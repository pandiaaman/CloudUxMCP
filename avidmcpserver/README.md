# MediaCentral MCP Server

An MCP (Model Context Protocol) server for interacting with Avid MediaCentral CTMS (Connectivity Toolkit Media Services) APIs. This server enables AI assistants and chatbots to help developers interact with MediaCentral's PAM (Production Asset Management) and MAM (Media Asset Management) systems.

## Overview

This FastAPI-based MCP server provides:
- **Authentication** with MediaCentral using OAuth2
- **Service Discovery** via CTMS Registry
- **System Browsing** of PAM/MAM databases
- **Resource Management** through HAL+JSON APIs
- **REST API** for direct HTTP access
- **WebSocket Support** for MCP protocol

## Architecture

```
mcpserver/
├── main.py                 # FastAPI application and REST endpoints
├── mcp_server.py          # MCP server implementation with tools
├── auth_service.py        # Authentication and OAuth token management
├── ctms_service.py        # CTMS API interaction service
├── models.py              # Pydantic data models
├── config.py              # Configuration management
├── requirements.txt       # Python dependencies
├── .env.example          # Environment variables template
└── README.md             # This file
```

## Setup

### 1. Install Dependencies

```powershell
# Create virtual environment
python -m venv venv

# Activate virtual environment
.\venv\Scripts\Activate.ps1

# Install requirements
pip install -r requirements.txt
```

### 2. Configure Environment

Copy `.env.example` to `.env` and update with your credentials:

```bash
cp .env.example .env
```

Edit `.env`:
```env
MCS_HOST=mun-esx6-ux.global.avidww.com
MCS_USER=your_username
MCS_PASSWORD=your_password
BEARER_TOKEN=your_bearer_token
SERVER_HOST=0.0.0.0
SERVER_PORT=8000
```

### 3. Run the Server

```powershell
python main.py
```

Or with uvicorn:
```powershell
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

The server will start at `http://localhost:8000`

## API Documentation

Once running, visit:
- **Interactive API Docs**: http://localhost:8000/docs
- **Alternative Docs**: http://localhost:8000/redoc

## Usage Guide

### Step 1: Authentication

First, authenticate with your MediaCentral credentials:

**REST API:**
```bash
POST http://localhost:8000/api/authenticate
Content-Type: application/json

{
  "mcs_host": "mun-esx6-ux.global.avidww.com",
  "username": "your_username",
  "password": "your_password",
  "bearer_token": "your_bearer_token"
}
```

**Response:**
```json
{
  "status": "authenticated",
  "message": "Successfully authenticated with MediaCentral",
  "token_type": "Bearer",
  "expires_in": 900
}
```

### Step 2: Get Service Roots

Retrieve all available systems and resources:

```bash
GET http://localhost:8000/api/service-roots
```

**Response:**
```json
{
  "resources": {
    "loc:root-item": [...],
    "aa:update-attributes-by-id": [...],
    ...
  },
  "systems": [
    {
      "systemType": "interplay-pam",
      "systemID": "...",
      "name": "...",
      ...
    }
  ],
  "_links": {...}
}
```

### Step 3: Browse Systems

Get all PAM/MAM systems:

```bash
GET http://localhost:8000/api/systems
```

Filter by type:
```bash
GET http://localhost:8000/api/systems?system_type=interplay-pam
```

### Step 4: Get Resources

Get all available link relations:

```bash
GET http://localhost:8000/api/resources
```

Get specific resource:
```bash
GET http://localhost:8000/api/resources?resource_name=loc:root-item
```

### Step 5: Make Custom API Calls

Call any CTMS endpoint:

```bash
POST http://localhost:8000/api/call
Content-Type: application/json

{
  "url": "https://mun-esx6-ux.global.avidww.com/pamctc/locations/folders/%2F",
  "method": "GET",
  "params": {
    "offset": 0,
    "limit": 25
  }
}
```

## MCP Tools

The server provides the following MCP tools that can be used by AI assistants:

### 1. `authenticate`
Authenticate with MediaCentral using credentials.

**Parameters:**
- `mcs_host`: MediaCentral host
- `username`: Username
- `password`: Password
- `bearer_token`: Basic bearer token

### 2. `get_service_roots`
Get service roots from CTMS registry (all systems, resources, links).

### 3. `get_systems`
Get all available systems (PAM, MAM, etc.).

### 4. `get_systems_by_type`
Filter systems by type.

**Parameters:**
- `system_type`: e.g., "interplay-pam", "interplay-mam"

### 5. `get_resources`
Get all available resources (link relations).

### 6. `get_resource_by_name`
Get a specific resource by name.

**Parameters:**
- `resource_name`: e.g., "loc:root-item"

### 7. `make_api_call`
Make a generic authenticated API call.

**Parameters:**
- `url`: Full URL to call
- `method`: HTTP method (GET, POST, PUT, DELETE)
- `data`: Request body (optional)
- `params`: Query parameters (optional)

### 8. `check_auth_status`
Check if currently authenticated.

## How It Works

### Authentication Flow

1. **Identity Provider Discovery**: The server calls `/auth/identity-providers` to discover OAuth endpoints
2. **OAuth Authentication**: Uses the discovered endpoint with Basic auth to get OAuth tokens
3. **Token Storage**: Tokens are stored in the auth service for subsequent API calls

### CTMS API Flow

1. **Service Roots Call**: `/apis/avid.ctms.registry;version=0;realm=global/serviceroots`
   - Returns all available systems (PAM, MAM databases)
   - Returns all available resources (link relations/API operations)
   
2. **Resource Selection**: User/AI selects what operation to perform
3. **API Execution**: Server makes authenticated call using stored OAuth token

### HAL+JSON Responses

MediaCentral uses HAL (Hypertext Application Language) format:
- `resources`: Available API operations
- `systems`: Available database systems
- `_links`: Navigation links
- `_embedded`: Related resources

## Code Structure Explained

### `main.py` - FastAPI Application
The main application file that:
- Defines REST API endpoints
- Handles HTTP requests/responses
- Provides WebSocket support for MCP protocol
- Integrates all services

**Key endpoints:**
- `/api/authenticate` - User authentication
- `/api/service-roots` - Get CTMS service roots
- `/api/systems` - Browse systems
- `/api/resources` - Browse resources
- `/api/call` - Generic API calls
- `/mcp` - WebSocket for MCP protocol

### `mcp_server.py` - MCP Server
Implements the Model Context Protocol:
- Registers MCP tools
- Handles tool invocations
- Manages tool schemas
- Formats responses for AI assistants

### `auth_service.py` - Authentication Service
Handles MediaCentral authentication:
- Identity provider discovery
- OAuth token management
- Credential storage
- Token validation

**Key methods:**
- `get_identity_provider()` - Discover OAuth endpoints
- `authenticate()` - Get OAuth tokens
- `get_access_token()` - Retrieve current token
- `is_authenticated()` - Check auth status

### `ctms_service.py` - CTMS Service
Manages CTMS API interactions:
- Service roots retrieval
- System browsing
- Resource discovery
- Generic API calls

**Key methods:**
- `get_service_roots()` - Get all systems and resources
- `get_systems()` - List all systems
- `get_systems_by_type()` - Filter systems
- `get_resources()` - List all link relations
- `make_api_call()` - Call any CTMS endpoint

### `models.py` - Data Models
Pydantic models for type safety:
- `UserCredentials` - Authentication data
- `AuthTokens` - OAuth tokens
- `SystemInfo` - System information
- `ServiceRootsResponse` - Service roots structure

### `config.py` - Configuration
Environment-based configuration using Pydantic settings:
- Loads from `.env` file
- Provides type-safe settings
- Manages default values

## Extending the Server

### Adding New MCP Tools

1. **Define the tool** in `mcp_server.py`:

```python
Tool(
    name="my_new_tool",
    description="Description of what this tool does",
    inputSchema={
        "type": "object",
        "properties": {
            "param1": {
                "type": "string",
                "description": "Parameter description"
            }
        },
        "required": ["param1"]
    }
)
```

2. **Implement the handler** in the `call_tool()` function:

```python
elif name == "my_new_tool":
    result = await some_service_method(arguments["param1"])
    return [TextContent(
        type="text",
        text=json.dumps(result, indent=2)
    )]
```

3. **Add service method** in `ctms_service.py` if needed:

```python
async def my_service_method(self, param: str) -> Dict[str, Any]:
    url = f"https://{self.auth_service.credentials.mcs_host}/your/endpoint"
    return await self.make_api_call(url)
```

### Adding New REST Endpoints

Add to `main.py`:

```python
@app.get("/api/my-endpoint")
async def my_endpoint():
    try:
        result = await mcp_server.ctms_service.my_method()
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
```

### Adding New Link Relations

To support new CTMS link relations (e.g., `loc:add-items`, `aa:update-attributes-by-id`):

1. Study the link relation documentation at https://developer.avid.com/ctms/api/all_linkrels.html
2. Understand the required HTTP method (GET, POST, PUT, DELETE)
3. Add a new method in `ctms_service.py`:

```python
async def add_items_to_location(self, location_href: str, items: List[str]) -> Dict[str, Any]:
    """Add items to a location"""
    return await self.make_api_call(
        url=location_href,
        method="POST",
        data={"items": items}
    )
```

4. Create an MCP tool for it in `mcp_server.py`
5. Add a REST endpoint in `main.py`

## Next Steps

### Immediate Enhancements

1. **Asset Management**:
   - Browse folders/locations
   - Get asset attributes
   - Update asset metadata
   - Add markers to clips

2. **Search Functionality**:
   - Implement `loc:simple-search`
   - Advanced search with filters
   - Search across systems

3. **Error Handling**:
   - Better error messages
   - Retry logic for failed requests
   - Token refresh mechanism

4. **Caching**:
   - Cache service roots response
   - Cache system information
   - Implement TTL for cached data

### Advanced Features

1. **Session Management**:
   - Multiple user sessions
   - Session persistence
   - User-specific credentials

2. **Webhook Support**:
   - Listen for MediaCentral events
   - Notify users of changes
   - Background job processing

3. **AI Assistant Integration**:
   - Natural language query parsing
   - Intent recognition
   - Context-aware responses

4. **UI Development**:
   - Web-based chatbot interface
   - System browser UI
   - Asset management dashboard

## Testing

### Manual Testing with curl

```powershell
# Authenticate
curl -X POST http://localhost:8000/api/authenticate `
  -H "Content-Type: application/json" `
  -d '{"mcs_host":"your-host","username":"user","password":"pass","bearer_token":"token"}'

# Get service roots
curl http://localhost:8000/api/service-roots

# Get systems
curl http://localhost:8000/api/systems

# Get PAM systems only
curl "http://localhost:8000/api/systems?system_type=interplay-pam"
```

### Testing with Python

```python
import requests

# Base URL
base_url = "http://localhost:8000"

# Authenticate
auth_response = requests.post(f"{base_url}/api/authenticate", json={
    "mcs_host": "your-host",
    "username": "your-username",
    "password": "your-password",
    "bearer_token": "your-token"
})
print(auth_response.json())

# Get service roots
service_roots = requests.get(f"{base_url}/api/service-roots")
print(service_roots.json())
```

## Troubleshooting

### Common Issues

1. **Authentication Failed**:
   - Verify credentials are correct
   - Check bearer token is valid
   - Ensure host is accessible

2. **Import Errors**:
   - Install all requirements: `pip install -r requirements.txt`
   - Activate virtual environment

3. **SSL Errors**:
   - The code uses `verify=False` for self-signed certificates
   - For production, use proper SSL certificates

4. **Token Expired**:
   - Tokens expire after 900 seconds (15 minutes)
   - Re-authenticate when tokens expire
   - Future: Implement automatic token refresh

## Security Notes

- Store credentials securely (use environment variables)
- Never commit `.env` file to version control
- Use HTTPS in production
- Implement proper token refresh mechanism
- Add rate limiting for production use
- Consider adding authentication for the FastAPI endpoints

## Resources

- **CTMS API Documentation**: https://developer.avid.com/ctms/
- **Link Relations**: https://developer.avid.com/ctms/api/all_linkrels.html
- **Avid Developer Portal**: https://developer.avid.com/
- **MCP Protocol**: https://modelcontextprotocol.io/
- **FastAPI**: https://fastapi.tiangolo.com/

## License

[Add your license here]

## Support

For issues and questions:
- Check the API documentation at https://developer.avid.com/
- Review this README
- Check the code comments for implementation details
