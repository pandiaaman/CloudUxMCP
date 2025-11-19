"""
MCP Client with OpenAI Integration
Translates natural language queries into MCP tool calls
"""
import json
from typing import Dict, Any, List
from openai import AsyncOpenAI
from config import get_settings
from mcp_server import MediaCentralMCPServer


class MCPClient:
    """MCP Client that uses OpenAI to translate natural language to tool calls"""
    
    def __init__(self, mcp_server: MediaCentralMCPServer):
        self.mcp_server = mcp_server
        settings = get_settings()
        
        # Validate API key
        if not settings.openai_api_key or settings.openai_api_key == "sk-proj-your-actual-key-here":
            raise ValueError(
                "OpenAI API key not configured. Please set OPENAI_API_KEY in .env file. "
                "Get your key from https://platform.openai.com/api-keys"
            )
        
        self.client = AsyncOpenAI(api_key=settings.openai_api_key)
        self.conversation_history: List[Dict[str, str]] = []
        
    async def get_available_tools(self) -> List[Dict[str, Any]]:
        """Get list of available MCP tools formatted for OpenAI"""
        tools = [
            {
                "type": "function",
                "function": {
                    "name": "authenticate",
                    "description": "Authenticate with MediaCentral using credentials. Required before using any other tools.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "mcs_host": {"type": "string", "description": "MediaCentral host"},
                            "username": {"type": "string", "description": "MediaCentral username"},
                            "password": {"type": "string", "description": "MediaCentral password"},
                            "bearer_token": {"type": "string", "description": "Basic bearer token"}
                        },
                        "required": ["mcs_host", "username", "password", "bearer_token"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "get_service_roots",
                    "description": "Get service roots from CTMS registry. Returns all available systems, resources, and link relations.",
                    "parameters": {"type": "object", "properties": {}}
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "get_systems",
                    "description": "Get all available systems (PAM, MAM, etc.) from CTMS registry.",
                    "parameters": {"type": "object", "properties": {}}
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "get_pam_systems",
                    "description": "Get all PAM (Production Asset Management) systems. Filters systems with systemType 'interplay-pam'.",
                    "parameters": {"type": "object", "properties": {}}
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "get_mam_systems",
                    "description": "Get all MAM (Media Asset Management) systems. Filters systems with systemType 'interplay-mam'.",
                    "parameters": {"type": "object", "properties": {}}
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "get_resources",
                    "description": "Get all available resources (link relations) from CTMS registry.",
                    "parameters": {"type": "object", "properties": {}}
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "get_resource_by_name",
                    "description": "Get a specific resource by name (e.g., 'loc:root-item').",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "resource_name": {"type": "string", "description": "Resource name"}
                        },
                        "required": ["resource_name"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "check_auth_status",
                    "description": "Check if currently authenticated with MediaCentral",
                    "parameters": {"type": "object", "properties": {}}
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "browse_system",
                    "description": "Browse a system's folder structure. Returns location details and all items (folders, projects, assets) in that location.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "system_name": {"type": "string", "description": "Name of the system to browse"},
                            "system_id": {"type": "string", "description": "System ID (alternative to name)"},
                            "path": {"type": "string", "description": "Optional specific path URL to browse"}
                        }
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "browse_location",
                    "description": "Browse a specific location URL to see items inside a folder/project",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "url": {"type": "string", "description": "The loc:collection URL to browse"}
                        },
                        "required": ["url"]
                    }
                }
            }
        ]
        return tools
    
    async def process_query(self, user_query: str) -> Dict[str, Any]:
        """
        Process a natural language query and execute appropriate MCP tools
        
        Args:
            user_query: Natural language query from user
            
        Returns:
            Dictionary with response, tool calls, and results
        """
        # Add user message to conversation history
        self.conversation_history.append({
            "role": "user",
            "content": user_query
        })
        
        # Get available tools
        tools = await self.get_available_tools()
        
        # System message to guide the AI
        system_message = {
            "role": "system",
            "content": """You are an AI assistant for Avid MediaCentral CTMS. You help users interact with PAM and MAM systems through natural language.

Available systems:
- PAM (Production Asset Management): Interplay PAM systems for production workflows
- MAM (Media Asset Management): Interplay MAM systems for media asset workflows

When users ask about:
- "systems", "connected systems", "all systems" -> use get_systems
- "PAM", "production systems", "PAM systems" -> use get_pam_systems  
- "MAM", "media systems", "MAM systems" -> use get_mam_systems
- "resources", "available resources", "API resources" -> use get_resources
- "service roots", "services" -> use get_service_roots
- "authentication status", "am I logged in" -> use check_auth_status
- "browse [system name]", "show me [system]", "explore [system]" -> use browse_system with system_name
- "show items in [folder]", "go into [folder]", "explore [folder]" -> use browse_location with the browse_url from previous results

For browsing:
1. When user wants to browse a system, call browse_system with the system name
2. The response includes items with their types (folder, project, workspace, asset, etc.)
3. Items that have a "browse_url" field can be browsed deeper (folders, projects, workspaces, catalogs, etc.)
4. When user asks to go into a specific folder/item, extract its name from the conversation context, find the matching item's browse_url, and call browse_location with that URL
5. IMPORTANT: When user says "Projects folder" or mentions a folder name, look in the previous browse results for an item with that name and use its browse_url
6. Remember the context from previous messages to find the correct browse_url

Present browsing results in a clear, structured format showing the folder hierarchy and which items can be browsed further."""
        }
        
        # Create messages for OpenAI
        # Keep more history for better context retention when browsing
        messages = [system_message] + self.conversation_history[-10:]  # Keep last 10 exchanges
        
        try:
            # First API call - let OpenAI decide which tools to call
            response = await self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=messages,
                tools=tools,
                tool_choice="auto"
            )
            
            response_message = response.choices[0].message
            tool_calls = response_message.tool_calls
            
            # If no tool calls, return the message
            if not tool_calls:
                assistant_message = response_message.content or "I'm not sure how to help with that."
                self.conversation_history.append({
                    "role": "assistant",
                    "content": assistant_message
                })
                return {
                    "response": assistant_message,
                    "tool_calls": [],
                    "results": []
                }
            
            # Execute the tool calls
            tool_results = []
            messages.append(response_message)
            
            for tool_call in tool_calls:
                function_name = tool_call.function.name
                function_args = json.loads(tool_call.function.arguments)
                
                # Execute the MCP tool
                result = await self._execute_mcp_tool(function_name, function_args)
                
                tool_results.append({
                    "tool": function_name,
                    "arguments": function_args,
                    "result": result
                })
                
                # Add tool result to messages
                messages.append({
                    "tool_call_id": tool_call.id,
                    "role": "tool",
                    "name": function_name,
                    "content": json.dumps(result)
                })
            
            # Second API call - get final response with tool results
            final_response = await self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=messages
            )
            
            final_message = final_response.choices[0].message.content
            
            # Add to conversation history
            self.conversation_history.append({
                "role": "assistant",
                "content": final_message
            })
            
            return {
                "response": final_message,
                "tool_calls": [{"tool": tc["tool"], "arguments": tc["arguments"]} for tc in tool_results],
                "results": tool_results
            }
            
        except Exception as e:
            # Provide helpful error messages
            error_str = str(e)
            if "401" in error_str or "invalid_api_key" in error_str:
                error_message = (
                    "❌ OpenAI API Key Error: The API key is invalid or expired.\n\n"
                    "To fix this:\n"
                    "1. Go to https://platform.openai.com/api-keys\n"
                    "2. Create a new API key\n"
                    "3. Update OPENAI_API_KEY in the .env file\n"
                    "4. Restart the backend server\n\n"
                    f"Technical details: {error_str}"
                )
            elif "insufficient_quota" in error_str:
                error_message = (
                    "❌ OpenAI Quota Exceeded: Your OpenAI account has run out of credits.\n\n"
                    "To fix this:\n"
                    "1. Go to https://platform.openai.com/account/billing\n"
                    "2. Add credits to your account\n\n"
                    f"Technical details: {error_str}"
                )
            else:
                error_message = f"Error processing query: {error_str}"
            
            return {
                "response": error_message,
                "tool_calls": [],
                "results": [],
                "error": str(e)
            }
    
    async def _execute_mcp_tool(self, tool_name: str, arguments: Dict[str, Any]) -> Any:
        """Execute an MCP tool and return the result"""
        try:
            if tool_name == "get_systems":
                systems = await self.mcp_server.ctms_service.get_systems()
                return {"systems": [s.model_dump() for s in systems], "count": len(systems)}
                
            elif tool_name == "get_pam_systems":
                systems = await self.mcp_server.ctms_service.get_systems_by_type("interplay-pam")
                return {"systems": [s.model_dump() for s in systems], "count": len(systems), "type": "PAM"}
                
            elif tool_name == "get_mam_systems":
                systems = await self.mcp_server.ctms_service.get_systems_by_type("interplay-mam")
                return {"systems": [s.model_dump() for s in systems], "count": len(systems), "type": "MAM"}
                
            elif tool_name == "get_service_roots":
                return await self.mcp_server.ctms_service.get_service_roots()
                
            elif tool_name == "get_resources":
                return await self.mcp_server.ctms_service.get_resources()
                
            elif tool_name == "get_resource_by_name":
                return await self.mcp_server.ctms_service.get_resource_by_name(arguments["resource_name"])
                
            elif tool_name == "check_auth_status":
                is_auth = self.mcp_server.auth_service.is_authenticated()
                return {"authenticated": is_auth}
                
            elif tool_name == "browse_system":
                # Get system_id either directly or by looking up system name
                system_id = arguments.get("system_id")
                
                if not system_id and arguments.get("system_name"):
                    # Look up system by name
                    systems = await self.mcp_server.ctms_service.get_systems()
                    for system in systems:
                        if system.name.lower() == arguments["system_name"].lower():
                            system_id = system.systemID
                            break
                    
                    if not system_id:
                        return {"error": f"System not found: {arguments['system_name']}"}
                
                if not system_id:
                    return {"error": "Either system_id or system_name is required"}
                
                return await self.mcp_server.ctms_service.browse_system(
                    system_id=system_id,
                    path=arguments.get("path")
                )
                
            elif tool_name == "browse_location":
                return await self.mcp_server.ctms_service.browse_location(arguments["url"])
                
            else:
                return {"error": f"Unknown tool: {tool_name}"}
                
        except Exception as e:
            return {"error": str(e)}
    
    def clear_history(self):
        """Clear conversation history"""
        self.conversation_history = []
