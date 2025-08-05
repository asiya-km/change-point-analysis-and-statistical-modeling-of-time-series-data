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
  BarChart,
  Bar,
  PieChart,
  Pie,
  Cell
} from 'recharts';
import { FaDollarSign, FaChartLine, FaExclamationTriangle, FaGlobe } from 'react-icons/fa';

const Dashboard = () => {
  const {
    overview,
    priceSeries,
    events,
    changePoints,
    impacts,
    loading,
    error,
    fetchOverview,
    fetchPriceSeries,
    fetchEvents,
    fetchChangePoints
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
    if (changePoints.length === 0) {
      fetchChangePoints();
    }
  }, [overview, priceSeries, events, changePoints]);

  if (loading) {
    return (
      <div className="loading-container">
        <Spinner animation="border" className="loading-spinner" />
        <span className="ms-3">Loading dashboard data...</span>
      </div>
    );
  }

  if (error) {
    return (
      <Alert variant="danger" className="alert-custom">
        <Alert.Heading>Error Loading Dashboard</Alert.Heading>
        <p>{error}</p>
      </Alert>
    );
  }

  // Prepare chart data
  const priceChartData = priceSeries.slice(-100).map(item => ({
    date: format(new Date(item.date), 'MMM dd'),
    price: item.price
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
      <h2 className="mb-4">Dashboard Overview</h2>
      
      {/* Key Metrics */}
      <Row className="mb-4">
        <Col md={3}>
          <Card className="metric-card">
            <div className="d-flex align-items-center">
              <FaDollarSign size={24} className="me-3" />
              <div>
                <div className="metric-value">
                  ${overview?.price_stats?.current_price?.toFixed(2) || 'N/A'}
                </div>
                <div className="metric-label">Current Price</div>
              </div>
            </div>
          </Card>
        </Col>
        <Col md={3}>
          <Card className="metric-card">
            <div className="d-flex align-items-center">
              <FaChartLine size={24} className="me-3" />
              <div>
                <div className="metric-value">
                  {overview?.total_records?.toLocaleString() || 'N/A'}
                </div>
                <div className="metric-label">Total Records</div>
              </div>
            </div>
          </Card>
        </Col>
        <Col md={3}>
          <Card className="metric-card">
            <div className="d-flex align-items-center">
              <FaExclamationTriangle size={24} className="me-3" />
              <div>
                <div className="metric-value">
                  {changePoints.length}
                </div>
                <div className="metric-label">Change Points</div>
              </div>
            </div>
          </Card>
        </Col>
        <Col md={3}>
          <Card className="metric-card">
            <div className="d-flex align-items-center">
              <FaGlobe size={24} className="me-3" />
              <div>
                <div className="metric-value">
                  {events.length}
                </div>
                <div className="metric-label">Geopolitical Events</div>
              </div>
            </div>
          </Card>
        </Col>
      </Row>

      {/* Charts Row */}
      <Row className="mb-4">
        <Col lg={8}>
          <Card className="dashboard-card">
            <Card.Title className="card-title">Recent Price Trends</Card.Title>
            <ResponsiveContainer width="100%" height={300}>
              <LineChart data={priceChartData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="date" />
                <YAxis />
                <Tooltip 
                  formatter={(value) => [`$${value}`, 'Price']}
                  labelFormatter={(label) => `Date: ${label}`}
                />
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
        </Col>
        <Col lg={4}>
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

      {/* Statistics and Insights */}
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
                  <strong>Price Range:</strong>
                  <div className="text-primary">
                    ${overview?.price_stats?.min_price?.toFixed(2)} - ${overview?.price_stats?.max_price?.toFixed(2)}
                  </div>
                </div>
              </Col>
              <Col md={6}>
                <div className="mb-3">
                  <strong>Volatility:</strong>
                  <div className="text-primary">{(overview?.returns_stats?.volatility * 100).toFixed(2)}%</div>
                </div>
                <div className="mb-3">
                  <strong>Data Period:</strong>
                  <div className="text-primary">
                    {overview?.date_range?.start && format(new Date(overview.date_range.start), 'MMM yyyy')} - 
                    {overview?.date_range?.end && format(new Date(overview.date_range.end), 'MMM yyyy')}
                  </div>
                </div>
              </Col>
            </Row>
          </Card>
        </Col>
        <Col lg={6}>
          <Card className="dashboard-card">
            <Card.Title className="card-title">Recent Change Points</Card.Title>
            {changePoints.length > 0 ? (
              <div>
                {changePoints.slice(0, 3).map((cp, index) => (
                  <div key={cp.id} className="mb-2 p-2 border rounded">
                    <div className="d-flex justify-content-between">
                      <strong>Change Point {cp.id}</strong>
                      <span className="text-muted">
                        {format(new Date(cp.date), 'MMM dd, yyyy')}
                      </span>
                    </div>
                    <div className="text-primary">${cp.price_at_cp.toFixed(2)}</div>
                  </div>
                ))}
              </div>
            ) : (
              <p className="text-muted">No change points detected yet.</p>
            )}
          </Card>
        </Col>
      </Row>

      {/* Impact Analysis */}
      {impacts.length > 0 && (
        <Row className="mb-4">
          <Col>
            <Card className="dashboard-card">
              <Card.Title className="card-title">Recent Impact Analysis</Card.Title>
              <Row>
                {impacts.slice(0, 3).map((impact, index) => (
                  <Col md={4} key={index}>
                    <div className="text-center p-3 border rounded">
                      <div className="h5 mb-2">
                        {format(new Date(impact.change_point_date), 'MMM dd, yyyy')}
                      </div>
                      <div className={`h4 ${impact.price_change_pct > 0 ? 'text-success' : 'text-danger'}`}>
                        {impact.price_change_pct > 0 ? '+' : ''}{impact.price_change_pct.toFixed(1)}%
                      </div>
                      <div className="text-muted small">
                        Price Change
                      </div>
                      <div className="mt-2">
                        <small className="text-muted">
                          Volatility: {impact.volatility_change_pct.toFixed(1)}%
                        </small>
                      </div>
                    </div>
                  </Col>
                ))}
              </Row>
            </Card>
          </Col>
        </Row>
      )}

      {/* Quick Actions */}
      <Row>
        <Col>
          <Card className="dashboard-card">
            <Card.Title className="card-title">Quick Actions</Card.Title>
            <Row>
              <Col md={3}>
                <button className="btn btn-outline-primary btn-custom w-100 mb-2">
                  Run Change Point Analysis
                </button>
              </Col>
              <Col md={3}>
                <button className="btn btn-outline-success btn-custom w-100 mb-2">
                  Export Data
                </button>
              </Col>
              <Col md={3}>
                <button className="btn btn-outline-info btn-custom w-100 mb-2">
                  Generate Report
                </button>
              </Col>
              <Col md={3}>
                <button className="btn btn-outline-warning btn-custom w-100 mb-2">
                  Settings
                </button>
              </Col>
            </Row>
          </Card>
        </Col>
      </Row>
    </div>
  );
};

export default Dashboard; 