"""
Debug OAuth with client credentials
"""
import asyncio
import httpx
import base64
import json


async def test_oauth_with_client():
    """Test OAuth login with client credentials"""
    print("=" * 60)
    print("MediaCentral OAuth with Client ID")
    print("=" * 60)
    print()
    
    url = "https://mun-esx6-ux.global.avidww.com/auth/sso/login/oauth2/openid"
    username = "svcadmin@domain.com"
    password = "Nxn12345!"
    client_id = "media-central-cloudux"
    
    print(f"URL: {url}")
    print(f"Username: {username}")
    print(f"Client ID: {client_id}")
    print()
    
    # Try with client_id in the request
    async with httpx.AsyncClient(timeout=30, verify=False) as client:
        # Attempt 1: client_id and client_secret in body
        print("Attempt 1: client_id in body with password grant")
        try:
            response = await client.post(
                url,
                headers={"Content-Type": "application/x-www-form-urlencoded"},
                data={
                    "grant_type": "password",
                    "username": username,
                    "password": password,
                    "client_id": client_id
                }
            )
            
            print(f"Status Code: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                print("✓ SUCCESS!")
                print(json.dumps(data, indent=2))
                return True
            else:
                print(f"Response:")
                try:
                    print(json.dumps(response.json(), indent=2))
                except:
                    print(response.text)
                    
        except Exception as e:
            print(f"✗ Error: {str(e)}")
        
        print()
        print("-" * 60)
        print()
        
        # Attempt 2: Use client_id as Basic auth
        print("Attempt 2: client_id as Basic Auth username (no password)")
        try:
            auth_string = f"{client_id}:"
            auth_bytes = auth_string.encode('ascii')
            base64_auth = base64.b64encode(auth_bytes).decode('ascii')
            
            response = await client.post(
                url,
                headers={
                    "Authorization": f"Basic {base64_auth}",
                    "Content-Type": "application/x-www-form-urlencoded"
                },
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
                return True
            else:
                print(f"Response:")
                try:
                    print(json.dumps(response.json(), indent=2))
                except:
                    print(response.text)
                    
        except Exception as e:
            print(f"✗ Error: {str(e)}")
        
        print()
        print("-" * 60)
        print()
        
        # Attempt 3: scope parameter
        print("Attempt 3: with scope parameter")
        try:
            response = await client.post(
                url,
                headers={"Content-Type": "application/x-www-form-urlencoded"},
                data={
                    "grant_type": "password",
                    "username": username,
                    "password": password,
                    "client_id": client_id,
                    "scope": "*/*"
                }
            )
            
            print(f"Status Code: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                print("✓ SUCCESS!")
                print(json.dumps(data, indent=2))
                return True
            else:
                print(f"Response:")
                try:
                    print(json.dumps(response.json(), indent=2))
                except:
                    print(response.text)
                    
        except Exception as e:
            print(f"✗ Error: {str(e)}")
    
    return False


if __name__ == "__main__":
    asyncio.run(test_oauth_with_client())
