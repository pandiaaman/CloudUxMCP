"""
Data models for MediaCentral API
"""
from pydantic import BaseModel
from typing import List, Dict, Any, Optional


class UserCredentials(BaseModel):
    """User credentials for authentication"""
    mcs_host: str
    username: str
    password: str
    bearer_token: str


class IdentityProvider(BaseModel):
    """Identity provider information"""
    kind: str
    ropc_url: str


class AuthTokens(BaseModel):
    """OAuth tokens from authentication"""
    access_token: str
    expires_in: int
    token_type: str
    refresh_token: str
    scope: str
    id_token: Optional[str] = None


class SystemInfo(BaseModel):
    """System information from service roots"""
    systemType: str
    systemID: str
    name: str
    systemTypeName: Optional[str] = None
    version: Optional[str] = None
    origin: Optional[str] = None
    federated: Optional[bool] = False
    properties: Optional[Dict[str, Any]] = {}
    options: Optional[List[Dict[str, Any]]] = []
    remoteAvailability: Optional[bool] = True


class ResourceLink(BaseModel):
    """Resource link relation"""
    href: str
    systems: List[Dict[str, Any]]
    templated: bool


class ServiceRootsResponse(BaseModel):
    """Service roots API response"""
    resources: Dict[str, List[ResourceLink]]
    systems: List[SystemInfo]
    links: Dict[str, Any]
