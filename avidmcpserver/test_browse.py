"""
Quick test to verify browse functionality returns correct structure
"""
import asyncio
import json
from ctms_service import CTMSService
from auth_service import AuthService

async def test_browse():
    # Initialize services
    auth_service = AuthService()
    ctms_service = CTMSService(auth_service)
    
    # Check if already authenticated
    if not auth_service.is_authenticated():
        print("Not authenticated. Please authenticate first.")
        return
    
    print("Testing browse functionality...\n")
    
    # Test 1: Get systems and find KW-VM-27
    print("1. Getting systems...")
    systems = await ctms_service.get_systems()
    kw_vm_27 = None
    for system in systems:
        if system.name == "KW-VM-27":
            kw_vm_27 = system
            print(f"   Found: {system.name} (ID: {system.systemID})")
            break
    
    if not kw_vm_27:
        print("   KW-VM-27 not found!")
        return
    
    # Test 2: Browse the system root
    print(f"\n2. Browsing root of {kw_vm_27.name}...")
    root_result = await ctms_service.browse_system(kw_vm_27.systemID)
    print(f"   Location: {root_result['location']['name']}")
    print(f"   Total items: {root_result['totalItems']}")
    
    # Find Projects folder
    projects_item = None
    for item in root_result['items']:
        print(f"   - {item['name']} (type: {item['type']})")
        if 'browse_url' in item:
            print(f"     └─ Can browse deeper: YES")
        if item['name'] == 'Projects':
            projects_item = item
    
    # Test 3: Browse into Projects if found
    if projects_item and 'browse_url' in projects_item:
        print(f"\n3. Browsing into Projects folder...")
        print(f"   URL: {projects_item['browse_url']}")
        projects_result = await ctms_service.browse_location(projects_item['browse_url'])
        
        # Check structure
        print(f"   Raw structure keys: {list(projects_result.keys())}")
        if '_embedded' in projects_result:
            embedded = projects_result['_embedded']
            print(f"   _embedded keys: {list(embedded.keys())}")
            
            if 'loc:item' in embedded:
                items = embedded['loc:item']
                print(f"   Found {len(items)} items in Projects:")
                for item in items[:5]:  # Show first 5
                    item_base = item.get('base', {})
                    item_common = item.get('common', {})
                    item_links = item.get('_links', {})
                    print(f"   - {item_common.get('name')} (type: {item_base.get('type')})")
                    if 'loc:collection' in item_links:
                        print(f"     └─ Has loc:collection link")
    else:
        print("\n3. Projects folder not found or cannot be browsed")

if __name__ == "__main__":
    asyncio.run(test_browse())
