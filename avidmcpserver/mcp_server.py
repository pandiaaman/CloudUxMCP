"""
MCP Server for Avid MediaCentral CTMS
Provides tools for authentication and CTMS API interactions
"""
import json
from typing import Any
from mcp.server import Server
from mcp.types import Tool, TextContent
from auth_service import AuthService, AuthenticationError
from ctms_service import CTMSService, CTMSError
from models import UserCredentials


class MediaCentralMCPServer:
    """MCP Server for MediaCentral CTMS interactions"""
    
    def __init__(self):
        self.server = Server("mediacentral-ctms")
        self.auth_service = AuthService()
        self.ctms_service = CTMSService(self.auth_service)
        
        # Register tools
        self._register_tools()
    
    def _register_tools(self):
        """Register all available MCP tools"""
        
        @self.server.list_tools()
        async def list_tools() -> list[Tool]:
            """List all available tools"""
            return [
                Tool(
                    name="authenticate",
                    description=(
                        "Authenticate with MediaCentral using credentials. "
                        "Required before using any other tools. "
                        "Requires: mcs_host, username, password, bearer_token"
                    ),
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "mcs_host": {
                                "type": "string",
                                "description": "MediaCentral host (e.g., mun-esx6-ux.global.avidww.com)"
                            },
                            "username": {
                                "type": "string",
                                "description": "MediaCentral username"
                            },
                            "password": {
                                "type": "string",
                                "description": "MediaCentral password"
                            },
                            "bearer_token": {
                                "type": "string",
                                "description": "Basic bearer token for initial authorization"
                            }
                        },
                        "required": ["mcs_host", "username", "password", "bearer_token"]
                    }
                ),
                Tool(
                    name="get_service_roots",
                    description=(
                        "Get service roots from CTMS registry. "
                        "Returns all available systems (PAM, MAM), resources, and link relations. "
                        "Must be authenticated first."
                    ),
                    inputSchema={
                        "type": "object",
                        "properties": {}
                    }
                ),
                Tool(
                    name="get_systems",
                    description=(
                        "Get all available systems (PAM, MAM, etc.) from CTMS registry. "
                        "Shows system details including type, ID, name, version, and capabilities. "
                        "Must be authenticated first."
                    ),
                    inputSchema={
                        "type": "object",
                        "properties": {}
                    }
                ),
                Tool(
                    name="get_systems_by_type",
                    description=(
                        "Filter systems by type (e.g., 'interplay-pam' or 'interplay-mam'). "
                        "Must be authenticated first."
                    ),
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "system_type": {
                                "type": "string",
                                "description": "System type to filter (e.g., 'interplay-pam', 'interplay-mam')"
                            }
                        },
                        "required": ["system_type"]
                    }
                ),
                Tool(
                    name="get_pam_systems",
                    description=(
                        "Get all PAM (Production Asset Management) systems. "
                        "Filters systems where systemType is 'interplay-pam'. "
                        "Must be authenticated first."
                    ),
                    inputSchema={
                        "type": "object",
                        "properties": {}
                    }
                ),
                Tool(
                    name="get_mam_systems",
                    description=(
                        "Get all MAM (Media Asset Management) systems. "
                        "Filters systems where systemType is 'interplay-mam'. "
                        "Must be authenticated first."
                    ),
                    inputSchema={
                        "type": "object",
                        "properties": {}
                    }
                ),
                Tool(
                    name="get_resources",
                    description=(
                        "Get all available resources (link relations) from CTMS registry. "
                        "Shows all possible API operations like loc:root-item, aa:update-attributes-by-id, etc. "
                        "Must be authenticated first."
                    ),
                    inputSchema={
                        "type": "object",
                        "properties": {}
                    }
                ),
                Tool(
                    name="get_resource_by_name",
                    description=(
                        "Get a specific resource by name (e.g., 'loc:root-item'). "
                        "Returns the href URLs and associated systems for that resource. "
                        "Must be authenticated first."
                    ),
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "resource_name": {
                                "type": "string",
                                "description": "Resource name (e.g., 'loc:root-item', 'aa:update-attributes-by-id')"
                            }
                        },
                        "required": ["resource_name"]
                    }
                ),
                Tool(
                    name="make_api_call",
                    description=(
                        "Make a generic authenticated API call to any CTMS endpoint. "
                        "Useful for custom requests to specific resource URLs. "
                        "Must be authenticated first."
                    ),
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "url": {
                                "type": "string",
                                "description": "Full URL to call"
                            },
                            "method": {
                                "type": "string",
                                "description": "HTTP method (GET, POST, PUT, DELETE, etc.)",
                                "default": "GET"
                            },
                            "data": {
                                "type": "object",
                                "description": "Request body data (for POST, PUT, etc.)"
                            },
                            "params": {
                                "type": "object",
                                "description": "Query parameters"
                            }
                        },
                        "required": ["url"]
                    }
                ),
                Tool(
                    name="browse_system",
                    description=(
                        "Browse a system's folder structure starting from root or a specific path. "
                        "Returns the location details and all items (folders, projects, assets) in that location. "
                        "Use systemID or system name. Must be authenticated first."
                    ),
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "system_name": {
                                "type": "string",
                                "description": "Name of the system to browse (e.g., 'AvidWG', 'Showreel')"
                            },
                            "system_id": {
                                "type": "string",
                                "description": "System ID to browse (alternative to system_name)"
                            },
                            "path": {
                                "type": "string",
                                "description": "Optional: specific path/URL to browse (if not provided, starts from root)"
                            }
                        }
                    }
                ),
                Tool(
                    name="browse_location",
                    description=(
                        "Browse a specific location URL to see what items are inside. "
                        "Use this to navigate into folders, projects, or collections. "
                        "Must be authenticated first."
                    ),
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "url": {
                                "type": "string",
                                "description": "The loc:collection URL to browse"
                            }
                        },
                        "required": ["url"]
                    }
                ),
                Tool(
                    name="check_auth_status",
                    description="Check if currently authenticated with MediaCentral",
                    inputSchema={
                        "type": "object",
                        "properties": {}
                    }
                )
            ]
        
        @self.server.call_tool()
        async def call_tool(name: str, arguments: Any) -> list[TextContent]:
            """Handle tool calls"""
            try:
                if name == "authenticate":
                    credentials = UserCredentials(
                        mcs_host=arguments["mcs_host"],
                        username=arguments["username"],
                        password=arguments["password"],
                        bearer_token=arguments["bearer_token"]
                    )
                    self.auth_service.set_credentials(credentials)
                    tokens = await self.auth_service.authenticate()
                    
                    return [TextContent(
                        type="text",
                        text=json.dumps({
                            "status": "authenticated",
                            "message": "Successfully authenticated with MediaCentral",
                            "token_type": tokens.token_type,
                            "expires_in": tokens.expires_in
                        }, indent=2)
                    )]
                
                elif name == "get_service_roots":
                    service_roots = await self.ctms_service.get_service_roots()
                    return [TextContent(
                        type="text",
                        text=json.dumps(service_roots, indent=2)
                    )]
                
                elif name == "get_systems":
                    systems = await self.ctms_service.get_systems()
                    systems_dict = [s.model_dump() for s in systems]
                    return [TextContent(
                        type="text",
                        text=json.dumps(systems_dict, indent=2)
                    )]
                
                elif name == "get_systems_by_type":
                    systems = await self.ctms_service.get_systems_by_type(
                        arguments["system_type"]
                    )
                    systems_dict = [s.model_dump() for s in systems]
                    return [TextContent(
                        type="text",
                        text=json.dumps(systems_dict, indent=2)
                    )]
                
                elif name == "get_pam_systems":
                    systems = await self.ctms_service.get_systems_by_type("interplay-pam")
                    systems_dict = [s.model_dump() for s in systems]
                    return [TextContent(
                        type="text",
                        text=json.dumps({
                            "system_type": "interplay-pam",
                            "count": len(systems_dict),
                            "systems": systems_dict
                        }, indent=2)
                    )]
                
                elif name == "get_mam_systems":
                    systems = await self.ctms_service.get_systems_by_type("interplay-mam")
                    systems_dict = [s.model_dump() for s in systems]
                    return [TextContent(
                        type="text",
                        text=json.dumps({
                            "system_type": "interplay-mam",
                            "count": len(systems_dict),
                            "systems": systems_dict
                        }, indent=2)
                    )]
                
                elif name == "get_resources":
                    resources = await self.ctms_service.get_resources()
                    return [TextContent(
                        type="text",
                        text=json.dumps(resources, indent=2)
                    )]
                
                elif name == "get_resource_by_name":
                    resource = await self.ctms_service.get_resource_by_name(
                        arguments["resource_name"]
                    )
                    return [TextContent(
                        type="text",
                        text=json.dumps(resource or {}, indent=2)
                    )]
                
                elif name == "make_api_call":
                    result = await self.ctms_service.make_api_call(
                        url=arguments["url"],
                        method=arguments.get("method", "GET"),
                        data=arguments.get("data"),
                        params=arguments.get("params")
                    )
                    return [TextContent(
                        type="text",
                        text=json.dumps(result, indent=2)
                    )]
                
                elif name == "browse_system":
                    # Get system_id either directly or by looking up system name
                    system_id = arguments.get("system_id")
                    
                    if not system_id and arguments.get("system_name"):
                        # Look up system by name
                        systems = await self.ctms_service.get_systems()
                        for system in systems:
                            if system.name.lower() == arguments["system_name"].lower():
                                system_id = system.systemID
                                break
                        
                        if not system_id:
                            return [TextContent(
                                type="text",
                                text=json.dumps({
                                    "error": f"System not found: {arguments['system_name']}"
                                }, indent=2)
                            )]
                    
                    if not system_id:
                        return [TextContent(
                            type="text",
                            text=json.dumps({
                                "error": "Either system_id or system_name is required"
                            }, indent=2)
                        )]
                    
                    result = await self.ctms_service.browse_system(
                        system_id=system_id,
                        path=arguments.get("path")
                    )
                    return [TextContent(
                        type="text",
                        text=json.dumps(result, indent=2)
                    )]
                
                elif name == "browse_location":
                    result = await self.ctms_service.browse_location(arguments["url"])
                    return [TextContent(
                        type="text",
                        text=json.dumps(result, indent=2)
                    )]
                
                elif name == "check_auth_status":
                    is_authenticated = self.auth_service.is_authenticated()
                    return [TextContent(
                        type="text",
                        text=json.dumps({
                            "authenticated": is_authenticated,
                            "message": "Authenticated" if is_authenticated else "Not authenticated"
                        }, indent=2)
                    )]
                
                else:
                    return [TextContent(
                        type="text",
                        text=f"Unknown tool: {name}"
                    )]
            
            except AuthenticationError as e:
                return [TextContent(
                    type="text",
                    text=json.dumps({
                        "error": "AuthenticationError",
                        "message": str(e)
                    }, indent=2)
                )]
            
            except CTMSError as e:
                return [TextContent(
                    type="text",
                    text=json.dumps({
                        "error": "CTMSError",
                        "message": str(e)
                    }, indent=2)
                )]
            
            except Exception as e:
                return [TextContent(
                    type="text",
                    text=json.dumps({
                        "error": type(e).__name__,
                        "message": str(e)
                    }, indent=2)
                )]
    
    def get_server(self) -> Server:
        """Get the MCP server instance"""
        return self.server
