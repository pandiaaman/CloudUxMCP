"""
Complete MCP Server Test - Authentication + Service Roots
"""
import asyncio
import json
from auth_service import AuthService, AuthenticationError
from ctms_service import CTMSService, CTMSError
from models import UserCredentials


async def full_test():
    """Complete test of authentication and service roots"""
    print("=" * 70)
    print("MediaCentral MCP Server - Complete Test")
    print("=" * 70)
    print()
    
    # Your credentials from .env
    credentials = UserCredentials(
        mcs_host="mun-esx6-ux.global.avidww.com",
        username="svcadmin@domain.com",
        password="Nxn12345!",
        bearer_token="Basic Y29tLmF2aWQubWVkaWFjZW50cmFsY2xvdWQtYTk1YjNmOTM4NDk3NWE1MzVjZTAwNTMzMTUzMWY2ZmI6Yzg2M2JhNmM0ZTAzZDM1NWEzZDI5NjY0MWQ2NTY2ZWYzZTU0Y2ZiZTU1MzQ5NjliNWY3MmY1YmQ5NTZhNzE5MQ=="
    )
    
    print(f"Host: {credentials.mcs_host}")
    print(f"Username: {credentials.username}")
    print()
    
    # Initialize services
    auth_service = AuthService()
    auth_service.set_credentials(credentials)
    
    try:
        # Step 1: Authenticate
        print("Step 1: Authenticating...")
        tokens = await auth_service.authenticate()
        print(f"✓ Authentication successful!")
        print(f"  Token expires in: {tokens.expires_in // 60} minutes")
        print()
        
        # Step 2: Get service roots
        print("Step 2: Getting service roots...")
        ctms_service = CTMSService(auth_service)
        service_roots = await ctms_service.get_service_roots()
        
        systems = service_roots.get("systems", [])
        resources = service_roots.get("resources", {})
        
        print(f"✓ Service roots retrieved!")
        print(f"  Systems found: {len(systems)}")
        print(f"  Resources found: {len(resources)}")
        print()
        
        # Step 3: Display systems
        print("=" * 70)
        print("Available Systems:")
        print("=" * 70)
        
        pam_count = 0
        mam_count = 0
        other_count = 0
        
        for system in systems:
            system_type = system.get("systemType", "unknown")
            system_name = system.get("name", "Unknown")
            system_id = system.get("systemID", "N/A")
            version = system.get("version", "N/A")
            
            if "pam" in system_type.lower():
                pam_count += 1
                icon = "📁"
            elif "mam" in system_type.lower():
                mam_count += 1
                icon = "🎬"
            else:
                other_count += 1
                icon = "📦"
            
            print(f"{icon} {system_name}")
            print(f"   Type: {system_type}")
            print(f"   Version: {version}")
            print(f"   ID: {system_id}")
            print()
        
        print(f"Summary: {pam_count} PAM, {mam_count} MAM, {other_count} Other")
        print()
        
        # Step 4: Display some key resources
        print("=" * 70)
        print("Key Available Operations (Resources):")
        print("=" * 70)
        
        key_resources = [
            "loc:root-item",
            "loc:simple-search",
            "aa:attributes-by-id",
            "aa:update-attributes-by-id",
            "loc:add-items",
            "loc:move-items"
        ]
        
        for resource_name in key_resources:
            if resource_name in resources:
                count = len(resources[resource_name])
                print(f"✓ {resource_name:30} ({count} endpoints)")
            else:
                print(f"  {resource_name:30} (not available)")
        
        print()
        print(f"Total resources available: {len(resources)}")
        print()
        
        # Step 5: Test getting PAM systems
        print("=" * 70)
        print("PAM Systems Detail:")
        print("=" * 70)
        
        pam_systems = await ctms_service.get_systems_by_type("interplay-pam")
        
        if pam_systems:
            for idx, system in enumerate(pam_systems, 1):
                print(f"{idx}. {system.name}")
                print(f"   System ID: {system.systemID}")
                print(f"   Origin: {system.origin}")
                print(f"   Remote Available: {system.remoteAvailability}")
                
                # Show some properties
                props = system.properties
                if "preferredThumbnailWidth" in props:
                    print(f"   Thumbnail: {props['preferredThumbnailWidth']}x{props.get('preferredThumbnailHeight', 'N/A')}")
                if "maximumCollectionPageElements" in props:
                    print(f"   Max Page Size: {props['maximumCollectionPageElements']}")
                print()
        else:
            print("No PAM systems found")
            print()
        
        # Final summary
        print("=" * 70)
        print("✓✓✓ ALL TESTS PASSED ✓✓✓")
        print("=" * 70)
        print()
        print("Your MCP server is ready to use!")
        print()
        print("Next steps:")
        print("1. Run: python main.py")
        print("2. Open: http://localhost:8000/docs")
        print("3. Test the REST API endpoints")
        print("4. Or use the MCP tools with an AI assistant")
        print()
        
        return True
        
    except AuthenticationError as e:
        print(f"\n✗ Authentication Error: {str(e)}")
        return False
        
    except CTMSError as e:
        print(f"\n✗ CTMS Error: {str(e)}")
        return False
        
    except Exception as e:
        print(f"\n✗ Unexpected Error: {str(e)}")
        print(f"   Error type: {type(e).__name__}")
        return False


if __name__ == "__main__":
    print()
    result = asyncio.run(full_test())
    
    if not result:
        import sys
        sys.exit(1)
