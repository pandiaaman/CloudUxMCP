# Next Steps & Future Enhancements

This document outlines how to extend the MediaCentral MCP Server with additional features.

## Immediate Next Steps (Priority 1)

### 1. Test the Basic Setup
```powershell
# Run the setup script
.\setup.ps1

# Edit .env with your credentials
# Then start the server
python main.py

# Test in another terminal
python test_server.py
```

### 2. Verify Authentication Flow
- Ensure you can authenticate successfully
- Check that service roots returns data
- Verify systems and resources are accessible

### 3. Test with API Documentation
- Open http://localhost:8000/docs
- Try each endpoint in the interactive UI
- Verify responses match expectations

## Feature Additions (Priority 2)

### Add Folder Browsing

**Use Case:** Browse folders in a PAM/MAM system

**Implementation:**

1. **Add method in `ctms_service.py`:**
```python
async def browse_location(self, location_href: str, 
                         offset: int = 0, 
                         limit: int = 25) -> Dict[str, Any]:
    """Browse items in a location/folder"""
    return await self.make_api_call(
        url=location_href,
        params={"offset": offset, "limit": limit}
    )
```

2. **Add MCP tool in `mcp_server.py`:**
```python
Tool(
    name="browse_location",
    description="Browse items in a folder/location",
    inputSchema={
        "type": "object",
        "properties": {
            "location_href": {"type": "string"},
            "offset": {"type": "integer", "default": 0},
            "limit": {"type": "integer", "default": 25}
        },
        "required": ["location_href"]
    }
)
```

3. **Add handler in tool call:**
```python
elif name == "browse_location":
    result = await self.ctms_service.browse_location(
        location_href=arguments["location_href"],
        offset=arguments.get("offset", 0),
        limit=arguments.get("limit", 25)
    )
    return [TextContent(type="text", text=json.dumps(result, indent=2))]
```

4. **Add REST endpoint in `main.py`:**
```python
@app.post("/api/browse")
async def browse_location(request: BrowseRequest):
    """Browse a location/folder"""
    try:
        result = await mcp_server.ctms_service.browse_location(
            location_href=request.location_href,
            offset=request.offset,
            limit=request.limit
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
```

### Add Asset Attribute Retrieval

**Use Case:** Get detailed attributes of an asset

**Link Relation:** `aa:attributes-by-id`

Follow the same pattern as above, using the appropriate link relation from service roots.

### Add Search Functionality

**Use Case:** Search for assets across systems

**Link Relation:** `loc:simple-search`

```python
async def simple_search(self, search_href: str, query: str) -> Dict[str, Any]:
    """Perform simple search"""
    return await self.make_api_call(
        url=search_href,
        params={"query": query}
    )
```

## Advanced Features (Priority 3)

### 1. Token Refresh Mechanism

**Problem:** Tokens expire after 15 minutes

**Solution:**
```python
# In auth_service.py
async def refresh_token(self) -> AuthTokens:
    """Refresh OAuth token"""
    if not self.tokens:
        raise AuthenticationError("No tokens to refresh")
    
    # Use refresh_token to get new access_token
    # Implementation depends on MediaCentral's refresh endpoint
    pass

async def ensure_valid_token(self):
    """Ensure token is valid, refresh if needed"""
    # Check expiration time
    # Refresh if expired
    pass
```

### 2. Session Management

**Problem:** Currently single-user only

**Solution:**
```python
# Create session manager
class SessionManager:
    def __init__(self):
        self.sessions = {}  # session_id -> (auth_service, ctms_service)
    
    def create_session(self, session_id: str, credentials: UserCredentials):
        auth_service = AuthService()
        auth_service.set_credentials(credentials)
        ctms_service = CTMSService(auth_service)
        self.sessions[session_id] = (auth_service, ctms_service)
    
    def get_session(self, session_id: str):
        return self.sessions.get(session_id)
```

### 3. Caching Layer

**Problem:** Repeated calls to service roots are slow

**Solution:**
```python
from functools import lru_cache
from datetime import datetime, timedelta

class CachedCTMSService(CTMSService):
    def __init__(self, auth_service: AuthService):
        super().__init__(auth_service)
        self._cache = {}
        self._cache_ttl = {}
    
    async def get_service_roots(self) -> Dict[str, Any]:
        cache_key = "service_roots"
        
        # Check cache
        if cache_key in self._cache:
            if datetime.now() < self._cache_ttl[cache_key]:
                return self._cache[cache_key]
        
        # Fetch from API
        result = await super().get_service_roots()
        
        # Cache for 5 minutes
        self._cache[cache_key] = result
        self._cache_ttl[cache_key] = datetime.now() + timedelta(minutes=5)
        
        return result
```

### 4. WebSocket Events

**Problem:** Need real-time updates

**Solution:**
```python
# Add WebSocket manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []
    
    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
    
    async def broadcast(self, message: str):
        for connection in self.active_connections:
            await connection.send_text(message)

# Use in main.py for notifications
manager = ConnectionManager()

@app.websocket("/ws/notifications")
async def websocket_notifications(websocket: WebSocket):
    await manager.connect(websocket)
    # Send updates when assets change, etc.
```

## AI Assistant Integration

### Claude Desktop Integration

Create an MCP server configuration for Claude Desktop:

**File:** `~/.config/claude/mcp_servers.json` (or Windows equivalent)

```json
{
  "mediacentral": {
    "command": "python",
    "args": [
      "c:\\Users\\aman.pandia\\workspace\\mcpserver\\main.py"
    ],
    "env": {
      "MCS_HOST": "your-host",
      "MCS_USER": "your-user",
      "MCS_PASSWORD": "your-password",
      "BEARER_TOKEN": "your-token"
    }
  }
}
```

### Custom Chatbot UI

Build a web interface:

```javascript
// frontend/app.js
const ws = new WebSocket('ws://localhost:8000/mcp');

ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  displayResponse(data);
};

function sendQuery(query) {
  // Parse user's natural language query
  // Determine which tool to call
  // Send via WebSocket
  ws.send(JSON.stringify({
    method: "tools/call",
    params: {
      name: "get_systems",
      arguments: {}
    }
  }));
}
```

## Testing Strategy

### Unit Tests

Create `tests/test_auth_service.py`:
```python
import pytest
from auth_service import AuthService
from models import UserCredentials

@pytest.mark.asyncio
async def test_authentication():
    service = AuthService()
    credentials = UserCredentials(...)
    service.set_credentials(credentials)
    
    tokens = await service.authenticate()
    assert tokens.access_token is not None
```

### Integration Tests

Create `tests/test_integration.py`:
```python
@pytest.mark.asyncio
async def test_full_workflow():
    # Authenticate
    # Get service roots
    # Browse systems
    # Make API call
    pass
```

### Load Testing

Use `locust` or `pytest-benchmark`:
```python
from locust import HttpUser, task

class MediaCentralUser(HttpUser):
    @task
    def get_systems(self):
        self.client.get("/api/systems")
```

## Deployment Considerations

### Docker Containerization

Create `Dockerfile`:
```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

EXPOSE 8000
CMD ["python", "main.py"]
```

Create `docker-compose.yml`:
```yaml
version: '3.8'
services:
  mcpserver:
    build: .
    ports:
      - "8000:8000"
    env_file:
      - .env
    restart: unless-stopped
```

### Production Configuration

1. **Use proper SSL certificates**
2. **Add authentication to FastAPI endpoints**
3. **Implement rate limiting**
4. **Add logging and monitoring**
5. **Use proper secret management (not .env)**

### Logging

Add to `config.py`:
```python
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('mediacentral.log'),
        logging.StreamHandler()
    ]
)
```

## Documentation Enhancements

### API Documentation

Add more detailed docstrings:
```python
async def get_service_roots(self) -> Dict[str, Any]:
    """
    Get service roots from CTMS registry.
    
    This endpoint returns:
    - systems: List of available PAM/MAM databases
    - resources: Available API operations (link relations)
    - _links: Navigation links
    
    Returns:
        Dict containing service roots response
        
    Raises:
        AuthenticationError: If not authenticated
        CTMSError: If API call fails
        
    Example:
        >>> service = CTMSService(auth_service)
        >>> roots = await service.get_service_roots()
        >>> systems = roots['systems']
    """
    pass
```

### User Guide

Create detailed guides:
- Getting Started Tutorial
- Common Use Cases
- Troubleshooting Guide
- API Reference

## Monitoring & Analytics

### Add Metrics

```python
from prometheus_client import Counter, Histogram

api_calls = Counter('api_calls_total', 'Total API calls')
api_latency = Histogram('api_latency_seconds', 'API call latency')

# Use in ctms_service.py
with api_latency.time():
    result = await self.make_api_call(url)
    api_calls.inc()
```

### Health Checks

Enhance `/health` endpoint:
```python
@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "authenticated": mcp_server.auth_service.is_authenticated(),
        "version": "1.0.0",
        "timestamp": datetime.now().isoformat()
    }
```

## Learning Resources

- **CTMS Documentation:** https://developer.avid.com/ctms/
- **MCP Protocol:** https://modelcontextprotocol.io/
- **FastAPI Tutorial:** https://fastapi.tiangolo.com/tutorial/
- **HAL Specification:** https://stateless.group/hal_specification.html

## Getting Help

1. Check the README.md for basic setup
2. Review ARCHITECTURE.md for system design
3. Look at examples.py for usage patterns
4. Check MediaCentral documentation
5. Review code comments for implementation details

## Conclusion

This MCP server provides a solid foundation for MediaCentral integration. Follow this guide to add features incrementally, testing each addition before moving to the next. Start with Priority 1 items, then gradually add more sophisticated features as needed.
