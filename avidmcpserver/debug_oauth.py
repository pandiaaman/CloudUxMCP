"""
Debug OAuth authentication
"""
import asyncio
import httpx
import base64
import json


async def test_oauth_login():
    """Test OAuth login with detailed debugging"""
    print("=" * 60)
    print("MediaCentral OAuth Login Debug")
    print("=" * 60)
    print()
    
    host = "mun-esx6-ux.global.avidww.com"
    username = "svcadmin@domain.com"
    password = "Nxn12345!"
    url = "https://mun-esx6-ux.global.avidww.com/auth/sso/login/oauth2/openid"
    
    # Create Basic auth header
    auth_string = f"{username}:{password}"
    auth_bytes = auth_string.encode('ascii')
    base64_bytes = base64.b64encode(auth_bytes)
    base64_auth = base64_bytes.decode('ascii')
    
    print(f"URL: {url}")
    print(f"Username: {username}")
    print(f"Password: {'*' * len(password)}")
    print(f"Basic Auth: {base64_auth[:20]}...")
    print()
    
    # Try different OAuth grant types
    grant_types = [
        {
            "name": "Password Grant (with grant_type)",
            "data": {
                "grant_type": "password",
                "username": username,
                "password": password
            }
        },
        {
            "name": "Password Grant (form data)",
            "data": {
                "username": username,
                "password": password
            }
        }
    ]
    
    async with httpx.AsyncClient(timeout=30, verify=False) as client:
        for attempt in grant_types:
            print(f"Attempt: {attempt['name']}")
            print(f"Data: {json.dumps(attempt['data'], indent=2)}")
            print()
            
            try:
                # Try POST with form data
                response = await client.post(
                    url,
                    headers={
                        "Authorization": f"Basic {base64_auth}",
                        "Content-Type": "application/x-www-form-urlencoded"
                    },
                    data=attempt['data']
                )
                
                print(f"Status Code: {response.status_code}")
                print(f"Response Headers: {dict(response.headers)}")
                print()
                
                if response.status_code == 200:
                    data = response.json()
                    print("✓ SUCCESS!")
                    print(json.dumps(data, indent=2))
                    return
                else:
                    print(f"Response Body:")
                    try:
                        print(json.dumps(response.json(), indent=2))
                    except:
                        print(response.text)
                    
                print()
                print("-" * 60)
                print()
                    
            except Exception as e:
                print(f"✗ Error: {str(e)}")
                print()
                print("-" * 60)
                print()
    
    # Also try without Basic auth (just in case)
    print("Attempt: Direct username/password (no Basic auth)")
    async with httpx.AsyncClient(timeout=30, verify=False) as client:
        try:
            response = await client.post(
                url,
                headers={"Content-Type": "application/x-www-form-urlencoded"},
                data={
                    "grant_type": "password",
                    "username": username,
                    "password": password
                }
            )
            
            print(f"Status Code: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                print("✓ SUCCESS!")
                print(json.dumps(data, indent=2))
            else:
                print(f"Response: {response.text}")
                
        except Exception as e:
            print(f"✗ Error: {str(e)}")


if __name__ == "__main__":
    asyncio.run(test_oauth_login())
