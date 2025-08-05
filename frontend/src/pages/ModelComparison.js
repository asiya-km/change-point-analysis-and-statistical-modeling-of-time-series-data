import React, { useEffect } from 'react';
import { Row, Col, Card, Alert, Spinner, Badge, Table } from 'react-bootstrap';
import { useData } from '../context/DataContext';
import { 
  BarChart, 
  Bar, 
  XAxis, 
  YAxis, 
  CartesianGrid, 
  Tooltip, 
  ResponsiveContainer,
  RadarChart,
  PolarGrid,
  PolarAngleAxis,
  PolarRadiusAxis,
  Radar
} from 'recharts';
import { FaBalanceScale, FaChartLine, FaCheckCircle } from 'react-icons/fa';

const ModelComparison = () => {
  const {
    modelComparison,
    loading,
    error,
    fetchModelComparison
  } = useData();

  useEffect(() => {
    if (!modelComparison) {
      fetchModelComparison();
    }
  }, [modelComparison]);

  if (loading) {
    return (
      <div className="loading-container">
        <Spinner animation="border" className="loading-spinner" />
        <span className="ms-3">Loading model comparison...</span>
      </div>
    );
  }

  if (error) {
    return (
      <Alert variant="danger" className="alert-custom">
        <Alert.Heading>Error Loading Model Comparison</Alert.Heading>
        <p>{error}</p>
      </Alert>
    );
  }

  if (!modelComparison) {
    return (
      <Alert variant="info" className="alert-custom">
        <Alert.Heading>No Model Comparison Data</Alert.Heading>
        <p>Please run the analysis first to compare models.</p>
      </Alert>
    );
  }

  // Prepare chart data
  const comparisonData = modelComparison.model_comparison?.map(model => ({
    name: model.Model,
    waic: model.WAIC,
    loo: model.LOO,
    changePoints: model.Change_Points,
    converged: model.Converged ? 1 : 0
  })) || [];

  const radarData = comparisonData.map(model => ({
    subject: model.name,
    WAIC: model.waic,
    LOO: model.loo,
    'Change Points': model.changePoints,
    'Convergence': model.converged
  }));

  const CustomTooltip = ({ active, payload, label }) => {
    if (active && payload && payload.length) {
      return (
        <div className="custom-tooltip">
          <p className="mb-1"><strong>Model:</strong> {label}</p>
          {payload.map((entry, index) => (
            <p key={index} className="mb-1">
              <strong>{entry.name}:</strong> {entry.value}
            </p>
          ))}
        </div>
      );
    }
    return null;
  };

  const getBestModel = () => {
    if (!comparisonData.length) return null;
    return comparisonData.reduce((best, current) => 
      current.waic < best.waic ? current : best
    );
  };

  const bestModel = getBestModel();

  return (
    <div className="fade-in">
      <h2 className="mb-4">Model Comparison</h2>

      {/* Model Overview */}
      <Row className="mb-4">
        <Col md={4}>
          <Card className="metric-card">
            <div className="text-center">
              <FaBalanceScale size={32} className="mb-2" />
              <div className="metric-value">{comparisonData.length}</div>
              <div className="metric-label">Models Compared</div>
            </div>
          </Card>
        </Col>
        <Col md={4}>
          <Card className="metric-card">
            <div className="text-center">
              <FaCheckCircle size={32} className="mb-2" />
              <div className="metric-value">
                {comparisonData.filter(m => m.converged).length}
              </div>
              <div className="metric-label">Converged Models</div>
            </div>
          </Card>
        </Col>
        <Col md={4}>
          <Card className="metric-card">
            <div className="text-center">
              <FaChartLine size={32} className="mb-2" />
              <div className="metric-value">
                {bestModel?.name || 'N/A'}
              </div>
              <div className="metric-label">Best Model (WAIC)</div>
            </div>
          </Card>
        </Col>
      </Row>

      {/* Model Comparison Table */}
      <Card className="dashboard-card mb-4">
        <Card.Title className="card-title">
          <FaBalanceScale className="me-2" />
          Model Performance Comparison
        </Card.Title>
        <div className="table-responsive">
          <Table striped hover>
            <thead>
              <tr>
                <th>Model</th>
                <th>WAIC</th>
                <th>LOO</th>
                <th>Change Points</th>
                <th>Converged</th>
                <th>Performance</th>
              </tr>
            </thead>
            <tbody>
              {comparisonData.map((model, index) => (
                <tr key={index}>
                  <td>
                    <strong>{model.name}</strong>
                  </td>
                  <td>{model.waic.toFixed(2)}</td>
                  <td>{model.loo.toFixed(2)}</td>
                  <td>{model.changePoints}</td>
                  <td>
                    <Badge bg={model.converged ? 'success' : 'danger'}>
                      {model.converged ? 'Yes' : 'No'}
                    </Badge>
                  </td>
                  <td>
                    <Badge bg={model.name === bestModel?.name ? 'success' : 'secondary'}>
                      {model.name === bestModel?.name ? 'Best' : 'Good'}
                    </Badge>
                  </td>
                </tr>
              ))}
            </tbody>
          </Table>
        </div>
      </Card>

      {/* Performance Charts */}
      <Row className="mb-4">
        <Col lg={6}>
          <Card className="dashboard-card">
            <Card.Title className="card-title">WAIC Comparison</Card.Title>
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={comparisonData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="name" />
                <YAxis />
                <Tooltip 
                  formatter={(value) => [value.toFixed(2), 'WAIC']}
                />
                <Bar dataKey="waic" fill="#1e3c72" />
              </BarChart>
            </ResponsiveContainer>
          </Card>
        </Col>
        <Col lg={6}>
          <Card className="dashboard-card">
            <Card.Title className="card-title">LOO Comparison</Card.Title>
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={comparisonData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="name" />
                <YAxis />
                <Tooltip 
                  formatter={(value) => [value.toFixed(2), 'LOO']}
                />
                <Bar dataKey="loo" fill="#28a745" />
              </BarChart>
            </ResponsiveContainer>
          </Card>
        </Col>
      </Row>

      {/* Radar Chart */}
      <Card className="dashboard-card mb-4">
        <Card.Title className="card-title">Model Performance Radar</Card.Title>
        <ResponsiveContainer width="100%" height={400}>
          <RadarChart data={radarData}>
            <PolarGrid />
            <PolarAngleAxis dataKey="subject" />
            <PolarRadiusAxis />
            <Radar 
              name="Model Performance" 
              dataKey="WAIC" 
              stroke="#1e3c72" 
              fill="#1e3c72" 
              fillOpacity={0.3} 
            />
          </RadarChart>
        </ResponsiveContainer>
      </Card>

      {/* Model Details */}
      <Row className="mb-4">
        <Col lg={6}>
          <Card className="dashboard-card">
            <Card.Title className="card-title">Best Model Analysis</Card.Title>
            {bestModel && (
              <div>
                <div className="mb-3">
                  <strong>Model Name:</strong>
                  <div className="text-primary">{bestModel.name}</div>
                </div>
                <div className="mb-3">
                  <strong>WAIC Score:</strong>
                  <div className="text-primary">{bestModel.waic.toFixed(2)}</div>
                </div>
                <div className="mb-3">
                  <strong>LOO Score:</strong>
                  <div className="text-primary">{bestModel.loo.toFixed(2)}</div>
                </div>
                <div className="mb-3">
                  <strong>Change Points Detected:</strong>
                  <div className="text-primary">{bestModel.changePoints}</div>
                </div>
                <div className="mb-3">
                  <strong>Convergence:</strong>
                  <div className="text-success">
                    <Badge bg="success">Converged</Badge>
                  </div>
                </div>
              </div>
            )}
          </Card>
        </Col>
        <Col lg={6}>
          <Card className="dashboard-card">
            <Card.Title className="card-title">Model Selection Criteria</Card.Title>
            <div className="mb-3">
              <strong>WAIC (Widely Applicable Information Criterion):</strong>
              <div className="text-muted small">
                Lower values indicate better model fit. Penalizes model complexity.
              </div>
            </div>
            <div className="mb-3">
              <strong>LOO (Leave-One-Out Cross-validation):</strong>
              <div className="text-muted small">
                Cross-validation metric. Lower values indicate better predictive performance.
              </div>
            </div>
            <div className="mb-3">
              <strong>Convergence:</strong>
              <div className="text-muted small">
                Models must converge for reliable inference. R-hat < 1.01 indicates convergence.
              </div>
            </div>
            <div className="mb-3">
              <strong>Change Points:</strong>
              <div className="text-muted small">
                Number of structural breaks detected. Should align with known events.
              </div>
            </div>
          </Card>
        </Col>
      </Row>

      {/* Recommendations */}
      <Card className="dashboard-card">
        <Card.Title className="card-title">Model Recommendations</Card.Title>
        <Row>
          <Col md={6}>
            <h6>For Single Change Point Detection:</h6>
            <div className="mb-3">
              <strong>Recommended Model:</strong>
              <div className="text-primary">Single Change Point Model</div>
            </div>
            <div className="mb-3">
              <strong>Use Case:</strong>
              <div className="text-muted">Identifying the most significant structural break</div>
            </div>
          </Col>
          <Col md={6}>
            <h6>For Multiple Change Points:</h6>
            <div className="mb-3">
              <strong>Recommended Model:</strong>
              <div className="text-primary">Multiple Change Points Model</div>
            </div>
            <div className="mb-3">
              <strong>Use Case:</strong>
              <div className="text-muted">Detecting multiple regime changes over time</div>
            </div>
          </Col>
        </Row>
        <Row className="mt-3">
          <Col>
            <div className="alert alert-info">
              <strong>Note:</strong> The best model is selected based on WAIC scores, 
              which balance model fit with complexity. Lower WAIC values indicate better models.
            </div>
          </Col>
        </Row>
      </Card>
    </div>
  );
};

export default ModelComparison; 