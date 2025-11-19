"""
Authentication service for MediaCentral
Handles identity provider discovery and OAuth token management
"""
import httpx
import base64
from typing import Optional
from models import UserCredentials, IdentityProvider, AuthTokens


class AuthenticationError(Exception):
    """Custom exception for authentication errors"""
    pass


class AuthService:
    """Service for handling MediaCentral authentication"""
    
    def __init__(self, timeout: int = 30):
        self.timeout = timeout
        self.credentials: Optional[UserCredentials] = None
        self.tokens: Optional[AuthTokens] = None
    
    def set_credentials(self, credentials: UserCredentials):
        """Set user credentials"""
        self.credentials = credentials
    
    async def get_identity_provider(self) -> IdentityProvider:
        """
        Step 1: Get identity provider information
        Calls: https://{{mcs_host}}/auth/identity-providers
        """
        if not self.credentials:
            raise AuthenticationError("Credentials not set")
        
        url = f"https://{self.credentials.mcs_host}/auth/identity-providers"
        
        async with httpx.AsyncClient(timeout=self.timeout, verify=False) as client:
            try:
                # Only add Authorization header if bearer_token is provided
                headers = {}
                if self.credentials.bearer_token:
                    headers["Authorization"] = f"Bearer {self.credentials.bearer_token}"
                
                response = await client.get(url, headers=headers)
                response.raise_for_status()
                data = response.json()
                
                # Extract the auth:ropc-default link
                embedded = data.get("_embedded", {})
                providers = embedded.get("auth:identity-provider", [])
                
                if not providers:
                    raise AuthenticationError("No identity providers found")
                
                # Find the provider with auth:ropc-default link
                ropc_url = None
                kind = "oauth"
                
                for provider in providers:
                    links = provider.get("_links", {})
                    if "auth:ropc-default" in links:
                        ropc_links = links.get("auth:ropc-default", [])
                        if ropc_links:
                            ropc_url = ropc_links[0].get("href")
                            kind = provider.get("kind", "oauth")
                            break
                
                if not ropc_url:
                    raise AuthenticationError("No ROPC default link found")
                
                return IdentityProvider(kind=kind, ropc_url=ropc_url)
            
            except httpx.HTTPError as e:
                raise AuthenticationError(f"Failed to get identity provider: {str(e)}")
    
    async def authenticate(self) -> AuthTokens:
        """
        Step 2: Authenticate and get OAuth tokens
        Calls the ropc-default endpoint with Basic auth
        """
        if not self.credentials:
            raise AuthenticationError("Credentials not set")
        
        # Get identity provider first
        identity_provider = await self.get_identity_provider()
        
        # Use the bearer_token from credentials (contains the client credentials)
        # Format: Basic <base64-encoded-client-id:client-secret>
        auth_header = self.credentials.bearer_token
        if not auth_header.startswith("Basic "):
            auth_header = f"Basic {auth_header}"
        
        async with httpx.AsyncClient(timeout=self.timeout, verify=False) as client:
            try:
                response = await client.post(
                    identity_provider.ropc_url,
                    headers={
                        "Authorization": auth_header,
                        "Content-Type": "application/x-www-form-urlencoded",
                        "Forwarded": f"host={self.credentials.mcs_host}"
                    },
                    data={
                        "username": self.credentials.username,
                        "password": self.credentials.password,
                        "grant_type": "password",
                        "context_id": "00000000-0000-4000-a000-000000000000",
                        "scope": "openid"
                    }
                )
                response.raise_for_status()
                data = response.json()
                
                self.tokens = AuthTokens(**data)
                return self.tokens
            
            except httpx.HTTPError as e:
                raise AuthenticationError(f"Authentication failed: {str(e)}")
    
    def get_access_token(self) -> str:
        """Get the current access token"""
        if not self.tokens:
            raise AuthenticationError("Not authenticated. Please authenticate first.")
        return self.tokens.access_token
    
    def is_authenticated(self) -> bool:
        """Check if user is authenticated"""
        return self.tokens is not None
