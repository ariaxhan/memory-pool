"""
Pool State routes - observation and health monitoring.
"""
from collections import Counter
from fastapi import APIRouter
from typing import Optional
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from operations import observe_pool, ensure_data_files
from llm import ollama
from llm.prompts.system import (
    get_analyst_prompt,
    get_pattern_analyst_prompt,
    get_action_advisor_prompt,
    get_distress_analyst_prompt,
)
from llm.prompts.insights import (
    health_insight_prompt,
    pattern_insight_prompt,
    action_insight_prompt,
    distress_prompt,
)
import pandas as pd

router = APIRouter()

DATA_DIR = Path(__file__).parent.parent.parent / "data"


def save_insight(insight_type: str, content: str, pool_health: str, stats: dict) -> str:
    """Save an insight to CSV and return the new ID."""
    csv_path = DATA_DIR / "insights.csv"

    if csv_path.exists():
        df = pd.read_csv(csv_path)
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

    if insight_type:
        df = df[df["insight_type"] == insight_type]

    df = df.sort_values(by="timestamp", ascending=False)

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
        import traceback
        print(f"Error in observe_pool: {e}")
        print(traceback.format_exc())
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

    if matter_path.exists():
        df = pd.read_csv(matter_path)
        if not df.empty:
            stats["matter_count"] = int(len(df))
            stats["avg_toxicity"] = float(round(df['toxicity'].mean(), 2))
            stats["avg_nutrient"] = float(round(df['nutrient_density'].mean(), 2))

            all_layers = []
            for layers in df['layers'].dropna():
                all_layers.extend(layers.split('|'))
            stats["layer_distribution"] = {k: int(v) for k, v in pd.Series(all_layers).value_counts().items()}

            stats["decay_distribution"] = {k: int(v) for k, v in df['decay_state'].value_counts().items()}

    if synthesis_path.exists():
        df = pd.read_csv(synthesis_path)
        if not df.empty:
            stats["synthesis_count"] = int(len(df))
            stats["type_distribution"] = {k: int(v) for k, v in df['type'].value_counts().items()}

    return stats


def generate_health_insight(stats: dict, state: dict) -> str:
    """Generate insight about what your memories reveal about your emotional/mental health."""
    matter_path = DATA_DIR / "memory_matter.csv"
    recent_memories = []

    if matter_path.exists():
        df = pd.read_csv(matter_path)
        if not df.empty:
            df_sorted = df.sort_values(by='timestamp_actual', ascending=False).head(15)
            recent_memories = df_sorted['raw'].tolist()

    prompt = health_insight_prompt(recent_memories[:10])
    return ollama.chat(prompt, system=get_analyst_prompt(), max_tokens=400)


def generate_pattern_insight(stats: dict) -> str:
    """Generate insight about patterns in your life and behavior."""
    matter_path = DATA_DIR / "memory_matter.csv"
    synthesis_path = DATA_DIR / "synthesis_outputs.csv"

    memories_sample = []
    all_tags = []

    if matter_path.exists():
        df = pd.read_csv(matter_path)
        if not df.empty:
            recent = df.sort_values(by='timestamp_actual', ascending=False).head(20)
            memories_sample = recent['raw'].tolist()[:12]

            for tags in df['tags'].dropna():
                all_tags.extend([t.strip() for t in tags.split(',')])

    tag_counts = Counter(all_tags)
    top_patterns = [tag for tag, count in tag_counts.most_common(8) if tag.startswith('pattern:')]
    top_themes = [tag for tag, count in tag_counts.most_common(10) if not tag.startswith('pattern:')]

    prompt = pattern_insight_prompt(
        memories=memories_sample[:10],
        tags=top_themes[:8],
        patterns=top_patterns[:5],
        syntheses=None
    )
    return ollama.chat(prompt, system=get_pattern_analyst_prompt(), max_tokens=400)


def generate_action_insight(stats: dict, state: dict) -> str:
    """Generate real-world actionable recommendations for your life."""
    matter_path = DATA_DIR / "memory_matter.csv"
    synthesis_path = DATA_DIR / "synthesis_outputs.csv"

    recent_memories = []
    high_toxicity = []
    recent_syntheses = []

    if matter_path.exists():
        df = pd.read_csv(matter_path)
        if not df.empty:
            recent = df.sort_values(by='timestamp_actual', ascending=False).head(15)
            recent_memories = recent['raw'].tolist()[:8]

            toxic = df[df['toxicity'] >= 4].sort_values(by='timestamp_actual', ascending=False).head(5)
            high_toxicity = toxic['raw'].tolist()

    if synthesis_path.exists():
        df_syn = pd.read_csv(synthesis_path)
        if not df_syn.empty:
            recent_syn = df_syn.sort_values(by='harvest_date', ascending=False).head(5)
            recent_syntheses = [
                f"{row['label']}: {row['description']}"
                for _, row in recent_syn.iterrows()
            ]

    prompt = action_insight_prompt(
        memories=recent_memories[:6],
        high_toxicity=high_toxicity[:3],
        syntheses=recent_syntheses[:3]
    )
    return ollama.chat(prompt, system=get_action_advisor_prompt(), max_tokens=450)


@router.get("/insights")
async def get_pool_insights():
    """
    Generate LLM-powered insights about your life based on memory content.

    Returns three types of insights:
    - health: What your memories reveal about your emotional/mental state
    - patterns: What patterns emerge in your life, relationships, and behavior
    - actions: Real-world actions you can take in your life (not pool management)
    """
    try:
        stats = await get_pool_stats()

        try:
            state = observe_pool().to_dict()
        except:
            state = {
                "health": "dissociated",
                "matter_count": stats['matter_count']
            }

        health_insight = generate_health_insight(stats, state)
        pattern_insight = generate_pattern_insight(stats)
        action_insight = generate_action_insight(stats, state)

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
    """Generate analysis of emotional distress and crisis points."""
    matter_path = DATA_DIR / "memory_matter.csv"

    distress_memories = []
    crisis_tags = []

    if matter_path.exists():
        df = pd.read_csv(matter_path)
        if not df.empty:
            toxic = df[df['toxicity'] >= 4].sort_values(by='timestamp_actual', ascending=False).head(10)
            distress_memories = toxic['raw'].tolist()

            for tags in toxic['tags'].dropna():
                tag_list = [t.strip() for t in tags.split(',')]
                crisis_tags.extend([t for t in tag_list if any(word in t.lower() for word in ['crisis', 'fear', 'panic', 'breakdown', 'trauma', 'hurt', 'pain'])])

    prompt = distress_prompt(
        distress_memories=distress_memories[:8],
        crisis_tags=crisis_tags[:10]
    )
    return ollama.chat(prompt, system=DISTRESS_ANALYST, max_tokens=400)


@router.get("/distress-analysis")
async def get_distress_analysis():
    """
    Generate LLM-powered analysis of emotional distress and crisis points.

    Returns an analysis of your most difficult/painful experiences,
    what patterns of distress emerge, and what you might need.
    """
    try:
        stats = await get_pool_stats()

        try:
            state = observe_pool().to_dict()
        except:
            state = {
                "health": "dissociated",
                "matter_count": stats['matter_count'],
                "distress_signals": "Unable to analyze - pool observation failed",
                "contamination": "None detected"
            }

        analysis = generate_distress_analysis(state, stats)

        return {
            "analysis": analysis,
            "raw_signals": state.get('distress_signals', 'None detected'),
            "raw_contamination": state.get('contamination', 'None detected'),
            "generated_at": pd.Timestamp.now().isoformat()
        }

    except Exception as e:
        return {
            "analysis": f"Unable to analyze distress signals: {str(e)}",
            "raw_signals": "Error",
            "raw_contamination": "Error",
            "generated_at": pd.Timestamp.now().isoformat(),
            "error": str(e)
        }
