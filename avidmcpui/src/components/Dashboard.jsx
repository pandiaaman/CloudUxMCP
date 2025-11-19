import { useState } from 'react';
import AIChatbot from './AIChatbot';
import './Dashboard.css';

const Dashboard = ({ authToken, credentials, onLogout }) => {
  const [activeView, setActiveView] = useState('ai-chatbot');
  const [loading, setLoading] = useState(false);
  const [response, setResponse] = useState(null);
  const [error, setError] = useState('');
  const [customEndpoint, setCustomEndpoint] = useState('');

  const makeApiCall = async (endpoint, data = null, method = null) => {
    setLoading(true);
    setError('');
    setResponse(null);

    try {
      const options = {
        method: method || (data ? 'POST' : 'GET'),
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${authToken}`
        }
      };

      if (data && (method === 'POST' || !method)) {
        options.body = JSON.stringify(data);
      }

      const res = await fetch(`http://localhost:8000${endpoint}`, options);
      const jsonData = await res.json();

      if (!res.ok) {
        // Handle error response properly
        const errorMessage = typeof jsonData.detail === 'string' 
          ? jsonData.detail 
          : jsonData.detail?.message || JSON.stringify(jsonData.detail) || 'API call failed';
        throw new Error(errorMessage);
      }

      setResponse(jsonData);
    } catch (err) {
      console.error('API call error:', err);
      setError(err.message || 'Failed to make API call');
    } finally {
      setLoading(false);
    }
  };

  const handleMenuClick = async (view, endpoint) => {
    setActiveView(view);
    if (endpoint) {
      // Most endpoints are GET requests, not POST
      await makeApiCall(endpoint, null, 'GET');
    }
  };

  const handleCustomCall = async () => {
    if (!customEndpoint.trim()) {
      setError('Please enter an endpoint');
      return;
    }
    // Send the proper format expected by /api/call endpoint
    await makeApiCall('/api/call', { 
      url: customEndpoint,
      method: 'GET'
    }, 'POST');
  };

  const renderContent = () => {
    if (loading) {
      return <div className="loading">Loading...</div>;
    }

    if (error) {
      return <div className="error-display">{error}</div>;
    }

    if (response) {
      return (
        <div className="response-container">
          <pre className="json-display">
            {JSON.stringify(response, null, 2)}
          </pre>
        </div>
      );
    }

    return (
      <div className="welcome-message">
        <h2>Welcome to MediaCentral MCP Server</h2>
        <p>Select an operation from the menu to get started.</p>
      </div>
    );
  };

  return (
    <div className="dashboard-container">
      <header className="dashboard-header">
        <h1>MediaCentral CTMS Dashboard</h1>
        <div className="user-info">
          <span>{credentials.username}</span>
          <button onClick={onLogout} className="logout-button">Logout</button>
        </div>
      </header>

      <div className="dashboard-content">
        <aside className="sidebar">
          <nav className="menu">
            <button
              className={activeView === 'ai-chatbot' ? 'active' : ''}
              onClick={() => setActiveView('ai-chatbot')}
            >
              🤖 AI Chatbot
            </button>
            <div className="menu-divider"></div>
            <button
              className={activeView === 'service-roots' ? 'active' : ''}
              onClick={() => handleMenuClick('service-roots', '/api/service-roots')}
            >
              Get Service Roots
            </button>
            <button
              className={activeView === 'systems' ? 'active' : ''}
              onClick={() => handleMenuClick('systems', '/api/systems')}
            >
              Get All Systems
            </button>
            <button
              className={activeView === 'pam-systems' ? 'active' : ''}
              onClick={() => handleMenuClick('pam-systems', '/api/systems/pam')}
            >
              Get PAM Systems
            </button>
            <button
              className={activeView === 'mam-systems' ? 'active' : ''}
              onClick={() => handleMenuClick('mam-systems', '/api/systems/mam')}
            >
              Get MAM Systems
            </button>
            <button
              className={activeView === 'resources' ? 'active' : ''}
              onClick={() => handleMenuClick('resources', '/api/resources')}
            >
              Get Resources
            </button>
            <button
              className={activeView === 'custom' ? 'active' : ''}
              onClick={() => setActiveView('custom')}
            >
              Custom API Call
            </button>
          </nav>
        </aside>

        <main className="main-content">
          {activeView === 'ai-chatbot' ? (
            <AIChatbot authToken={authToken} onLogout={onLogout} />
          ) : (
            <>
              {activeView === 'custom' && (
                <div className="custom-call-form">
                  <h2>Make Custom API Call</h2>
                  <div className="input-group">
                    <input
                      type="text"
                      value={customEndpoint}
                      onChange={(e) => setCustomEndpoint(e.target.value)}
                      placeholder="Enter endpoint (e.g., /cloudux-pam-service/api/v1/...)"
                    />
                    <button onClick={handleCustomCall} disabled={loading}>
                      Execute
                    </button>
                  </div>
                </div>
              )}
              
              {renderContent()}
            </>
          )}
        </main>
      </div>
    </div>
  );
};

export default Dashboard;
