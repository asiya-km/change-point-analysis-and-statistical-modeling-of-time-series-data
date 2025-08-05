import React from 'react';
import { Container, Row, Col } from 'react-bootstrap';
import { FaOilCan, FaChartLine, FaGlobe } from 'react-icons/fa';

const Header = () => {
  return (
    <header className="header">
      <Container fluid>
        <Row className="align-items-center">
          <Col md={6}>
            <div className="d-flex align-items-center">
              <FaOilCan size={32} className="me-3" />
              <div>
                <h1>Brent Oil Price Analysis</h1>
                <p className="subtitle">Change Point Detection & Geopolitical Event Correlation</p>
              </div>
            </div>
          </Col>
          <Col md={6} className="text-end">
            <div className="d-flex justify-content-end align-items-center">
              <div className="me-4">
                <FaChartLine className="me-2" />
                <span>Real-time Analysis</span>
              </div>
              <div>
                <FaGlobe className="me-2" />
                <span>Global Events</span>
              </div>
            </div>
          </Col>
        </Row>
      </Container>
    </header>
  );
};

export default Header; 