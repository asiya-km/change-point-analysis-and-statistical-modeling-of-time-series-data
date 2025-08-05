import React, { createContext, useContext, useReducer, useEffect } from 'react';
import axios from 'axios';

// API base URL
const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:5000/api';

// Initial state
const initialState = {
  // Data
  overview: null,
  priceSeries: [],
  events: [],
  changePoints: [],
  impacts: [],
  eventCorrelations: [],
  volatilityData: [],
  returnsData: [],
  modelComparison: null,
  
  // Filters
  dateRange: {
    startDate: null,
    endDate: null
  },
  selectedCategories: [],
  selectedRegions: [],
  
  // UI State
  loading: false,
  error: null,
  activeAnalysis: 'single',
  
  // Available filters
  availableCategories: [],
  availableRegions: [],
  dateRangeLimits: null
};

// Action types
const ACTIONS = {
  SET_LOADING: 'SET_LOADING',
  SET_ERROR: 'SET_ERROR',
  SET_OVERVIEW: 'SET_OVERVIEW',
  SET_PRICE_SERIES: 'SET_PRICE_SERIES',
  SET_EVENTS: 'SET_EVENTS',
  SET_CHANGE_POINTS: 'SET_CHANGE_POINTS',
  SET_IMPACTS: 'SET_IMPACTS',
  SET_EVENT_CORRELATIONS: 'SET_EVENT_CORRELATIONS',
  SET_VOLATILITY_DATA: 'SET_VOLATILITY_DATA',
  SET_RETURNS_DATA: 'SET_RETURNS_DATA',
  SET_MODEL_COMPARISON: 'SET_MODEL_COMPARISON',
  SET_DATE_RANGE: 'SET_DATE_RANGE',
  SET_SELECTED_CATEGORIES: 'SET_SELECTED_CATEGORIES',
  SET_SELECTED_REGIONS: 'SET_SELECTED_REGIONS',
  SET_AVAILABLE_CATEGORIES: 'SET_AVAILABLE_CATEGORIES',
  SET_AVAILABLE_REGIONS: 'SET_AVAILABLE_REGIONS',
  SET_DATE_RANGE_LIMITS: 'SET_DATE_RANGE_LIMITS',
  SET_ACTIVE_ANALYSIS: 'SET_ACTIVE_ANALYSIS',
  RESET_STATE: 'RESET_STATE'
};

// Reducer
const dataReducer = (state, action) => {
  switch (action.type) {
    case ACTIONS.SET_LOADING:
      return { ...state, loading: action.payload };
    case ACTIONS.SET_ERROR:
      return { ...state, error: action.payload, loading: false };
    case ACTIONS.SET_OVERVIEW:
      return { ...state, overview: action.payload };
    case ACTIONS.SET_PRICE_SERIES:
      return { ...state, priceSeries: action.payload };
    case ACTIONS.SET_EVENTS:
      return { ...state, events: action.payload };
    case ACTIONS.SET_CHANGE_POINTS:
      return { ...state, changePoints: action.payload };
    case ACTIONS.SET_IMPACTS:
      return { ...state, impacts: action.payload };
    case ACTIONS.SET_EVENT_CORRELATIONS:
      return { ...state, eventCorrelations: action.payload };
    case ACTIONS.SET_VOLATILITY_DATA:
      return { ...state, volatilityData: action.payload };
    case ACTIONS.SET_RETURNS_DATA:
      return { ...state, returnsData: action.payload };
    case ACTIONS.SET_MODEL_COMPARISON:
      return { ...state, modelComparison: action.payload };
    case ACTIONS.SET_DATE_RANGE:
      return { ...state, dateRange: action.payload };
    case ACTIONS.SET_SELECTED_CATEGORIES:
      return { ...state, selectedCategories: action.payload };
    case ACTIONS.SET_SELECTED_REGIONS:
      return { ...state, selectedRegions: action.payload };
    case ACTIONS.SET_AVAILABLE_CATEGORIES:
      return { ...state, availableCategories: action.payload };
    case ACTIONS.SET_AVAILABLE_REGIONS:
      return { ...state, availableRegions: action.payload };
    case ACTIONS.SET_DATE_RANGE_LIMITS:
      return { ...state, dateRangeLimits: action.payload };
    case ACTIONS.SET_ACTIVE_ANALYSIS:
      return { ...state, activeAnalysis: action.payload };
    case ACTIONS.RESET_STATE:
      return initialState;
    default:
      return state;
  }
};

// Create context
const DataContext = createContext();

// Provider component
export const DataProvider = ({ children }) => {
  const [state, dispatch] = useReducer(dataReducer, initialState);

  // API helper function
  const apiCall = async (endpoint, params = {}) => {
    try {
      dispatch({ type: ACTIONS.SET_LOADING, payload: true });
      dispatch({ type: ACTIONS.SET_ERROR, payload: null });
      
      const response = await axios.get(`${API_BASE_URL}${endpoint}`, { params });
      return response.data;
    } catch (error) {
      const errorMessage = error.response?.data?.error || error.message || 'An error occurred';
      dispatch({ type: ACTIONS.SET_ERROR, payload: errorMessage });
      throw error;
    } finally {
      dispatch({ type: ACTIONS.SET_LOADING, payload: false });
    }
  };

  // Data fetching functions
  const fetchOverview = async () => {
    try {
      const data = await apiCall('/data/overview');
      dispatch({ type: ACTIONS.SET_OVERVIEW, payload: data });
    } catch (error) {
      console.error('Error fetching overview:', error);
    }
  };

  const fetchPriceSeries = async (startDate = null, endDate = null) => {
    try {
      const params = {};
      if (startDate) params.start_date = startDate;
      if (endDate) params.end_date = endDate;
      
      const data = await apiCall('/data/price-series', params);
      dispatch({ type: ACTIONS.SET_PRICE_SERIES, payload: data.price_series });
    } catch (error) {
      console.error('Error fetching price series:', error);
    }
  };

  const fetchEvents = async () => {
    try {
      const data = await apiCall('/data/events');
      dispatch({ type: ACTIONS.SET_EVENTS, payload: data.events });
      dispatch({ type: ACTIONS.SET_AVAILABLE_CATEGORIES, payload: data.categories });
      dispatch({ type: ACTIONS.SET_AVAILABLE_REGIONS, payload: data.regions });
    } catch (error) {
      console.error('Error fetching events:', error);
    }
  };

  const fetchChangePoints = async (analysisType = 'single', nChangePoints = 3) => {
    try {
      const params = { type: analysisType };
      if (analysisType === 'multiple') {
        params.n_changepoints = nChangePoints;
      }
      
      const data = await apiCall('/analysis/change-points', params);
      dispatch({ type: ACTIONS.SET_CHANGE_POINTS, payload: data.change_points });
      dispatch({ type: ACTIONS.SET_IMPACTS, payload: data.impacts });
    } catch (error) {
      console.error('Error fetching change points:', error);
    }
  };

  const fetchEventCorrelations = async () => {
    try {
      const data = await apiCall('/analysis/event-correlations');
      dispatch({ type: ACTIONS.SET_EVENT_CORRELATIONS, payload: data.associations });
    } catch (error) {
      console.error('Error fetching event correlations:', error);
    }
  };

  const fetchVolatilityAnalysis = async (window = 30) => {
    try {
      const data = await apiCall('/analysis/volatility-analysis', { window });
      dispatch({ type: ACTIONS.SET_VOLATILITY_DATA, payload: data.volatility_data });
    } catch (error) {
      console.error('Error fetching volatility analysis:', error);
    }
  };

  const fetchReturnsAnalysis = async () => {
    try {
      const data = await apiCall('/analysis/returns-analysis');
      dispatch({ type: ACTIONS.SET_RETURNS_DATA, payload: data.returns_data });
    } catch (error) {
      console.error('Error fetching returns analysis:', error);
    }
  };

  const fetchModelComparison = async () => {
    try {
      const data = await apiCall('/analysis/model-comparison');
      dispatch({ type: ACTIONS.SET_MODEL_COMPARISON, payload: data });
    } catch (error) {
      console.error('Error fetching model comparison:', error);
    }
  };

  const fetchDateRangeLimits = async () => {
    try {
      const data = await apiCall('/filters/date-range');
      dispatch({ type: ACTIONS.SET_DATE_RANGE_LIMITS, payload: data });
    } catch (error) {
      console.error('Error fetching date range limits:', error);
    }
  };

  // Filter functions
  const setDateRange = (startDate, endDate) => {
    dispatch({ type: ACTIONS.SET_DATE_RANGE, payload: { startDate, endDate } });
  };

  const setSelectedCategories = (categories) => {
    dispatch({ type: ACTIONS.SET_SELECTED_CATEGORIES, payload: categories });
  };

  const setSelectedRegions = (regions) => {
    dispatch({ type: ACTIONS.SET_SELECTED_REGIONS, payload: regions });
  };

  const setActiveAnalysis = (analysisType) => {
    dispatch({ type: ACTIONS.SET_ACTIVE_ANALYSIS, payload: analysisType });
  };

  // Initialize data on mount
  useEffect(() => {
    const initializeData = async () => {
      await Promise.all([
        fetchOverview(),
        fetchPriceSeries(),
        fetchEvents(),
        fetchDateRangeLimits()
      ]);
    };

    initializeData();
  }, []);

  // Context value
  const value = {
    ...state,
    // Actions
    fetchOverview,
    fetchPriceSeries,
    fetchEvents,
    fetchChangePoints,
    fetchEventCorrelations,
    fetchVolatilityAnalysis,
    fetchReturnsAnalysis,
    fetchModelComparison,
    setDateRange,
    setSelectedCategories,
    setSelectedRegions,
    setActiveAnalysis,
    // Helper functions
    apiCall,
    clearError: () => dispatch({ type: ACTIONS.SET_ERROR, payload: null }),
    resetState: () => dispatch({ type: ACTIONS.RESET_STATE })
  };

  return (
    <DataContext.Provider value={value}>
      {children}
    </DataContext.Provider>
  );
};

// Custom hook to use the data context
export const useData = () => {
  const context = useContext(DataContext);
  if (!context) {
    throw new Error('useData must be used within a DataProvider');
  }
  return context;
}; 