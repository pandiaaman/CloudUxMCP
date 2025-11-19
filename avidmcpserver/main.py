"""
FastAPI Application for MediaCentral MCP Server
Provides REST API endpoints and WebSocket support for MCP protocol
"""
from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, Dict, Any
import json
import asyncio

from mcp_server import MediaCentralMCPServer
from mcp_client import MCPClient
from models import UserCredentials
from auth_service import AuthenticationError
from ctms_service import CTMSError
from config import get_settings

# Create FastAPI app
app = FastAPI(
    title="MediaCentral MCP Server",
    description="MCP Server for Avid MediaCentral CTMS API interactions",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize MCP Server and Client
mcp_server = MediaCentralMCPServer()

# Initialize MCP Client (will be None if OpenAI key is invalid)
try:
    mcp_client = MCPClient(mcp_server)
except ValueError as e:
    print(f"WARNING: MCP Client initialization failed: {e}")
    print("The chatbot will not be available. Please configure a valid OpenAI API key.")
    mcp_client = None


# Request/Response Models
class AuthRequest(BaseModel):
    mcs_host: str
    username: str
    password: str
    bearer_token: str


class ChatRequest(BaseModel):
    query: str


class ToolCallRequest(BaseModel):
    tool_name: str
    arguments: Dict[str, Any]


class ApiCallRequest(BaseModel):
    url: str
    method: str = "GET"
    data: Optional[Dict[str, Any]] = None
    params: Optional[Dict[str, Any]] = None


# REST Endpoints
@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "service": "MediaCentral MCP Server",
        "version": "1.0.0",
        "status": "running",
        "endpoints": {
            "docs": "/docs",
            "authenticate": "/api/authenticate",
            "service_roots": "/api/service-roots",
            "systems": "/api/systems",
            "resources": "/api/resources",
            "mcp_websocket": "/mcp"
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}


@app.post("/api/authenticate")
async def authenticate(auth_request: AuthRequest):
    """
    Authenticate with MediaCentral
    
    This is the first step - provide your credentials to get authenticated.
    """
    try:
        credentials = UserCredentials(
            mcs_host=auth_request.mcs_host,
            username=auth_request.username,
            password=auth_request.password,
            bearer_token=auth_request.bearer_token
        )
        
        mcp_server.auth_service.set_credentials(credentials)
        tokens = await mcp_server.auth_service.authenticate()
        
        return {
            "status": "authenticated",
            "message": "Successfully authenticated with MediaCentral",
            "access_token": tokens.access_token,
            "token_type": tokens.token_type,
            "expires_in": tokens.expires_in
        }
    
    except AuthenticationError as e:
        raise HTTPException(status_code=401, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/auth-status")
async def check_auth_status():
    """Check authentication status"""
    is_authenticated = mcp_server.auth_service.is_authenticated()
    return {
        "authenticated": is_authenticated,
        "message": "Authenticated" if is_authenticated else "Not authenticated"
    }


@app.post("/api/chat")
async def chat(request: ChatRequest):
    """
    AI Chatbot endpoint - Process natural language queries using MCP client
    
    The AI will translate user queries into appropriate MCP tool calls and return
    conversational responses with the results.
    """
    if mcp_client is None:
        raise HTTPException(
            status_code=503, 
            detail={
                "error": "AI Chatbot is not available",
                "message": "OpenAI API key is not configured or invalid. Please check the server logs and configure a valid API key in the .env file.",
                "help": "Get your API key from https://platform.openai.com/api-keys"
            }
        )
    
    try:
        result = await mcp_client.process_query(request.query)
        return result
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/chat/clear")
async def clear_chat_history():
    """Clear chat conversation history"""
    if mcp_client is None:
        raise HTTPException(status_code=503, detail="AI Chatbot is not available")
    
    mcp_client.clear_history()
    return {"message": "Chat history cleared"}


@app.get("/api/openai/status")
async def check_openai_status():
    """Check if OpenAI API key is configured and valid"""
    settings = get_settings()
    
    if not settings.openai_api_key:
        return {
            "status": "error",
            "configured": False,
            "message": "OpenAI API key not set in .env file"
        }
    
    if settings.openai_api_key == "sk-proj-your-actual-key-here":
        return {
            "status": "error",
            "configured": False,
            "message": "Please replace the placeholder API key with your actual OpenAI key"
        }
    
    return {
        "status": "ok",
        "configured": True,
        "message": "OpenAI API key is configured (validation requires making a test call)",
        "key_prefix": settings.openai_api_key[:15] + "..."
    }


@app.get("/api/service-roots")
async def get_service_roots():
    """
    Get service roots from CTMS registry
    
    Returns all available systems, resources, and link relations.
    Must be authenticated first.
    """
    try:
        service_roots = await mcp_server.ctms_service.get_service_roots()
        return service_roots
    
    except AuthenticationError as e:
        raise HTTPException(status_code=401, detail=str(e))
    except CTMSError as e:
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/systems")
async def get_systems(system_type: Optional[str] = None):
    """
    Get all systems or filter by type
    
    Query params:
    - system_type: Optional filter (e.g., 'interplay-pam', 'interplay-mam')
    """
    try:
        if system_type:
            systems = await mcp_server.ctms_service.get_systems_by_type(system_type)
        else:
            systems = await mcp_server.ctms_service.get_systems()
        
        return {"systems": [s.model_dump() for s in systems]}
    
    except AuthenticationError as e:
        raise HTTPException(status_code=401, detail=str(e))
    except CTMSError as e:
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/systems/pam")
async def get_pam_systems():
    """
    Get all PAM (Production Asset Management) systems
    
    Filters systems where systemType is 'interplay-pam'
    """
    try:
        systems = await mcp_server.ctms_service.get_systems_by_type("interplay-pam")
        return {"systems": [s.model_dump() for s in systems]}
    
    except AuthenticationError as e:
        raise HTTPException(status_code=401, detail=str(e))
    except CTMSError as e:
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/systems/mam")
async def get_mam_systems():
    """
    Get all MAM (Media Asset Management) systems
    
    Filters systems where systemType is 'interplay-mam'
    """
    try:
        systems = await mcp_server.ctms_service.get_systems_by_type("interplay-mam")
        return {"systems": [s.model_dump() for s in systems]}
    
    except AuthenticationError as e:
        raise HTTPException(status_code=401, detail=str(e))
    except CTMSError as e:
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/resources")
async def get_resources(resource_name: Optional[str] = None):
    """
    Get all resources or a specific resource by name
    
    Query params:
    - resource_name: Optional filter (e.g., 'loc:root-item')
    """
    try:
        if resource_name:
            resource = await mcp_server.ctms_service.get_resource_by_name(resource_name)
            return {"resource": resource}
        else:
            resources = await mcp_server.ctms_service.get_resources()
            return {"resources": resources}
    
    except AuthenticationError as e:
        raise HTTPException(status_code=401, detail=str(e))
    except CTMSError as e:
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/call")
async def make_api_call(request: ApiCallRequest):
    """
    Make a generic API call to any CTMS endpoint
    
    Useful for calling specific resource URLs from service roots
    """
    try:
        result = await mcp_server.ctms_service.make_api_call(
            url=request.url,
            method=request.method,
            data=request.data,
            params=request.params
        )
        return result
    
    except AuthenticationError as e:
        raise HTTPException(status_code=401, detail=str(e))
    except CTMSError as e:
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.websocket("/mcp")
async def mcp_websocket(websocket: WebSocket):
    """
    MCP Protocol WebSocket endpoint
    
    This endpoint follows the MCP (Model Context Protocol) specification
    for communication with AI assistants.
    """
    await websocket.accept()
    
    try:
        while True:
            # Receive message from client
            message = await websocket.receive_text()
            data = json.loads(message)
            
            # Handle MCP protocol messages
            if data.get("method") == "tools/list":
                # Return list of available tools
                tools_handler = mcp_server.server._tool_manager._list_handler
                if tools_handler:
                    tools = await tools_handler()
                    response = {
                        "tools": [
                            {
                                "name": tool.name,
                                "description": tool.description,
                                "inputSchema": tool.inputSchema
                            }
                            for tool in tools
                        ]
                    }
                    await websocket.send_text(json.dumps(response))
            
            elif data.get("method") == "tools/call":
                # Call a specific tool
                tool_name = data.get("params", {}).get("name")
                arguments = data.get("params", {}).get("arguments", {})
                
                call_handler = mcp_server.server._tool_manager._call_handler
                if call_handler:
                    result = await call_handler(tool_name, arguments)
                    response = {
                        "content": [
                            {"type": r.type, "text": r.text}
                            for r in result
                        ]
                    }
                    await websocket.send_text(json.dumps(response))
            
            else:
                await websocket.send_text(json.dumps({
                    "error": "Unknown method"
                }))
    
    except WebSocketDisconnect:
        print("WebSocket disconnected")
    except Exception as e:
        print(f"WebSocket error: {str(e)}")
        await websocket.close()


if __name__ == "__main__":
    import uvicorn
    from config import settings
    
    uvicorn.run(
        "main:app",
        host=settings.server_host,
        port=settings.server_port,
        reload=True
    )
