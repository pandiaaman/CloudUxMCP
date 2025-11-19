"""
Simple test script to verify the server is working
"""
import asyncio
from auth_service import AuthService
from ctms_service import CTMSService
from models import UserCredentials


async def test_authentication():
    """Test basic authentication flow"""
    print("=== Testing MediaCentral Authentication ===\n")
    
    # Initialize services
    auth_service = AuthService()
    
    # Set credentials (replace with actual values)
    credentials = UserCredentials(
        mcs_host="mun-esx6-ux.global.avidww.com",
        username="your_username",
        password="your_password",
        bearer_token="your_bearer_token"
    )
    
    print(f"Host: {credentials.mcs_host}")
    print(f"Username: {credentials.username}")
    print()
    
    # Set credentials
    auth_service.set_credentials(credentials)
    
    try:
        # Step 1: Get identity provider
        print("Step 1: Getting identity provider...")
        identity_provider = await auth_service.get_identity_provider()
        print(f"✓ Identity provider found: {identity_provider.kind}")
        print(f"  ROPC URL: {identity_provider.ropc_url}")
        print()
        
        # Step 2: Authenticate
        print("Step 2: Authenticating...")
        tokens = await auth_service.authenticate()
        print(f"✓ Authentication successful!")
        print(f"  Token type: {tokens.token_type}")
        print(f"  Expires in: {tokens.expires_in} seconds")
        print(f"  Access token: {tokens.access_token[:50]}...")
        print()
        
        # Step 3: Test CTMS service
        print("Step 3: Getting service roots...")
        ctms_service = CTMSService(auth_service)
        service_roots = await ctms_service.get_service_roots()
        
        systems = service_roots.get("systems", [])
        resources = service_roots.get("resources", {})
        
        print(f"✓ Service roots retrieved!")
        print(f"  Systems found: {len(systems)}")
        print(f"  Resources found: {len(resources)}")
        print()
        
        # Display systems
        if systems:
            print("Available Systems:")
            for system in systems[:3]:  # Show first 3
                print(f"  - {system.get('name')} ({system.get('systemType')})")
                print(f"    ID: {system.get('systemID')}")
                print(f"    Version: {system.get('version')}")
            if len(systems) > 3:
                print(f"  ... and {len(systems) - 3} more")
        print()
        
        # Display some resources
        if resources:
            print("Available Resources (first 5):")
            for i, resource_name in enumerate(list(resources.keys())[:5]):
                print(f"  - {resource_name}")
            if len(resources) > 5:
                print(f"  ... and {len(resources) - 5} more")
        
        print("\n=== All tests passed! ===")
        
    except Exception as e:
        print(f"\n✗ Error: {str(e)}")
        print(f"  Type: {type(e).__name__}")


if __name__ == "__main__":
    print("MediaCentral MCP Server - Test Script")
    print("=" * 50)
    print()
    print("NOTE: Update the credentials in this file before running!")
    print()
    
    asyncio.run(test_authentication())
