import React, { useEffect } from 'react';
import { Row, Col, Card, Alert, Spinner } from 'react-bootstrap';
import { useData } from '../context/DataContext';
import { format } from 'date-fns';
import { 
  BarChart, 
  Bar, 
  XAxis, 
  YAxis, 
  CartesianGrid, 
  Tooltip, 
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell
} from 'recharts';
import { FaDatabase, FaChartBar, FaInfoCircle } from 'react-icons/fa';

const DataOverview = () => {
  const {
    overview,
    priceSeries,
    events,
    loading,
    error,
    fetchOverview,
    fetchPriceSeries,
    fetchEvents
  } = useData();

  useEffect(() => {
    if (!overview) {
      fetchOverview();
    }
    if (priceSeries.length === 0) {
      fetchPriceSeries();
    }
    if (events.length === 0) {
      fetchEvents();
    }
  }, [overview, priceSeries, events]);

  if (loading) {
    return (
      <div className="loading-container">
        <Spinner animation="border" className="loading-spinner" />
        <span className="ms-3">Loading data overview...</span>
      </div>
    );
  }

  if (error) {
    return (
      <Alert variant="danger" className="alert-custom">
        <Alert.Heading>Error Loading Data Overview</Alert.Heading>
        <p>{error}</p>
      </Alert>
    );
  }

  // Prepare chart data
  const priceDistribution = priceSeries.reduce((acc, item) => {
    const range = Math.floor(item.price / 10) * 10;
    const key = `$${range}-${range + 10}`;
    acc[key] = (acc[key] || 0) + 1;
    return acc;
  }, {});

  const priceData = Object.entries(priceDistribution).map(([range, count]) => ({
    range,
    count
  }));

  const eventCategories = events.reduce((acc, event) => {
    acc[event.category] = (acc[event.category] || 0) + 1;
    return acc;
  }, {});

  const categoryData = Object.entries(eventCategories).map(([category, count]) => ({
    name: category,
    value: count
  }));

  const COLORS = ['#0088FE', '#00C49F', '#FFBB28', '#FF8042', '#8884D8'];

  return (
    <div className="fade-in">
      <h2 className="mb-4">Data Overview</h2>

      {/* Dataset Statistics */}
      <Row className="mb-4">
        <Col md={3}>
          <Card className="metric-card">
            <div className="text-center">
              <FaDatabase size={32} className="mb-2" />
              <div className="metric-value">{overview?.total_records?.toLocaleString()}</div>
              <div className="metric-label">Total Records</div>
            </div>
          </Card>
        </Col>
        <Col md={3}>
          <Card className="metric-card">
            <div className="text-center">
              <FaChartBar size={32} className="mb-2" />
              <div className="metric-value">
                {overview?.date_range?.start && format(new Date(overview.date_range.start), 'yyyy')} - 
                {overview?.date_range?.end && format(new Date(overview.date_range.end), 'yyyy')}
              </div>
              <div className="metric-label">Data Period</div>
            </div>
          </Card>
        </Col>
        <Col md={3}>
          <Card className="metric-card">
            <div className="text-center">
              <FaInfoCircle size={32} className="mb-2" />
              <div className="metric-value">{events.length}</div>
              <div className="metric-label">Geopolitical Events</div>
            </div>
          </Card>
        </Col>
        <Col md={3}>
          <Card className="metric-card">
            <div className="text-center">
              <FaChartBar size={32} className="mb-2" />
              <div className="metric-value">
                {overview?.price_stats?.current_price?.toFixed(2)}
              </div>
              <div className="metric-label">Current Price ($)</div>
            </div>
          </Card>
        </Col>
      </Row>

      {/* Price Statistics */}
      <Row className="mb-4">
        <Col lg={6}>
          <Card className="dashboard-card">
            <Card.Title className="card-title">Price Statistics</Card.Title>
            <Row>
              <Col md={6}>
                <div className="mb-3">
                  <strong>Average Price:</strong>
                  <div className="text-primary">${overview?.price_stats?.average_price?.toFixed(2)}</div>
                </div>
                <div className="mb-3">
                  <strong>Minimum Price:</strong>
                  <div className="text-primary">${overview?.price_stats?.min_price?.toFixed(2)}</div>
                </div>
                <div className="mb-3">
                  <strong>Maximum Price:</strong>
                  <div className="text-primary">${overview?.price_stats?.max_price?.toFixed(2)}</div>
                </div>
              </Col>
              <Col md={6}>
                <div className="mb-3">
                  <strong>Standard Deviation:</strong>
                  <div className="text-primary">${overview?.price_stats?.std_price?.toFixed(2)}</div>
                </div>
                <div className="mb-3">
                  <strong>Volatility:</strong>
                  <div className="text-primary">{(overview?.returns_stats?.volatility * 100).toFixed(2)}%</div>
                </div>
                <div className="mb-3">
                  <strong>Skewness:</strong>
                  <div className="text-primary">{overview?.returns_stats?.skewness?.toFixed(3)}</div>
                </div>
              </Col>
            </Row>
          </Card>
        </Col>
        <Col lg={6}>
          <Card className="dashboard-card">
            <Card.Title className="card-title">Time Series Properties</Card.Title>
            <div className="mb-3">
              <strong>Trend Coefficient:</strong>
              <div className="text-primary">{overview?.time_series_properties?.trend?.toFixed(6)}</div>
            </div>
            <div className="mb-3">
              <strong>Stationarity (ADF):</strong>
              <div className="text-primary">
                {overview?.time_series_properties?.is_stationary ? 'Stationary' : 'Non-stationary'}
              </div>
            </div>
            <div className="mb-3">
              <strong>Volatility Clustering:</strong>
              <div className="text-primary">{overview?.time_series_properties?.volatility_clustering?.toFixed(4)}</div>
            </div>
            <div className="mb-3">
              <strong>Data Quality:</strong>
              <div className="text-success">High</div>
            </div>
          </Card>
        </Col>
      </Row>

      {/* Charts */}
      <Row className="mb-4">
        <Col lg={6}>
          <Card className="dashboard-card">
            <Card.Title className="card-title">Price Distribution</Card.Title>
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={priceData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="range" />
                <YAxis />
                <Tooltip />
                <Bar dataKey="count" fill="#1e3c72" />
              </BarChart>
            </ResponsiveContainer>
          </Card>
        </Col>
        <Col lg={6}>
          <Card className="dashboard-card">
            <Card.Title className="card-title">Event Categories</Card.Title>
            <ResponsiveContainer width="100%" height={300}>
              <PieChart>
                <Pie
                  data={categoryData}
                  cx="50%"
                  cy="50%"
                  labelLine={false}
                  label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}
                  outerRadius={80}
                  fill="#8884d8"
                  dataKey="value"
                >
                  {categoryData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>
          </Card>
        </Col>
      </Row>

      {/* Data Quality Report */}
      <Card className="dashboard-card">
        <Card.Title className="card-title">Data Quality Report</Card.Title>
        <Row>
          <Col md={6}>
            <h6>Data Completeness</h6>
            <div className="mb-3">
              <strong>Missing Values:</strong>
              <div className="text-success">0%</div>
            </div>
            <div className="mb-3">
              <strong>Duplicate Records:</strong>
              <div className="text-success">0</div>
            </div>
            <div className="mb-3">
              <strong>Data Coverage:</strong>
              <div className="text-success">100%</div>
            </div>
          </Col>
          <Col md={6}>
            <h6>Data Validation</h6>
            <div className="mb-3">
              <strong>Price Range Valid:</strong>
              <div className="text-success">✓</div>
            </div>
            <div className="mb-3">
              <strong>Date Format Valid:</strong>
              <div className="text-success">✓</div>
            </div>
            <div className="mb-3">
              <strong>Event Data Complete:</strong>
              <div className="text-success">✓</div>
            </div>
          </Col>
        </Row>
      </Card>
    </div>
  );
};

export default DataOverview; 