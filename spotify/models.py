"""
Pydantic models for Spotify integration.
"""

from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class SpotifyTrack(BaseModel):
    """A single played track."""
    track_id: str
    track_name: str
    artist_name: str
    album_name: Optional[str] = None
    duration_ms: int
    played_at: datetime


class AudioFeatures(BaseModel):
    """Audio features for a track from Spotify API."""
    track_id: str
    valence: float  # 0-1, happiness/positivity
    energy: float   # 0-1, intensity
    tempo: float    # BPM
    danceability: float
    acousticness: float
    instrumentalness: float


class DailyAggregate(BaseModel):
    """Aggregated metrics for a single day of listening."""
    date: str  # YYYY-MM-DD
    track_count: int
    total_minutes: float
    avg_valence: Optional[float] = None  # None if no audio features
    avg_energy: Optional[float] = None
    valence_variance: Optional[float] = None
    top_artist: str
    top_track: str
    repeat_count: int  # Max plays of any single track
    unique_artists: int
    unique_tracks: int


class DailyAnalysis(BaseModel):
    """LLM-analyzed daily listening pattern."""
    date: str
    emotional_state: str
    regulation_pattern: str  # spiral|shift|stable|chaotic
    toxicity: int  # 0-5
    nutrient_density: int  # 0-5
    tags: list[str]
    synthesis: str
    raw_metrics: DailyAggregate


class TemporalSynthesisReport(BaseModel):
    """Full synthesis report across all analyzed days."""
    date_range: str
    days_analyzed: int
    dominant_pattern: str
    avg_toxicity: float
    avg_nutrient: float
    crisis_periods: list[str]
    comfort_artists: list[str]
    full_report: str


class ProcessingUpdate(BaseModel):
    """Progress update during processing."""
    stage: str  # aggregating|analyzing|synthesizing
    progress: float  # 0-1
    current_day: Optional[str] = None
    result: Optional[DailyAnalysis] = None
    error: Optional[str] = None
