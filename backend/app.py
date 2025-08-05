"""
Flask Backend API for Brent Oil Price Change Point Analysis Dashboard.
Provides RESTful APIs to serve analysis results and data.
"""

from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import sys
import os
import json

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from data_processing import BrentOilDataProcessor, GeopoliticalEventsProcessor
from change_point_models import ChangePointAnalyzer, run_complete_analysis
from visualization import TimeSeriesVisualizer, create_summary_statistics

app = Flask(__name__)
CORS(app)  # Enable CORS for React frontend

# Global variables to store data
data_processor = None
events_processor = None
analyzer = None
analysis_results = None

def initialize_data():
    """Initialize data processors and load data."""
    global data_processor, events_processor, analyzer
    
    print("Initializing data...")
    data_processor = BrentOilDataProcessor()
    events_processor = GeopoliticalEventsProcessor()
    
    # Load data
    raw_data = data_processor.load_brent_data()
    cleaned_data = data_processor.clean_data(raw_data)
    events_data = events_processor.load_events_data()
    
    # Initialize analyzer
    analyzer = ChangePointAnalyzer(cleaned_data)
    
    return cleaned_data, events_data

# Initialize data on startup
cleaned_data, events_data = initialize_data()

@app.route('/')
def index():
    """Serve the React frontend."""
    return send_from_directory('../frontend/build', 'index.html')

@app.route('/api/health')
def health_check():
    """Health check endpoint."""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'data_loaded': cleaned_data is not None
    })

@app.route('/api/data/overview')
def get_data_overview():
    """Get data overview and summary statistics."""
    try:
        # Calculate summary statistics
        stats = create_summary_statistics(cleaned_data)
        
        # Get time series properties
        properties = data_processor.get_time_series_properties(cleaned_data)
        
        overview = {
            'total_records': len(cleaned_data),
            'date_range': {
                'start': cleaned_data['Date'].min().isoformat(),
                'end': cleaned_data['Date'].max().isoformat()
            },
            'price_stats': {
                'current_price': float(cleaned_data['Price'].iloc[-1]),
                'average_price': float(cleaned_data['Price'].mean()),
                'min_price': float(cleaned_data['Price'].min()),
                'max_price': float(cleaned_data['Price'].max()),
                'std_price': float(cleaned_data['Price'].std())
            },
            'returns_stats': {
                'volatility': float(cleaned_data['Price_Returns'].std() * np.sqrt(252)),
                'skewness': float(cleaned_data['Price_Returns'].skew()),
                'kurtosis': float(cleaned_data['Price_Returns'].kurtosis())
            },
            'time_series_properties': {
                'trend': float(properties['trend']),
                'is_stationary': bool(properties['is_stationary_adf']),
                'volatility_clustering': float(properties['volatility_clustering'])
            }
        }
        
        return jsonify(overview)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/data/price-series')
def get_price_series():
    """Get price series data for visualization."""
    try:
        # Get date range parameters
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        
        # Filter data if date range provided
        filtered_data = cleaned_data.copy()
        if start_date:
            filtered_data = filtered_data[filtered_data['Date'] >= pd.Timestamp(start_date)]
        if end_date:
            filtered_data = filtered_data[filtered_data['Date'] <= pd.Timestamp(end_date)]
        
        # Convert to JSON-serializable format
        price_series = []
        for _, row in filtered_data.iterrows():
            price_series.append({
                'date': row['Date'].isoformat(),
                'price': float(row['Price']),
                'returns': float(row['Price_Returns']) if pd.notna(row['Price_Returns']) else None,
                'log_returns': float(row['Price_Log_Returns']) if pd.notna(row['Price_Log_Returns']) else None
            })
        
        return jsonify({
            'price_series': price_series,
            'total_points': len(price_series)
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/data/events')
def get_events():
    """Get geopolitical events data."""
    try:
        events_list = []
        for _, event in events_data.iterrows():
            events_list.append({
                'date': event['Date'].isoformat(),
                'event': event['Event'],
                'category': event['Category'],
                'region': event['Region'],
                'impact_score': int(event['Impact_Score']),
                'description': event['Description']
            })
        
        return jsonify({
            'events': events_list,
            'categories': events_data['Category'].unique().tolist(),
            'regions': events_data['Region'].unique().tolist()
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/analysis/change-points')
def get_change_points():
    """Get change point analysis results."""
    try:
        # Get analysis type parameter
        analysis_type = request.args.get('type', 'single')
        
        # Run analysis if not already done
        if analysis_type == 'single':
            results = analyzer.run_single_change_point_analysis()
        elif analysis_type == 'volatility':
            results = analyzer.run_volatility_change_point_analysis()
        elif analysis_type == 'multiple':
            n_cp = int(request.args.get('n_changepoints', 3))
            results = analyzer.run_multiple_change_points_analysis(n_cp)
        else:
            results = run_complete_analysis(cleaned_data, events_data)
        
        # Format change points
        change_points = []
        for i, cp in enumerate(results['change_points']):
            change_points.append({
                'id': i + 1,
                'date': cp.isoformat(),
                'price_at_cp': float(cleaned_data[cleaned_data['Date'] >= cp]['Price'].iloc[0])
            })
        
        # Format impacts
        impacts = []
        if 'impacts' in results:
            for i, impact in enumerate(results['impacts']):
                if 'error' not in impact:
                    impacts.append({
                        'change_point_id': i + 1,
                        'change_point_date': impact['change_point_date'].isoformat(),
                        'pre_change_mean': float(impact['pre_change_mean']),
                        'post_change_mean': float(impact['post_change_mean']),
                        'price_change': float(impact['price_change']),
                        'price_change_pct': float(impact['price_change_pct']),
                        'volatility_change': float(impact['volatility_change']),
                        'volatility_change_pct': float(impact['volatility_change_pct']),
                        'price_range': {
                            'min': float(impact['min_price']),
                            'max': float(impact['max_price'])
                        }
                    })
        
        return jsonify({
            'change_points': change_points,
            'impacts': impacts,
            'analysis_type': analysis_type,
            'convergence': results.get('convergence', {}),
            'model_summary': results.get('summary', {}).to_dict('records') if 'summary' in results else []
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/analysis/event-correlations')
def get_event_correlations():
    """Get event correlation analysis."""
    try:
        # Get change points first
        change_points_response = get_change_points()
        change_points_data = json.loads(change_points_response.get_data(as_text=True))
        
        if 'error' in change_points_data:
            return change_points_response
        
        # Associate events with change points
        associations = []
        for cp in change_points_data['change_points']:
            cp_date = datetime.fromisoformat(cp['date'])
            
            # Find events within 30 days
            window_start = cp_date - timedelta(days=30)
            window_end = cp_date + timedelta(days=30)
            
            relevant_events = events_data[
                (events_data['Date'] >= window_start) &
                (events_data['Date'] <= window_end)
            ]
            
            for _, event in relevant_events.iterrows():
                days_diff = abs((event['Date'] - cp_date).days)
                associations.append({
                    'change_point_id': cp['id'],
                    'change_point_date': cp['date'],
                    'event_date': event['Date'].isoformat(),
                    'event': event['Event'],
                    'category': event['Category'],
                    'region': event['Region'],
                    'impact_score': int(event['Impact_Score']),
                    'description': event['Description'],
                    'days_difference': days_diff
                })
        
        return jsonify({
            'associations': associations,
            'total_associations': len(associations)
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/analysis/volatility-analysis')
def get_volatility_analysis():
    """Get volatility analysis data."""
    try:
        # Calculate rolling volatility
        window = int(request.args.get('window', 30))
        rolling_vol = cleaned_data['Price_Returns'].rolling(window=window).std()
        
        volatility_data = []
        for i, (date, vol) in enumerate(zip(cleaned_data['Date'], rolling_vol)):
            if pd.notna(vol):
                volatility_data.append({
                    'date': date.isoformat(),
                    'volatility': float(vol),
                    'annualized_volatility': float(vol * np.sqrt(252))
                })
        
        return jsonify({
            'volatility_data': volatility_data,
            'window': window,
            'average_volatility': float(rolling_vol.mean()),
            'max_volatility': float(rolling_vol.max()),
            'min_volatility': float(rolling_vol.min())
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/analysis/returns-analysis')
def get_returns_analysis():
    """Get returns analysis data."""
    try:
        returns_data = []
        for _, row in cleaned_data.iterrows():
            if pd.notna(row['Price_Returns']):
                returns_data.append({
                    'date': row['Date'].isoformat(),
                    'returns': float(row['Price_Returns']),
                    'log_returns': float(row['Price_Log_Returns']) if pd.notna(row['Price_Log_Returns']) else None
                })
        
        # Calculate returns statistics
        returns_series = cleaned_data['Price_Returns'].dropna()
        
        return jsonify({
            'returns_data': returns_data,
            'statistics': {
                'mean': float(returns_series.mean()),
                'std': float(returns_series.std()),
                'skewness': float(returns_series.skew()),
                'kurtosis': float(returns_series.kurtosis()),
                'min': float(returns_series.min()),
                'max': float(returns_series.max())
            }
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/analysis/model-comparison')
def get_model_comparison():
    """Get model comparison results."""
    try:
        # Run all models
        single_results = analyzer.run_single_change_point_analysis()
        volatility_results = analyzer.run_volatility_change_point_analysis()
        multiple_results = analyzer.run_multiple_change_points_analysis(3)
        
        # Compare models
        comparison = analyzer.compare_models()
        
        return jsonify({
            'model_comparison': comparison.to_dict('records'),
            'models': {
                'single': {
                    'change_points': len(single_results['change_points']),
                    'converged': single_results['convergence']['converged']
                },
                'volatility': {
                    'change_points': len(volatility_results['change_points']),
                    'converged': volatility_results['convergence']['converged']
                },
                'multiple': {
                    'change_points': len(multiple_results['change_points']),
                    'converged': multiple_results['convergence']['converged']
                }
            }
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/filters/date-range')
def get_date_range():
    """Get available date range for filtering."""
    try:
        return jsonify({
            'min_date': cleaned_data['Date'].min().isoformat(),
            'max_date': cleaned_data['Date'].max().isoformat(),
            'total_days': len(cleaned_data)
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/filters/event-categories')
def get_event_categories():
    """Get available event categories for filtering."""
    try:
        categories = events_data['Category'].unique().tolist()
        regions = events_data['Region'].unique().tolist()
        
        return jsonify({
            'categories': categories,
            'regions': regions,
            'total_events': len(events_data)
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    print("Starting Flask API server...")
    print("Available endpoints:")
    print("  GET /api/health - Health check")
    print("  GET /api/data/overview - Data overview")
    print("  GET /api/data/price-series - Price series data")
    print("  GET /api/data/events - Events data")
    print("  GET /api/analysis/change-points - Change point analysis")
    print("  GET /api/analysis/event-correlations - Event correlations")
    print("  GET /api/analysis/volatility-analysis - Volatility analysis")
    print("  GET /api/analysis/returns-analysis - Returns analysis")
    print("  GET /api/analysis/model-comparison - Model comparison")
    print("  GET /api/filters/date-range - Available date range")
    print("  GET /api/filters/event-categories - Event categories")
    
    app.run(debug=True, host='0.0.0.0', port=5000) 