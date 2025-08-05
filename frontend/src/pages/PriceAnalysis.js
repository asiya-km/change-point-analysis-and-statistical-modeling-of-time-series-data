import React, { useEffect } from 'react';
import { Row, Col, Card, Alert, Spinner } from 'react-bootstrap';
import { useData } from '../context/DataContext';
import { format } from 'date-fns';
import { 
  LineChart, 
  Line, 
  XAxis, 
  YAxis, 
  CartesianGrid, 
  Tooltip, 
  ResponsiveContainer,
  AreaChart,
  Area
} from 'recharts';
import { FaChartLine, FaTrendingUp, FaTrendingDown } from 'react-icons/fa';

const PriceAnalysis = () => {
  const {
    priceSeries,
    loading,
    error,
    fetchPriceSeries
  } = useData();

  useEffect(() => {
    if (priceSeries.length === 0) {
      fetchPriceSeries();
    }
  }, [priceSeries]);

  if (loading) {
    return (
      <div className="loading-container">
        <Spinner animation="border" className="loading-spinner" />
        <span className="ms-3">Loading price analysis...</span>
      </div>
    );
  }

  if (error) {
    return (
      <Alert variant="danger" className="alert-custom">
        <Alert.Heading>Error Loading Price Analysis</Alert.Heading>
        <p>{error}</p>
      </Alert>
    );
  }

  // Prepare chart data
  const chartData = priceSeries.map(item => ({
    date: format(new Date(item.date), 'MMM dd'),
    price: item.price,
    returns: item.returns,
    log_returns: item.log_returns
  }));

  // Calculate trends
  const recentData = priceSeries.slice(-30);
  const trend = recentData.length > 1 
    ? (recentData[recentData.length - 1].price - recentData[0].price) / recentData[0].price * 100
    : 0;

  const CustomTooltip = ({ active, payload, label }) => {
    if (active && payload && payload.length) {
      const data = payload[0].payload;
      return (
        <div className="custom-tooltip">
          <p className="mb-1"><strong>Date:</strong> {label}</p>
          <p className="mb-1"><strong>Price:</strong> ${data.price?.toFixed(2)}</p>
          {data.returns && (
            <p className="mb-0"><strong>Returns:</strong> {(data.returns * 100).toFixed(2)}%</p>
          )}
        </div>
      );
    }
    return null;
  };

  return (
    <div className="fade-in">
      <h2 className="mb-4">Price Analysis</h2>

      {/* Price Trends */}
      <Row className="mb-4">
        <Col md={4}>
          <Card className="metric-card">
            <div className="text-center">
              <FaChartLine size={32} className="mb-2" />
              <div className="metric-value">
                ${priceSeries[priceSeries.length - 1]?.price?.toFixed(2) || 'N/A'}
              </div>
              <div className="metric-label">Current Price</div>
            </div>
          </Card>
        </Col>
        <Col md={4}>
          <Card className="metric-card">
            <div className="text-center">
              {trend > 0 ? <FaTrendingUp size={32} className="mb-2 text-success" /> : <FaTrendingDown size={32} className="mb-2 text-danger" />}
              <div className={`metric-value ${trend > 0 ? 'text-success' : 'text-danger'}`}>
                {trend > 0 ? '+' : ''}{trend.toFixed(2)}%
              </div>
              <div className="metric-label">30-Day Trend</div>
            </div>
          </Card>
        </Col>
        <Col md={4}>
          <Card className="metric-card">
            <div className="text-center">
              <FaChartLine size={32} className="mb-2" />
              <div className="metric-value">
                {priceSeries.length.toLocaleString()}
              </div>
              <div className="metric-label">Data Points</div>
            </div>
          </Card>
        </Col>
      </Row>

      {/* Price Chart */}
      <Card className="dashboard-card mb-4">
        <Card.Title className="card-title">
          <FaChartLine className="me-2" />
          Brent Oil Price History
        </Card.Title>
        <ResponsiveContainer width="100%" height={400}>
          <LineChart data={chartData}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis 
              dataKey="date" 
              angle={-45}
              textAnchor="end"
              height={80}
            />
            <YAxis />
            <Tooltip content={<CustomTooltip />} />
            <Line 
              type="monotone" 
              dataKey="price" 
              stroke="#1e3c72" 
              strokeWidth={2}
              dot={false}
            />
          </LineChart>
        </ResponsiveContainer>
      </Card>

      {/* Returns Analysis */}
      <Row className="mb-4">
        <Col lg={6}>
          <Card className="dashboard-card">
            <Card.Title className="card-title">Price Returns</Card.Title>
            <ResponsiveContainer width="100%" height={300}>
              <AreaChart data={chartData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="date" />
                <YAxis />
                <Tooltip 
                  formatter={(value) => [`${(value * 100).toFixed(2)}%`, 'Returns']}
                />
                <Area 
                  type="monotone" 
                  dataKey="returns" 
                  stroke="#28a745" 
                  fill="#28a745"
                  fillOpacity={0.3}
                />
              </AreaChart>
            </ResponsiveContainer>
          </Card>
        </Col>
        <Col lg={6}>
          <Card className="dashboard-card">
            <Card.Title className="card-title">Log Returns</Card.Title>
            <ResponsiveContainer width="100%" height={300}>
              <AreaChart data={chartData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="date" />
                <YAxis />
                <Tooltip 
                  formatter={(value) => [`${(value * 100).toFixed(2)}%`, 'Log Returns']}
                />
                <Area 
                  type="monotone" 
                  dataKey="log_returns" 
                  stroke="#dc3545" 
                  fill="#dc3545"
                  fillOpacity={0.3}
                />
              </AreaChart>
            </ResponsiveContainer>
          </Card>
        </Col>
      </Row>

      {/* Price Statistics */}
      <Card className="dashboard-card">
        <Card.Title className="card-title">Price Statistics</Card.Title>
        <Row>
          <Col md={6}>
            <h6>Price Summary</h6>
            <div className="mb-3">
              <strong>Highest Price:</strong>
              <div className="text-primary">
                ${Math.max(...priceSeries.map(p => p.price)).toFixed(2)}
              </div>
            </div>
            <div className="mb-3">
              <strong>Lowest Price:</strong>
              <div className="text-primary">
                ${Math.min(...priceSeries.map(p => p.price)).toFixed(2)}
              </div>
            </div>
            <div className="mb-3">
              <strong>Average Price:</strong>
              <div className="text-primary">
                ${(priceSeries.reduce((sum, p) => sum + p.price, 0) / priceSeries.length).toFixed(2)}
              </div>
            </div>
          </Col>
          <Col md={6}>
            <h6>Volatility Analysis</h6>
            <div className="mb-3">
              <strong>Returns Volatility:</strong>
              <div className="text-primary">
                {(Math.std(priceSeries.map(p => p.returns || 0)) * 100).toFixed(2)}%
              </div>
            </div>
            <div className="mb-3">
              <strong>Price Range:</strong>
              <div className="text-primary">
                ${(Math.max(...priceSeries.map(p => p.price)) - Math.min(...priceSeries.map(p => p.price))).toFixed(2)}
              </div>
            </div>
            <div className="mb-3">
              <strong>Data Period:</strong>
              <div className="text-primary">
                {format(new Date(priceSeries[0]?.date), 'MMM dd, yyyy')} - 
                {format(new Date(priceSeries[priceSeries.length - 1]?.date), 'MMM dd, yyyy')}
              </div>
            </div>
          </Col>
        </Row>
      </Card>
    </div>
  );
};

// Helper function for standard deviation
Math.std = function(array) {
  const n = array.length;
  const mean = array.reduce((a, b) => a + b) / n;
  return Math.sqrt(array.map(x => Math.pow(x - mean, 2)).reduce((a, b) => a + b) / n);
};

export default PriceAnalysis; 