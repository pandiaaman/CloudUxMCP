import { useState } from 'react';
import './LoginScreen.css';

const LoginScreen = ({ onLoginSuccess }) => {
  const [credentials, setCredentials] = useState({
    host: 'mun-esx6-ux.global.avidww.com',
    username: 'svcadmin@domain.com',
    password: 'Nxn12345!',
    bearer_token: 'Basic Y29tLmF2aWQubWVkaWFjZW50cmFsY2xvdWQtYTk1YjNmOTM4NDk3NWE1MzVjZTAwNTMzMTUzMWY2ZmI6Yzg2M2JhNmM0ZTAzZDM1NWEzZDI5NjY0MWQ2NTY2ZWYzZTU0Y2ZiZTU1MzQ5NjliNWY3MmY1YmQ5NTZhNzE5MQ=='
  });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleChange = (e) => {
    const { name, value } = e.target;
    setCredentials(prev => ({
      ...prev,
      [name]: value
    }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');

    try {
      // Map 'host' to 'mcs_host' for backend compatibility
      const authData = {
        mcs_host: credentials.host,
        username: credentials.username,
        password: credentials.password,
        bearer_token: credentials.bearer_token
      };

      const response = await fetch('http://localhost:8000/api/authenticate', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(authData)
      });

      const data = await response.json();

      if (!response.ok) {
        // Handle error response properly
        const errorMessage = typeof data.detail === 'string' 
          ? data.detail 
          : data.detail?.message || JSON.stringify(data.detail) || 'Authentication failed';
        throw new Error(errorMessage);
      }

      // The backend now returns access_token along with status, message, token_type, expires_in
      onLoginSuccess(data.access_token, credentials);
    } catch (err) {
      console.error('Authentication error:', err);
      setError(err.message || 'Failed to authenticate. Please check your credentials.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="login-container">
      <div className="login-card">
        <h1>Avid MediaCentral CTMS</h1>
        <p className="subtitle">MCP Server Authentication</p>
        
        <form onSubmit={handleSubmit}>
          <div className="form-group">
            <label htmlFor="host">Host</label>
            <input
              type="text"
              id="host"
              name="host"
              value={credentials.host}
              onChange={handleChange}
              placeholder="mun-esx6-ux.global.avidww.com"
              required
            />
          </div>

          <div className="form-group">
            <label htmlFor="username">Username</label>
            <input
              type="text"
              id="username"
              name="username"
              value={credentials.username}
              onChange={handleChange}
              placeholder="username@domain.com"
              required
            />
          </div>

          <div className="form-group">
            <label htmlFor="password">Password</label>
            <input
              type="password"
              id="password"
              name="password"
              value={credentials.password}
              onChange={handleChange}
              placeholder="Enter password"
              required
            />
          </div>

          <div className="form-group">
            <label htmlFor="bearer_token">Bearer Token</label>
            <textarea
              id="bearer_token"
              name="bearer_token"
              value={credentials.bearer_token}
              onChange={handleChange}
              placeholder="Basic ..."
              rows="3"
              required
            />
          </div>

          {error && <div className="error-message">{error}</div>}

          <button type="submit" disabled={loading} className="login-button">
            {loading ? 'Authenticating...' : 'Login'}
          </button>
        </form>
      </div>
    </div>
  );
};

export default LoginScreen;
