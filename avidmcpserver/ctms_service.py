"""
CTMS Service for interacting with MediaCentral CTMS Registry
"""
import httpx
from typing import Dict, List, Any, Optional
from models import ServiceRootsResponse, SystemInfo, ResourceLink
from auth_service import AuthService, AuthenticationError


class CTMSError(Exception):
    """Custom exception for CTMS errors"""
    pass


class CTMSService:
    """Service for interacting with CTMS Registry APIs"""
    
    def __init__(self, auth_service: AuthService, timeout: int = 30):
        self.auth_service = auth_service
        self.timeout = timeout
    
    async def get_service_roots(self) -> Dict[str, Any]:
        """
        Step 3: Get service roots from CTMS registry
        Calls: https://{{mcs_host}}/apis/avid.ctms.registry;version=0;realm=global/serviceroots
        
        Returns all available systems, resources, and links from the CTMS registry
        """
        if not self.auth_service.is_authenticated():
            raise AuthenticationError("Not authenticated. Please authenticate first.")
        
        if not self.auth_service.credentials:
            raise CTMSError("No credentials set")
        
        url = (
            f"https://{self.auth_service.credentials.mcs_host}"
            f"/apis/avid.ctms.registry;version=0;realm=global/serviceroots"
        )
        
        async with httpx.AsyncClient(timeout=self.timeout, verify=False) as client:
            try:
                response = await client.get(
                    url,
                    headers={
                        "Authorization": f"Bearer {self.auth_service.get_access_token()}",
                        "Accept": "application/hal+json"
                    }
                )
                response.raise_for_status()
                return response.json()
            
            except httpx.HTTPError as e:
                raise CTMSError(f"Failed to get service roots: {str(e)}")
    
    async def get_systems(self) -> List[SystemInfo]:
        """
        Get all available systems (PAM, MAM, etc.) from service roots
        """
        service_roots = await self.get_service_roots()
        systems_data = service_roots.get("systems", [])
        
        return [SystemInfo(**system) for system in systems_data]
    
    async def get_resources(self) -> Dict[str, List[Dict[str, Any]]]:
        """
        Get all available resources (link relations) from service roots
        Returns a dictionary mapping resource names to their link information
        """
        service_roots = await self.get_service_roots()
        return service_roots.get("resources", {})
    
    async def get_resource_by_name(self, resource_name: str) -> Optional[List[Dict[str, Any]]]:
        """
        Get a specific resource by name (e.g., 'loc:root-item')
        """
        resources = await self.get_resources()
        return resources.get(resource_name)
    
    async def get_systems_by_type(self, system_type: str) -> List[SystemInfo]:
        """
        Filter systems by type (e.g., 'interplay-pam', 'interplay-mam')
        """
        systems = await self.get_systems()
        return [s for s in systems if s.systemType == system_type]
    
    async def make_api_call(self, url: str, method: str = "GET", 
                           data: Optional[Dict] = None,
                           params: Optional[Dict] = None) -> Dict[str, Any]:
        """
        Generic method to make authenticated API calls to any CTMS endpoint
        
        Args:
            url: Full URL to call
            method: HTTP method (GET, POST, PUT, DELETE, etc.)
            data: Request body data
            params: Query parameters
        """
        if not self.auth_service.is_authenticated():
            raise AuthenticationError("Not authenticated. Please authenticate first.")
        
        async with httpx.AsyncClient(timeout=self.timeout, verify=False) as client:
            try:
                response = await client.request(
                    method=method,
                    url=url,
                    headers={
                        "Authorization": f"Bearer {self.auth_service.get_access_token()}",
                        "Accept": "application/hal+json",
                        "Content-Type": "application/json"
                    },
                    json=data,
                    params=params
                )
                response.raise_for_status()
                return response.json()
            
            except httpx.HTTPError as e:
                raise CTMSError(f"API call failed: {str(e)}")
    
    async def get_system_root_location(self, system_id: str) -> Optional[str]:
        """
        Get the root location href for a specific system
        
        Args:
            system_id: The systemID to find the root location for
            
        Returns:
            The href URL for the root location, or None if not found
        """
        service_roots = await self.get_service_roots()
        resources = service_roots.get("resources", {})
        root_items = resources.get("loc:root-item", [])
        
        for item in root_items:
            systems = item.get("systems", [])
            for system in systems:
                if system.get("systemID") == system_id:
                    return item.get("href")
        
        return None
    
    async def browse_location(self, url: str) -> Dict[str, Any]:
        """
        Browse a location (folder/directory) in a system
        
        Args:
            url: The full URL to browse
            
        Returns:
            The location details with embedded items
        """
        if not self.auth_service.is_authenticated():
            raise AuthenticationError("Not authenticated. Please authenticate first.")
        
        async with httpx.AsyncClient(timeout=self.timeout, verify=False) as client:
            try:
                response = await client.get(
                    url,
                    headers={
                        "Authorization": f"Bearer {self.auth_service.get_access_token()}",
                        "Accept": "application/hal+json"
                    }
                )
                response.raise_for_status()
                return response.json()
            
            except httpx.HTTPError as e:
                raise CTMSError(f"Browse location failed: {str(e)}")
    
    async def browse_system(self, system_id: str, path: Optional[str] = None) -> Dict[str, Any]:
        """
        Browse a system starting from root or a specific path
        
        Args:
            system_id: The systemID to browse
            path: Optional path to browse (if None, starts from root)
            
        Returns:
            Dictionary containing location info and items
        """
        # Get the root location URL for this system
        root_url = await self.get_system_root_location(system_id)
        
        if not root_url:
            raise CTMSError(f"System with ID {system_id} not found or has no root location")
        
        # If a specific path is provided, use it; otherwise use root
        browse_url = path if path else root_url
        
        # Fetch the location data
        location_data = await self.browse_location(browse_url)
        
        # Extract the relevant information
        base = location_data.get("base", {})
        common = location_data.get("common", {})
        embedded = location_data.get("_embedded", {})
        
        # Get items from the collection
        # For root locations: _embedded.loc:collection._embedded.loc:item
        # For non-root locations: _embedded.loc:item
        items = []
        loc_collection = embedded.get("loc:collection", {})
        
        if loc_collection:
            # Root location structure
            items_embedded = loc_collection.get("_embedded", {})
            items = items_embedded.get("loc:item", [])
        elif "loc:item" in embedded:
            # Non-root location structure (direct items)
            items = embedded.get("loc:item", [])
        
        # Process items to extract key information and links
        processed_items = []
        for item in items:
            item_base = item.get("base", {})
            item_common = item.get("common", {})
            item_links = item.get("_links", {})
            
            processed_item = {
                "id": item_base.get("id"),
                "name": item_common.get("name"),
                "type": item_base.get("type"),
                "path": item_common.get("path"),
                "created": item_common.get("created"),
                "modified": item_common.get("modified")
            }
            
            # Include the loc:collection link if present (for browsing deeper)
            if "loc:collection" in item_links:
                processed_item["browse_url"] = item_links["loc:collection"].get("href")
            
            processed_items.append(processed_item)
        
        return {
            "location": {
                "systemID": base.get("systemID"),
                "systemType": base.get("systemType"),
                "id": base.get("id"),
                "type": base.get("type"),
                "name": common.get("name"),
                "path": common.get("path"),
                "created": common.get("created"),
                "modified": common.get("modified")
            },
            "items": processed_items,
            "totalItems": len(processed_items)
        }
    
    async def get_system_tree(self, system_id: str, max_depth: int = 3) -> Dict[str, Any]:
        """
        Get a complete tree structure of a system (limited by depth)
        
        Args:
            system_id: The systemID to browse
            max_depth: Maximum depth to traverse (default 3 to prevent infinite loops)
            
        Returns:
            Tree structure with all folders and items
        """
        async def traverse(url: str, depth: int) -> Dict[str, Any]:
            if depth >= max_depth:
                return {"truncated": True, "reason": "max_depth_reached"}
            
            try:
                location_data = await self.browse_location(url)
                base = location_data.get("base", {})
                common = location_data.get("common", {})
                embedded = location_data.get("_embedded", {})
                loc_collection = embedded.get("loc:collection", {})
                
                node = {
                    "id": base.get("id"),
                    "name": common.get("name"),
                    "type": base.get("type"),
                    "path": common.get("path"),
                    "children": []
                }
                
                # Get items
                if loc_collection:
                    items_embedded = loc_collection.get("_embedded", {})
                    items = items_embedded.get("loc:item", [])
                    
                    for item in items:
                        item_base = item.get("base", {})
                        item_common = item.get("common", {})
                        item_links = item.get("_links", {})
                        
                        child = {
                            "id": item_base.get("id"),
                            "name": item_common.get("name"),
                            "type": item_base.get("type"),
                            "path": item_common.get("path"),
                            "hasChildren": "loc:collection" in item_links
                        }
                        
                        # Recursively traverse if it has children and we haven't hit max depth
                        if child["hasChildren"] and depth < max_depth - 1:
                            collection_url = item_links["loc:collection"]["href"]
                            child["children"] = (await traverse(collection_url, depth + 1)).get("children", [])
                        else:
                            child["children"] = []
                        
                        node["children"].append(child)
                
                return node
            
            except Exception as e:
                return {"error": str(e)}
        
        root_url = await self.get_system_root_location(system_id)
        if not root_url:
            raise CTMSError(f"System with ID {system_id} not found")
        
        return await traverse(root_url, 0)
