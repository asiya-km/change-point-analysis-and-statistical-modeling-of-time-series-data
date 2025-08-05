"""
Streamlit Dashboard for Brent Oil Price Change Point Analysis.
Interactive dashboard for exploring change points and geopolitical events.
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import sys
import os

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from data_processing import BrentOilDataProcessor, GeopoliticalEventsProcessor
from change_point_models import ChangePointAnalyzer, run_complete_analysis
from visualization import TimeSeriesVisualizer, create_summary_statistics

# Page configuration
st.set_page_config(
    page_title="Brent Oil Price Change Point Analysis",
    page_icon="🛢️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
    }
    .sidebar .sidebar-content {
        background-color: #f8f9fa;
    }
</style>
""", unsafe_allow_html=True)

def load_data():
    """Load and process data."""
    with st.spinner("Loading data..."):
        # Load Brent oil data
        processor = BrentOilDataProcessor()
        data = processor.load_brent_data()
        cleaned_data = processor.clean_data(data)
        
        # Load events data
        events_processor = GeopoliticalEventsProcessor()
        events_data = events_processor.load_events_data()
        
        return cleaned_data, events_data, processor

def main():
    """Main dashboard function."""
    
    # Header
    st.markdown('<h1 class="main-header">🛢️ Brent Oil Price Change Point Analysis</h1>', 
                unsafe_allow_html=True)
    st.markdown("### Detecting Structural Changes and Geopolitical Event Correlations")
    
    # Load data
    data, events, processor = load_data()
    
    # Sidebar
    st.sidebar.title("📊 Analysis Controls")
    
    # Analysis type selection
    analysis_type = st.sidebar.selectbox(
        "Select Analysis Type",
        ["Single Change Point", "Volatility Change Point", "Multiple Change Points", "Complete Analysis"]
    )
    
    # Date range selection
    st.sidebar.subheader("📅 Date Range")
    min_date = data['Date'].min()
    max_date = data['Date'].max()
    
    start_date = st.sidebar.date_input(
        "Start Date",
        value=min_date,
        min_value=min_date,
        max_value=max_date
    )
    
    end_date = st.sidebar.date_input(
        "End Date",
        value=max_date,
        min_value=min_date,
        max_value=max_date
    )
    
    # Filter data based on date range
    filtered_data = data[
        (data['Date'] >= pd.Timestamp(start_date)) &
        (data['Date'] <= pd.Timestamp(end_date))
    ]
    
    # Event filtering
    st.sidebar.subheader("🌍 Event Filtering")
    event_categories = events['Category'].unique()
    selected_categories = st.sidebar.multiselect(
        "Event Categories",
        options=event_categories,
        default=event_categories
    )
    
    filtered_events = events[events['Category'].isin(selected_categories)]
    
    # Main content
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📈 Overview", "🔍 Change Point Analysis", "🌍 Event Correlation", 
        "📊 Statistics", "📋 Report"
    ])
    
    with tab1:
        st.header("📈 Data Overview")
        
        # Key metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                "Current Price",
                f"${filtered_data['Price'].iloc[-1]:.2f}",
                f"{filtered_data['Price'].pct_change().iloc[-1]*100:.2f}%"
            )
        
        with col2:
            st.metric(
                "Average Price",
                f"${filtered_data['Price'].mean():.2f}",
                f"${filtered_data['Price'].std():.2f} std"
            )
        
        with col3:
            total_return = (filtered_data['Price'].iloc[-1] / filtered_data['Price'].iloc[0] - 1) * 100
            st.metric(
                "Total Return",
                f"{total_return:.2f}%",
                f"{len(filtered_data)} days"
            )
        
        with col4:
            volatility = filtered_data['Price_Returns'].std() * np.sqrt(252) * 100
            st.metric(
                "Annualized Volatility",
                f"{volatility:.2f}%",
                "252 trading days"
            )
        
        # Price series plot
        st.subheader("Price Time Series")
        viz = TimeSeriesVisualizer(filtered_data)
        price_fig = viz.plot_price_series(events=filtered_events)
        st.plotly_chart(price_fig, use_container_width=True)
        
        # Summary statistics
        st.subheader("Summary Statistics")
        stats_df = create_summary_statistics(filtered_data)
        st.dataframe(stats_df, use_container_width=True)
    
    with tab2:
        st.header("🔍 Change Point Analysis")
        
        if st.button("Run Change Point Analysis", type="primary"):
            with st.spinner("Running Bayesian change point analysis..."):
                try:
                    # Run analysis
                    analyzer = ChangePointAnalyzer(filtered_data)
                    
                    if analysis_type == "Single Change Point":
                        results = analyzer.run_single_change_point_analysis()
                    elif analysis_type == "Volatility Change Point":
                        results = analyzer.run_volatility_change_point_analysis()
                    elif analysis_type == "Multiple Change Points":
                        n_cp = st.sidebar.slider("Number of Change Points", 2, 5, 3)
                        results = analyzer.run_multiple_change_points_analysis(n_cp)
                    else:
                        results = run_complete_analysis(filtered_data, filtered_events)
                    
                    # Display results
                    st.success(f"Analysis complete! Found {len(results['change_points'])} change points.")
                    
                    # Change points table
                    st.subheader("Detected Change Points")
                    cp_df = pd.DataFrame({
                        'Change Point': range(1, len(results['change_points']) + 1),
                        'Date': results['change_points'],
                        'Price at CP': [filtered_data[filtered_data['Date'] >= cp]['Price'].iloc[0] 
                                      for cp in results['change_points']]
                    })
                    st.dataframe(cp_df, use_container_width=True)
                    
                    # Model summary
                    st.subheader("Model Summary")
                    summary_df = results['summary']
                    st.dataframe(summary_df, use_container_width=True)
                    
                    # Convergence diagnostics
                    if 'convergence' in results:
                        st.subheader("Convergence Diagnostics")
                        conv = results['convergence']
                        col1, col2, col3 = st.columns(3)
                        col1.metric("Converged", "Yes" if conv['converged'] else "No")
                        col2.metric("Max R-hat", f"{conv['r_hat_max']:.3f}")
                        col3.metric("Min ESS", f"{conv['ess_min']:.0f}")
                    
                    # Impact quantification
                    if 'impacts' in results:
                        st.subheader("Impact Quantification")
                        for i, impact in enumerate(results['impacts']):
                            if 'error' not in impact:
                                with st.expander(f"Change Point {i+1}: {impact['change_point_date'].strftime('%Y-%m-%d')}"):
                                    col1, col2 = st.columns(2)
                                    col1.metric("Price Change", f"${impact['price_change']:.2f}", f"{impact['price_change_pct']:.1f}%")
                                    col2.metric("Volatility Change", f"{impact['volatility_change']:.4f}", f"{impact['volatility_change_pct']:.1f}%")
                                    st.write(f"**Pre-change mean:** ${impact['pre_change_mean']:.2f}")
                                    st.write(f"**Post-change mean:** ${impact['post_change_mean']:.2f}")
                                    st.write(f"**Price range:** ${impact['min_price']:.2f} - ${impact['max_price']:.2f}")
                    
                    # Posterior plots
                    st.subheader("Posterior Distributions")
                    posterior_fig = viz.plot_change_point_posterior(
                        results['trace'], results['change_points']
                    )
                    st.plotly_chart(posterior_fig, use_container_width=True)
                    
                    # Store results in session state
                    st.session_state['analysis_results'] = results
                    
                except Exception as e:
                    st.error(f"Error during analysis: {str(e)}")
                    st.info("This might be due to computational limitations. Try a smaller date range.")
        
        # Display stored results if available
        if 'analysis_results' in st.session_state:
            st.subheader("Previous Analysis Results")
            results = st.session_state['analysis_results']
            
            # Price series with change points
            price_cp_fig = viz.plot_price_series(
                change_points=results['change_points'],
                events=filtered_events
            )
            st.plotly_chart(price_cp_fig, use_container_width=True)
    
    with tab3:
        st.header("🌍 Event Correlation Analysis")
        
        # Event summary
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Events by Category")
            category_counts = filtered_events['Category'].value_counts()
            fig = px.pie(values=category_counts.values, names=category_counts.index)
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.subheader("Impact Score Distribution")
            fig = px.histogram(filtered_events, x='Impact_Score', nbins=10)
            st.plotly_chart(fig, use_container_width=True)
        
        # Event timeline
        st.subheader("Events Timeline")
        fig = px.scatter(
            filtered_events,
            x='Date',
            y='Impact_Score',
            size='Impact_Score',
            color='Category',
            hover_data=['Event', 'Description'],
            title="Geopolitical Events Timeline"
        )
        st.plotly_chart(fig, use_container_width=True)
        
        # Event correlation with change points
        if 'analysis_results' in st.session_state:
            st.subheader("Change Points vs Events")
            results = st.session_state['analysis_results']
            
            # Match events to change points
            events_processor = GeopoliticalEventsProcessor()
            events_processor.events_data = filtered_events
            matches = events_processor.match_events_to_changes(
                results['change_points'], window_days=30
            )
            
            if not matches.empty:
                st.dataframe(matches, use_container_width=True)
                
                # Correlation plot
                correlation_fig = viz.plot_event_correlation(
                    results['change_points'], filtered_events
                )
                st.plotly_chart(correlation_fig, use_container_width=True)
            else:
                st.info("No events found within 30 days of detected change points.")
    
    with tab4:
        st.header("📊 Statistical Analysis")
        
        # Returns analysis
        st.subheader("Returns Analysis")
        returns_fig = viz.plot_returns_analysis()
        st.plotly_chart(returns_fig, use_container_width=True)
        
        # Volatility analysis
        st.subheader("Volatility Analysis")
        volatility_fig = viz.plot_volatility_analysis()
        st.plotly_chart(volatility_fig, use_container_width=True)
        
        # Time series properties
        st.subheader("Time Series Properties")
        properties = processor.get_time_series_properties(filtered_data)
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.metric("ADF Test p-value", f"{properties['adf_pvalue']:.4f}")
            st.metric("Is Stationary (ADF)", "Yes" if properties['is_stationary_adf'] else "No")
            st.metric("Trend Coefficient", f"{properties['trend']:.6f}")
        
        with col2:
            st.metric("KPSS Test p-value", f"{properties['kpss_pvalue']:.4f}" if properties['kpss_pvalue'] else "N/A")
            st.metric("Is Stationary (KPSS)", "Yes" if properties['is_stationary_kpss'] else "No")
            st.metric("Volatility Clustering", f"{properties['volatility_clustering']:.4f}")
    
    with tab5:
        st.header("📋 Analysis Report")
        
        # Generate report
        report = generate_analysis_report(filtered_data, filtered_events)
        st.markdown(report)
        
        # Download report
        st.download_button(
            label="Download Report as PDF",
            data=report,
            file_name="brent_oil_analysis_report.md",
            mime="text/markdown"
        )

def generate_analysis_report(data: pd.DataFrame, events: pd.DataFrame) -> str:
    """Generate comprehensive analysis report."""
    
    report = f"""
# Brent Oil Price Change Point Analysis Report

## Executive Summary

This report presents a comprehensive analysis of Brent oil price dynamics using Bayesian change point detection methods. The analysis covers the period from {data['Date'].min().strftime('%B %d, %Y')} to {data['Date'].max().strftime('%B %d, %Y')}.

## Key Findings

### Price Statistics
- **Average Price**: ${data['Price'].mean():.2f} per barrel
- **Price Range**: ${data['Price'].min():.2f} - ${data['Price'].max():.2f}
- **Total Return**: {((data['Price'].iloc[-1] / data['Price'].iloc[0] - 1) * 100):.2f}%
- **Annualized Volatility**: {data['Price_Returns'].std() * np.sqrt(252) * 100:.2f}%

### Geopolitical Events
- **Total Events Analyzed**: {len(events)}
- **Event Categories**: {', '.join(events['Category'].unique())}
- **Average Impact Score**: {events['Impact_Score'].mean():.1f}/10

## Methodology

### Bayesian Change Point Detection
The analysis employs PyMC3 for Bayesian inference, using:
- **Single Change Point Model**: Detects the most significant structural break
- **Multiple Change Points Model**: Identifies multiple regime changes
- **Model Comparison**: Uses WAIC and LOO criteria for model selection

### Event Correlation Analysis
- **Time Window**: 30 days before and after detected change points
- **Impact Scoring**: Events rated 1-10 based on market significance
- **Statistical Testing**: Correlation analysis between events and price changes

## Business Implications

### For Investors
- **Risk Management**: Identify periods of increased volatility
- **Portfolio Timing**: Adjust positions around detected change points
- **Event-Driven Strategies**: Capitalize on geopolitical event impacts

### For Policymakers
- **Economic Stability**: Monitor oil price shocks and their duration
- **Energy Security**: Understand supply disruption impacts
- **Policy Response**: Develop frameworks for market stabilization

### For Energy Companies
- **Supply Chain Planning**: Anticipate price volatility periods
- **Cost Management**: Adjust procurement strategies
- **Investment Timing**: Optimize capital allocation decisions

## Limitations and Assumptions

### Statistical Limitations
- **Correlation vs. Causation**: Statistical relationships don't prove causality
- **Market Complexity**: Multiple factors influence oil prices simultaneously
- **Model Assumptions**: Bayesian models make specific distributional assumptions

### Data Limitations
- **Event Data Quality**: Historical event data may be incomplete
- **Market Efficiency**: Assumes prices reflect all available information
- **Time Lag Effects**: Events may have delayed impacts on prices

## Recommendations

### Short-term Actions
1. **Monitor Key Events**: Track high-impact geopolitical developments
2. **Volatility Hedging**: Implement strategies for identified volatile periods
3. **Dynamic Positioning**: Adjust portfolios based on change point signals

### Long-term Strategies
1. **Event Database**: Maintain comprehensive geopolitical event tracking
2. **Model Refinement**: Continuously improve change point detection models
3. **Scenario Planning**: Develop response frameworks for different event types

## Conclusion

This analysis provides a robust framework for understanding the relationship between geopolitical events and Brent oil price dynamics. The Bayesian change point detection approach offers valuable insights for risk management and strategic decision-making in the energy sector.

---

*Report generated on {datetime.now().strftime('%B %d, %Y at %H:%M')}*
"""
    
    return report

if __name__ == "__main__":
    main() 