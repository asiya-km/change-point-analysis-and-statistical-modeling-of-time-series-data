"""
Bayesian Change Point Analysis for Brent Oil Prices.
Implements various change point detection models using PyMC3.
"""

import numpy as np
import pandas as pd
import pymc3 as pm
import arviz as az
from typing import List, Tuple, Dict, Optional
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

class BayesianChangePointModel:
    """
    Bayesian change point detection model using PyMC3.
    """
    
    def __init__(self, data: pd.DataFrame):
        """
        Initialize the change point model.
        
        Args:
            data: DataFrame with 'Date' and 'Price' columns
        """
        self.data = data
        self.model = None
        self.trace = None
        self.change_points = []
        
    def single_change_point_model(self, price_col: str = 'Price') -> pm.Model:
        """
        Create a single change point model.
        
        Args:
            price_col: Column name for the price data
            
        Returns:
            PyMC3 model
        """
        prices = self.data[price_col].values
        n = len(prices)
        
        with pm.Model() as model:
            # Prior for change point location (tau)
            tau = pm.DiscreteUniform('tau', lower=0, upper=n-1)
            
            # Prior for means before and after change point
            mu1 = pm.Normal('mu1', mu=prices.mean(), sd=prices.std()*2)
            mu2 = pm.Normal('mu2', mu=prices.mean(), sd=prices.std()*2)
            
            # Prior for standard deviation
            sigma = pm.HalfNormal('sigma', sd=prices.std())
            
            # Switch function to select correct mean
            mu = pm.math.switch(tau >= np.arange(n), mu1, mu2)
            likelihood = pm.Normal('likelihood', mu=mu, sd=sigma, observed=prices)
            
        self.model = model
        return model
    
    def volatility_change_point_model(self, price_col: str = 'Price_Returns') -> pm.Model:
        """
        Create a change point model that detects changes in volatility.
        
        Args:
            price_col: Column name for the returns data
            
        Returns:
            PyMC3 model
        """
        returns = self.data[price_col].values
        n = len(returns)
        
        with pm.Model() as model:
            # Prior for change point location
            tau = pm.DiscreteUniform('tau', lower=0, upper=n-1)
            
            # Prior for volatility before and after change point
            sigma1 = pm.HalfNormal('sigma1', sd=returns.std())
            sigma2 = pm.HalfNormal('sigma2', sd=returns.std())
            
            # Switch function for volatility
            sigma = pm.math.switch(tau >= np.arange(n), sigma1, sigma2)
            
            # Likelihood (returns are typically mean-zero)
            likelihood = pm.Normal('likelihood', mu=0, sd=sigma, observed=returns)
            
        self.model = model
        return model
    
    def multiple_change_points_model(self, n_changepoints: int = 3, 
                                   price_col: str = 'Price') -> pm.Model:
        """
        Create a multiple change points model.
        
        Args:
            n_changepoints: Number of change points to detect
            price_col: Column name for the price data
            
        Returns:
            PyMC3 model
        """
        prices = self.data[price_col].values
        n = len(prices)
        
        with pm.Model() as model:
            # Priors for change point locations
            cps = pm.Uniform('cps', lower=0, upper=n-1, shape=n_changepoints)
            
            # Sort change points
            cps_sorted = pm.Deterministic('cps_sorted', pm.math.sort(cps))
            
            # Priors for means in each segment
            mus = pm.Normal('mus', mu=prices.mean(), sd=prices.std()*2, 
                           shape=n_changepoints + 1)
            
            # Prior for standard deviation
            sigma = pm.HalfNormal('sigma', sd=prices.std())
            
            # Create segment indicators
            segment_idx = pm.Deterministic('segment_idx', 
                pm.math.searchsorted(cps_sorted, np.arange(n)))
            
            # Likelihood
            mu = mus[segment_idx]
            likelihood = pm.Normal('likelihood', mu=mu, sd=sigma, observed=prices)
            
        self.model = model
        return model
    
    def hierarchical_change_point_model(self, price_col: str = 'Price') -> pm.Model:
        """
        Create a hierarchical change point model with varying volatility.
        
        Args:
            price_col: Column name for the price data
            
        Returns:
            PyMC3 model
        """
        prices = self.data[price_col].values
        n = len(prices)
        
        with pm.Model() as model:
            # Hyperpriors
            mu_global = pm.Normal('mu_global', mu=prices.mean(), sd=prices.std())
            sigma_global = pm.HalfNormal('sigma_global', sd=prices.std())
            
            # Number of change points (Poisson prior)
            n_cp = pm.Poisson('n_cp', mu=3)
            
            # Change point locations (if n_cp > 0)
            def create_cps():
                with pm.Model():
                    cps = pm.Uniform('cps', lower=0, upper=n-1, shape=n_cp)
                    return cps
            
            # Segment means and volatilities
            mus = pm.Normal('mus', mu=mu_global, sd=sigma_global, shape=n_cp + 1)
            sigmas = pm.HalfNormal('sigmas', sd=sigma_global, shape=n_cp + 1)
            
            # Likelihood (simplified for demonstration)
            likelihood = pm.Normal('likelihood', mu=mus[0], sd=sigmas[0], 
                                 observed=prices)
            
        self.model = model
        return model
    
    def fit_model(self, model: pm.Model = None, draws: int = 2000, 
                  tune: int = 1000, chains: int = 2) -> az.InferenceData:
        """
        Fit the Bayesian model using MCMC sampling.
        
        Args:
            model: PyMC3 model to fit
            draws: Number of posterior draws
            tune: Number of tuning steps
            chains: Number of MCMC chains
            
        Returns:
            ArviZ inference data object
        """
        if model is None:
            model = self.model
        
        with model:
            # Use NUTS sampler
            trace = pm.sample(draws=draws, tune=tune, chains=chains, 
                            return_inferencedata=True)
        
        self.trace = trace
        return trace
    
    def check_convergence(self) -> Dict:
        """
        Check model convergence using diagnostic tests.
        
        Returns:
            Dictionary with convergence diagnostics
        """
        if self.trace is None:
            raise ValueError("Model must be fitted before checking convergence")
        
        # Get summary statistics
        summary = az.summary(self.trace)
        
        # Check Gelman-Rubin statistic (r_hat)
        r_hat_values = summary['r_hat'].values
        convergence_good = all(r_hat < 1.01 for r_hat in r_hat_values)
        
        # Check effective sample size
        ess_values = summary['ess_bulk'].values
        ess_good = all(ess > 1000 for ess in ess_values)
        
        # Check autocorrelation
        autocorr = az.autocorr(self.trace)
        autocorr_good = np.max(autocorr) < 0.1
        
        return {
            'converged': convergence_good and ess_good and autocorr_good,
            'r_hat_max': np.max(r_hat_values),
            'ess_min': np.min(ess_values),
            'autocorr_max': np.max(autocorr),
            'summary': summary
        }
    
    def extract_change_points(self, threshold: float = 0.1) -> List[datetime]:
        """
        Extract change points from the posterior samples.
        
        Args:
            threshold: Threshold for change point detection
            
        Returns:
            List of change point dates
        """
        if self.trace is None:
            raise ValueError("Model must be fitted before extracting change points")
        
        # Get posterior samples
        posterior = self.trace.posterior
        
        if 'tau' in posterior:
            # Single change point model
            tau_samples = posterior['tau'].values.flatten()
            tau_mean = np.mean(tau_samples)
            tau_std = np.std(tau_samples)
            
            # Convert to date
            cp_date = self.data.iloc[int(tau_mean)]['Date']
            self.change_points = [cp_date]
            
        elif 'cp' in posterior:
            # Alternative single change point model
            cp_samples = posterior['cp'].values.flatten()
            cp_mean = np.mean(cp_samples)
            cp_std = np.std(cp_samples)
            
            # Convert to date
            cp_date = self.data.iloc[int(cp_mean)]['Date']
            self.change_points = [cp_date]
            
        elif 'cps_sorted' in posterior:
            # Multiple change points model
            cps_samples = posterior['cps_sorted'].values
            cp_means = np.mean(cps_samples, axis=(0, 1))
            
            # Convert to dates
            cp_dates = [self.data.iloc[int(cp)]['Date'] for cp in cp_means]
            self.change_points = cp_dates
            
        return self.change_points
    
    def quantify_impact(self, change_point_date: datetime, 
                       window_days: int = 30) -> Dict:
        """
        Quantify the impact of a change point on oil prices.
        
        Args:
            change_point_date: Date of the detected change point
            window_days: Number of days to analyze around the change point
            
        Returns:
            Dictionary with impact metrics
        """
        # Define windows
        pre_window_start = change_point_date - timedelta(days=window_days)
        pre_window_end = change_point_date
        post_window_start = change_point_date
        post_window_end = change_point_date + timedelta(days=window_days)
        
        # Extract data
        pre_change = self.data[
            (self.data['Date'] >= pre_window_start) & 
            (self.data['Date'] < pre_window_end)
        ]
        post_change = self.data[
            (self.data['Date'] >= post_window_start) & 
            (self.data['Date'] <= post_window_end)
        ]
        
        if len(pre_change) == 0 or len(post_change) == 0:
            return {'error': 'Insufficient data for analysis'}
        
        # Calculate impact metrics
        pre_mean = pre_change['Price'].mean()
        post_mean = post_change['Price'].mean()
        price_change = post_mean - pre_mean
        price_change_pct = ((post_mean / pre_mean) - 1) * 100
        
        pre_vol = pre_change['Price_Returns'].std()
        post_vol = post_change['Price_Returns'].std()
        vol_change = post_vol - pre_vol
        vol_change_pct = ((post_vol / pre_vol) - 1) * 100
        
        return {
            'change_point_date': change_point_date,
            'pre_change_mean': pre_mean,
            'post_change_mean': post_mean,
            'price_change': price_change,
            'price_change_pct': price_change_pct,
            'pre_change_volatility': pre_vol,
            'post_change_volatility': post_vol,
            'volatility_change': vol_change,
            'volatility_change_pct': vol_change_pct,
            'max_price': post_change['Price'].max(),
            'min_price': post_change['Price'].min(),
            'price_range': post_change['Price'].max() - post_change['Price'].min()
        }
    
    def associate_with_events(self, events_data: pd.DataFrame, 
                             window_days: int = 30) -> List[Dict]:
        """
        Associate detected change points with geopolitical events.
        
        Args:
            events_data: DataFrame with geopolitical events
            window_days: Number of days to consider for matching
            
        Returns:
            List of dictionaries with event associations
        """
        associations = []
        
        for cp_date in self.change_points:
            # Find events within the window
            window_start = cp_date - timedelta(days=window_days)
            window_end = cp_date + timedelta(days=window_days)
            
            relevant_events = events_data[
                (events_data['Date'] >= window_start) &
                (events_data['Date'] <= window_end)
            ]
            
            # Calculate impact for this change point
            impact = self.quantify_impact(cp_date, window_days)
            
            for _, event in relevant_events.iterrows():
                days_diff = abs((event['Date'] - cp_date).days)
                associations.append({
                    'change_point_date': cp_date,
                    'event_date': event['Date'],
                    'event': event['Event'],
                    'category': event['Category'],
                    'impact_score': event['Impact_Score'],
                    'description': event['Description'],
                    'days_difference': days_diff,
                    'price_impact': impact
                })
        
        return associations
    
    def plot_posterior(self, figsize: Tuple[int, int] = (12, 8)):
        """
        Plot posterior distributions and diagnostics.
        
        Args:
            figsize: Figure size
        """
        if self.trace is None:
            raise ValueError("Model must be fitted before plotting")
        
        fig, axes = plt.subplots(2, 2, figsize=figsize)
        
        # Plot 1: Posterior distributions
        az.plot_posterior(self.trace, ax=axes[0, 0])
        axes[0, 0].set_title('Posterior Distributions')
        
        # Plot 2: Trace plot
        az.plot_trace(self.trace, ax=axes[0, 1])
        axes[0, 1].set_title('Trace Plot')
        
        # Plot 3: Price series with change points
        axes[1, 0].plot(self.data['Date'], self.data['Price'])
        for cp in self.change_points:
            axes[1, 0].axvline(x=cp, color='red', linestyle='--', alpha=0.7)
        axes[1, 0].set_title('Price Series with Change Points')
        axes[1, 0].tick_params(axis='x', rotation=45)
        
        # Plot 4: Autocorrelation
        az.plot_autocorr(self.trace, ax=axes[1, 1])
        axes[1, 1].set_title('Autocorrelation')
        
        plt.tight_layout()
        plt.show()
    
    def get_model_summary(self) -> pd.DataFrame:
        """
        Get summary statistics for the fitted model.
        
        Returns:
            DataFrame with model summary
        """
        if self.trace is None:
            raise ValueError("Model must be fitted before getting summary")
        
        summary = az.summary(self.trace)
        return summary

class ChangePointAnalyzer:
    """
    High-level interface for change point analysis.
    """
    
    def __init__(self, data: pd.DataFrame):
        """
        Initialize the analyzer.
        
        Args:
            data: DataFrame with price data
        """
        self.data = data
        self.models = {}
        self.results = {}
    
    def run_single_change_point_analysis(self) -> Dict:
        """
        Run single change point analysis.
        
        Returns:
            Dictionary with results
        """
        model = BayesianChangePointModel(self.data)
        cp_model = model.single_change_point_model()
        trace = model.fit_model(cp_model)
        
        # Check convergence
        convergence = model.check_convergence()
        
        # Extract change points
        change_points = model.extract_change_points()
        
        # Quantify impacts
        impacts = []
        for cp in change_points:
            impact = model.quantify_impact(cp)
            impacts.append(impact)
        
        results = {
            'model': model,
            'trace': trace,
            'change_points': change_points,
            'convergence': convergence,
            'impacts': impacts,
            'summary': model.get_model_summary()
        }
        
        self.models['single_cp'] = model
        self.results['single_cp'] = results
        
        return results
    
    def run_volatility_change_point_analysis(self) -> Dict:
        """
        Run volatility change point analysis.
        
        Returns:
            Dictionary with results
        """
        model = BayesianChangePointModel(self.data)
        cp_model = model.volatility_change_point_model()
        trace = model.fit_model(cp_model)
        
        # Check convergence
        convergence = model.check_convergence()
        
        # Extract change points
        change_points = model.extract_change_points()
        
        # Quantify impacts
        impacts = []
        for cp in change_points:
            impact = model.quantify_impact(cp)
            impacts.append(impact)
        
        results = {
            'model': model,
            'trace': trace,
            'change_points': change_points,
            'convergence': convergence,
            'impacts': impacts,
            'summary': model.get_model_summary()
        }
        
        self.models['volatility_cp'] = model
        self.results['volatility_cp'] = results
        
        return results
    
    def run_multiple_change_points_analysis(self, n_changepoints: int = 3) -> Dict:
        """
        Run multiple change points analysis.
        
        Args:
            n_changepoints: Number of change points to detect
            
        Returns:
            Dictionary with results
        """
        model = BayesianChangePointModel(self.data)
        cp_model = model.multiple_change_points_model(n_changepoints)
        trace = model.fit_model(cp_model)
        
        # Check convergence
        convergence = model.check_convergence()
        
        # Extract change points
        change_points = model.extract_change_points()
        
        # Quantify impacts
        impacts = []
        for cp in change_points:
            impact = model.quantify_impact(cp)
            impacts.append(impact)
        
        results = {
            'model': model,
            'trace': trace,
            'change_points': change_points,
            'convergence': convergence,
            'impacts': impacts,
            'summary': model.get_model_summary()
        }
        
        self.models['multiple_cp'] = model
        self.results['multiple_cp'] = results
        
        return results
    
    def associate_events_with_changes(self, events_data: pd.DataFrame) -> Dict:
        """
        Associate all detected change points with geopolitical events.
        
        Args:
            events_data: DataFrame with geopolitical events
            
        Returns:
            Dictionary with event associations
        """
        associations = {}
        
        for model_name, result in self.results.items():
            model = result['model']
            change_points = result['change_points']
            
            # Associate events with change points
            event_associations = model.associate_with_events(events_data)
            associations[model_name] = event_associations
        
        return associations
    
    def compare_models(self) -> pd.DataFrame:
        """
        Compare different change point models.
        
        Returns:
            DataFrame with model comparison
        """
        if len(self.results) < 2:
            raise ValueError("Need at least 2 models to compare")
        
        comparison_data = []
        
        for model_name, result in self.results.items():
            # Calculate WAIC (Widely Applicable Information Criterion)
            waic = az.waic(result['trace'])
            
            # Calculate LOO (Leave-One-Out cross-validation)
            loo = az.loo(result['trace'])
            
            # Check convergence
            convergence = result['convergence']['converged']
            
            comparison_data.append({
                'Model': model_name,
                'WAIC': waic.waic,
                'LOO': loo.loo,
                'Change_Points': len(result['change_points']),
                'Converged': convergence,
                'Effective_Sample_Size': result['trace'].posterior.dims['draw']
            })
        
        return pd.DataFrame(comparison_data)
    
    def plot_all_results(self, figsize: Tuple[int, int] = (15, 10)):
        """
        Plot results from all models.
        
        Args:
            figsize: Figure size
        """
        n_models = len(self.results)
        fig, axes = plt.subplots(n_models, 1, figsize=figsize)
        
        if n_models == 1:
            axes = [axes]
        
        for i, (model_name, result) in enumerate(self.results.items()):
            ax = axes[i]
            
            # Plot price series
            ax.plot(self.data['Date'], self.data['Price'], alpha=0.7)
            
            # Plot change points
            for cp in result['change_points']:
                ax.axvline(x=cp, color='red', linestyle='--', alpha=0.8)
            
            ax.set_title(f'{model_name.replace("_", " ").title()} Analysis')
            ax.tick_params(axis='x', rotation=45)
        
        plt.tight_layout()
        plt.show()

def run_complete_analysis(data: pd.DataFrame, events_data: pd.DataFrame = None) -> Dict:
    """
    Run complete change point analysis pipeline.
    
    Args:
        data: DataFrame with price data
        events_data: DataFrame with geopolitical events (optional)
        
    Returns:
        Dictionary with all analysis results
    """
    analyzer = ChangePointAnalyzer(data)
    
    # Run different models
    single_cp_results = analyzer.run_single_change_point_analysis()
    volatility_cp_results = analyzer.run_volatility_change_point_analysis()
    multiple_cp_results = analyzer.run_multiple_change_points_analysis(n_changepoints=3)
    
    # Compare models
    model_comparison = analyzer.compare_models()
    
    # Associate with events if provided
    event_associations = {}
    if events_data is not None:
        event_associations = analyzer.associate_events_with_changes(events_data)
    
    # Plot results
    analyzer.plot_all_results()
    
    return {
        'single_change_point': single_cp_results,
        'volatility_change_point': volatility_cp_results,
        'multiple_change_points': multiple_cp_results,
        'model_comparison': model_comparison,
        'event_associations': event_associations,
        'analyzer': analyzer
    }

if __name__ == "__main__":
    # Example usage
    from data_processing import BrentOilDataProcessor, GeopoliticalEventsProcessor
    
    # Load and process data
    processor = BrentOilDataProcessor()
    data = processor.load_brent_data()
    cleaned_data = processor.clean_data(data)
    
    # Load events data
    events_processor = GeopoliticalEventsProcessor()
    events_data = events_processor.load_events_data()
    
    # Run analysis
    results = run_complete_analysis(cleaned_data, events_data)
    
    print("Change Point Analysis Complete!")
    print(f"Single CP Model: {len(results['single_change_point']['change_points'])} change points")
    print(f"Volatility CP Model: {len(results['volatility_change_point']['change_points'])} change points")
    print(f"Multiple CP Model: {len(results['multiple_change_points']['change_points'])} change points")
    
    # Print event associations
    if results['event_associations']:
        print("\nEvent Associations:")
        for model_name, associations in results['event_associations'].items():
            print(f"\n{model_name}:")
            for assoc in associations:
                print(f"  {assoc['change_point_date'].strftime('%Y-%m-%d')} -> {assoc['event']} (Impact: {assoc['price_impact']['price_change_pct']:.1f}%)") 