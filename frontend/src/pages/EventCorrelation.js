import React, { useState, useEffect } from 'react';
import { Row, Col, Card, Form, Alert, Spinner, Badge, Table } from 'react-bootstrap';
import { useData } from '../context/DataContext';
import { format } from 'date-fns';
import { 
  ScatterChart, 
  Scatter, 
  XAxis, 
  YAxis, 
  CartesianGrid, 
  Tooltip, 
  ResponsiveContainer,
  LineChart,
  Line,
  BarChart,
  Bar
} from 'recharts';
import { FaGlobe, FaChartLine, FaExclamationTriangle, FaFilter } from 'react-icons/fa';

const EventCorrelation = () => {
  const {
    events,
    eventCorrelations,
    changePoints,
    loading,
    error,
    availableCategories,
    availableRegions,
    selectedCategories,
    selectedRegions,
    fetchEventCorrelations,
    setSelectedCategories,
    setSelectedRegions
  } = useData();

  const [filteredEvents, setFilteredEvents] = useState([]);
  const [selectedEvent, setSelectedEvent] = useState(null);

  useEffect(() => {
    if (events.length > 0 && changePoints.length > 0) {
      fetchEventCorrelations();
    }
  }, [events, changePoints]);

  useEffect(() => {
    // Filter events based on selected categories and regions
    let filtered = events;
    
    if (selectedCategories.length > 0) {
      filtered = filtered.filter(event => selectedCategories.includes(event.category));
    }
    
    if (selectedRegions.length > 0) {
      filtered = filtered.filter(event => selectedRegions.includes(event.region));
    }
    
    setFilteredEvents(filtered);
  }, [events, selectedCategories, selectedRegions]);

  const handleCategoryChange = (categories) => {
    setSelectedCategories(categories);
  };

  const handleRegionChange = (regions) => {
    setSelectedRegions(regions);
  };

  const getImpactLevel = (score) => {
    if (score >= 8) return { level: 'High', color: 'danger' };
    if (score >= 5) return { level: 'Medium', color: 'warning' };
    return { level: 'Low', color: 'success' };
  };

  const getDaysDifferenceColor = (days) => {
    if (days <= 7) return 'success';
    if (days <= 30) return 'warning';
    return 'danger';
  };

  // Prepare correlation data for scatter plot
  const correlationData = eventCorrelations.map(corr => ({
    x: corr.days_difference,
    y: corr.impact_score,
    event: corr.event,
    category: corr.category,
    change_point_id: corr.change_point_id
  }));

  // Prepare timeline data
  const timelineData = events.map(event => ({
    date: format(new Date(event.date), 'MMM dd'),
    impact_score: event.impact_score,
    category: event.category,
    event: event.event
  }));

  const CustomTooltip = ({ active, payload, label }) => {
    if (active && payload && payload.length) {
      const data = payload[0].payload;
      return (
        <div className="custom-tooltip">
          <p className="mb-1"><strong>Event:</strong> {data.event}</p>
          <p className="mb-1"><strong>Days Difference:</strong> {data.x}</p>
          <p className="mb-1"><strong>Impact Score:</strong> {data.y}/10</p>
          <p className="mb-0"><strong>Category:</strong> {data.category}</p>
        </div>
      );
    }
    return null;
  };

  if (loading) {
    return (
      <div className="loading-container">
        <Spinner animation="border" className="loading-spinner" />
        <span className="ms-3">Loading event correlations...</span>
      </div>
    );
  }

  if (error) {
    return (
      <Alert variant="danger" className="alert-custom">
        <Alert.Heading>Error Loading Event Correlations</Alert.Heading>
        <p>{error}</p>
      </Alert>
    );
  }

  return (
    <div className="fade-in">
      <h2 className="mb-4">Event Correlation Analysis</h2>

      {/* Filters */}
      <Card className="dashboard-card mb-4">
        <Card.Title className="card-title">
          <FaFilter className="me-2" />
          Event Filters
        </Card.Title>
        <Row>
          <Col md={6}>
            <Form.Group className="mb-3">
              <Form.Label>Event Categories</Form.Label>
              <Form.Select
                multiple
                value={selectedCategories}
                onChange={(e) => {
                  const values = Array.from(e.target.selectedOptions, option => option.value);
                  handleCategoryChange(values);
                }}
              >
                {availableCategories.map(category => (
                  <option key={category} value={category}>{category}</option>
                ))}
              </Form.Select>
              <Form.Text className="text-muted">
                Select categories to filter events
              </Form.Text>
            </Form.Group>
          </Col>
          <Col md={6}>
            <Form.Group className="mb-3">
              <Form.Label>Regions</Form.Label>
              <Form.Select
                multiple
                value={selectedRegions}
                onChange={(e) => {
                  const values = Array.from(e.target.selectedOptions, option => option.value);
                  handleRegionChange(values);
                }}
              >
                {availableRegions.map(region => (
                  <option key={region} value={region}>{region}</option>
                ))}
              </Form.Select>
              <Form.Text className="text-muted">
                Select regions to filter events
              </Form.Text>
            </Form.Group>
          </Col>
        </Row>
      </Card>

      {/* Correlation Overview */}
      <Row className="mb-4">
        <Col md={4}>
          <Card className="metric-card">
            <div className="text-center">
              <FaGlobe size={32} className="mb-2" />
              <div className="metric-value">{filteredEvents.length}</div>
              <div className="metric-label">Filtered Events</div>
            </div>
          </Card>
        </Col>
        <Col md={4}>
          <Card className="metric-card">
            <div className="text-center">
              <FaExclamationTriangle size={32} className="mb-2" />
              <div className="metric-value">{eventCorrelations.length}</div>
              <div className="metric-label">Event Correlations</div>
            </div>
          </Card>
        </Col>
        <Col md={4}>
          <Card className="metric-card">
            <div className="text-center">
              <FaChartLine size={32} className="mb-2" />
              <div className="metric-value">
                {eventCorrelations.length > 0 
                  ? (eventCorrelations.reduce((sum, corr) => sum + corr.days_difference, 0) / eventCorrelations.length).toFixed(1)
                  : 'N/A'
                }
              </div>
              <div className="metric-label">Avg Days to Impact</div>
            </div>
          </Card>
        </Col>
      </Row>

      {/* Correlation Scatter Plot */}
      {eventCorrelations.length > 0 && (
        <Card className="dashboard-card mb-4">
          <Card.Title className="card-title">
            <FaChartLine className="me-2" />
            Event-Change Point Correlation
          </Card.Title>
          <ResponsiveContainer width="100%" height={400}>
            <ScatterChart data={correlationData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis 
                dataKey="x" 
                name="Days Difference"
                label={{ value: 'Days Between Event and Change Point', position: 'bottom' }}
              />
              <YAxis 
                dataKey="y" 
                name="Impact Score"
                label={{ value: 'Event Impact Score', angle: -90, position: 'left' }}
              />
              <Tooltip content={<CustomTooltip />} />
              <Scatter 
                dataKey="y" 
                fill="#1e3c72"
                shape="circle"
              />
            </ScatterChart>
          </ResponsiveContainer>
        </Card>
      )}

      {/* Event Timeline */}
      <Card className="dashboard-card mb-4">
        <Card.Title className="card-title">
          <FaGlobe className="me-2" />
          Event Timeline
        </Card.Title>
        <ResponsiveContainer width="100%" height={300}>
          <LineChart data={timelineData}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="date" />
            <YAxis />
            <Tooltip 
              formatter={(value, name) => [value, 'Impact Score']}
              labelFormatter={(label) => `Date: ${label}`}
            />
            <Line 
              type="monotone" 
              dataKey="impact_score" 
              stroke="#1e3c72" 
              strokeWidth={2}
              dot={{ fill: '#1e3c72', strokeWidth: 2, r: 4 }}
            />
          </LineChart>
        </ResponsiveContainer>
      </Card>

      {/* Event Correlations Table */}
      {eventCorrelations.length > 0 && (
        <Card className="dashboard-card mb-4">
          <Card.Title className="card-title">
            <FaExclamationTriangle className="me-2" />
            Event-Change Point Associations
          </Card.Title>
          <div className="table-responsive">
            <Table striped hover>
              <thead>
                <tr>
                  <th>Change Point</th>
                  <th>Event</th>
                  <th>Category</th>
                  <th>Region</th>
                  <th>Impact Score</th>
                  <th>Days Difference</th>
                  <th>Correlation</th>
                </tr>
              </thead>
              <tbody>
                {eventCorrelations.map((corr, index) => {
                  const impactLevel = getImpactLevel(corr.impact_score);
                  const daysColor = getDaysDifferenceColor(corr.days_difference);
                  
                  return (
                    <tr key={index}>
                      <td>
                        <Badge bg="danger">CP{corr.change_point_id}</Badge>
                      </td>
                      <td>
                        <div className="fw-bold">{corr.event}</div>
                        <small className="text-muted">
                          {format(new Date(corr.event_date), 'MMM dd, yyyy')}
                        </small>
                      </td>
                      <td>
                        <Badge bg="info">{corr.category}</Badge>
                      </td>
                      <td>{corr.region}</td>
                      <td>
                        <Badge bg={impactLevel.color}>
                          {corr.impact_score}/10 ({impactLevel.level})
                        </Badge>
                      </td>
                      <td>
                        <Badge bg={daysColor}>
                          {corr.days_difference} days
                        </Badge>
                      </td>
                      <td>
                        <Badge bg="success">Strong</Badge>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </Table>
          </div>
        </Card>
      )}

      {/* Event Distribution by Category */}
      <Row className="mb-4">
        <Col md={6}>
          <Card className="dashboard-card">
            <Card.Title className="card-title">Events by Category</Card.Title>
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={Object.entries(
                filteredEvents.reduce((acc, event) => {
                  acc[event.category] = (acc[event.category] || 0) + 1;
                  return acc;
                }, {})
              ).map(([category, count]) => ({ category, count }))}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="category" />
                <YAxis />
                <Tooltip />
                <Bar dataKey="count" fill="#1e3c72" />
              </BarChart>
            </ResponsiveContainer>
          </Card>
        </Col>
        <Col md={6}>
          <Card className="dashboard-card">
            <Card.Title className="card-title">Impact Score Distribution</Card.Title>
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={Object.entries(
                filteredEvents.reduce((acc, event) => {
                  const level = getImpactLevel(event.impact_score).level;
                  acc[level] = (acc[level] || 0) + 1;
                  return acc;
                }, {})
              ).map(([level, count]) => ({ level, count }))}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="level" />
                <YAxis />
                <Tooltip />
                <Bar dataKey="count" fill="#28a745" />
              </BarChart>
            </ResponsiveContainer>
          </Card>
        </Col>
      </Row>

      {/* Analysis Summary */}
      <Card className="dashboard-card">
        <Card.Title className="card-title">Correlation Analysis Summary</Card.Title>
        <Row>
          <Col md={6}>
            <div className="mb-3">
              <strong>Total Events Analyzed:</strong>
              <div className="text-primary">{filteredEvents.length}</div>
            </div>
            <div className="mb-3">
              <strong>Events with Correlations:</strong>
              <div className="text-primary">{eventCorrelations.length}</div>
            </div>
            <div className="mb-3">
              <strong>Average Impact Score:</strong>
              <div className="text-primary">
                {filteredEvents.length > 0 
                  ? (filteredEvents.reduce((sum, event) => sum + event.impact_score, 0) / filteredEvents.length).toFixed(1)
                  : 'N/A'
                }/10
              </div>
            </div>
          </Col>
          <Col md={6}>
            <div className="mb-3">
              <strong>Most Common Category:</strong>
              <div className="text-primary">
                {filteredEvents.length > 0 
                  ? Object.entries(
                      filteredEvents.reduce((acc, event) => {
                        acc[event.category] = (acc[event.category] || 0) + 1;
                        return acc;
                      }, {})
                    ).sort((a, b) => b[1] - a[1])[0]?.[0] || 'N/A'
                  : 'N/A'
                }
              </div>
            </div>
            <div className="mb-3">
              <strong>Strongest Correlation:</strong>
              <div className="text-primary">
                {eventCorrelations.length > 0 
                  ? eventCorrelations.sort((a, b) => b.impact_score - a.impact_score)[0]?.event || 'N/A'
                  : 'N/A'
                }
              </div>
            </div>
            <div className="mb-3">
              <strong>Analysis Status:</strong>
              <div className="text-success">
                <Badge bg="success">Completed</Badge>
              </div>
            </div>
          </Col>
        </Row>
      </Card>
    </div>
  );
};

export default EventCorrelation; 