"""
Simple authentication test script
Tests the authentication flow with your credentials
"""
import asyncio
import sys
from auth_service import AuthService, AuthenticationError
from models import UserCredentials


async def test_auth():
    """Test authentication with provided credentials"""
    print("=" * 60)
    print("MediaCentral Authentication Test")
    print("=" * 60)
    print()
    
    # Your credentials
    credentials = UserCredentials(
        mcs_host="mun-esx6-ux.global.avidww.com",
        username="svcadmin@domain.com",
        password="Nxn12345!",
        bearer_token="Basic Y29tLmF2aWQubWVkaWFjZW50cmFsY2xvdWQtYTk1YjNmOTM4NDk3NWE1MzVjZTAwNTMzMTUzMWY2ZmI6Yzg2M2JhNmM0ZTAzZDM1NWEzZDI5NjY0MWQ2NTY2ZWYzZTU0Y2ZiZTU1MzQ5NjliNWY3MmY1YmQ5NTZhNzE5MQ=="
    )
    
    print(f"Host: {credentials.mcs_host}")
    print(f"Username: {credentials.username}")
    print()
    
    # Initialize auth service
    auth_service = AuthService()
    auth_service.set_credentials(credentials)
    
    try:
        # Step 1: Get identity provider
        print("Step 1: Discovering identity provider...")
        identity_provider = await auth_service.get_identity_provider()
        print(f"✓ Identity provider found")
        print(f"  Type: {identity_provider.kind}")
        print(f"  URL: {identity_provider.ropc_url}")
        print()
        
        # Step 2: Authenticate
        print("Step 2: Authenticating...")
        tokens = await auth_service.authenticate()
        print(f"✓ Authentication successful!")
        print(f"  Token type: {tokens.token_type}")
        print(f"  Expires in: {tokens.expires_in} seconds ({tokens.expires_in // 60} minutes)")
        print(f"  Access token (first 50 chars): {tokens.access_token[:50]}...")
        print(f"  Refresh token (first 50 chars): {tokens.refresh_token[:50]}...")
        print()
        
        print("=" * 60)
        print("✓✓✓ AUTHENTICATION TEST PASSED ✓✓✓")
        print("=" * 60)
        print()
        print("You can now use the MCP server!")
        print("Run: python main.py")
        return True
        
    except AuthenticationError as e:
        print(f"\n✗ Authentication Error: {str(e)}")
        print()
        print("Possible issues:")
        print("1. Check if credentials are correct")
        print("2. Verify host is accessible")
        print("3. Check if bearer_token is needed (currently empty)")
        print("4. Check network connectivity")
        return False
        
    except Exception as e:
        print(f"\n✗ Unexpected Error: {str(e)}")
        print(f"   Error type: {type(e).__name__}")
        return False


if __name__ == "__main__":
    print("\n")
    result = asyncio.run(test_auth())
    print()
    
    if not result:
        sys.exit(1)
