import React from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import { Container, Row, Col } from 'react-bootstrap';
import 'bootstrap/dist/css/bootstrap.min.css';
import './App.css';

// Components
import Header from './components/Header';
import Sidebar from './components/Sidebar';
import Dashboard from './pages/Dashboard';
import PriceAnalysis from './pages/PriceAnalysis';
import ChangePointAnalysis from './pages/ChangePointAnalysis';
import EventCorrelation from './pages/EventCorrelation';
import VolatilityAnalysis from './pages/VolatilityAnalysis';
import ModelComparison from './pages/ModelComparison';
import DataOverview from './pages/DataOverview';

// Context
import { DataProvider } from './context/DataContext';

function App() {
  return (
    <DataProvider>
      <Router>
        <div className="App">
          <Header />
          <Container fluid>
            <Row>
              <Col md={3} lg={2} className="sidebar-container">
                <Sidebar />
              </Col>
              <Col md={9} lg={10} className="main-content">
                <Routes>
                  <Route path="/" element={<Dashboard />} />
                  <Route path="/dashboard" element={<Dashboard />} />
                  <Route path="/data-overview" element={<DataOverview />} />
                  <Route path="/price-analysis" element={<PriceAnalysis />} />
                  <Route path="/change-point-analysis" element={<ChangePointAnalysis />} />
                  <Route path="/event-correlation" element={<EventCorrelation />} />
                  <Route path="/volatility-analysis" element={<VolatilityAnalysis />} />
                  <Route path="/model-comparison" element={<ModelComparison />} />
                </Routes>
              </Col>
            </Row>
          </Container>
        </div>
      </Router>
    </DataProvider>
  );
}

export default App; 