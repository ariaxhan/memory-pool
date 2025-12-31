"""
Pool State routes - observation and health monitoring.
"""
from fastapi import APIRouter
from typing import Optional
import sys
from pathlib import Path
import requests

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from operations import observe_pool, ensure_data_files
import pandas as pd

router = APIRouter()

DATA_DIR = Path(__file__).parent.parent.parent / "data"

# Ollama configuration
OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "llama3.2"


@router.get("/state")
async def get_pool_state():
    """Get current pool state (triggers observation)."""
    try:
        state = observe_pool()
        return state.to_dict()
    except Exception as e:
        # Log the error for debugging
        import traceback
        print(f"Error in observe_pool: {e}")
        print(traceback.format_exc())
        # Return empty state if no data yet
        return {
            "snapshot_date": None,
            "health": "dissociated",
            "matter_count": 0,
            "active_synthesis": "",
            "distress_signals": f"Error: {str(e)}",
            "contamination": ""
        }


@router.get("/history")
async def get_pool_history(limit: Optional[int] = 10):
    """Get pool state history."""
    ensure_data_files()

    csv_path = DATA_DIR / "pool_states.csv"
    if not csv_path.exists():
        return []

    df = pd.read_csv(csv_path)
    if df.empty:
        return []

    # Sort by date descending
    df = df.sort_values(by='snapshot_date', ascending=False)

    if limit:
        df = df.head(limit)

    return df.fillna('').to_dict(orient='records')


@router.get("/stats")
async def get_pool_stats():
    """Get aggregate pool statistics."""
    ensure_data_files()

    matter_path = DATA_DIR / "memory_matter.csv"
    synthesis_path = DATA_DIR / "synthesis_outputs.csv"

    stats = {
        "matter_count": 0,
        "synthesis_count": 0,
        "avg_toxicity": 0,
        "avg_nutrient": 0,
        "layer_distribution": {},
        "type_distribution": {},
        "decay_distribution": {}
    }

    # Matter stats
    if matter_path.exists():
        df = pd.read_csv(matter_path)
        if not df.empty:
            stats["matter_count"] = int(len(df))
            stats["avg_toxicity"] = float(round(df['toxicity'].mean(), 2))
            stats["avg_nutrient"] = float(round(df['nutrient_density'].mean(), 2))

            # Layer distribution
            all_layers = []
            for layers in df['layers'].dropna():
                all_layers.extend(layers.split('|'))
            stats["layer_distribution"] = {k: int(v) for k, v in pd.Series(all_layers).value_counts().items()}

            # Decay distribution
            stats["decay_distribution"] = {k: int(v) for k, v in df['decay_state'].value_counts().items()}

    # Synthesis stats
    if synthesis_path.exists():
        df = pd.read_csv(synthesis_path)
        if not df.empty:
            stats["synthesis_count"] = int(len(df))
            stats["type_distribution"] = {k: int(v) for k, v in df['type'].value_counts().items()}

    return stats


def call_ollama(prompt: str, system: str = None, max_tokens: int = 400) -> str:
    """Call Ollama API for insight generation."""
    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})

    payload = {
        "model": MODEL,
        "messages": messages,
        "stream": False,
        "options": {
            "temperature": 0.7,
            "num_predict": max_tokens,
        }
    }

    try:
        resp = requests.post(OLLAMA_URL, json=payload, timeout=60)
        resp.raise_for_status()
        result = resp.json()
        return result["message"]["content"].strip()
    except Exception as e:
        raise RuntimeError(f"Ollama failed: {e}")


def generate_health_insight(stats: dict, state: dict) -> str:
    """Generate insight about pool health and what it means."""
    system = "You are analyzing Aria's personal memory data. Speak directly to her. Be honest and insightful. Respond in 2-3 clear paragraphs."

    prompt = f"""Aria, here's your current state:
- Health: {state.get('health', 'unknown')}
- Total memories: {stats['matter_count']}
- Average toxicity: {stats['avg_toxicity']}/5
- Average nutrient density: {stats['avg_nutrient']}/5
- Syntheses created: {stats['synthesis_count']}

What does this mean for you? Be direct about what you see in these numbers."""

    return call_ollama(prompt, system, max_tokens=300)


def generate_pattern_insight(stats: dict) -> str:
    """Generate insight about patterns in the data."""
    system = "You are analyzing Aria's personal memory data. Speak directly to her. Be honest and perceptive. Respond in 2-3 clear paragraphs."

    # Format distributions concisely
    layers = stats.get('layer_distribution', {})
    types = stats.get('type_distribution', {})
    decay = stats.get('decay_distribution', {})

    prompt = f"""Aria, looking at your data patterns:

Life layers: {', '.join(f'{k}={v}' for k, v in sorted(layers.items(), key=lambda x: x[1], reverse=True)[:5])}
Synthesis types: {', '.join(f'{k}={v}' for k, v in sorted(types.items(), key=lambda x: x[1], reverse=True))}
Decay states: {', '.join(f'{k}={v}' for k, v in decay.items())}

What patterns do you see here? Where is your attention focused? What does this distribution tell you about your current priorities?"""

    return call_ollama(prompt, system, max_tokens=300)


def generate_action_insight(stats: dict, state: dict) -> str:
    """Generate actionable recommendations."""
    system = "You are giving Aria direct, actionable advice based on her memory data. Be specific and concrete. Tell her exactly what to do next. Respond in 2-3 clear paragraphs."

    layers = stats.get('layer_distribution', {})
    top_layer = max(layers.items(), key=lambda x: x[1])[0] if layers else "unknown"

    prompt = f"""Aria, based on your current state:
- Health: {state.get('health', 'unknown')}
- {stats['matter_count']} memories, {stats['synthesis_count']} syntheses
- Most attention on: {top_layer}
- Toxicity: {stats['avg_toxicity']}/5
- Nutrient density: {stats['avg_nutrient']}/5

What should you do next? Give specific, actionable steps. Should you add more memories? Create syntheses from existing data? Focus on a particular area of your life? Be concrete."""

    return call_ollama(prompt, system, max_tokens=400)


@router.get("/insights")
async def get_pool_insights():
    """
    Generate LLM-powered insights about the pool state.

    Returns three types of insights:
    - health: What the current state means
    - patterns: What patterns emerge from the data
    - actions: What you should do next
    """
    try:
        # Get current data
        stats = await get_pool_stats()

        try:
            state = observe_pool().to_dict()
        except:
            # Fallback state if observe_pool fails
            state = {
                "health": "dissociated",
                "matter_count": stats['matter_count']
            }

        # Generate insights in parallel (could be sequential for now)
        health_insight = generate_health_insight(stats, state)
        pattern_insight = generate_pattern_insight(stats)
        action_insight = generate_action_insight(stats, state)

        return {
            "health": health_insight,
            "patterns": pattern_insight,
            "actions": action_insight,
            "generated_at": pd.Timestamp.now().isoformat()
        }

    except Exception as e:
        # Return error but don't crash
        return {
            "health": f"Error generating insights: {str(e)}",
            "patterns": "Insight generation unavailable. Ensure Ollama is running.",
            "actions": "Start Ollama with: ollama serve",
            "generated_at": pd.Timestamp.now().isoformat(),
            "error": str(e)
        }
