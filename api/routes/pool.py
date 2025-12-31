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


def save_insight(insight_type: str, content: str, pool_health: str, stats: dict) -> str:
    """Save an insight to CSV and return the new ID."""
    csv_path = DATA_DIR / "insights.csv"

    if csv_path.exists():
        df = pd.read_csv(csv_path)
        # Get next ID
        if df.empty:
            next_num = 1
        else:
            last_id = df["id"].max()
            if pd.isna(last_id):
                next_num = 1
            else:
                next_num = int(last_id.split("_")[1]) + 1
    else:
        df = pd.DataFrame()
        next_num = 1

    insight_id = f"in_{next_num:03d}"

    # Create new row
    new_row = {
        "id": insight_id,
        "timestamp": pd.Timestamp.now().isoformat(),
        "insight_type": insight_type,
        "content": content,
        "pool_health": pool_health,
        "matter_count": stats.get("matter_count", 0),
        "synthesis_count": stats.get("synthesis_count", 0),
        "avg_toxicity": stats.get("avg_toxicity", 0),
        "avg_nutrient": stats.get("avg_nutrient", 0),
    }

    # Append and save
    df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
    df.to_csv(csv_path, index=False)

    return insight_id


def load_insights(limit: int = None, insight_type: str = None) -> list:
    """Load insights from CSV with optional filtering."""
    csv_path = DATA_DIR / "insights.csv"

    if not csv_path.exists():
        return []

    df = pd.read_csv(csv_path)

    if df.empty:
        return []

    # Filter by type if specified
    if insight_type:
        df = df[df["insight_type"] == insight_type]

    # Sort by timestamp descending (newest first)
    df = df.sort_values(by="timestamp", ascending=False)

    # Apply limit
    if limit:
        df = df.head(limit)

    return df.fillna("").to_dict(orient="records")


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
    system = "You are analyzing Aria's personal memory data. Speak directly to her. Be honest, perceptive, and insightful. Each analysis should be unique - find something NEW to notice. Respond in 2-3 clear paragraphs."

    # Add variety by including different contextual details
    layers = stats.get('layer_distribution', {})
    top_layers = sorted(layers.items(), key=lambda x: x[1], reverse=True)[:3]
    layer_context = ", ".join([f"{k} ({v})" for k, v in top_layers]) if top_layers else "none"

    prompt = f"""Aria, analyzing your current memory pool state:

Health: {state.get('health', 'unknown')}
{stats['matter_count']} total memories, {stats['synthesis_count']} syntheses created
Toxicity level: {stats['avg_toxicity']}/5
Nutrient density: {stats['avg_nutrient']}/5
Top life areas: {layer_context}

Look beyond the obvious. What's the underlying story here? What does this balance (or imbalance) reveal about where you are right now? Be specific and perceptive."""

    return call_ollama(prompt, system, max_tokens=350)


def generate_pattern_insight(stats: dict) -> str:
    """Generate insight about patterns in the data."""
    system = "You are analyzing Aria's personal memory data. Speak directly to her. Be honest, perceptive, and look for unexpected patterns. Don't just describe - interpret what the patterns MEAN. Each analysis should reveal something new. Respond in 2-3 clear paragraphs."

    # Format distributions with more context
    layers = stats.get('layer_distribution', {})
    types = stats.get('type_distribution', {})
    decay = stats.get('decay_distribution', {})

    # Calculate ratios and trends for richer analysis
    total_matter = stats.get('matter_count', 1)
    synthesis_ratio = stats.get('synthesis_count', 0) / max(total_matter, 1)

    prompt = f"""Aria, examining the patterns in your {total_matter} memories:

Life layer distribution: {', '.join(f'{k}={v}' for k, v in sorted(layers.items(), key=lambda x: x[1], reverse=True)[:5])}
Synthesis types created: {', '.join(f'{k}={v}' for k, v in sorted(types.items(), key=lambda x: x[1], reverse=True))}
Decay distribution: {', '.join(f'{k}={v}' for k, v in decay.items())}
Synthesis rate: {synthesis_ratio:.2%} of memories synthesized

What hidden patterns emerge? What's surprising or notable about these distributions? What do the gaps or imbalances reveal? Look for what's NOT obvious."""

    return call_ollama(prompt, system, max_tokens=350)


def generate_action_insight(stats: dict, state: dict) -> str:
    """Generate actionable recommendations."""
    system = "You are giving Aria direct, specific, actionable advice. Don't be generic - give her CONCRETE next steps based on the actual data. Each recommendation should be unique and tailored. Respond in 2-3 clear paragraphs."

    layers = stats.get('layer_distribution', {})
    types = stats.get('type_distribution', {})
    decay = stats.get('decay_distribution', {})

    # Find what's underrepresented
    top_layer = max(layers.items(), key=lambda x: x[1])[0] if layers else "unknown"
    bottom_layers = sorted(layers.items(), key=lambda x: x[1])[:2]
    underrep_layers = ", ".join([k for k, v in bottom_layers]) if bottom_layers else "none"

    composting_count = decay.get('composting', 0)
    fresh_count = decay.get('fresh', 0)

    prompt = f"""Aria, here's where you are:
Health: {state.get('health', 'unknown')}
{stats['matter_count']} memories, {stats['synthesis_count']} syntheses
Focus: {top_layer} (dominant)
Underrepresented: {underrep_layers}
Toxicity: {stats['avg_toxicity']}/5 | Nutrient: {stats['avg_nutrient']}/5
Processing: {fresh_count} fresh, {composting_count} composting

What's your next move? Don't give me platitudes - tell me EXACTLY what to do. What specific memories should I add? What area needs attention? What should I synthesize? Be concrete and direct."""

    return call_ollama(prompt, system, max_tokens=450)


@router.get("/insights")
async def get_pool_insights():
    """
    Generate LLM-powered insights about the pool state and save to CSV.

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

        # Generate insights
        health_insight = generate_health_insight(stats, state)
        pattern_insight = generate_pattern_insight(stats)
        action_insight = generate_action_insight(stats, state)

        # Save each insight to CSV
        pool_health = state.get('health', 'unknown')
        health_id = save_insight("health", health_insight, pool_health, stats)
        pattern_id = save_insight("patterns", pattern_insight, pool_health, stats)
        action_id = save_insight("actions", action_insight, pool_health, stats)

        return {
            "health": health_insight,
            "patterns": pattern_insight,
            "actions": action_insight,
            "generated_at": pd.Timestamp.now().isoformat(),
            "saved_ids": {
                "health": health_id,
                "patterns": pattern_id,
                "actions": action_id
            }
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


@router.get("/insights/history")
async def get_insights_history(
    limit: Optional[int] = 50,
    insight_type: Optional[str] = None
):
    """
    Get historical insights with optional filtering.

    Query params:
    - limit: Maximum number of insights to return (default: 50)
    - insight_type: Filter by type (health|patterns|actions|distress)
    """
    try:
        insights = load_insights(limit=limit, insight_type=insight_type)
        return {
            "count": len(insights),
            "insights": insights
        }
    except Exception as e:
        return {
            "count": 0,
            "insights": [],
            "error": str(e)
        }


def generate_distress_analysis(state: dict, stats: dict) -> str:
    """Generate LLM-powered analysis of distress signals."""
    system = "You are analyzing Aria's memory pool for distress signals. Speak directly to her. Be honest, perceptive, and compassionate. Focus on what the gaps and imbalances mean. Respond in 2-3 clear, direct paragraphs."

    # Parse distress signals
    distress = state.get('distress_signals', 'None detected')
    contamination = state.get('contamination', 'None detected')
    
    # Extract specific issues
    layers = stats.get('layer_distribution', {})
    
    prompt = f"""Aria, analyzing your memory pool's distress signals:

Current State:
- Health: {state.get('health', 'unknown')}
- Distress signals: {distress}
- Contamination: {contamination}
- Layer distribution: {', '.join(f'{k}={v}' for k, v in sorted(layers.items(), key=lambda x: x[1], reverse=True))}

What do these signals mean? What's really going on beneath the surface? What should you pay attention to?"""

    return call_ollama(prompt, system, max_tokens=400)


@router.get("/distress-analysis")
async def get_distress_analysis():
    """
    Generate LLM-powered analysis of distress signals.
    
    Returns a deep analysis of what the distress signals mean,
    what patterns they reveal, and what to do about them.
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
                "matter_count": stats['matter_count'],
                "distress_signals": "Unable to analyze - pool observation failed",
                "contamination": "None detected"
            }
        
        # Generate analysis
        analysis = generate_distress_analysis(state, stats)
        
        return {
            "analysis": analysis,
            "raw_signals": state.get('distress_signals', 'None detected'),
            "raw_contamination": state.get('contamination', 'None detected'),
            "generated_at": pd.Timestamp.now().isoformat()
        }
    
    except Exception as e:
        # Return error but don't crash
        return {
            "analysis": f"Unable to analyze distress signals: {str(e)}",
            "raw_signals": "Error",
            "raw_contamination": "Error",
            "generated_at": pd.Timestamp.now().isoformat(),
            "error": str(e)
        }
