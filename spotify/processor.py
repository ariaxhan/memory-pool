"""
Spotify data processing pipeline.

Aggregates listening history, analyzes with LLM, and creates memory matter.
"""

import json
import sys
from pathlib import Path
from datetime import date, datetime
from collections import defaultdict, Counter
from typing import Generator, Optional

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from llm.client import ollama
from operations import feed_memory
from models import TimestampConfidence, DecayState

from .client import SpotifyClient
from .models import (
    SpotifyTrack,
    AudioFeatures,
    DailyAggregate,
    DailyAnalysis,
    TemporalSynthesisReport,
    ProcessingUpdate
)


class SpotifyProcessor:
    """
    Process Spotify listening history into memory matter.

    Supports both API data and Extended History JSON imports.
    """

    def __init__(self):
        self.client = SpotifyClient()

    def parse_extended_history(self, json_data: list[dict]) -> list[SpotifyTrack]:
        """
        Parse Spotify Extended History JSON export format.

        The export contains entries like:
        {
            "ts": "2024-12-15T14:30:00Z",
            "master_metadata_track_name": "Song Name",
            "master_metadata_album_artist_name": "Artist Name",
            "master_metadata_album_album_name": "Album Name",
            "ms_played": 180000,
            "spotify_track_uri": "spotify:track:abc123"
        }
        """
        tracks = []

        for entry in json_data:
            # Skip entries without track info (podcasts, etc.)
            track_name = entry.get("master_metadata_track_name")
            if not track_name:
                continue

            # Extract track ID from URI if available
            uri = entry.get("spotify_track_uri", "")
            track_id = uri.split(":")[-1] if uri else ""

            # Parse timestamp
            ts = entry.get("ts", "")
            try:
                played_at = datetime.fromisoformat(ts.replace("Z", "+00:00"))
            except (ValueError, AttributeError):
                continue

            tracks.append(SpotifyTrack(
                track_id=track_id,
                track_name=track_name,
                artist_name=entry.get("master_metadata_album_artist_name", "Unknown"),
                album_name=entry.get("master_metadata_album_album_name"),
                duration_ms=entry.get("ms_played", 0),
                played_at=played_at
            ))

        return tracks

    def aggregate_by_day(
        self,
        tracks: list[SpotifyTrack],
        audio_features: Optional[dict[str, AudioFeatures]] = None
    ) -> dict[str, DailyAggregate]:
        """
        Group tracks by date and calculate daily metrics.

        Args:
            tracks: List of played tracks
            audio_features: Optional dict of track_id -> AudioFeatures

        Returns:
            Dict of date string -> DailyAggregate
        """
        # Group tracks by date
        by_date: dict[str, list[SpotifyTrack]] = defaultdict(list)
        for track in tracks:
            date_str = track.played_at.strftime("%Y-%m-%d")
            by_date[date_str].append(track)

        aggregates = {}

        for date_str, day_tracks in by_date.items():
            # Count artists and tracks
            artist_counts = Counter(t.artist_name for t in day_tracks)
            track_counts = Counter(t.track_name for t in day_tracks)

            # Find top artist and track
            top_artist = artist_counts.most_common(1)[0][0] if artist_counts else "Unknown"
            top_track_name, top_track_count = track_counts.most_common(1)[0] if track_counts else ("Unknown", 0)

            # Calculate total listening time
            total_ms = sum(t.duration_ms for t in day_tracks)
            total_minutes = total_ms / 60000

            # Calculate audio feature averages if available
            avg_valence = None
            avg_energy = None
            valence_variance = None

            if audio_features:
                valences = []
                energies = []

                for track in day_tracks:
                    if track.track_id in audio_features:
                        features = audio_features[track.track_id]
                        valences.append(features.valence)
                        energies.append(features.energy)

                if valences:
                    avg_valence = sum(valences) / len(valences)
                    avg_energy = sum(energies) / len(energies)

                    # Calculate valence variance (emotional volatility)
                    if len(valences) > 1:
                        mean = avg_valence
                        valence_variance = sum((v - mean) ** 2 for v in valences) / len(valences)

            aggregates[date_str] = DailyAggregate(
                date=date_str,
                track_count=len(day_tracks),
                total_minutes=round(total_minutes, 1),
                avg_valence=round(avg_valence, 3) if avg_valence else None,
                avg_energy=round(avg_energy, 3) if avg_energy else None,
                valence_variance=round(valence_variance, 4) if valence_variance else None,
                top_artist=top_artist,
                top_track=top_track_name,
                repeat_count=top_track_count,
                unique_artists=len(artist_counts),
                unique_tracks=len(track_counts)
            )

        return aggregates

    def analyze_day_with_llm(self, daily: DailyAggregate) -> DailyAnalysis:
        """
        Use Ollama to analyze a single day's listening pattern.

        Returns structured analysis with emotional inference.
        """
        # Build analysis prompt
        valence_str = f"{daily.avg_valence:.2f}" if daily.avg_valence else "N/A"
        energy_str = f"{daily.avg_energy:.2f}" if daily.avg_energy else "N/A"
        variance_str = f"{daily.valence_variance:.3f}" if daily.valence_variance else "N/A"

        prompt = f"""Analyze this day of Spotify listening:

Date: {daily.date}
Tracks played: {daily.track_count}
Total listening time: {daily.total_minutes:.0f} minutes
Average valence (happiness): {valence_str}
Average energy (intensity): {energy_str}
Valence variance (volatility): {variance_str}
Top artist: {daily.top_artist}
Most played track: "{daily.top_track}" (played {daily.repeat_count} times)
Unique artists: {daily.unique_artists}
Unique tracks: {daily.unique_tracks}

Return a JSON object with these exact fields:
{{
  "emotional_state": "brief inference about mood/emotional state this day",
  "regulation_pattern": "spiral|shift|stable|chaotic",
  "toxicity": 0-5,
  "nutrient_density": 0-5,
  "tags": ["tag1", "tag2", "tag3", "tag4", "tag5"],
  "synthesis": "2-3 sentence summary of what this listening pattern suggests"
}}

Guidelines for scoring:
- regulation_pattern:
  - spiral: stuck in one emotional space, repetitive, ruminating
  - shift: actively processing, moving between states
  - stable: consistent, balanced, grounded listening
  - chaotic: erratic, fragmented, possibly dissociated
- toxicity (higher = more distress):
  - Low valence + high variance = emotional turmoil (4-5)
  - Excessive repeats of same track = obsessive/stuck (3-4)
  - Very low valence + low energy = depressive (4-5)
  - Moderate/balanced = lower toxicity (0-2)
- nutrient_density (higher = more nourishing):
  - Diverse artists + stable valence = exploratory/growth (4-5)
  - Successful mood shift (low to high) = regulation success (4-5)
  - Moderate variety + engagement = sustaining (2-3)
  - Monotonous + distressed = depleting (0-1)
- tags: Include artist names, inferred moods, activities, patterns observed"""

        try:
            response = ollama.chat(prompt, json_mode=True, max_tokens=500)
            data = json.loads(response)

            # Validate and clamp values
            toxicity = max(0, min(5, int(data.get("toxicity", 2))))
            nutrient = max(0, min(5, int(data.get("nutrient_density", 3))))
            pattern = data.get("regulation_pattern", "stable")
            if pattern not in ["spiral", "shift", "stable", "chaotic"]:
                pattern = "stable"

            return DailyAnalysis(
                date=daily.date,
                emotional_state=data.get("emotional_state", "Unknown"),
                regulation_pattern=pattern,
                toxicity=toxicity,
                nutrient_density=nutrient,
                tags=data.get("tags", [])[:5],
                synthesis=data.get("synthesis", "Analysis unavailable."),
                raw_metrics=daily
            )

        except Exception as e:
            # Fallback analysis if LLM fails
            return DailyAnalysis(
                date=daily.date,
                emotional_state="Analysis unavailable",
                regulation_pattern="stable",
                toxicity=2,
                nutrient_density=3,
                tags=[daily.top_artist.lower().replace(" ", "_")],
                synthesis=f"Listened to {daily.track_count} tracks over {daily.total_minutes:.0f} minutes. Top artist: {daily.top_artist}.",
                raw_metrics=daily
            )

    def generate_temporal_synthesis(
        self,
        analyses: list[DailyAnalysis]
    ) -> TemporalSynthesisReport:
        """
        Generate overall synthesis after all days processed.

        Analyzes patterns across the full listening history.
        """
        if not analyses:
            return TemporalSynthesisReport(
                date_range="No data",
                days_analyzed=0,
                dominant_pattern="unknown",
                avg_toxicity=0,
                avg_nutrient=0,
                crisis_periods=[],
                comfort_artists=[],
                full_report="No listening data to analyze."
            )

        # Sort by date
        analyses = sorted(analyses, key=lambda a: a.date)

        # Calculate aggregates
        start_date = analyses[0].date
        end_date = analyses[-1].date
        days = len(analyses)

        patterns = Counter(a.regulation_pattern for a in analyses)
        dominant_pattern = patterns.most_common(1)[0][0]

        total_toxicity = sum(a.toxicity for a in analyses)
        total_nutrient = sum(a.nutrient_density for a in analyses)
        avg_toxicity = total_toxicity / days
        avg_nutrient = total_nutrient / days

        # Collect all tags
        all_tags = []
        for a in analyses:
            all_tags.extend(a.tags)
        tag_counts = Counter(all_tags).most_common(15)
        top_tags = [t[0] for t in tag_counts]

        # Identify crisis periods (toxicity >= 4)
        crisis_periods = [a.date for a in analyses if a.toxicity >= 4]

        # Identify comfort artists (appear during high toxicity days)
        high_tox_artists = []
        for a in analyses:
            if a.toxicity >= 3:
                high_tox_artists.append(a.raw_metrics.top_artist)
        comfort_artists = [a[0] for a in Counter(high_tox_artists).most_common(5)]

        # Build synthesis prompt
        prompt = f"""Analyze {days} days of Spotify listening history from {start_date} to {end_date}.

Summary metrics:
- Dominant regulation pattern: {dominant_pattern} ({patterns[dominant_pattern]}/{days} days)
- Pattern distribution: spiral={patterns.get('spiral', 0)}, shift={patterns.get('shift', 0)}, stable={patterns.get('stable', 0)}, chaotic={patterns.get('chaotic', 0)}
- Average toxicity: {avg_toxicity:.1f}/5
- Average nutrient density: {avg_nutrient:.1f}/5
- Most frequent themes: {', '.join(top_tags[:10])}
- Crisis periods (high distress): {len(crisis_periods)} days
- Comfort artists: {', '.join(comfort_artists) if comfort_artists else 'None identified'}

Generate a 3-5 paragraph synthesis report covering:
1. Overall music usage patterns - how is music being used emotionally?
2. Emotional trends over the time period - any arcs or progressions visible?
3. Crisis periods identified - when were things hardest? What does the music reveal?
4. Comfort patterns - what artists/sounds provide regulation?
5. Insights and observations - what does this listening history suggest about needs?

Write in second person ("you"), addressing the listener directly. Be insightful and compassionate but not clinical. Focus on patterns that reveal something meaningful about emotional regulation and processing."""

        try:
            full_report = ollama.chat(prompt, max_tokens=1500)
        except Exception as e:
            full_report = f"Temporal synthesis unavailable: {e}"

        return TemporalSynthesisReport(
            date_range=f"{start_date} to {end_date}",
            days_analyzed=days,
            dominant_pattern=dominant_pattern,
            avg_toxicity=round(avg_toxicity, 2),
            avg_nutrient=round(avg_nutrient, 2),
            crisis_periods=crisis_periods,
            comfort_artists=comfort_artists,
            full_report=full_report
        )

    def create_memory_matter(self, analysis: DailyAnalysis) -> str:
        """
        Convert daily analysis to memory matter entry.

        Returns the created matter ID.
        """
        # Build raw content
        metrics = analysis.raw_metrics
        raw_content = f"""Sonic Memory: {analysis.date}

{analysis.synthesis}

Emotional state: {analysis.emotional_state}
Regulation pattern: {analysis.regulation_pattern}

Listening: {metrics.track_count} tracks, {metrics.total_minutes:.0f} min
Top artist: {metrics.top_artist}
Top track: "{metrics.top_track}" (x{metrics.repeat_count})"""

        if metrics.avg_valence:
            raw_content += f"\nValence: {metrics.avg_valence:.2f}, Energy: {metrics.avg_energy:.2f}"

        memory = feed_memory(
            timestamp_actual=date.fromisoformat(analysis.date),
            timestamp_confidence=TimestampConfidence.EXACT,
            source_type="spotify",
            raw=raw_content,
            layers="self",  # Music listening is self-regulatory
            tags=",".join(analysis.tags),
            toxicity=analysis.toxicity,
            nutrient_density=analysis.nutrient_density,
            decay_state=DecayState.FRESH,
            pool_reaction=f"Regulation: {analysis.regulation_pattern}"
        )

        return memory.id

    def process_api_history(
        self,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None
    ) -> Generator[ProcessingUpdate, None, list[DailyAnalysis]]:
        """
        Process recent plays from Spotify API.

        Yields progress updates and returns list of analyses.
        """
        # Get recent plays
        yield ProcessingUpdate(stage="fetching", progress=0.05)

        tracks = self.client.get_recently_played(limit=50)

        if not tracks:
            yield ProcessingUpdate(stage="error", progress=0, error="No recent plays found")
            return []

        # Filter by date range if specified
        if start_date:
            tracks = [t for t in tracks if t.played_at.date() >= start_date]
        if end_date:
            tracks = [t for t in tracks if t.played_at.date() <= end_date]

        yield ProcessingUpdate(stage="fetching_features", progress=0.15)

        # Get audio features
        track_ids = [t.track_id for t in tracks if t.track_id]
        audio_features_list = self.client.get_audio_features(track_ids)
        audio_features = {f.track_id: f for f in audio_features_list}

        yield ProcessingUpdate(stage="aggregating", progress=0.25)

        # Aggregate by day
        daily_aggregates = self.aggregate_by_day(tracks, audio_features)

        # Analyze each day
        analyses = []
        total_days = len(daily_aggregates)

        for i, (date_str, daily) in enumerate(sorted(daily_aggregates.items())):
            progress = 0.3 + (0.6 * (i / total_days))
            yield ProcessingUpdate(
                stage="analyzing",
                progress=progress,
                current_day=date_str
            )

            analysis = self.analyze_day_with_llm(daily)
            analyses.append(analysis)

            # Create memory matter
            self.create_memory_matter(analysis)

            yield ProcessingUpdate(
                stage="analyzing",
                progress=progress,
                current_day=date_str,
                result=analysis
            )

        yield ProcessingUpdate(stage="synthesizing", progress=0.95)

        return analyses

    def process_json_history(
        self,
        json_data: list[dict],
        start_date: Optional[date] = None,
        end_date: Optional[date] = None
    ) -> Generator[ProcessingUpdate, None, list[DailyAnalysis]]:
        """
        Process Extended History JSON export.

        Yields progress updates and returns list of analyses.
        """
        yield ProcessingUpdate(stage="parsing", progress=0.05)

        # Parse JSON
        tracks = self.parse_extended_history(json_data)

        if not tracks:
            yield ProcessingUpdate(stage="error", progress=0, error="No valid tracks found in JSON")
            return []

        # Filter by date range if specified
        if start_date:
            tracks = [t for t in tracks if t.played_at.date() >= start_date]
        if end_date:
            tracks = [t for t in tracks if t.played_at.date() <= end_date]

        yield ProcessingUpdate(stage="aggregating", progress=0.15)

        # Aggregate by day (no audio features for JSON import)
        daily_aggregates = self.aggregate_by_day(tracks, None)

        # Analyze each day
        analyses = []
        total_days = len(daily_aggregates)

        for i, (date_str, daily) in enumerate(sorted(daily_aggregates.items())):
            progress = 0.2 + (0.7 * (i / total_days))
            yield ProcessingUpdate(
                stage="analyzing",
                progress=progress,
                current_day=date_str
            )

            analysis = self.analyze_day_with_llm(daily)
            analyses.append(analysis)

            # Create memory matter
            self.create_memory_matter(analysis)

            yield ProcessingUpdate(
                stage="analyzing",
                progress=progress,
                current_day=date_str,
                result=analysis
            )

        yield ProcessingUpdate(stage="synthesizing", progress=0.95)

        return analyses
