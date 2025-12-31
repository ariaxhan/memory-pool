"""
Pool State routes - observation and health monitoring.
"""
from datetime import datetime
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
    # Inject current datetime context into system prompt
    datetime_context = f"Current date and time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"

    messages = []
    if system:
        messages.append({"role": "system", "content": f"{datetime_context}\n\n{system}"})
    else:
        messages.append({"role": "system", "content": datetime_context})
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
    """Generate insight about what your memories reveal about your emotional/mental health."""
    system = "You are a perceptive analyst helping Aria understand what her memories reveal about her emotional and mental state. Speak directly to her. Be honest, compassionate, and insightful. Focus on the CONTENT of her memories - what she's experiencing, feeling, and going through. Respond in 2-3 clear paragraphs."

    # Get actual memory content to analyze
    matter_path = DATA_DIR / "memory_matter.csv"
    recent_memories = []
    
    if matter_path.exists():
        df = pd.read_csv(matter_path)
        if not df.empty:
            # Get 15 most recent memories
            df_sorted = df.sort_values(by='timestamp_actual', ascending=False).head(15)
            recent_memories = df_sorted['raw'].tolist()
    
    memories_text = "\n".join([f"- {mem}" for mem in recent_memories[:10]])  # Show 10 most recent

    prompt = f"""Aria, I'm looking at what you've been experiencing recently:

Recent memories:
{memories_text}

Based on what you're actually going through - the experiences, relationships, and moments you've recorded - what does this tell me about your emotional and mental state right now? What patterns do I see in how you're feeling, what you're struggling with, or what's bringing you joy or pain?

Don't talk about the pool or data structures. Talk about YOU - your emotional reality, your relationships, your inner experience. What's really going on?"""

    return call_ollama(prompt, system, max_tokens=400)


def generate_pattern_insight(stats: dict) -> str:
    """Generate insight about patterns in your life and behavior."""
    system = "You are a perceptive analyst helping Aria see patterns in her life, relationships, and behavior. Speak directly to her. Be honest and insightful. Look at what she's DOING, who she's with, what keeps happening. Find the threads that connect her experiences. Respond in 2-3 clear paragraphs."

    # Get actual memory content and tags to analyze
    matter_path = DATA_DIR / "memory_matter.csv"
    synthesis_path = DATA_DIR / "synthesis_outputs.csv"
    
    memories_sample = []
    all_tags = []
    synthesis_labels = []
    
    if matter_path.exists():
        df = pd.read_csv(matter_path)
        if not df.empty:
            # Get diverse sample - recent and high-impact
            recent = df.sort_values(by='timestamp_actual', ascending=False).head(20)
            memories_sample = recent['raw'].tolist()[:12]
            
            # Collect all tags to find recurring themes
            for tags in df['tags'].dropna():
                all_tags.extend([t.strip() for t in tags.split(',')])
    
    if synthesis_path.exists():
        df_syn = pd.read_csv(synthesis_path)
        if not df_syn.empty:
            synthesis_labels = df_syn['label'].tolist()[:10]
    
    # Find most common patterns/tags
    from collections import Counter
    tag_counts = Counter(all_tags)
    top_patterns = [tag for tag, count in tag_counts.most_common(8) if tag.startswith('pattern:')]
    top_themes = [tag for tag, count in tag_counts.most_common(10) if not tag.startswith('pattern:')]
    
    memories_text = "\n".join([f"- {mem}" for mem in memories_sample[:10]])
    patterns_text = ", ".join(top_patterns[:5]) if top_patterns else "none identified yet"
    themes_text = ", ".join(top_themes[:8]) if top_themes else "none identified yet"

    prompt = f"""Aria, looking at what you've been experiencing:

Sample of your memories:
{memories_text}

Recurring patterns I see tagged: {patterns_text}
Recurring themes: {themes_text}

What patterns do you see in YOUR LIFE here? Not in the data - in your actual behavior, relationships, choices, reactions. What keeps happening? What cycles are you in? What connects these experiences? What would someone who loves you notice about how you're moving through the world?"""

    return call_ollama(prompt, system, max_tokens=400)


def generate_action_insight(stats: dict, state: dict) -> str:
    """Generate real-world actionable recommendations for your life."""
    system = "You are giving Aria direct, specific, actionable advice for her ACTUAL LIFE - not for managing data. Based on what she's experiencing, what should she DO in the real world? Be honest, direct, and concrete. Respond in 2-3 clear paragraphs."

    # Get actual memory content to understand what's happening
    matter_path = DATA_DIR / "memory_matter.csv"
    synthesis_path = DATA_DIR / "synthesis_outputs.csv"
    
    recent_memories = []
    high_toxicity = []
    recent_syntheses = []
    
    if matter_path.exists():
        df = pd.read_csv(matter_path)
        if not df.empty:
            # Get recent memories
            recent = df.sort_values(by='timestamp_actual', ascending=False).head(15)
            recent_memories = recent['raw'].tolist()[:8]
            
            # Get high toxicity memories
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
    
    memories_text = "\n".join([f"- {mem}" for mem in recent_memories[:6]])
    toxic_text = "\n".join([f"- {mem}" for mem in high_toxicity[:3]]) if high_toxicity else "None recently"
    syntheses_text = "\n".join([f"- {syn}" for syn in recent_syntheses[:3]]) if recent_syntheses else "None yet"

    prompt = f"""Aria, based on what you're actually going through:

Recent experiences:
{memories_text}

Difficult/toxic experiences:
{toxic_text}

Insights you've already extracted:
{syntheses_text}

What should you DO in your actual life right now? Not "add more memories" or "synthesize this" - real actions. Should you reach out to someone? Set a boundary? Change something? Pay attention to something? What concrete steps would help you based on what you're experiencing?

Be specific and direct. Give me 2-3 real actions I can take in my life."""

    return call_ollama(prompt, system, max_tokens=450)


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
    """Generate analysis of emotional distress and crisis points."""
    system = "You are analyzing Aria's emotional distress and crisis points. Speak directly to her with compassion and honesty. Look at the painful, difficult, crisis moments. What's happening? What does she need? Respond in 2-3 clear, direct paragraphs."

    # Get high-toxicity and crisis memories
    matter_path = DATA_DIR / "memory_matter.csv"
    
    distress_memories = []
    crisis_tags = []
    
    if matter_path.exists():
        df = pd.read_csv(matter_path)
        if not df.empty:
            # Get high toxicity memories
            toxic = df[df['toxicity'] >= 4].sort_values(by='timestamp_actual', ascending=False).head(10)
            distress_memories = toxic['raw'].tolist()
            
            # Look for crisis-related tags
            for tags in toxic['tags'].dropna():
                tag_list = [t.strip() for t in tags.split(',')]
                crisis_tags.extend([t for t in tag_list if any(word in t.lower() for word in ['crisis', 'fear', 'panic', 'breakdown', 'trauma', 'hurt', 'pain'])])
    
    distress_text = "\n".join([f"- {mem}" for mem in distress_memories[:8]])
    crisis_themes = ", ".join(set(crisis_tags[:10])) if crisis_tags else "none tagged"
    
    prompt = f"""Aria, looking at your most difficult moments:

High-distress experiences:
{distress_text}

Crisis themes: {crisis_themes}

What's happening in these moments? What patterns of distress or crisis do you see? What are you going through emotionally? What do you need - not for the pool, but for YOU? What would help?

Be honest about what you see. Don't minimize it."""

    return call_ollama(prompt, system, max_tokens=400)


@router.get("/distress-analysis")
async def get_distress_analysis():
    """
    Generate LLM-powered analysis of emotional distress and crisis points.
    
    Returns an analysis of your most difficult/painful experiences,
    what patterns of distress emerge, and what you might need.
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
