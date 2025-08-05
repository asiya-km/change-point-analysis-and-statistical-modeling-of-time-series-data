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
import { FaChartBar, FaExclamationTriangle } from 'react-icons/fa';

const VolatilityAnalysis = () => {
  const {
    volatilityData,
    loading,
    error,
    fetchVolatilityAnalysis
  } = useData();

  useEffect(() => {
    if (volatilityData.length === 0) {
      fetchVolatilityAnalysis();
    }
  }, [volatilityData]);

  if (loading) {
    return (
      <div className="loading-container">
        <Spinner animation="border" className="loading-spinner" />
        <span className="ms-3">Loading volatility analysis...</span>
      </div>
    );
  }

  if (error) {
    return (
      <Alert variant="danger" className="alert-custom">
        <Alert.Heading>Error Loading Volatility Analysis</Alert.Heading>
        <p>{error}</p>
      </Alert>
    );
  }

  // Prepare chart data
  const chartData = volatilityData.map(item => ({
    date: format(new Date(item.date), 'MMM dd'),
    volatility: item.volatility,
    annualized_volatility: item.annualized_volatility
  }));

  const CustomTooltip = ({ active, payload, label }) => {
    if (active && payload && payload.length) {
      const data = payload[0].payload;
      return (
        <div className="custom-tooltip">
          <p className="mb-1"><strong>Date:</strong> {label}</p>
          <p className="mb-1"><strong>Volatility:</strong> {(data.volatility * 100).toFixed(2)}%</p>
          <p className="mb-0"><strong>Annualized:</strong> {(data.annualized_volatility * 100).toFixed(2)}%</p>
        </div>
      );
    }
    return null;
  };

  return (
    <div className="fade-in">
      <h2 className="mb-4">Volatility Analysis</h2>

      {/* Volatility Metrics */}
      <Row className="mb-4">
        <Col md={4}>
          <Card className="metric-card">
            <div className="text-center">
              <FaChartBar size={32} className="mb-2" />
              <div className="metric-value">
                {(volatilityData[volatilityData.length - 1]?.volatility * 100).toFixed(2)}%
              </div>
              <div className="metric-label">Current Volatility</div>
            </div>
          </Card>
        </Col>
        <Col md={4}>
          <Card className="metric-card">
            <div className="text-center">
              <FaExclamationTriangle size={32} className="mb-2" />
              <div className="metric-value">
                {(Math.max(...volatilityData.map(v => v.volatility)) * 100).toFixed(2)}%
              </div>
              <div className="metric-label">Peak Volatility</div>
            </div>
          </Card>
        </Col>
        <Col md={4}>
          <Card className="metric-card">
            <div className="text-center">
              <FaChartBar size={32} className="mb-2" />
              <div className="metric-value">
                {(volatilityData.reduce((sum, v) => sum + v.volatility, 0) / volatilityData.length * 100).toFixed(2)}%
              </div>
              <div className="metric-label">Average Volatility</div>
            </div>
          </Card>
        </Col>
      </Row>

      {/* Volatility Chart */}
      <Card className="dashboard-card mb-4">
        <Card.Title className="card-title">
          <FaChartBar className="me-2" />
          Rolling Volatility (30-day window)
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
              dataKey="volatility" 
              stroke="#dc3545" 
              strokeWidth={2}
              dot={false}
              name="Volatility"
            />
          </LineChart>
        </ResponsiveContainer>
      </Card>

      {/* Annualized Volatility */}
      <Card className="dashboard-card mb-4">
        <Card.Title className="card-title">
          <FaExclamationTriangle className="me-2" />
          Annualized Volatility
        </Card.Title>
        <ResponsiveContainer width="100%" height={300}>
          <AreaChart data={chartData}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="date" />
            <YAxis />
            <Tooltip 
              formatter={(value) => [`${(value * 100).toFixed(2)}%`, 'Annualized Volatility']}
            />
            <Area 
              type="monotone" 
              dataKey="annualized_volatility" 
              stroke="#dc3545" 
              fill="#dc3545"
              fillOpacity={0.3}
            />
          </AreaChart>
        </ResponsiveContainer>
      </Card>

      {/* Volatility Statistics */}
      <Card className="dashboard-card">
        <Card.Title className="card-title">Volatility Statistics</Card.Title>
        <Row>
          <Col md={6}>
            <h6>Volatility Summary</h6>
            <div className="mb-3">
              <strong>Average Volatility:</strong>
              <div className="text-primary">
                {(volatilityData.reduce((sum, v) => sum + v.volatility, 0) / volatilityData.length * 100).toFixed(2)}%
              </div>
            </div>
            <div className="mb-3">
              <strong>Maximum Volatility:</strong>
              <div className="text-primary">
                {(Math.max(...volatilityData.map(v => v.volatility)) * 100).toFixed(2)}%
              </div>
            </div>
            <div className="mb-3">
              <strong>Minimum Volatility:</strong>
              <div className="text-primary">
                {(Math.min(...volatilityData.map(v => v.volatility)) * 100).toFixed(2)}%
              </div>
            </div>
          </Col>
          <Col md={6}>
            <h6>Risk Analysis</h6>
            <div className="mb-3">
              <strong>Volatility Range:</strong>
              <div className="text-primary">
                {((Math.max(...volatilityData.map(v => v.volatility)) - Math.min(...volatilityData.map(v => v.volatility))) * 100).toFixed(2)}%
              </div>
            </div>
            <div className="mb-3">
              <strong>High Volatility Periods:</strong>
              <div className="text-primary">
                {volatilityData.filter(v => v.volatility > 0.05).length} days
              </div>
            </div>
            <div className="mb-3">
              <strong>Low Volatility Periods:</strong>
              <div className="text-primary">
                {volatilityData.filter(v => v.volatility < 0.02).length} days
              </div>
            </div>
          </Col>
        </Row>
      </Card>
    </div>
  );
};

export default VolatilityAnalysis; 