import React from 'react';
import { Nav } from 'react-bootstrap';
import { Link, useLocation } from 'react-router-dom';
import { 
  FaHome, 
  FaDatabase, 
  FaChartLine, 
  FaExclamationTriangle, 
  FaGlobe, 
  FaChartBar, 
  FaBalanceScale 
} from 'react-icons/fa';

const Sidebar = () => {
  const location = useLocation();

  const navItems = [
    {
      path: '/dashboard',
      icon: <FaHome />,
      label: 'Dashboard',
      description: 'Overview & Key Metrics'
    },
    {
      path: '/data-overview',
      icon: <FaDatabase />,
      label: 'Data Overview',
      description: 'Dataset Statistics'
    },
    {
      path: '/price-analysis',
      icon: <FaChartLine />,
      label: 'Price Analysis',
      description: 'Historical Trends'
    },
    {
      path: '/change-point-analysis',
      icon: <FaExclamationTriangle />,
      label: 'Change Points',
      description: 'Structural Breaks'
    },
    {
      path: '/event-correlation',
      icon: <FaGlobe />,
      label: 'Event Correlation',
      description: 'Geopolitical Impact'
    },
    {
      path: '/volatility-analysis',
      icon: <FaChartBar />,
      label: 'Volatility Analysis',
      description: 'Market Risk'
    },
    {
      path: '/model-comparison',
      icon: <FaBalanceScale />,
      label: 'Model Comparison',
      description: 'Statistical Models'
    }
  ];

  return (
    <nav className="sidebar">
      <div className="px-3 py-2">
        <h6 className="text-white-50 mb-3">Analysis Sections</h6>
      </div>
      
      <Nav className="flex-column">
        {navItems.map((item) => (
          <Nav.Item key={item.path}>
            <Link
              to={item.path}
              className={`nav-link ${location.pathname === item.path ? 'active' : ''}`}
            >
              <span className="d-flex align-items-center">
                {item.icon}
                <span className="ms-2">{item.label}</span>
              </span>
              <small className="text-muted d-block ms-4 mt-1">
                {item.description}
              </small>
            </Link>
          </Nav.Item>
        ))}
      </Nav>
      
      <div className="px-3 py-4 mt-auto">
        <div className="text-white-50 small">
          <div className="mb-2">
            <strong>Data Coverage:</strong>
          </div>
          <div>1987 - 2022</div>
          <div>Daily Prices</div>
          <div>Geopolitical Events</div>
        </div>
      </div>
    </nav>
  );
};

export default Sidebar; 