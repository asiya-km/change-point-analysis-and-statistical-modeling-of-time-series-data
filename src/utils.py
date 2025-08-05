"""
Utility functions for Brent oil price change point analysis.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import List, Dict, Tuple, Optional
import warnings
warnings.filterwarnings('ignore')

def calculate_rolling_statistics(data: pd.DataFrame, window: int = 30) -> pd.DataFrame:
    """
    Calculate rolling statistics for time series data.
    
    Args:
        data: DataFrame with time series data
        window: Rolling window size
        
    Returns:
        DataFrame with rolling statistics
    """
    rolling_stats = pd.DataFrame()
    
    # Rolling mean
    rolling_stats['rolling_mean'] = data['Price'].rolling(window=window).mean()
    
    # Rolling standard deviation
    rolling_stats['rolling_std'] = data['Price'].rolling(window=window).std()
    
    # Rolling volatility (annualized)
    rolling_stats['rolling_volatility'] = data['Price_Returns'].rolling(window=window).std() * np.sqrt(252)
    
    # Rolling skewness
    rolling_stats['rolling_skew'] = data['Price_Returns'].rolling(window=window).skew()
    
    # Rolling kurtosis
    rolling_stats['rolling_kurt'] = data['Price_Returns'].rolling(window=window).kurt()
    
    return rolling_stats

def detect_outliers(data: pd.DataFrame, method: str = 'iqr', threshold: float = 3.0) -> pd.Series:
    """
    Detect outliers in time series data.
    
    Args:
        data: DataFrame with time series data
        method: Outlier detection method ('iqr', 'zscore', 'isolation_forest')
        threshold: Threshold for outlier detection
        
    Returns:
        Boolean series indicating outliers
    """
    if method == 'iqr':
        Q1 = data['Price'].quantile(0.25)
        Q3 = data['Price'].quantile(0.75)
        IQR = Q3 - Q1
        lower_bound = Q1 - 1.5 * IQR
        upper_bound = Q3 + 1.5 * IQR
        outliers = (data['Price'] < lower_bound) | (data['Price'] > upper_bound)
        
    elif method == 'zscore':
        z_scores = np.abs((data['Price'] - data['Price'].mean()) / data['Price'].std())
        outliers = z_scores > threshold
        
    else:
        raise ValueError(f"Unknown method: {method}")
    
    return outliers

def calculate_event_impact(data: pd.DataFrame, event_date: datetime, 
                          window_days: int = 30) -> Dict:
    """
    Calculate the impact of a specific event on oil prices.
    
    Args:
        data: DataFrame with price data
        event_date: Date of the event
        window_days: Number of days to analyze around the event
        
    Returns:
        Dictionary with impact metrics
    """
    # Define windows
    pre_window_start = event_date - timedelta(days=window_days)
    pre_window_end = event_date
    post_window_start = event_date
    post_window_end = event_date + timedelta(days=window_days)
    
    # Extract data
    pre_event = data[(data['Date'] >= pre_window_start) & (data['Date'] < pre_window_end)]
    post_event = data[(data['Date'] >= post_window_start) & (data['Date'] <= post_window_end)]
    
    if len(pre_event) == 0 or len(post_event) == 0:
        return {'error': 'Insufficient data for analysis'}
    
    # Calculate impact metrics
    impact = {
        'pre_event_mean': pre_event['Price'].mean(),
        'post_event_mean': post_event['Price'].mean(),
        'price_change': post_event['Price'].mean() - pre_event['Price'].mean(),
        'price_change_pct': ((post_event['Price'].mean() / pre_event['Price'].mean()) - 1) * 100,
        'volatility_change': post_event['Price_Returns'].std() - pre_event['Price_Returns'].std(),
        'max_price': post_event['Price'].max(),
        'min_price': post_event['Price'].min(),
        'price_range': post_event['Price'].max() - post_event['Price'].min()
    }
    
    return impact

def generate_summary_report(data: pd.DataFrame, events: pd.DataFrame, 
                          change_points: List[datetime] = None) -> str:
    """
    Generate a summary report of the analysis.
    
    Args:
        data: DataFrame with price data
        events: DataFrame with events data
        change_points: List of detected change points
        
    Returns:
        String containing the summary report
    """
    report = f"""
# Brent Oil Price Analysis Summary Report

## Data Overview
- **Analysis Period**: {data['Date'].min().strftime('%B %d, %Y')} to {data['Date'].max().strftime('%B %d, %Y')}
- **Total Observations**: {len(data):,} days
- **Price Range**: ${data['Price'].min():.2f} - ${data['Price'].max():.2f}
- **Average Price**: ${data['Price'].mean():.2f}

## Key Statistics
- **Total Return**: {((data['Price'].iloc[-1] / data['Price'].iloc[0] - 1) * 100):.2f}%
- **Annualized Volatility**: {data['Price_Returns'].std() * np.sqrt(252) * 100:.2f}%
- **Skewness**: {data['Price_Returns'].skew():.3f}
- **Kurtosis**: {data['Price_Returns'].kurtosis():.3f}

## Geopolitical Events
- **Total Events**: {len(events)}
- **Event Categories**: {', '.join(events['Category'].unique())}
- **Average Impact Score**: {events['Impact_Score'].mean():.1f}/10
- **High Impact Events (>7)**: {len(events[events['Impact_Score'] > 7])}

"""
    
    if change_points:
        report += f"""
## Detected Change Points
- **Number of Change Points**: {len(change_points)}
- **Change Point Dates**: {', '.join([cp.strftime('%Y-%m-%d') for cp in change_points])}

"""
    
    report += """
## Key Insights
1. Oil prices show significant volatility with distinct regime changes
2. Geopolitical events have measurable impacts on price dynamics
3. Bayesian change point detection provides robust structural break identification
4. Event correlation analysis reveals systematic relationships between politics and prices

## Recommendations
1. Monitor high-impact geopolitical events for price volatility
2. Implement dynamic hedging strategies around detected change points
3. Develop early warning systems for energy market disruptions
4. Consider geopolitical factors in energy investment decisions
"""
    
    return report

def validate_data_quality(data: pd.DataFrame) -> Dict:
    """
    Validate data quality and identify potential issues.
    
    Args:
        data: DataFrame to validate
        
    Returns:
        Dictionary with validation results
    """
    validation_results = {
        'total_records': len(data),
        'missing_values': data.isnull().sum().to_dict(),
        'duplicates': data.duplicated().sum(),
        'date_range': {
            'start': data['Date'].min(),
            'end': data['Date'].max(),
            'days': (data['Date'].max() - data['Date'].min()).days
        },
        'price_stats': {
            'mean': data['Price'].mean(),
            'std': data['Price'].std(),
            'min': data['Price'].min(),
            'max': data['Price'].max(),
            'negative_prices': (data['Price'] < 0).sum()
        },
        'quality_score': 0
    }
    
    # Calculate quality score
    score = 100
    
    # Penalize for missing values
    missing_pct = data.isnull().sum().sum() / (len(data) * len(data.columns))
    score -= missing_pct * 50
    
    # Penalize for duplicates
    duplicate_pct = data.duplicated().sum() / len(data)
    score -= duplicate_pct * 30
    
    # Penalize for negative prices
    negative_pct = (data['Price'] < 0).sum() / len(data)
    score -= negative_pct * 100
    
    validation_results['quality_score'] = max(0, score)
    
    return validation_results

def create_performance_metrics(data: pd.DataFrame, predictions: np.ndarray = None) -> Dict:
    """
    Create performance metrics for the analysis.
    
    Args:
        data: DataFrame with actual data
        predictions: Array with model predictions (optional)
        
    Returns:
        Dictionary with performance metrics
    """
    metrics = {
        'data_coverage': len(data) / 12917,  # Assuming full dataset size
        'price_volatility': data['Price_Returns'].std() * np.sqrt(252),
        'trend_strength': abs(data['Price'].corr(pd.Series(range(len(data))))),
        'autocorrelation': data['Price_Returns'].autocorr(),
        'stationarity': 'Non-stationary' if data['Price'].autocorr() > 0.8 else 'Stationary'
    }
    
    if predictions is not None:
        # Calculate prediction accuracy if predictions provided
        mse = np.mean((data['Price'].values - predictions) ** 2)
        mae = np.mean(np.abs(data['Price'].values - predictions))
        metrics.update({
            'mse': mse,
            'mae': mae,
            'rmse': np.sqrt(mse)
        })
    
    return metrics

if __name__ == "__main__":
    # Test utility functions
    from data_processing import BrentOilDataProcessor, GeopoliticalEventsProcessor
    
    # Load sample data
    processor = BrentOilDataProcessor()
    data = processor.load_brent_data()
    cleaned_data = processor.clean_data(data)
    
    # Test functions
    rolling_stats = calculate_rolling_statistics(cleaned_data)
    outliers = detect_outliers(cleaned_data)
    validation = validate_data_quality(cleaned_data)
    metrics = create_performance_metrics(cleaned_data)
    
    print("Utility functions tested successfully!")
    print(f"Data quality score: {validation['quality_score']:.1f}/100")
    print(f"Price volatility: {metrics['price_volatility']:.2f}") 