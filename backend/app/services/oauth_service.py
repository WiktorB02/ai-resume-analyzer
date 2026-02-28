"""OAuth service for handling authentication with external providers."""
import logging
from typing import Dict, Optional, Tuple
from urllib.parse import urlencode
import httpx
from authlib.integrations.starlette_client import OAuth
from sqlalchemy.orm import Session

from app.core.oauth import OAUTH_PROVIDERS, get_oauth_redirect_uri, is_provider_configured
from app.models.user import User
from app.core.security import get_password_hash
import secrets

logger = logging.getLogger(__name__)


class OAuthService:
    """Service for OAuth authentication."""
    
    def __init__(self):
        """Initialize OAuth service."""
        self.oauth = OAuth()
        self._register_providers()
    
    def _register_providers(self):
        """Register OAuth providers with authlib."""
        for provider_name, config in OAUTH_PROVIDERS.items():
            if is_provider_configured(provider_name):
                try:
                    self.oauth.register(
                        name=provider_name,
                        client_id=config["client_id"],
                        client_secret=config["client_secret"],
                        authorize_url=config["authorize_url"],
                        access_token_url=config["access_token_url"],
                        client_kwargs={"scope": " ".join(config["scope"])},
                    )
                    logger.info(f"Registered OAuth provider: {provider_name}")
                except Exception as e:
                    logger.error(f"Failed to register {provider_name}: {str(e)}")
    
    def get_authorization_url(self, provider: str, state: str) -> str:
        """Get authorization URL for OAuth provider.
        
        Args:
            provider: OAuth provider name
            state: CSRF token for security
            
        Returns:
            str: Authorization URL
            
        Raises:
            ValueError: If provider not configured or invalid
        """
        if not is_provider_configured(provider):
            raise ValueError(f"OAuth provider '{provider}' is not configured")
        
        config = OAUTH_PROVIDERS[provider]
        redirect_uri = get_oauth_redirect_uri(provider)
        
        params = {
            "client_id": config["client_id"],
            "redirect_uri": redirect_uri,
            "response_type": "code",
            "scope": " ".join(config["scope"]),
            "state": state,
        }
        
        # Provider-specific parameters
        if provider == "google":
            params["access_type"] = "offline"
            params["prompt"] = "consent"
        elif provider == "apple":
            params["response_mode"] = "form_post"
        
        return f"{config['authorize_url']}?{urlencode(params)}"
    
    async def exchange_code_for_token(
        self, 
        provider: str, 
        code: str
    ) -> Dict:
        """Exchange authorization code for access token.
        
        Args:
            provider: OAuth provider name
            code: Authorization code from provider
            
        Returns:
            Dict: Token response containing access_token
            
        Raises:
            ValueError: If provider not configured
            httpx.HTTPError: If token exchange fails
        """
        if not is_provider_configured(provider):
            raise ValueError(f"OAuth provider '{provider}' is not configured")
        
        config = OAUTH_PROVIDERS[provider]
        redirect_uri = get_oauth_redirect_uri(provider)
        
        data = {
            "client_id": config["client_id"],
            "client_secret": config["client_secret"],
            "code": code,
            "grant_type": "authorization_code",
            "redirect_uri": redirect_uri,
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                config["access_token_url"],
                data=data,
                headers={"Accept": "application/json"}
            )
            response.raise_for_status()
            return response.json()
    
    async def get_user_info(self, provider: str, access_token: str) -> Dict:
        """Get user information from OAuth provider.
        
        Args:
            provider: OAuth provider name
            access_token: Access token from provider
            
        Returns:
            Dict: User information from provider
            
        Raises:
            ValueError: If provider not configured
            httpx.HTTPError: If user info request fails
        """
        if not is_provider_configured(provider):
            raise ValueError(f"OAuth provider '{provider}' is not configured")
        
        config = OAUTH_PROVIDERS[provider]
        
        headers = {"Authorization": f"Bearer {access_token}"}
        
        # GitHub requires specific User-Agent
        if provider == "github":
            headers["User-Agent"] = "AI-Resume-Analyzer"
        
        async with httpx.AsyncClient() as client:
            response = await client.get(
                config["userinfo_url"],
                headers=headers
            )
            response.raise_for_status()
            user_data = response.json()
            
            # Normalize user data across providers
            return self._normalize_user_data(provider, user_data)
    
    def _normalize_user_data(self, provider: str, user_data: Dict) -> Dict:
        """Normalize user data from different OAuth providers.
        
        Args:
            provider: OAuth provider name
            user_data: Raw user data from provider
            
        Returns:
            Dict: Normalized user data with standard keys
        """
        normalized = {
            "oauth_id": None,
            "email": None,
            "full_name": None,
            "avatar_url": None,
        }
        
        if provider == "google":
            normalized["oauth_id"] = user_data.get("id")
            normalized["email"] = user_data.get("email")
            normalized["full_name"] = user_data.get("name")
            normalized["avatar_url"] = user_data.get("picture")
            
        elif provider == "facebook":
            normalized["oauth_id"] = user_data.get("id")
            normalized["email"] = user_data.get("email")
            normalized["full_name"] = user_data.get("name")
            normalized["avatar_url"] = user_data.get("picture", {}).get("data", {}).get("url")
            
        elif provider == "apple":
            normalized["oauth_id"] = user_data.get("sub")
            normalized["email"] = user_data.get("email")
            # Apple doesn't provide name in userinfo endpoint
            normalized["full_name"] = user_data.get("name", "")
            
        elif provider == "linkedin":
            normalized["oauth_id"] = user_data.get("sub")
            normalized["email"] = user_data.get("email")
            normalized["full_name"] = user_data.get("name")
            normalized["avatar_url"] = user_data.get("picture")
            
        elif provider == "github":
            normalized["oauth_id"] = str(user_data.get("id"))
            normalized["email"] = user_data.get("email")
            normalized["full_name"] = user_data.get("name") or user_data.get("login")
            normalized["avatar_url"] = user_data.get("avatar_url")
            
        elif provider == "discord":
            normalized["oauth_id"] = user_data.get("id")
            normalized["email"] = user_data.get("email")
            normalized["full_name"] = user_data.get("username")
            avatar_hash = user_data.get("avatar")
            if avatar_hash:
                user_id = user_data.get("id")
                normalized["avatar_url"] = f"https://cdn.discordapp.com/avatars/{user_id}/{avatar_hash}.png"
        
        return normalized
    
    async def authenticate_or_create_user(
        self,
        db: Session,
        provider: str,
        oauth_id: str,
        email: Optional[str],
        full_name: Optional[str],
        avatar_url: Optional[str]
    ) -> User:
        """Authenticate existing user or create new user from OAuth data.
        
        Args:
            db: Database session
            provider: OAuth provider name
            oauth_id: OAuth user ID from provider
            email: User email
            full_name: User full name
            avatar_url: User avatar URL
            
        Returns:
            User: Authenticated or newly created user
        """
        # Try to find existing user by OAuth provider and ID
        user = db.query(User).filter(
            User.oauth_provider == provider,
            User.oauth_id == oauth_id
        ).first()
        
        if user:
            # Update user info from OAuth provider
            if email and email != user.email:
                user.email = email
            if full_name and full_name != user.full_name:
                user.full_name = full_name
            if avatar_url and avatar_url != user.avatar_url:
                user.avatar_url = avatar_url
            
            user.is_active = True
            user.email_verified = True  # OAuth providers verify email
            db.commit()
            db.refresh(user)
            logger.info(f"User logged in via {provider}: {user.email}")
            return user
        
        # Try to find user by email (link OAuth to existing account)
        if email:
            user = db.query(User).filter(User.email == email).first()
            if user:
                # Link OAuth account to existing user
                user.oauth_provider = provider
                user.oauth_id = oauth_id
                if full_name:
                    user.full_name = full_name
                if avatar_url:
                    user.avatar_url = avatar_url
                user.email_verified = True
                db.commit()
                db.refresh(user)
                logger.info(f"Linked {provider} OAuth to existing user: {user.email}")
                return user
        
        # Create new user
        if not email:
            # Some providers don't give email, generate placeholder
            email = f"{provider}_{oauth_id}@oauth.local"
        
        user = User(
            email=email,
            hashed_password=None,  # OAuth users don't need password
            full_name=full_name or "",
            avatar_url=avatar_url,
            oauth_provider=provider,
            oauth_id=oauth_id,
            is_active=True,
            email_verified=True,
        )
        
        db.add(user)
        db.commit()
        db.refresh(user)
        logger.info(f"New user registered via {provider}: {user.email}")
        return user


# Singleton instance
oauth_service = OAuthService()
