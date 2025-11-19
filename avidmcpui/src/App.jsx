import React, { useState } from 'react';
import LoginScreen from './components/LoginScreen';
import Dashboard from './components/Dashboard';
import './App.css';

function App() {
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [authToken, setAuthToken] = useState(null);
  const [credentials, setCredentials] = useState(null);

  const handleLoginSuccess = (token, creds) => {
    setAuthToken(token);
    setCredentials(creds);
    setIsAuthenticated(true);
  };

  const handleLogout = () => {
    setIsAuthenticated(false);
    setAuthToken(null);
    setCredentials(null);
  };

  return (
    <div className="app">
      {!isAuthenticated ? (
        <LoginScreen onLoginSuccess={handleLoginSuccess} />
      ) : (
        <Dashboard 
          authToken={authToken} 
          credentials={credentials}
          onLogout={handleLogout}
        />
      )}
    </div>
  );
}

export default App;
