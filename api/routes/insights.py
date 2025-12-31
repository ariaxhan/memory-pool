"""
Advanced insights routes - relationship dynamics, cyclical patterns, layer analysis, healing pathways.
"""
import calendar
from fastapi import APIRouter, HTTPException
from typing import Optional
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from llm import ollama
from llm.prompts.system import (
    RELATIONSHIP_ANALYST,
    CYCLICAL_ANALYST,
    LAYER_ANALYST,
    HEALING_GUIDE,
)
from llm.prompts.insights import (
    relationship_dynamics_prompt,
    cyclical_patterns_prompt,
    layer_imbalance_prompt,
)
from llm.prompts.synthesis import healing_pathway_prompt
import pandas as pd

router = APIRouter()

DATA_DIR = Path(__file__).parent.parent.parent / "data"


@router.get("/relationships/{person}")
async def analyze_relationship(person: str):
    """
    Generate LLM-powered analysis of relationship dynamics with a specific person.

    Analyzes all memories mentioning the person to identify:
    - Relationship arc over time
    - Attachment patterns
    - Recurring dynamics
    - Emotional charge (toxicity vs nourishment)
    """
    matter_path = DATA_DIR / "memory_matter.csv"

    if not matter_path.exists():
        raise HTTPException(status_code=404, detail="No memory data found")

    df = pd.read_csv(matter_path)
    if df.empty:
        raise HTTPException(status_code=404, detail="No memories found")

    # Search for person in raw content and tags (case-insensitive)
    person_lower = person.lower()
    mask = (
        df['raw'].str.lower().str.contains(person_lower, na=False) |
        df['tags'].str.lower().str.contains(person_lower, na=False)
    )
    related = df[mask].sort_values(by='timestamp_actual', ascending=True)

    if related.empty:
        return {
            "person": person,
            "analysis": f"No memories found mentioning '{person}'. Try a different name or check spelling.",
            "memory_count": 0,
            "generated_at": pd.Timestamp.now().isoformat()
        }

    # Build memory list for prompt
    memories = [
        {
            "raw": row['raw'],
            "timestamp_actual": row['timestamp_actual'],
            "toxicity": row.get('toxicity', 0),
            "nutrient_density": row.get('nutrient_density', 0),
        }
        for _, row in related.iterrows()
    ]

    earliest = related['timestamp_actual'].min()
    latest = related['timestamp_actual'].max()

    prompt = relationship_dynamics_prompt(
        person=person,
        memories=memories[:15],
        earliest_date=earliest,
        latest_date=latest
    )

    analysis = ollama.chat(prompt, system=RELATIONSHIP_ANALYST, max_tokens=500)

    return {
        "person": person,
        "analysis": analysis,
        "memory_count": len(related),
        "date_range": {"earliest": earliest, "latest": latest},
        "avg_toxicity": float(round(related['toxicity'].mean(), 2)),
        "avg_nutrient": float(round(related['nutrient_density'].mean(), 2)),
        "generated_at": pd.Timestamp.now().isoformat()
    }


@router.get("/relationships")
async def list_people():
    """
    List all people mentioned in memories (extracted from tags).

    Returns names that appear to be people based on tag patterns.
    """
    matter_path = DATA_DIR / "memory_matter.csv"

    if not matter_path.exists():
        return {"people": []}

    df = pd.read_csv(matter_path)
    if df.empty:
        return {"people": []}

    # Extract all tags and find ones that look like names
    all_tags = []
    for tags in df['tags'].dropna():
        all_tags.extend([t.strip() for t in tags.split(',')])

    # Filter to tags that might be names (capitalized, not pattern: prefixed)
    from collections import Counter
    tag_counts = Counter(all_tags)

    potential_names = [
        {"name": tag, "count": count}
        for tag, count in tag_counts.most_common(50)
        if tag and tag[0].isupper() and not tag.startswith('pattern:') and len(tag) > 2
    ]

    return {"people": potential_names}


@router.get("/cycles")
async def analyze_cyclical_patterns(month: Optional[int] = None):
    """
    Generate LLM-powered analysis of cyclical/seasonal patterns.

    If month is provided (1-12), analyzes that specific month across all years.
    If not provided, uses the current month.
    """
    import datetime

    if month is None:
        month = datetime.datetime.now().month

    if month < 1 or month > 12:
        raise HTTPException(status_code=400, detail="Month must be between 1 and 12")

    month_name = calendar.month_name[month]
    matter_path = DATA_DIR / "memory_matter.csv"

    if not matter_path.exists():
        raise HTTPException(status_code=404, detail="No memory data found")

    df = pd.read_csv(matter_path)
    if df.empty:
        raise HTTPException(status_code=404, detail="No memories found")

    # Parse dates and filter to the target month
    df['date_parsed'] = pd.to_datetime(df['timestamp_actual'], errors='coerce')
    df['month'] = df['date_parsed'].dt.month
    df['year'] = df['date_parsed'].dt.year

    month_memories = df[df['month'] == month].sort_values(by='timestamp_actual')

    if month_memories.empty:
        return {
            "month": month,
            "month_name": month_name,
            "analysis": f"No memories found for {month_name}. You may need more data across different times of year.",
            "memory_count": 0,
            "generated_at": pd.Timestamp.now().isoformat()
        }

    # Group by year
    memories_by_year = {}
    for year in sorted(month_memories['year'].unique()):
        year_mems = month_memories[month_memories['year'] == year]['raw'].tolist()
        if year_mems:
            memories_by_year[int(year)] = year_mems[:5]  # Max 5 per year

    prompt = cyclical_patterns_prompt(
        month=month,
        month_name=month_name,
        memories_by_year=memories_by_year
    )

    analysis = ollama.chat(prompt, system=CYCLICAL_ANALYST, max_tokens=500)

    return {
        "month": month,
        "month_name": month_name,
        "analysis": analysis,
        "memory_count": len(month_memories),
        "years_covered": list(memories_by_year.keys()),
        "generated_at": pd.Timestamp.now().isoformat()
    }


@router.get("/layer-analysis")
async def analyze_layer_imbalance():
    """
    Generate LLM-powered analysis of life domain (layer) balance.

    Analyzes the distribution of memories across layers:
    - work, self, relational, environmental, financial

    Identifies imbalances and what they might reveal about your life focus.
    """
    matter_path = DATA_DIR / "memory_matter.csv"

    if not matter_path.exists():
        raise HTTPException(status_code=404, detail="No memory data found")

    df = pd.read_csv(matter_path)
    if df.empty:
        raise HTTPException(status_code=404, detail="No memories found")

    # Count layer occurrences
    layer_counts = {"work": 0, "self": 0, "relational": 0, "environmental": 0, "financial": 0}

    for layers in df['layers'].dropna():
        for layer in layers.split('|'):
            layer = layer.strip().lower()
            if layer in layer_counts:
                layer_counts[layer] += 1

    total = sum(layer_counts.values())
    if total == 0:
        return {
            "analysis": "No layer data found in memories.",
            "layer_stats": layer_counts,
            "generated_at": pd.Timestamp.now().isoformat()
        }

    # Find dominant and neglected layers
    sorted_layers = sorted(layer_counts.items(), key=lambda x: -x[1])
    dominant = sorted_layers[0][0]
    neglected = [layer for layer, count in sorted_layers if count < total * 0.1]

    # Get recent memories for context
    recent = df.sort_values(by='timestamp_actual', ascending=False).head(10)
    recent_memories = recent['raw'].tolist()

    prompt = layer_imbalance_prompt(
        layer_stats=layer_counts,
        total_memories=total,
        dominant_layer=dominant,
        neglected_layers=neglected,
        recent_memories=recent_memories[:5]
    )

    analysis = ollama.chat(prompt, system=LAYER_ANALYST, max_tokens=500)

    return {
        "analysis": analysis,
        "layer_stats": layer_counts,
        "total_memories": total,
        "dominant_layer": dominant,
        "neglected_layers": neglected,
        "percentages": {k: round(v / total * 100, 1) for k, v in layer_counts.items()},
        "generated_at": pd.Timestamp.now().isoformat()
    }


@router.get("/synthesis/{synthesis_id}/healing")
async def get_healing_pathway(synthesis_id: str):
    """
    Generate LLM-powered healing pathway for a specific synthesis.

    Especially useful for high-toxicity or 'toxin' type syntheses.
    Provides specific, actionable steps for processing and healing.
    """
    synthesis_path = DATA_DIR / "synthesis_outputs.csv"
    matter_path = DATA_DIR / "memory_matter.csv"

    if not synthesis_path.exists():
        raise HTTPException(status_code=404, detail="No synthesis data found")

    syn_df = pd.read_csv(synthesis_path)
    synthesis = syn_df[syn_df['id'] == synthesis_id]

    if synthesis.empty:
        raise HTTPException(status_code=404, detail=f"Synthesis '{synthesis_id}' not found")

    syn_row = synthesis.iloc[0].to_dict()

    # Get source memories
    source_memories = []
    if matter_path.exists() and pd.notna(syn_row.get('derived_from')):
        matter_df = pd.read_csv(matter_path)
        source_ids = syn_row['derived_from'].split('|')
        sources = matter_df[matter_df['id'].isin(source_ids)]
        source_memories = sources['raw'].tolist()

    prompt = healing_pathway_prompt(
        synthesis=syn_row,
        source_memories=source_memories
    )

    healing = ollama.chat(prompt, system=HEALING_GUIDE, max_tokens=600)

    return {
        "synthesis_id": synthesis_id,
        "synthesis_type": syn_row.get('type', 'unknown'),
        "synthesis_label": syn_row.get('label', 'Unknown'),
        "concentration": syn_row.get('concentration', 0),
        "healing_pathway": healing,
        "source_memory_count": len(source_memories),
        "generated_at": pd.Timestamp.now().isoformat()
    }
