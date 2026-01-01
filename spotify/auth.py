"""
Spotify OAuth authentication handler.
"""

import json
import base64
import requests
from pathlib import Path
from datetime import datetime, timedelta
from typing import Optional
from urllib.parse import urlencode


CONFIG_PATH = Path(__file__).parent.parent / "config" / "spotify.json"

# Spotify OAuth endpoints
AUTH_URL = "https://accounts.spotify.com/authorize"
TOKEN_URL = "https://accounts.spotify.com/api/token"

# Required scopes for listening history
SCOPES = "user-read-recently-played user-top-read"


class SpotifyAuth:
    """
    Handle Spotify OAuth flow and token management.

    Tokens are persisted to config/spotify.json for reuse across sessions.
    """

    def __init__(self):
        self.config = self._load_config()

    def _load_config(self) -> dict:
        """Load or create config file."""
        if not CONFIG_PATH.exists():
            CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
            default = {
                "client_id": "",
                "client_secret": "",
                "redirect_uri": "http://localhost:8000/api/spotify/callback",
                "access_token": None,
                "refresh_token": None,
                "token_expiry": None
            }
            self._save_config(default)
            return default

        with open(CONFIG_PATH) as f:
            return json.load(f)

    def _save_config(self, config: Optional[dict] = None):
        """Persist config to file."""
        if config:
            self.config = config
        with open(CONFIG_PATH, "w") as f:
            json.dump(self.config, f, indent=2)

    def is_configured(self) -> bool:
        """Check if client credentials are set."""
        return bool(self.config.get("client_id") and self.config.get("client_secret"))

    def is_connected(self) -> bool:
        """Check if we have valid tokens."""
        if not self.config.get("access_token"):
            return False

        # Check if token is expired
        expiry = self.config.get("token_expiry")
        if expiry:
            expiry_time = datetime.fromisoformat(expiry)
            if datetime.now() >= expiry_time:
                # Try to refresh
                try:
                    self.refresh_access_token()
                    return True
                except Exception:
                    return False

        return True

    def get_auth_url(self) -> str:
        """Generate Spotify OAuth authorization URL."""
        if not self.is_configured():
            raise ValueError(
                "Spotify credentials not configured. "
                "Set client_id and client_secret in config/spotify.json"
            )

        params = {
            "client_id": self.config["client_id"],
            "response_type": "code",
            "redirect_uri": self.config["redirect_uri"],
            "scope": SCOPES,
            "show_dialog": "true"
        }

        return f"{AUTH_URL}?{urlencode(params)}"

    def exchange_code(self, code: str) -> dict:
        """Exchange authorization code for access and refresh tokens."""
        if not self.is_configured():
            raise ValueError("Spotify credentials not configured")

        # Create basic auth header
        credentials = f"{self.config['client_id']}:{self.config['client_secret']}"
        auth_header = base64.b64encode(credentials.encode()).decode()

        response = requests.post(
            TOKEN_URL,
            headers={
                "Authorization": f"Basic {auth_header}",
                "Content-Type": "application/x-www-form-urlencoded"
            },
            data={
                "grant_type": "authorization_code",
                "code": code,
                "redirect_uri": self.config["redirect_uri"]
            }
        )

        if response.status_code != 200:
            raise ValueError(f"Token exchange failed: {response.text}")

        data = response.json()

        # Calculate expiry time
        expires_in = data.get("expires_in", 3600)
        expiry = datetime.now() + timedelta(seconds=expires_in)

        # Update config
        self.config["access_token"] = data["access_token"]
        self.config["refresh_token"] = data.get("refresh_token")
        self.config["token_expiry"] = expiry.isoformat()
        self._save_config()

        return data

    def refresh_access_token(self) -> str:
        """Refresh expired access token using refresh token."""
        if not self.config.get("refresh_token"):
            raise ValueError("No refresh token available")

        credentials = f"{self.config['client_id']}:{self.config['client_secret']}"
        auth_header = base64.b64encode(credentials.encode()).decode()

        response = requests.post(
            TOKEN_URL,
            headers={
                "Authorization": f"Basic {auth_header}",
                "Content-Type": "application/x-www-form-urlencoded"
            },
            data={
                "grant_type": "refresh_token",
                "refresh_token": self.config["refresh_token"]
            }
        )

        if response.status_code != 200:
            raise ValueError(f"Token refresh failed: {response.text}")

        data = response.json()

        # Calculate expiry time
        expires_in = data.get("expires_in", 3600)
        expiry = datetime.now() + timedelta(seconds=expires_in)

        # Update config (refresh_token may or may not be returned)
        self.config["access_token"] = data["access_token"]
        if "refresh_token" in data:
            self.config["refresh_token"] = data["refresh_token"]
        self.config["token_expiry"] = expiry.isoformat()
        self._save_config()

        return data["access_token"]

    def get_valid_token(self) -> Optional[str]:
        """Get valid access token, refreshing if needed."""
        if not self.config.get("access_token"):
            return None

        # Check expiry
        expiry = self.config.get("token_expiry")
        if expiry:
            expiry_time = datetime.fromisoformat(expiry)
            # Refresh 5 minutes before expiry
            if datetime.now() >= expiry_time - timedelta(minutes=5):
                try:
                    return self.refresh_access_token()
                except Exception:
                    return None

        return self.config["access_token"]

    def disconnect(self):
        """Clear stored tokens."""
        self.config["access_token"] = None
        self.config["refresh_token"] = None
        self.config["token_expiry"] = None
        self._save_config()
