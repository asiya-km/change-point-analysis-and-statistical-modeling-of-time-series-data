"""
Data processing module for Brent oil price analysis.
Handles data loading, cleaning, and preprocessing for change point analysis.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import requests
from typing import Tuple, List, Dict, Optional
import warnings
warnings.filterwarnings('ignore')

class BrentOilDataProcessor:
    """
    A class to handle Brent oil price data processing and cleaning.
    """
    
    def __init__(self):
        self.raw_data = None
        self.processed_data = None
        self.events_data = None
        
    def load_brent_data(self, file_path: str = None) -> pd.DataFrame:
        """
        Load Brent oil price data from file or generate sample data.
        
        Args:
            file_path: Path to the CSV file containing Brent oil prices
            
        Returns:
            DataFrame with Date and Price columns
        """
        if file_path:
            try:
                self.raw_data = pd.read_csv(file_path)
                self.raw_data['Date'] = pd.to_datetime(self.raw_data['Date'])
                return self.raw_data
            except FileNotFoundError:
                print(f"File {file_path} not found. Generating sample data...")
                return self._generate_sample_brent_data()
        else:
            return self._generate_sample_brent_data()
    
    def _generate_sample_brent_data(self) -> pd.DataFrame:
        """
        Generate sample Brent oil price data for demonstration.
        Creates realistic price movements with known change points.
        """
        # Generate date range from 1987 to 2022
        start_date = datetime(1987, 5, 20)
        end_date = datetime(2022, 9, 30)
        dates = pd.date_range(start=start_date, end=end_date, freq='D')
        
        # Initialize price series
        np.random.seed(42)  # For reproducibility
        n_days = len(dates)
        
        # Create base price with trend and seasonality
        base_price = 20 + 0.0001 * np.arange(n_days)  # Slight upward trend
        seasonal = 5 * np.sin(2 * np.pi * np.arange(n_days) / 365.25)  # Annual seasonality
        
        # Add structural breaks (change points)
        prices = base_price + seasonal
        
        # Major change points with their effects
        change_points = [
            (datetime(1990, 8, 1), 15),    # Gulf War
            (datetime(2001, 9, 11), 10),   # 9/11 attacks
            (datetime(2008, 9, 15), -30),  # Financial crisis
            (datetime(2014, 6, 1), -40),   # Shale oil boom
            (datetime(2020, 3, 1), -20),   # COVID-19 pandemic
            (datetime(2022, 2, 24), 30),   # Russia-Ukraine conflict
        ]
        
        # Apply change point effects
        for cp_date, effect in change_points:
            cp_idx = (dates >= cp_date).argmax()
            if cp_idx < n_days:
                prices[cp_idx:] += effect
        
        # Add random noise
        noise = np.random.normal(0, 2, n_days)
        prices += noise
        
        # Ensure prices are positive
        prices = np.maximum(prices, 5)
        
        # Create DataFrame
        self.raw_data = pd.DataFrame({
            'Date': dates,
            'Price': prices
        })
        
        return self.raw_data
    
    def clean_data(self, df: pd.DataFrame = None) -> pd.DataFrame:
        """
        Clean and preprocess the Brent oil price data.
        
        Args:
            df: Input DataFrame, uses self.raw_data if None
            
        Returns:
            Cleaned DataFrame
        """
        if df is None:
            df = self.raw_data.copy()
        
        # Remove duplicates
        df = df.drop_duplicates(subset=['Date'])
        
        # Sort by date
        df = df.sort_values('Date').reset_index(drop=True)
        
        # Handle missing values
        df = df.dropna()
        
        # Remove outliers (prices outside 3 standard deviations)
        price_mean = df['Price'].mean()
        price_std = df['Price'].std()
        df = df[
            (df['Price'] >= price_mean - 3 * price_std) &
            (df['Price'] <= price_mean + 3 * price_std)
        ]
        
        # Add derived features
        df['Price_Log'] = np.log(df['Price'])
        df['Price_Returns'] = df['Price'].pct_change()
        df['Price_Log_Returns'] = df['Price_Log'].diff()
        
        # Remove first row (NaN from differencing)
        df = df.dropna().reset_index(drop=True)
        
        self.processed_data = df
        return df
    
    def get_time_series_properties(self, df: pd.DataFrame = None) -> Dict:
        """
        Analyze time series properties for stationarity and trends.
        
        Args:
            df: Input DataFrame, uses self.processed_data if None
            
        Returns:
            Dictionary with time series properties
        """
        if df is None:
            df = self.processed_data
        
        from statsmodels.tsa.stattools import adfuller, kpss
        from statsmodels.tsa.seasonal import seasonal_decompose
        
        properties = {}
        
        # Basic statistics
        properties['mean'] = df['Price'].mean()
        properties['std'] = df['Price'].std()
        properties['min'] = df['Price'].min()
        properties['max'] = df['Price'].max()
        
        # Trend analysis
        properties['trend'] = np.polyfit(range(len(df)), df['Price'], 1)[0]
        
        # ADF test for stationarity
        adf_result = adfuller(df['Price'])
        properties['adf_statistic'] = adf_result[0]
        properties['adf_pvalue'] = adf_result[1]
        properties['is_stationary_adf'] = adf_result[1] < 0.05
        
        # KPSS test for stationarity
        try:
            kpss_result = kpss(df['Price'])
            properties['kpss_statistic'] = kpss_result[0]
            properties['kpss_pvalue'] = kpss_result[1]
            properties['is_stationary_kpss'] = kpss_result[1] > 0.05
        except:
            properties['kpss_statistic'] = None
            properties['kpss_pvalue'] = None
            properties['is_stationary_kpss'] = None
        
        # Volatility clustering
        returns = df['Price_Returns'].dropna()
        properties['volatility_clustering'] = returns.rolling(20).std().mean()
        
        return properties

class GeopoliticalEventsProcessor:
    """
    A class to handle geopolitical events data processing.
    """
    
    def __init__(self):
        self.events_data = None
    
    def load_events_data(self, file_path: str = None) -> pd.DataFrame:
        """
        Load or generate geopolitical events data.
        
        Args:
            file_path: Path to the CSV file containing events data
            
        Returns:
            DataFrame with events information
        """
        if file_path:
            try:
                self.events_data = pd.read_csv(file_path)
                self.events_data['Date'] = pd.to_datetime(self.events_data['Date'])
                return self.events_data
            except FileNotFoundError:
                print(f"File {file_path} not found. Generating sample events data...")
                return self._generate_sample_events_data()
        else:
            return self._generate_sample_events_data()
    
    def _generate_sample_events_data(self) -> pd.DataFrame:
        """
        Generate sample geopolitical events data for demonstration.
        """
        events = [
            {
                'Date': '1990-08-02',
                'Event': 'Iraq invades Kuwait',
                'Category': 'Military Conflict',
                'Region': 'Middle East',
                'Impact_Score': 9,
                'Description': 'Iraqi invasion of Kuwait led to Gulf War and oil supply disruptions'
            },
            {
                'Date': '2001-09-11',
                'Event': '9/11 Terrorist Attacks',
                'Category': 'Terrorism',
                'Region': 'United States',
                'Impact_Score': 8,
                'Description': 'Terrorist attacks on World Trade Center and Pentagon'
            },
            {
                'Date': '2008-09-15',
                'Event': 'Lehman Brothers Bankruptcy',
                'Category': 'Financial Crisis',
                'Region': 'Global',
                'Impact_Score': 9,
                'Description': 'Global financial crisis leading to economic recession'
            },
            {
                'Date': '2014-06-01',
                'Event': 'Shale Oil Boom',
                'Category': 'Technology',
                'Region': 'United States',
                'Impact_Score': 7,
                'Description': 'Rapid increase in US shale oil production'
            },
            {
                'Date': '2016-11-30',
                'Event': 'OPEC Production Cut Agreement',
                'Category': 'OPEC Policy',
                'Region': 'Global',
                'Impact_Score': 6,
                'Description': 'OPEC and non-OPEC countries agree to production cuts'
            },
            {
                'Date': '2020-03-11',
                'Event': 'COVID-19 Pandemic Declaration',
                'Category': 'Health Crisis',
                'Region': 'Global',
                'Impact_Score': 9,
                'Description': 'WHO declares COVID-19 as global pandemic'
            },
            {
                'Date': '2022-02-24',
                'Event': 'Russia-Ukraine Conflict',
                'Category': 'Military Conflict',
                'Region': 'Europe',
                'Impact_Score': 8,
                'Description': 'Russian invasion of Ukraine affecting energy markets'
            },
            {
                'Date': '2019-09-14',
                'Event': 'Saudi Arabia Oil Facility Attack',
                'Category': 'Infrastructure',
                'Region': 'Middle East',
                'Impact_Score': 7,
                'Description': 'Drone attacks on Saudi oil facilities'
            },
            {
                'Date': '2015-07-14',
                'Event': 'Iran Nuclear Deal',
                'Category': 'Diplomatic',
                'Region': 'Middle East',
                'Impact_Score': 5,
                'Description': 'Joint Comprehensive Plan of Action signed'
            },
            {
                'Date': '2018-05-08',
                'Event': 'US Withdrawal from Iran Deal',
                'Category': 'Diplomatic',
                'Region': 'Middle East',
                'Impact_Score': 6,
                'Description': 'US withdraws from Iran nuclear deal'
            }
        ]
        
        self.events_data = pd.DataFrame(events)
        self.events_data['Date'] = pd.to_datetime(self.events_data['Date'])
        return self.events_data
    
    def match_events_to_changes(self, change_points: List[datetime], 
                               window_days: int = 30) -> pd.DataFrame:
        """
        Match detected change points with known geopolitical events.
        
        Args:
            change_points: List of detected change point dates
            window_days: Number of days to consider for matching
            
        Returns:
            DataFrame with matched events and change points
        """
        matches = []
        
        for cp_date in change_points:
            # Find events within the window
            window_start = cp_date - timedelta(days=window_days)
            window_end = cp_date + timedelta(days=window_days)
            
            relevant_events = self.events_data[
                (self.events_data['Date'] >= window_start) &
                (self.events_data['Date'] <= window_end)
            ]
            
            for _, event in relevant_events.iterrows():
                days_diff = abs((event['Date'] - cp_date).days)
                matches.append({
                    'Change_Point_Date': cp_date,
                    'Event_Date': event['Date'],
                    'Event': event['Event'],
                    'Category': event['Category'],
                    'Region': event['Region'],
                    'Impact_Score': event['Impact_Score'],
                    'Description': event['Description'],
                    'Days_Difference': days_diff
                })
        
        return pd.DataFrame(matches)

def create_sample_data():
    """
    Create and save sample data files for the project.
    """
    # Create Brent oil data
    processor = BrentOilDataProcessor()
    brent_data = processor.load_brent_data()
    cleaned_data = processor.clean_data(brent_data)
    
    # Save processed data
    cleaned_data.to_csv('data/processed/brent_oil_prices.csv', index=False)
    
    # Create events data
    events_processor = GeopoliticalEventsProcessor()
    events_data = events_processor.load_events_data()
    
    # Save events data
    events_data.to_csv('data/events/geopolitical_events.csv', index=False)
    
    print("Sample data files created successfully!")
    print(f"Brent oil prices: {len(cleaned_data)} records")
    print(f"Geopolitical events: {len(events_data)} events")
    
    return cleaned_data, events_data

if __name__ == "__main__":
    create_sample_data() 