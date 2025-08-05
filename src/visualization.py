"""
Visualization module for Brent oil price analysis.
Provides comprehensive plotting functions for time series data and change point analysis.
"""

import matplotlib.pyplot as plt
import seaborn as sns
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np
from typing import List, Dict, Tuple, Optional
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

# Set style
plt.style.use('seaborn-v0_8')
sns.set_palette("husl")

class TimeSeriesVisualizer:
    """
    Comprehensive visualization class for time series analysis.
    """
    
    def __init__(self, data: pd.DataFrame):
        """
        Initialize the visualizer.
        
        Args:
            data: DataFrame with time series data
        """
        self.data = data
        self.figsize = (12, 8)
    
    def plot_price_series(self, change_points: List[datetime] = None, 
                         events: pd.DataFrame = None, 
                         figsize: Tuple[int, int] = None) -> go.Figure:
        """
        Create an interactive price series plot with change points and events.
        
        Args:
            change_points: List of change point dates
            events: DataFrame with geopolitical events
            figsize: Figure size
            
        Returns:
            Plotly figure object
        """
        if figsize is None:
            figsize = self.figsize
        
        fig = go.Figure()
        
        # Main price series
        fig.add_trace(go.Scatter(
            x=self.data['Date'],
            y=self.data['Price'],
            mode='lines',
            name='Brent Oil Price',
            line=dict(color='blue', width=2),
            hovertemplate='<b>Date:</b> %{x}<br><b>Price:</b> $%{y:.2f}<extra></extra>'
        ))
        
        # Add change points
        if change_points:
            for i, cp in enumerate(change_points):
                fig.add_vline(
                    x=cp,
                    line_dash="dash",
                    line_color="red",
                    annotation_text=f"Change Point {i+1}",
                    annotation_position="top right"
                )
        
        # Add events
        if events is not None:
            for _, event in events.iterrows():
                fig.add_vline(
                    x=event['Date'],
                    line_dash="dot",
                    line_color="orange",
                    annotation_text=event['Event'][:20] + "...",
                    annotation_position="bottom right"
                )
        
        fig.update_layout(
            title="Brent Oil Price Time Series with Change Points",
            xaxis_title="Date",
            yaxis_title="Price (USD per barrel)",
            hovermode='x unified',
            height=600
        )
        
        return fig
    
    def plot_returns_analysis(self, figsize: Tuple[int, int] = None) -> go.Figure:
        """
        Create returns analysis plots.
        
        Args:
            figsize: Figure size
            
        Returns:
            Plotly figure object
        """
        if figsize is None:
            figsize = self.figsize
        
        fig = make_subplots(
            rows=3, cols=1,
            subplot_titles=('Price Returns', 'Returns Distribution', 'Autocorrelation'),
            vertical_spacing=0.1
        )
        
        # Returns time series
        fig.add_trace(
            go.Scatter(
                x=self.data['Date'],
                y=self.data['Price_Returns'],
                mode='lines',
                name='Returns',
                line=dict(color='green', width=1)
            ),
            row=1, col=1
        )
        
        # Returns distribution
        fig.add_trace(
            go.Histogram(
                x=self.data['Price_Returns'],
                nbinsx=50,
                name='Returns Distribution',
                marker_color='lightblue'
            ),
            row=2, col=1
        )
        
        # Autocorrelation
        max_lag = 50
        autocorr = [1.0]
        for lag in range(1, max_lag + 1):
            corr = self.data['Price_Returns'].autocorr(lag=lag)
            autocorr.append(corr)
        
        fig.add_trace(
            go.Bar(
                x=list(range(max_lag + 1)),
                y=autocorr,
                name='Autocorrelation',
                marker_color='purple'
            ),
            row=3, col=1
        )
        
        fig.update_layout(
            title="Returns Analysis",
            height=800,
            showlegend=False
        )
        
        return fig
    
    def plot_volatility_analysis(self, window: int = 30, 
                                figsize: Tuple[int, int] = None) -> go.Figure:
        """
        Create volatility analysis plots.
        
        Args:
            window: Rolling window size
            figsize: Figure size
            
        Returns:
            Plotly figure object
        """
        if figsize is None:
            figsize = self.figsize
        
        # Calculate rolling volatility
        rolling_vol = self.data['Price_Returns'].rolling(window=window).std()
        
        fig = make_subplots(
            rows=2, cols=1,
            subplot_titles=('Rolling Volatility', 'Volatility Clustering'),
            vertical_spacing=0.1
        )
        
        # Rolling volatility
        fig.add_trace(
            go.Scatter(
                x=self.data['Date'],
                y=rolling_vol,
                mode='lines',
                name=f'{window}-Day Rolling Volatility',
                line=dict(color='red', width=2)
            ),
            row=1, col=1
        )
        
        # Volatility clustering (scatter of returns vs lagged returns)
        lagged_returns = self.data['Price_Returns'].shift(1)
        
        fig.add_trace(
            go.Scatter(
                x=lagged_returns,
                y=self.data['Price_Returns'],
                mode='markers',
                name='Returns vs Lagged Returns',
                marker=dict(color='blue', size=3, opacity=0.6)
            ),
            row=2, col=1
        )
        
        fig.update_layout(
            title="Volatility Analysis",
            height=600,
            showlegend=False
        )
        
        return fig
    
    def plot_change_point_posterior(self, trace, change_points: List[datetime],
                                   figsize: Tuple[int, int] = None) -> go.Figure:
        """
        Create posterior distribution plots for change points.
        
        Args:
            trace: PyMC3 trace object
            change_points: List of detected change points
            figsize: Figure size
            
        Returns:
            Plotly figure object
        """
        if figsize is None:
            figsize = self.figsize
        
        fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=('Change Point Posterior', 'Parameter Distributions', 
                           'Price with Change Points', 'Trace Plot'),
            specs=[[{"secondary_y": False}, {"secondary_y": False}],
                   [{"secondary_y": False}, {"secondary_y": False}]]
        )
        
        # Change point posterior distribution
        if 'cp' in trace.posterior:
            cp_samples = trace.posterior['cp'].values.flatten()
            fig.add_trace(
                go.Histogram(
                    x=cp_samples,
                    nbinsx=50,
                    name='CP Posterior',
                    marker_color='lightgreen'
                ),
                row=1, col=1
            )
        
        # Parameter distributions
        if 'mu1' in trace.posterior and 'mu2' in trace.posterior:
            mu1_samples = trace.posterior['mu1'].values.flatten()
            mu2_samples = trace.posterior['mu2'].values.flatten()
            
            fig.add_trace(
                go.Histogram(
                    x=mu1_samples,
                    nbinsx=30,
                    name='μ1 (Before CP)',
                    marker_color='blue',
                    opacity=0.7
                ),
                row=1, col=2
            )
            
            fig.add_trace(
                go.Histogram(
                    x=mu2_samples,
                    nbinsx=30,
                    name='μ2 (After CP)',
                    marker_color='red',
                    opacity=0.7
                ),
                row=1, col=2
            )
        
        # Price series with change points
        fig.add_trace(
            go.Scatter(
                x=self.data['Date'],
                y=self.data['Price'],
                mode='lines',
                name='Price',
                line=dict(color='blue', width=2)
            ),
            row=2, col=1
        )
        
        for cp in change_points:
            fig.add_vline(
                x=cp,
                line_dash="dash",
                line_color="red",
                row=2, col=1
            )
        
        # Trace plot
        if 'cp' in trace.posterior:
            cp_trace = trace.posterior['cp'].values[0, :, 0]  # First chain
            fig.add_trace(
                go.Scatter(
                    x=list(range(len(cp_trace))),
                    y=cp_trace,
                    mode='lines',
                    name='CP Trace',
                    line=dict(color='purple', width=1)
                ),
                row=2, col=2
            )
        
        fig.update_layout(
            title="Change Point Analysis Results",
            height=800,
            showlegend=True
        )
        
        return fig
    
    def plot_event_correlation(self, change_points: List[datetime], 
                              events: pd.DataFrame,
                              figsize: Tuple[int, int] = None) -> go.Figure:
        """
        Create event correlation analysis plots.
        
        Args:
            change_points: List of detected change points
            events: DataFrame with geopolitical events
            figsize: Figure size
            
        Returns:
            Plotly figure object
        """
        if figsize is None:
            figsize = self.figsize
        
        fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=('Events by Category', 'Impact Score Distribution',
                           'Events Timeline', 'Change Points vs Events'),
            specs=[[{"type": "pie"}, {"type": "histogram"}],
                   [{"type": "scatter"}, {"type": "scatter"}]]
        )
        
        # Events by category
        category_counts = events['Category'].value_counts()
        fig.add_trace(
            go.Pie(
                labels=category_counts.index,
                values=category_counts.values,
                name="Events by Category"
            ),
            row=1, col=1
        )
        
        # Impact score distribution
        fig.add_trace(
            go.Histogram(
                x=events['Impact_Score'],
                nbinsx=10,
                name='Impact Score Distribution',
                marker_color='orange'
            ),
            row=1, col=2
        )
        
        # Events timeline
        fig.add_trace(
            go.Scatter(
                x=events['Date'],
                y=events['Impact_Score'],
                mode='markers+text',
                text=events['Event'],
                textposition="top center",
                name='Events Timeline',
                marker=dict(
                    size=events['Impact_Score'] * 3,
                    color=events['Impact_Score'],
                    colorscale='Reds',
                    showscale=True
                )
            ),
            row=2, col=1
        )
        
        # Change points vs events
        cp_dates = pd.Series(change_points)
        fig.add_trace(
            go.Scatter(
                x=cp_dates,
                y=[1] * len(cp_dates),
                mode='markers',
                name='Change Points',
                marker=dict(symbol='diamond', size=15, color='red')
            ),
            row=2, col=2
        )
        
        fig.add_trace(
            go.Scatter(
                x=events['Date'],
                y=[0.5] * len(events),
                mode='markers',
                name='Events',
                marker=dict(symbol='circle', size=10, color='blue')
            ),
            row=2, col=2
        )
        
        fig.update_layout(
            title="Event Correlation Analysis",
            height=800,
            showlegend=True
        )
        
        return fig
    
    def create_dashboard_plots(self, change_points: List[datetime] = None,
                              events: pd.DataFrame = None) -> Dict[str, go.Figure]:
        """
        Create all dashboard plots.
        
        Args:
            change_points: List of change point dates
            events: DataFrame with geopolitical events
            
        Returns:
            Dictionary of plotly figures
        """
        plots = {}
        
        # Main price series
        plots['price_series'] = self.plot_price_series(change_points, events)
        
        # Returns analysis
        plots['returns_analysis'] = self.plot_returns_analysis()
        
        # Volatility analysis
        plots['volatility_analysis'] = self.plot_volatility_analysis()
        
        # Event correlation
        if events is not None and change_points is not None:
            plots['event_correlation'] = self.plot_event_correlation(change_points, events)
        
        return plots

def create_summary_statistics(data: pd.DataFrame) -> pd.DataFrame:
    """
    Create summary statistics table.
    
    Args:
        data: DataFrame with price data
        
    Returns:
        DataFrame with summary statistics
    """
    stats = {
        'Metric': [
            'Mean Price',
            'Median Price',
            'Standard Deviation',
            'Minimum Price',
            'Maximum Price',
            'Total Return',
            'Annualized Return',
            'Volatility',
            'Skewness',
            'Kurtosis'
        ],
        'Value': [
            f"${data['Price'].mean():.2f}",
            f"${data['Price'].median():.2f}",
            f"${data['Price'].std():.2f}",
            f"${data['Price'].min():.2f}",
            f"${data['Price'].max():.2f}",
            f"{((data['Price'].iloc[-1] / data['Price'].iloc[0] - 1) * 100):.2f}%",
            f"{((data['Price'].iloc[-1] / data['Price'].iloc[0]) ** (365.25 / len(data)) - 1) * 100:.2f}%",
            f"{data['Price_Returns'].std() * np.sqrt(252) * 100:.2f}%",
            f"{data['Price_Returns'].skew():.3f}",
            f"{data['Price_Returns'].kurtosis():.3f}"
        ]
    }
    
    return pd.DataFrame(stats)

if __name__ == "__main__":
    # Example usage
    from data_processing import BrentOilDataProcessor
    
    # Load data
    processor = BrentOilDataProcessor()
    data = processor.load_brent_data()
    cleaned_data = processor.clean_data(data)
    
    # Create visualizer
    viz = TimeSeriesVisualizer(cleaned_data)
    
    # Create plots
    price_plot = viz.plot_price_series()
    returns_plot = viz.plot_returns_analysis()
    volatility_plot = viz.plot_volatility_analysis()
    
    print("Visualization module ready!") 