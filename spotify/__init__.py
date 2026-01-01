"""
Spotify integration module for Synthesis Pool.

Transforms listening history into memory matter with LLM-analyzed emotional patterns.
"""

from spotify.auth import SpotifyAuth
from spotify.client import SpotifyClient
from spotify.processor import SpotifyProcessor

__all__ = ["SpotifyAuth", "SpotifyClient", "SpotifyProcessor"]
