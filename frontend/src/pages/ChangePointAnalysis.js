import React, { useState, useEffect } from 'react';
import { Row, Col, Card, Button, Form, Alert, Spinner, Badge } from 'react-bootstrap';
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
  ReferenceLine,
  BarChart,
  Bar
} from 'recharts';
import { FaPlay, FaChartLine, FaExclamationTriangle, FaInfoCircle } from 'react-icons/fa';

const ChangePointAnalysis = () => {
  const {
    priceSeries,
    changePoints,
    impacts,
    loading,
    error,
    activeAnalysis,
    fetchChangePoints,
    setActiveAnalysis
  } = useData();

  const [analysisType, setAnalysisType] = useState('single');
  const [nChangePoints, setNChangePoints] = useState(3);
  const [showChangePoints, setShowChangePoints] = useState(false);

  useEffect(() => {
    if (priceSeries.length > 0 && !changePoints.length) {
      fetchChangePoints(analysisType, nChangePoints);
    }
  }, [priceSeries, analysisType, nChangePoints]);

  const handleRunAnalysis = async () => {
    setShowChangePoints(true);
    await fetchChangePoints(analysisType, nChangePoints);
  };

  // Prepare chart data with change points
  const chartData = priceSeries.map(item => ({
    date: format(new Date(item.date), 'MMM dd'),
    price: item.price,
    fullDate: item.date
  }));

  // Add change point markers
  const changePointData = changePoints.map(cp => ({
    date: format(new Date(cp.date), 'MMM dd'),
    price: cp.price_at_cp,
    type: 'change_point',
    id: cp.id
  }));

  const CustomTooltip = ({ active, payload, label }) => {
    if (active && payload && payload.length) {
      const data = payload[0].payload;
      return (
        <div className="custom-tooltip">
          <p className="mb-1"><strong>Date:</strong> {label}</p>
          <p className="mb-1"><strong>Price:</strong> ${data.price?.toFixed(2)}</p>
          {data.type === 'change_point' && (
            <p className="mb-0"><strong>Change Point {data.id}</strong></p>
          )}
        </div>
      );
    }
    return null;
  };

  const getImpactColor = (impact) => {
    if (impact.price_change_pct > 10) return 'danger';
    if (impact.price_change_pct > 5) return 'warning';
    if (impact.price_change_pct > 0) return 'success';
    return 'info';
  };

  return (
    <div className="fade-in">
      <h2 className="mb-4">Change Point Analysis</h2>

      {/* Analysis Controls */}
      <Card className="dashboard-card mb-4">
        <Card.Title className="card-title">
          <FaExclamationTriangle className="me-2" />
          Analysis Configuration
        </Card.Title>
        <Row>
          <Col md={4}>
            <Form.Group className="mb-3">
              <Form.Label>Analysis Type</Form.Label>
              <Form.Select 
                value={analysisType} 
                onChange={(e) => setAnalysisType(e.target.value)}
              >
                <option value="single">Single Change Point</option>
                <option value="volatility">Volatility Change Point</option>
                <option value="multiple">Multiple Change Points</option>
              </Form.Select>
            </Form.Group>
          </Col>
          <Col md={4}>
            <Form.Group className="mb-3">
              <Form.Label>Number of Change Points</Form.Label>
              <Form.Control
                type="number"
                min="2"
                max="10"
                value={nChangePoints}
                onChange={(e) => setNChangePoints(parseInt(e.target.value))}
                disabled={analysisType !== 'multiple'}
              />
            </Form.Group>
          </Col>
          <Col md={4}>
            <div className="d-flex align-items-end h-100">
              <Button 
                variant="primary" 
                className="btn-custom w-100"
                onClick={handleRunAnalysis}
                disabled={loading}
              >
                {loading ? (
                  <>
                    <Spinner animation="border" size="sm" className="me-2" />
                    Running Analysis...
                  </>
                ) : (
                  <>
                    <FaPlay className="me-2" />
                    Run Analysis
                  </>
                )}
              </Button>
            </div>
          </Col>
        </Row>
      </Card>

      {error && (
        <Alert variant="danger" className="alert-custom mb-4">
          <Alert.Heading>Analysis Error</Alert.Heading>
          <p>{error}</p>
        </Alert>
      )}

      {/* Price Chart with Change Points */}
      {showChangePoints && (
        <Card className="dashboard-card mb-4">
          <Card.Title className="card-title">
            <FaChartLine className="me-2" />
            Price Series with Detected Change Points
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
              {changePoints.map((cp, index) => (
                <ReferenceLine
                  key={cp.id}
                  x={format(new Date(cp.date), 'MMM dd')}
                  stroke="#dc3545"
                  strokeDasharray="5 5"
                  label={{
                    value: `CP${cp.id}`,
                    position: 'top',
                    fill: '#dc3545',
                    fontSize: 12
                  }}
                />
              ))}
            </LineChart>
          </ResponsiveContainer>
        </Card>
      )}

      {/* Change Points Table */}
      {changePoints.length > 0 && (
        <Card className="dashboard-card mb-4">
          <Card.Title className="card-title">
            <FaInfoCircle className="me-2" />
            Detected Change Points
          </Card.Title>
          <div className="table-responsive">
            <table className="table table-hover">
              <thead>
                <tr>
                  <th>ID</th>
                  <th>Date</th>
                  <th>Price at Change Point</th>
                  <th>Analysis Type</th>
                  <th>Confidence</th>
                </tr>
              </thead>
              <tbody>
                {changePoints.map((cp) => (
                  <tr key={cp.id}>
                    <td>
                      <Badge bg="danger">CP{cp.id}</Badge>
                    </td>
                    <td>{format(new Date(cp.date), 'MMM dd, yyyy')}</td>
                    <td>${cp.price_at_cp.toFixed(2)}</td>
                    <td>
                      <Badge bg="info">{analysisType.toUpperCase()}</Badge>
                    </td>
                    <td>
                      <Badge bg="success">High</Badge>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </Card>
      )}

      {/* Impact Analysis */}
      {impacts.length > 0 && (
        <Row className="mb-4">
          <Col>
            <Card className="dashboard-card">
              <Card.Title className="card-title">
                <FaChartLine className="me-2" />
                Impact Analysis
              </Card.Title>
              <Row>
                {impacts.map((impact, index) => (
                  <Col md={6} lg={4} key={index}>
                    <Card className={`border-${getImpactColor(impact)} mb-3`}>
                      <Card.Body>
                        <div className="d-flex justify-content-between align-items-start mb-2">
                          <h6 className="mb-0">
                            Change Point {impact.change_point_id}
                          </h6>
                          <Badge bg={getImpactColor(impact)}>
                            {impact.price_change_pct > 0 ? '+' : ''}{impact.price_change_pct.toFixed(1)}%
                          </Badge>
                        </div>
                        <div className="small text-muted mb-2">
                          {format(new Date(impact.change_point_date), 'MMM dd, yyyy')}
                        </div>
                        <div className="row text-center">
                          <div className="col-6">
                            <div className="text-success">
                              <strong>${impact.pre_change_mean.toFixed(2)}</strong>
                              <div className="small">Before</div>
                            </div>
                          </div>
                          <div className="col-6">
                            <div className="text-primary">
                              <strong>${impact.post_change_mean.toFixed(2)}</strong>
                              <div className="small">After</div>
                            </div>
                          </div>
                        </div>
                        <div className="mt-2">
                          <small className="text-muted">
                            Volatility: {impact.volatility_change_pct.toFixed(1)}%
                          </small>
                        </div>
                      </Card.Body>
                    </Card>
                  </Col>
                ))}
              </Row>
            </Card>
          </Col>
        </Row>
      )}

      {/* Impact Distribution Chart */}
      {impacts.length > 0 && (
        <Card className="dashboard-card mb-4">
          <Card.Title className="card-title">Impact Distribution</Card.Title>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={impacts}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="change_point_id" />
              <YAxis />
              <Tooltip 
                formatter={(value, name) => [
                  `${value > 0 ? '+' : ''}${value.toFixed(1)}%`, 
                  'Price Change %'
                ]}
              />
              <Bar 
                dataKey="price_change_pct" 
                fill="#1e3c72"
                name="Price Change %"
              />
            </BarChart>
          </ResponsiveContainer>
        </Card>
      )}

      {/* Analysis Summary */}
      <Card className="dashboard-card">
        <Card.Title className="card-title">Analysis Summary</Card.Title>
        <Row>
          <Col md={6}>
            <div className="mb-3">
              <strong>Analysis Type:</strong>
              <div className="text-primary">{analysisType.toUpperCase()}</div>
            </div>
            <div className="mb-3">
              <strong>Change Points Detected:</strong>
              <div className="text-primary">{changePoints.length}</div>
            </div>
            <div className="mb-3">
              <strong>Data Points Analyzed:</strong>
              <div className="text-primary">{priceSeries.length.toLocaleString()}</div>
            </div>
          </Col>
          <Col md={6}>
            <div className="mb-3">
              <strong>Average Price Change:</strong>
              <div className="text-primary">
                {impacts.length > 0 
                  ? `${(impacts.reduce((sum, imp) => sum + imp.price_change_pct, 0) / impacts.length).toFixed(1)}%`
                  : 'N/A'
                }
              </div>
            </div>
            <div className="mb-3">
              <strong>Largest Impact:</strong>
              <div className="text-primary">
                {impacts.length > 0 
                  ? `${Math.max(...impacts.map(imp => Math.abs(imp.price_change_pct))).toFixed(1)}%`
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

export default ChangePointAnalysis; 