import { useState, useRef, useEffect } from 'react';
import ReactMarkdown from 'react-markdown';
import './AIChatbot.css';

const BrowseTree = ({ items, authToken, onBrowseDeeper }) => {
  const [expandedItems, setExpandedItems] = useState({});

  const toggleExpand = (id) => {
    setExpandedItems(prev => ({
      ...prev,
      [id]: !prev[id]
    }));
  };

  const handleBrowse = async (item) => {
    const collectionUrl = item._links?.['loc:collection']?.href;
    if (collectionUrl && onBrowseDeeper) {
      onBrowseDeeper(collectionUrl, item.common?.name || 'folder');
    }
  };

  const getItemIcon = (type) => {
    switch (type) {
      case 'folder': return '📁';
      case 'project': return '📋';
      case 'asset': return '🎬';
      case 'file': return '📄';
      default: return '📦';
    }
  };

  const renderItem = (item, depth = 0) => {
    const hasChildren = item._links && item._links['loc:collection'];
    const itemId = item.base?.id || item.id;
    const itemName = item.common?.name || item.name || 'Unnamed';
    const itemType = item.base?.type || item.type || 'unknown';
    const isExpanded = expandedItems[itemId];

    return (
      <div key={itemId} className="browse-item" style={{ marginLeft: `${depth * 20}px` }}>
        <div className="item-row">
          {hasChildren && (
            <span 
              className="expand-icon"
              onClick={() => toggleExpand(itemId)}
            >
              {isExpanded ? '▼' : '▶'}
            </span>
          )}
          {!hasChildren && <span className="expand-icon-spacer"></span>}
          
          <span className="item-icon">{getItemIcon(itemType)}</span>
          
          {hasChildren ? (
            <button
              className="item-link"
              onClick={() => handleBrowse(item)}
              title="Click to browse inside"
            >
              {itemName}
            </button>
          ) : (
            <span className="item-name">{itemName}</span>
          )}
          
          <span className="item-type">{itemType}</span>
        </div>
        
        {item.children && isExpanded && (
          <div className="item-children">
            {item.children.map(child => renderItem(child, depth + 1))}
          </div>
        )}
      </div>
    );
  };

  return (
    <div className="browse-tree">
      {items && items.length > 0 ? (
        items.map(item => renderItem(item, 0))
      ) : (
        <div className="no-items">📂 No items in this folder</div>
      )}
    </div>
  );
};

const AIChatbot = ({ authToken, onLogout }) => {
  const [messages, setMessages] = useState([
    {
      role: 'assistant',
      content: 'Hi! I\'m your MediaCentral AI assistant. You can ask me things like:\n\n• "Show me all connected systems"\n• "What PAM systems are available?"\n• "List all MAM systems"\n• "Browse the AvidWG system"\n• "Show me what\'s in [system name]"\n• "What resources are available?"\n• "Get service roots"\n\nHow can I help you today?'
    }
  ]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const handleBrowseDeeper = async (url, folderName) => {
    // Send a message to browse deeper
    const query = `Browse into the location: ${url}`;
    setMessages(prev => [...prev, { 
      role: 'user', 
      content: `📂 Opening: ${folderName}`,
      isBrowseAction: true 
    }]);
    setLoading(true);

    try {
      const response = await fetch('http://localhost:8000/api/chat', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${authToken}`
        },
        body: JSON.stringify({ query })
      });

      const data = await response.json();

      if (!response.ok) {
        const errorMessage = typeof data.detail === 'string' 
          ? data.detail 
          : data.detail?.message || JSON.stringify(data.detail) || 'Failed to process query';
        throw new Error(errorMessage);
      }

      setMessages(prev => [...prev, {
        role: 'assistant',
        content: data.response,
        toolCalls: data.tool_calls,
        results: data.results
      }]);

    } catch (err) {
      console.error('Browse error:', err);
      setMessages(prev => [...prev, {
        role: 'assistant',
        content: `Error: ${err.message}`,
        isError: true
      }]);
    } finally {
      setLoading(false);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!input.trim() || loading) return;

    const userMessage = input.trim();
    setInput('');
    
    // Add user message to chat
    setMessages(prev => [...prev, { role: 'user', content: userMessage }]);
    setLoading(true);

    try {
      const response = await fetch('http://localhost:8000/api/chat', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${authToken}`
        },
        body: JSON.stringify({ query: userMessage })
      });

      const data = await response.json();

      if (!response.ok) {
        const errorMessage = typeof data.detail === 'string' 
          ? data.detail 
          : data.detail?.message || JSON.stringify(data.detail) || 'Failed to process query';
        throw new Error(errorMessage);
      }

      // Add AI response to chat
      setMessages(prev => [...prev, {
        role: 'assistant',
        content: data.response,
        toolCalls: data.tool_calls,
        results: data.results
      }]);

    } catch (err) {
      console.error('Chat error:', err);
      setMessages(prev => [...prev, {
        role: 'assistant',
        content: `Error: ${err.message}`,
        isError: true
      }]);
    } finally {
      setLoading(false);
    }
  };

  const handleClearHistory = async () => {
    try {
      await fetch('http://localhost:8000/api/chat/clear', {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${authToken}`
        }
      });
      setMessages([{
        role: 'assistant',
        content: 'Chat history cleared! How can I help you?'
      }]);
    } catch (err) {
      console.error('Failed to clear history:', err);
    }
  };

  const renderMessage = (message, index) => {
    // Check if this message contains browse results
    const hasBrowseResults = message.results && message.results.some(r => 
      r.tool === 'browse_system' || r.tool === 'browse_location'
    );

    return (
      <div key={index} className={`message ${message.role}`}>
        <div className="message-header">
          <span className="message-role">
            {message.role === 'user' ? '👤 You' : '🤖 AI Assistant'}
          </span>
        </div>
        <div className={`message-content ${message.isError ? 'error' : ''}`}>
          <ReactMarkdown>{message.content}</ReactMarkdown>
        </div>
        
        {message.toolCalls && message.toolCalls.length > 0 && (
          <div className="tool-calls">
            <div className="tool-calls-header">🔧 Tools Used:</div>
            {message.toolCalls.map((call, idx) => (
              <div key={idx} className="tool-call">
                <span className="tool-name">{call.tool}</span>
                {Object.keys(call.arguments).length > 0 && (
                  <span className="tool-args">
                    ({JSON.stringify(call.arguments)})
                  </span>
                )}
              </div>
            ))}
          </div>
        )}

        {hasBrowseResults && (
          <div className="browse-results">
            {message.results.map((result, idx) => {
              if (result.tool === 'browse_system' || result.tool === 'browse_location') {
                const items = result.result?.items || [];
                const location = result.result?.location;
                
                return (
                  <div key={idx} className="browse-section">
                    {location && (
                      <div className="location-info">
                        <strong>📍 {location.name || location.path}</strong>
                        <span className="location-type">({location.type})</span>
                        <span className="item-count">{items.length} items</span>
                      </div>
                    )}
                    <BrowseTree 
                      items={items} 
                      authToken={authToken}
                      onBrowseDeeper={handleBrowseDeeper}
                    />
                  </div>
                );
              }
              return null;
            })}
          </div>
        )}

        {message.results && message.results.length > 0 && (
          <div className="results-section">
            <button 
              className="toggle-results"
              onClick={() => {
                const resultsDiv = document.getElementById(`results-${index}`);
                resultsDiv.style.display = resultsDiv.style.display === 'none' ? 'block' : 'none';
              }}
            >
              📊 View Raw Data
            </button>
            <div id={`results-${index}`} className="results-data" style={{ display: 'none' }}>
              <pre>{JSON.stringify(message.results, null, 2)}</pre>
            </div>
          </div>
        )}
      </div>
    );
  };

  return (
    <div className="chatbot-container">
      <div className="chatbot-header">
        <div className="chatbot-title">
          <h2>🤖 AI Chatbot</h2>
          <p>Ask me anything about your MediaCentral systems</p>
        </div>
        <div className="chatbot-actions">
          <button onClick={handleClearHistory} className="clear-btn" title="Clear chat history">
            🗑️ Clear
          </button>
          <button onClick={onLogout} className="logout-btn">
            Logout
          </button>
        </div>
      </div>

      <div className="messages-container">
        {messages.map((message, index) => renderMessage(message, index))}
        {loading && (
          <div className="message assistant">
            <div className="message-header">
              <span className="message-role">🤖 AI Assistant</span>
            </div>
            <div className="message-content loading-dots">
              Thinking<span>.</span><span>.</span><span>.</span>
            </div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      <form onSubmit={handleSubmit} className="input-container">
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Ask me anything... (e.g., 'Show me all PAM systems')"
          disabled={loading}
          className="chat-input"
        />
        <button 
          type="submit" 
          disabled={loading || !input.trim()}
          className="send-btn"
        >
          {loading ? '⏳' : '📤'} Send
        </button>
      </form>
    </div>
  );
};

export default AIChatbot;
