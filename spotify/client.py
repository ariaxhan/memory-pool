"""
Spotify API client wrapper.
"""

import time
import requests
from typing import Optional
from datetime import datetime

from .auth import SpotifyAuth
from .models import SpotifyTrack, AudioFeatures


class SpotifyClient:
    """
    Wrapper for Spotify Web API endpoints.

    Handles authentication, rate limiting, and data transformation.
    """

    BASE_URL = "https://api.spotify.com/v1"

    def __init__(self):
        self.auth = SpotifyAuth()
        self._last_request_time = 0
        self._min_request_interval = 0.1  # 100ms between requests

    def _request(
        self,
        method: str,
        endpoint: str,
        params: Optional[dict] = None,
        retry_count: int = 3
    ) -> dict:
        """
        Make authenticated request with rate limit handling.

        Implements exponential backoff on 429 responses.
        """
        token = self.auth.get_valid_token()
        if not token:
            raise ValueError("Not authenticated with Spotify")

        # Rate limiting
        elapsed = time.time() - self._last_request_time
        if elapsed < self._min_request_interval:
            time.sleep(self._min_request_interval - elapsed)

        url = f"{self.BASE_URL}{endpoint}"
        headers = {"Authorization": f"Bearer {token}"}

        for attempt in range(retry_count):
            self._last_request_time = time.time()

            if method == "GET":
                response = requests.get(url, headers=headers, params=params)
            else:
                response = requests.request(method, url, headers=headers, params=params)

            if response.status_code == 200:
                return response.json()

            if response.status_code == 429:
                # Rate limited - wait and retry
                retry_after = int(response.headers.get("Retry-After", 1))
                wait_time = retry_after * (2 ** attempt)  # Exponential backoff
                time.sleep(wait_time)
                continue

            if response.status_code == 401:
                # Token expired - try to refresh
                try:
                    self.auth.refresh_access_token()
                    token = self.auth.get_valid_token()
                    headers = {"Authorization": f"Bearer {token}"}
                    continue
                except Exception:
                    raise ValueError("Authentication expired")

            response.raise_for_status()

        raise ValueError(f"Request failed after {retry_count} attempts")

    def get_recently_played(
        self,
        limit: int = 50,
        before: Optional[int] = None,
        after: Optional[int] = None
    ) -> list[SpotifyTrack]:
        """
        Get recently played tracks.

        Note: Spotify API only returns up to 50 tracks.

        Args:
            limit: Max tracks to return (max 50)
            before: Unix timestamp - only tracks before this time
            after: Unix timestamp - only tracks after this time

        Returns:
            List of SpotifyTrack objects
        """
        params = {"limit": min(limit, 50)}
        if before:
            params["before"] = before
        if after:
            params["after"] = after

        data = self._request("GET", "/me/player/recently-played", params)

        tracks = []
        for item in data.get("items", []):
            track = item.get("track", {})
            artists = track.get("artists", [])
            artist_name = artists[0].get("name", "Unknown") if artists else "Unknown"

            tracks.append(SpotifyTrack(
                track_id=track.get("id", ""),
                track_name=track.get("name", "Unknown"),
                artist_name=artist_name,
                album_name=track.get("album", {}).get("name"),
                duration_ms=track.get("duration_ms", 0),
                played_at=datetime.fromisoformat(
                    item.get("played_at", "").replace("Z", "+00:00")
                )
            ))

        return tracks

    def get_audio_features(self, track_ids: list[str]) -> list[AudioFeatures]:
        """
        Get audio features for multiple tracks.

        Args:
            track_ids: List of Spotify track IDs (max 100 per request)

        Returns:
            List of AudioFeatures objects
        """
        if not track_ids:
            return []

        features = []

        # Process in batches of 100
        for i in range(0, len(track_ids), 100):
            batch = track_ids[i:i + 100]
            ids_str = ",".join(batch)

            data = self._request("GET", "/audio-features", {"ids": ids_str})

            for feature in data.get("audio_features", []):
                if feature:  # Can be null for some tracks
                    features.append(AudioFeatures(
                        track_id=feature.get("id", ""),
                        valence=feature.get("valence", 0.5),
                        energy=feature.get("energy", 0.5),
                        tempo=feature.get("tempo", 120),
                        danceability=feature.get("danceability", 0.5),
                        acousticness=feature.get("acousticness", 0.5),
                        instrumentalness=feature.get("instrumentalness", 0)
                    ))

        return features

    def get_top_artists(
        self,
        time_range: str = "medium_term",
        limit: int = 20
    ) -> list[dict]:
        """
        Get user's top artists for context.

        Args:
            time_range: short_term (4 weeks), medium_term (6 months), long_term (years)
            limit: Max artists to return (max 50)

        Returns:
            List of artist data dicts
        """
        params = {
            "time_range": time_range,
            "limit": min(limit, 50)
        }

        data = self._request("GET", "/me/top/artists", params)

        return [
            {
                "name": artist.get("name", "Unknown"),
                "genres": artist.get("genres", []),
                "popularity": artist.get("popularity", 0)
            }
            for artist in data.get("items", [])
        ]
