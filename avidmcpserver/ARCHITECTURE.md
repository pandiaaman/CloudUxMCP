# MediaCentral MCP Server Architecture

## System Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                        Client Layer                              │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐         │
│  │  AI Chatbot  │  │   REST API   │  │  WebSocket   │         │
│  │   (Claude)   │  │   Client     │  │    Client    │         │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘         │
└─────────┼──────────────────┼──────────────────┼─────────────────┘
          │                  │                  │
          │                  ▼                  │
          │         ┌─────────────────┐         │
          └────────►│   FastAPI App   │◄────────┘
                    │    (main.py)    │
                    └────────┬────────┘
                             │
          ┌──────────────────┼──────────────────┐
          │                  │                  │
          ▼                  ▼                  ▼
  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐
  │  MCP Server  │  │ Auth Service │  │ CTMS Service │
  │mcp_server.py │  │auth_service  │  │ctms_service  │
  └──────────────┘  └──────┬───────┘  └──────┬───────┘
                           │                  │
                           │                  │
          ┌────────────────┴──────────────────┘
          │
          ▼
┌─────────────────────────────────────────────────────────────────┐
│                  MediaCentral CTMS System                        │
│  ┌─────────────────────────────────────────────────────┐       │
│  │  https://{{mcs_host}}/                               │       │
│  │    ├── /auth/identity-providers                     │       │
│  │    ├── /auth/sso/login/oauth2/openid                │       │
│  │    └── /apis/avid.ctms.registry/serviceroots        │       │
│  └─────────────────────────────────────────────────────┘       │
│                                                                  │
│  ┌───────────────┐  ┌───────────────┐  ┌───────────────┐      │
│  │  PAM System   │  │  MAM System   │  │ Other Systems │      │
│  │  (Production) │  │  (Media Mgmt) │  │               │      │
│  └───────────────┘  └───────────────┘  └───────────────┘      │
└─────────────────────────────────────────────────────────────────┘
```

## Authentication Flow

```
1. Client
   └─► POST /api/authenticate
       └─► AuthService.authenticate()
           ├─► GET /auth/identity-providers
           │   └─► Discover OAuth endpoint
           │
           └─► POST /auth/sso/login/oauth2/openid
               └─► Get OAuth tokens
                   └─► Store tokens for future calls
```

## Service Roots Flow

```
2. Client (after authentication)
   └─► GET /api/service-roots
       └─► CTMSService.get_service_roots()
           └─► GET /apis/avid.ctms.registry/serviceroots
               └─► Returns:
                   ├─► systems[] - Available PAM/MAM databases
                   ├─► resources{} - Available link relations
                   └─► _links{} - Navigation links
```

## Tool Execution Flow (MCP)

```
3. AI Assistant
   └─► WebSocket /mcp
       └─► Send: { method: "tools/call", params: {...} }
           └─► MCP Server handles tool
               └─► Calls appropriate service method
                   └─► Makes authenticated API call
                       └─► Returns result to AI
```

## File Structure

```
mcpserver/
│
├── main.py                    # Entry point - FastAPI application
│   ├── REST endpoints         # HTTP API for clients
│   ├── WebSocket endpoint     # MCP protocol support
│   └── CORS configuration     # Security settings
│
├── mcp_server.py             # MCP Protocol Implementation
│   ├── Tool definitions       # Available AI tools
│   ├── Tool handlers          # Tool execution logic
│   └── Response formatting    # Format for AI consumption
│
├── auth_service.py           # Authentication Logic
│   ├── Identity provider      # OAuth discovery
│   ├── Token management       # OAuth token handling
│   └── Credential storage     # User credentials
│
├── ctms_service.py           # CTMS API Integration
│   ├── Service roots          # System discovery
│   ├── System browsing        # PAM/MAM access
│   ├── Resource management    # Link relation handling
│   └── Generic API calls      # Custom endpoint access
│
├── models.py                 # Data Models
│   ├── UserCredentials        # Auth data
│   ├── AuthTokens            # OAuth tokens
│   ├── SystemInfo            # System metadata
│   └── ServiceRootsResponse  # API response structure
│
└── config.py                 # Configuration
    └── Settings              # Environment variables
```

## Data Flow Example: Browse PAM System

```
┌──────────┐
│  Client  │  "Show me all PAM systems"
└────┬─────┘
     │
     ▼
┌──────────────┐
│  FastAPI     │  GET /api/systems?system_type=interplay-pam
│  main.py     │
└────┬─────────┘
     │
     ▼
┌──────────────┐
│ CTMS Service │  get_systems_by_type("interplay-pam")
│ctms_service  │
└────┬─────────┘
     │
     ├─► Check authentication (AuthService)
     │
     └─► GET /apis/avid.ctms.registry/serviceroots
         └─► Filter systems by type
             └─► Return SystemInfo[]
                 │
                 ▼
         ┌──────────────────────────────────┐
         │ [                                 │
         │   {                               │
         │     "systemType": "interplay-pam",│
         │     "systemID": "ABC-123",        │
         │     "name": "Production DB",      │
         │     "version": "4.7.0",           │
         │     ...                           │
         │   }                               │
         │ ]                                 │
         └──────────────────────────────────┘
```

## MCP Tools Overview

```
┌─────────────────────────────────────────────────────────┐
│                    MCP Tools                            │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  Authentication Tools:                                  │
│  ├─ authenticate          - Initial login               │
│  └─ check_auth_status     - Verify authentication       │
│                                                         │
│  Discovery Tools:                                       │
│  ├─ get_service_roots     - Get all systems/resources   │
│  ├─ get_systems           - List all systems            │
│  ├─ get_systems_by_type   - Filter systems by type      │
│  ├─ get_resources         - List all link relations     │
│  └─ get_resource_by_name  - Get specific resource       │
│                                                         │
│  Execution Tools:                                       │
│  └─ make_api_call         - Custom API requests         │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

## Extension Points

### Adding New Features

```
1. New Link Relations (e.g., loc:add-items)
   └─► Add method in ctms_service.py
       └─► Add tool in mcp_server.py
           └─► Add endpoint in main.py

2. New System Types
   └─► Update models.py with new types
       └─► Add filtering logic in ctms_service.py

3. New Authentication Methods
   └─► Extend auth_service.py
       └─► Update UserCredentials model

4. Caching Layer
   └─► Add cache decorator
       └─► Cache service roots response
           └─► Add TTL management
```

## API Endpoints Summary

```
GET  /                         - Server info
GET  /health                   - Health check
GET  /docs                     - Interactive API docs

POST /api/authenticate         - Authenticate user
GET  /api/auth-status          - Check auth status
GET  /api/service-roots        - Get CTMS service roots
GET  /api/systems              - List systems (filter by type)
GET  /api/resources            - List resources (filter by name)
POST /api/call                 - Make custom API call

WS   /mcp                      - MCP protocol WebSocket
```

## Security Considerations

```
┌─────────────────────────────────────────────────────────┐
│  Security Layer                                         │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  ✓ OAuth2 token management                             │
│  ✓ HTTPS communication (with SSL verification)         │
│  ✓ Credentials in environment variables (.env)         │
│  ✓ Token expiration handling (900 sec / 15 min)        │
│  ✓ CORS configuration for web clients                  │
│                                                         │
│  ⚠ TODO:                                                │
│    - Add API key authentication for FastAPI endpoints  │
│    - Implement token refresh mechanism                 │
│    - Add rate limiting                                 │
│    - Session management for multiple users             │
│    - Audit logging                                     │
│                                                         │
└─────────────────────────────────────────────────────────┘
```
