"""
Debug authentication test - shows full API responses
"""
import asyncio
import httpx
import json


async def test_identity_providers():
    """Test the identity provider endpoint"""
    print("=" * 60)
    print("MediaCentral Identity Provider Debug")
    print("=" * 60)
    print()
    
    host = "mun-esx6-ux.global.avidww.com"
    url = f"https://{host}/auth/identity-providers"
    
    print(f"Calling: {url}")
    print()
    
    async with httpx.AsyncClient(timeout=30, verify=False) as client:
        try:
            response = await client.get(url)
            print(f"Status Code: {response.status_code}")
            print()
            
            if response.status_code == 200:
                data = response.json()
                print("Full Response:")
                print(json.dumps(data, indent=2))
                print()
                
                # Analyze structure
                print("=" * 60)
                print("Response Structure Analysis:")
                print("=" * 60)
                
                if "_embedded" in data:
                    print(f"✓ Has '_embedded' key")
                    embedded = data["_embedded"]
                    
                    for key in embedded.keys():
                        print(f"  - Embedded key: '{key}'")
                        items = embedded[key]
                        if isinstance(items, list):
                            print(f"    Type: list with {len(items)} items")
                            if items:
                                print(f"    First item keys: {list(items[0].keys())}")
                                if "_links" in items[0]:
                                    print(f"    First item _links keys: {list(items[0]['_links'].keys())}")
                
                if "_links" in data:
                    print(f"✓ Has root '_links' key: {list(data['_links'].keys())}")
                
            else:
                print(f"Error Response:")
                print(response.text)
                
        except Exception as e:
            print(f"✗ Error: {str(e)}")
            print(f"  Type: {type(e).__name__}")


if __name__ == "__main__":
    asyncio.run(test_identity_providers())
