"""OAuth configuration and provider settings."""
from typing import Dict, List
from pydantic import BaseModel
import logging

from app.core.config import settings

logger = logging.getLogger(__name__)


class OAuthProvider(BaseModel):
    """OAuth provider configuration."""
    name: str
    client_id: str
    client_secret: str
    authorize_url: str
    access_token_url: str
    userinfo_url: str
    scope: List[str]
    

# OAuth Provider Configurations
OAUTH_PROVIDERS: Dict[str, Dict] = {
    "google": {
        "name": "Google",
        "client_id": settings.GOOGLE_CLIENT_ID if hasattr(settings, "GOOGLE_CLIENT_ID") else "",
        "client_secret": settings.GOOGLE_CLIENT_SECRET if hasattr(settings, "GOOGLE_CLIENT_SECRET") else "",
        "authorize_url": "https://accounts.google.com/o/oauth2/v2/auth",
        "access_token_url": "https://oauth2.googleapis.com/token",
        "userinfo_url": "https://www.googleapis.com/oauth2/v2/userinfo",
        "scope": ["openid", "email", "profile"],
    },
    "facebook": {
        "name": "Facebook",
        "client_id": settings.FACEBOOK_CLIENT_ID if hasattr(settings, "FACEBOOK_CLIENT_ID") else "",
        "client_secret": settings.FACEBOOK_CLIENT_SECRET if hasattr(settings, "FACEBOOK_CLIENT_SECRET") else "",
        "authorize_url": "https://www.facebook.com/v18.0/dialog/oauth",
        "access_token_url": "https://graph.facebook.com/v18.0/oauth/access_token",
        "userinfo_url": "https://graph.facebook.com/me?fields=id,name,email,picture",
        "scope": ["email", "public_profile"],
    },
    "apple": {
        "name": "Apple",
        "client_id": settings.APPLE_CLIENT_ID if hasattr(settings, "APPLE_CLIENT_ID") else "",
        "client_secret": settings.APPLE_CLIENT_SECRET if hasattr(settings, "APPLE_CLIENT_SECRET") else "",
        "authorize_url": "https://appleid.apple.com/auth/authorize",
        "access_token_url": "https://appleid.apple.com/auth/token",
        "userinfo_url": "https://appleid.apple.com/auth/userinfo",
        "scope": ["name", "email"],
    },
    "linkedin": {
        "name": "LinkedIn",
        "client_id": settings.LINKEDIN_CLIENT_ID if hasattr(settings, "LINKEDIN_CLIENT_ID") else "",
        "client_secret": settings.LINKEDIN_CLIENT_SECRET if hasattr(settings, "LINKEDIN_CLIENT_SECRET") else "",
        "authorize_url": "https://www.linkedin.com/oauth/v2/authorization",
        "access_token_url": "https://www.linkedin.com/oauth/v2/accessToken",
        "userinfo_url": "https://api.linkedin.com/v2/userinfo",
        "scope": ["openid", "profile", "email"],
    },
    "github": {
        "name": "GitHub",
        "client_id": settings.GITHUB_CLIENT_ID if hasattr(settings, "GITHUB_CLIENT_ID") else "",
        "client_secret": settings.GITHUB_CLIENT_SECRET if hasattr(settings, "GITHUB_CLIENT_SECRET") else "",
        "authorize_url": "https://github.com/login/oauth/authorize",
        "access_token_url": "https://github.com/login/oauth/access_token",
        "userinfo_url": "https://api.github.com/user",
        "scope": ["user:email"],
    },
    "discord": {
        "name": "Discord",
        "client_id": settings.DISCORD_CLIENT_ID if hasattr(settings, "DISCORD_CLIENT_ID") else "",
        "client_secret": settings.DISCORD_CLIENT_SECRET if hasattr(settings, "DISCORD_CLIENT_SECRET") else "",
        "authorize_url": "https://discord.com/api/oauth2/authorize",
        "access_token_url": "https://discord.com/api/oauth2/token",
        "userinfo_url": "https://discord.com/api/users/@me",
        "scope": ["identify", "email"],
    },
}


def get_oauth_redirect_uri(provider: str) -> str:
    """Get OAuth redirect URI for a provider.
    
    Args:
        provider: OAuth provider name
        
    Returns:
        str: Redirect URI
    """
    return f"{settings.BACKEND_URL}/api/auth/oauth/{provider}/callback"


def is_provider_configured(provider: str) -> bool:
    """Check if OAuth provider is configured.
    
    Args:
        provider: OAuth provider name
        
    Returns:
        bool: True if provider has client_id and client_secret
    """
    if provider not in OAUTH_PROVIDERS:
        return False
    
    config = OAUTH_PROVIDERS[provider]
    return bool(config.get("client_id") and config.get("client_secret"))


def get_configured_providers() -> List[str]:
    """Get list of configured OAuth providers.
    
    Returns:
        List[str]: List of provider names that are configured
    """
    return [
        provider 
        for provider in OAUTH_PROVIDERS.keys() 
        if is_provider_configured(provider)
    ]
