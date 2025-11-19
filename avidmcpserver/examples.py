"""
Example: Using MediaCentral MCP Server with Python Client
This demonstrates how to interact with the MCP server programmatically
"""
import requests
import json
from typing import Dict, Any


class MediaCentralClient:
    """Simple client for MediaCentral MCP Server"""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.session = requests.Session()
        self.authenticated = False
    
    def authenticate(self, mcs_host: str, username: str, password: str, bearer_token: str) -> Dict[str, Any]:
        """Authenticate with MediaCentral"""
        response = self.session.post(
            f"{self.base_url}/api/authenticate",
            json={
                "mcs_host": mcs_host,
                "username": username,
                "password": password,
                "bearer_token": bearer_token
            }
        )
        response.raise_for_status()
        self.authenticated = True
        return response.json()
    
    def get_service_roots(self) -> Dict[str, Any]:
        """Get service roots"""
        response = self.session.get(f"{self.base_url}/api/service-roots")
        response.raise_for_status()
        return response.json()
    
    def get_systems(self, system_type: str = None) -> Dict[str, Any]:
        """Get all systems or filter by type"""
        params = {"system_type": system_type} if system_type else {}
        response = self.session.get(f"{self.base_url}/api/systems", params=params)
        response.raise_for_status()
        return response.json()
    
    def get_resources(self, resource_name: str = None) -> Dict[str, Any]:
        """Get all resources or a specific one"""
        params = {"resource_name": resource_name} if resource_name else {}
        response = self.session.get(f"{self.base_url}/api/resources", params=params)
        response.raise_for_status()
        return response.json()
    
    def make_api_call(self, url: str, method: str = "GET", 
                     data: Dict = None, params: Dict = None) -> Dict[str, Any]:
        """Make a custom API call"""
        response = self.session.post(
            f"{self.base_url}/api/call",
            json={
                "url": url,
                "method": method,
                "data": data,
                "params": params
            }
        )
        response.raise_for_status()
        return response.json()


def example_workflow():
    """Example workflow showing common operations"""
    
    print("=" * 60)
    print("MediaCentral MCP Server - Example Workflow")
    print("=" * 60)
    print()
    
    # Initialize client
    client = MediaCentralClient()
    
    # Step 1: Authenticate
    print("Step 1: Authenticating...")
    try:
        auth_result = client.authenticate(
            mcs_host="your-host.avidww.com",
            username="your_username",
            password="your_password",
            bearer_token="your_bearer_token"
        )
        print(f"✓ Authenticated successfully")
        print(f"  Token expires in: {auth_result['expires_in']} seconds")
        print()
    except Exception as e:
        print(f"✗ Authentication failed: {e}")
        return
    
    # Step 2: Get service roots
    print("Step 2: Getting service roots...")
    try:
        service_roots = client.get_service_roots()
        systems = service_roots.get("systems", [])
        resources = service_roots.get("resources", {})
        
        print(f"✓ Service roots retrieved")
        print(f"  Systems found: {len(systems)}")
        print(f"  Resources found: {len(resources)}")
        print()
    except Exception as e:
        print(f"✗ Failed to get service roots: {e}")
        return
    
    # Step 3: List PAM systems
    print("Step 3: Listing PAM systems...")
    try:
        pam_systems = client.get_systems(system_type="interplay-pam")
        systems_list = pam_systems.get("systems", [])
        
        print(f"✓ Found {len(systems_list)} PAM system(s)")
        for system in systems_list:
            print(f"  - {system['name']}")
            print(f"    ID: {system['systemID']}")
            print(f"    Version: {system['version']}")
        print()
    except Exception as e:
        print(f"✗ Failed to get PAM systems: {e}")
        return
    
    # Step 4: List MAM systems
    print("Step 4: Listing MAM systems...")
    try:
        mam_systems = client.get_systems(system_type="interplay-mam")
        systems_list = mam_systems.get("systems", [])
        
        print(f"✓ Found {len(systems_list)} MAM system(s)")
        for system in systems_list:
            print(f"  - {system['name']}")
            print(f"    ID: {system['systemID']}")
            print(f"    Version: {system['version']}")
        print()
    except Exception as e:
        print(f"✗ Failed to get MAM systems: {e}")
        return
    
    # Step 5: Get specific resource
    print("Step 5: Getting 'loc:root-item' resource...")
    try:
        resource = client.get_resources(resource_name="loc:root-item")
        resource_data = resource.get("resource", [])
        
        print(f"✓ Found {len(resource_data)} location(s)")
        if resource_data:
            print("  First location:")
            first = resource_data[0]
            print(f"    URL: {first['href']}")
            print(f"    System: {first['systems'][0]['systemType']}")
        print()
    except Exception as e:
        print(f"✗ Failed to get resource: {e}")
        return
    
    # Step 6: Example of making a custom API call
    print("Step 6: Example - Making custom API call")
    print("  (This would call a specific resource URL)")
    print("  Example:")
    print("    url = resource_data[0]['href']")
    print("    result = client.make_api_call(url, method='GET')")
    print()
    
    print("=" * 60)
    print("Workflow complete!")
    print("=" * 60)


def example_ai_queries():
    """Examples of natural language queries that could be handled"""
    
    print("\n" + "=" * 60)
    print("Example AI Assistant Queries")
    print("=" * 60)
    print()
    
    examples = [
        {
            "query": "Show me all the systems",
            "action": "Call get_systems tool",
            "result": "List all PAM and MAM systems with details"
        },
        {
            "query": "What PAM systems are available?",
            "action": "Call get_systems_by_type with 'interplay-pam'",
            "result": "List only PAM systems"
        },
        {
            "query": "Get the root location for browsing",
            "action": "Call get_resource_by_name with 'loc:root-item'",
            "result": "Return root location URLs for each system"
        },
        {
            "query": "Browse the first PAM system",
            "action": "1. Get PAM systems\n       2. Get loc:root-item resource\n       3. Call that URL",
            "result": "Return folder contents from PAM system"
        },
        {
            "query": "What operations can I perform?",
            "action": "Call get_resources",
            "result": "List all available link relations (operations)"
        }
    ]
    
    for i, example in enumerate(examples, 1):
        print(f"{i}. User Query: \"{example['query']}\"")
        print(f"   Action: {example['action']}")
        print(f"   Result: {example['result']}")
        print()


if __name__ == "__main__":
    print("\nIMPORTANT: Update the credentials in this file before running!")
    print("Press Enter to continue or Ctrl+C to exit...")
    input()
    
    # Run example workflow
    example_workflow()
    
    # Show AI query examples
    example_ai_queries()
    
    print("\nFor more examples, see the README.md file")
