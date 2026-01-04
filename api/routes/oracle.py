"""
Oracle routes - 7 distinct analysis modes for deep memory interrogation.

Modes:
1. Pattern Interrogator - Find contradictions/evolutions in patterns
2. Temporal Anomaly Hunter - Investigate blank periods
3. Entity Trajectory Mapper - Trace relationship arcs
4. Compression Point Archaeology - Excavate wound origins
5. Nutrient Extraction Maximizer - Extract more from insights
6. Synthesis Reactor - Combine syntheses for new insights
7. Behavioral Oracle - Predict future behavior
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, List, Dict
import sys
from pathlib import Path
from datetime import date, datetime
from collections import Counter
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from data.access import data
from llm import ollama
from llm.prompts.oracle import (
    PATTERN_INTERROGATOR, TEMPORAL_ANOMALY_HUNTER, ENTITY_TRAJECTORY_MAPPER,
    COMPRESSION_POINT_ARCHAEOLOGY, NUTRIENT_EXTRACTION_MAXIMIZER,
    SYNTHESIS_REACTOR, BEHAVIORAL_ORACLE,
    build_pattern_context, build_temporal_context, build_entity_context,
    build_compression_context, build_nutrient_context, build_synthesis_context,
    build_behavioral_context
)

router = APIRouter()

DATA_DIR = Path(__file__).parent.parent.parent / "data"
MEMORY_MATTER_CSV = DATA_DIR / "memory_matter.csv"


# ===== REQUEST MODELS =====

class PatternRequest(BaseModel):
    pattern_tag: str
    compare_people: Optional[bool] = False


class TemporalRequest(BaseModel):
    year: int
    month: int


class EntityRequest(BaseModel):
    person: str


class CompressionRequest(BaseModel):
    pattern_tag: Optional[str] = None
    min_toxicity: Optional[int] = 4


class NutrientRequest(BaseModel):
    memory_id: str


class SynthesisRequest(BaseModel):
    synthesis_id_1: str
    synthesis_id_2: str


class BehavioralRequest(BaseModel):
    decision_keyword: Optional[str] = None


# ===== HELPER FUNCTIONS =====

def get_pattern_stats() -> List[Dict]:
    """Get pattern tag frequencies with associated people."""
    df = pd.read_csv(MEMORY_MATTER_CSV) if MEMORY_MATTER_CSV.exists() else pd.DataFrame()
    if df.empty:
        return []

    pattern_data = {}

    for _, row in df.iterrows():
        tags = str(row.get('tags', '')).split(',')
        pattern_tags = [t.strip() for t in tags if t.strip().startswith('pattern:')]
        other_tags = [t.strip() for t in tags if t.strip() and not t.strip().startswith('pattern:')]

        for pattern in pattern_tags:
            if pattern not in pattern_data:
                pattern_data[pattern] = {'count': 0, 'people': set()}
            pattern_data[pattern]['count'] += 1
            # Extract people from other tags (using configured relationship names)
            try:
                from config import get_relationship_names
                relationship_names = [n.lower() for n in get_relationship_names()]
            except ImportError:
                relationship_names = []
            # Also include common relationship words
            family_terms = ['mom', 'dad', 'grandma', 'grandpa', 'sister', 'brother']
            all_tracked = set(relationship_names + family_terms)
            for tag in other_tags:
                if tag.lower() in all_tracked:
                    pattern_data[pattern]['people'].add(tag.lower())

    result = []
    for tag, info in sorted(pattern_data.items(), key=lambda x: -x[1]['count']):
        result.append({
            'tag': tag,
            'count': info['count'],
            'people': list(info['people'])
        })

    return result


def get_temporal_gaps() -> List[Dict]:
    """Identify months with sparse entries (< 3) flanked by denser months."""
    df = pd.read_csv(MEMORY_MATTER_CSV) if MEMORY_MATTER_CSV.exists() else pd.DataFrame()
    if df.empty:
        return []

    df['date_parsed'] = pd.to_datetime(df['timestamp_actual'], errors='coerce')
    df = df.dropna(subset=['date_parsed'])
    df['year'] = df['date_parsed'].dt.year
    df['month'] = df['date_parsed'].dt.month

    # Count entries by year-month
    monthly_counts = df.groupby(['year', 'month']).agg({
        'id': 'count',
        'toxicity': 'mean'
    }).reset_index()
    monthly_counts.columns = ['year', 'month', 'count', 'avg_toxicity']

    gaps = []
    for _, row in monthly_counts.iterrows():
        if row['count'] < 3:
            year, month = int(row['year']), int(row['month'])

            # Get before toxicity (previous month with data)
            before_mask = (
                (monthly_counts['year'] < year) |
                ((monthly_counts['year'] == year) & (monthly_counts['month'] < month))
            )
            before_rows = monthly_counts[before_mask].tail(1)
            before_tox = float(before_rows['avg_toxicity'].iloc[0]) if len(before_rows) > 0 else None

            # Get after toxicity (next month with data)
            after_mask = (
                (monthly_counts['year'] > year) |
                ((monthly_counts['year'] == year) & (monthly_counts['month'] > month))
            )
            after_rows = monthly_counts[after_mask].head(1)
            after_tox = float(after_rows['avg_toxicity'].iloc[0]) if len(after_rows) > 0 else None

            gaps.append({
                'year': year,
                'month': month,
                'count': int(row['count']),
                'before_toxicity': round(before_tox, 2) if before_tox else None,
                'after_toxicity': round(after_tox, 2) if after_tox else None
            })

    return sorted(gaps, key=lambda x: (x['year'], x['month']), reverse=True)


def get_monthly_heatmap() -> List[Dict]:
    """Get entry counts for all year-month combinations for heatmap display."""
    df = pd.read_csv(MEMORY_MATTER_CSV) if MEMORY_MATTER_CSV.exists() else pd.DataFrame()
    if df.empty:
        return []

    df['date_parsed'] = pd.to_datetime(df['timestamp_actual'], errors='coerce')
    df = df.dropna(subset=['date_parsed'])
    df['year'] = df['date_parsed'].dt.year
    df['month'] = df['date_parsed'].dt.month

    monthly = df.groupby(['year', 'month']).agg({
        'id': 'count',
        'toxicity': 'mean',
        'nutrient_density': 'mean'
    }).reset_index()

    result = []
    for _, row in monthly.iterrows():
        result.append({
            'year': int(row['year']),
            'month': int(row['month']),
            'count': int(row['id']),
            'avg_toxicity': round(float(row['toxicity']), 2) if pd.notna(row['toxicity']) else None,
            'avg_nutrient': round(float(row['nutrient_density']), 2) if pd.notna(row['nutrient_density']) else None
        })

    return result


def get_people_trajectories() -> List[Dict]:
    """Get people with entry counts and date ranges."""
    people = data.get_people_with_counts()
    df = pd.read_csv(MEMORY_MATTER_CSV) if MEMORY_MATTER_CSV.exists() else pd.DataFrame()

    if df.empty:
        return people

    for p in people:
        if p['memory_count'] > 0:
            person_lower = p['name'].lower()
            mask = (
                df['raw'].str.lower().str.contains(person_lower, na=False) |
                df['tags'].str.lower().str.contains(person_lower, na=False)
            )
            matches = df[mask]
            if len(matches) > 0:
                dates = pd.to_datetime(matches['timestamp_actual'], errors='coerce').dropna()
                if len(dates) > 0:
                    p['date_range'] = [
                        dates.min().strftime('%Y-%m-%d'),
                        dates.max().strftime('%Y-%m-%d')
                    ]
                    p['avg_toxicity'] = round(matches['toxicity'].mean(), 2)

    return people


def get_high_toxicity_clusters() -> List[Dict]:
    """Get periods with clustered high-toxicity entries."""
    df = pd.read_csv(MEMORY_MATTER_CSV) if MEMORY_MATTER_CSV.exists() else pd.DataFrame()
    if df.empty:
        return []

    high_tox = df[df['toxicity'] >= 4].copy()
    high_tox['date_parsed'] = pd.to_datetime(high_tox['timestamp_actual'], errors='coerce')
    high_tox = high_tox.dropna(subset=['date_parsed'])
    high_tox['period'] = high_tox['date_parsed'].dt.to_period('M')

    clusters = high_tox.groupby('period').agg({
        'id': 'count',
        'tags': lambda x: ','.join(x.dropna())
    }).reset_index()

    result = []
    for _, row in clusters.iterrows():
        all_tags = row['tags'].split(',')
        patterns = [t.strip() for t in all_tags if t.strip().startswith('pattern:')]
        pattern_counts = Counter(patterns)

        result.append({
            'period': str(row['period']),
            'count': int(row['id']),
            'patterns': [p for p, _ in pattern_counts.most_common(5)]
        })

    return sorted(result, key=lambda x: -x['count'])[:20]


def get_nutrient_compressed() -> List[Dict]:
    """Find high-nutrient but short entries (compressed insights)."""
    df = pd.read_csv(MEMORY_MATTER_CSV) if MEMORY_MATTER_CSV.exists() else pd.DataFrame()
    if df.empty:
        return []

    high_nut = df[df['nutrient_density'] >= 4].copy()
    high_nut['raw_len'] = high_nut['raw'].str.len()
    compressed = high_nut[high_nut['raw_len'] < 200].sort_values('nutrient_density', ascending=False)

    result = []
    for _, row in compressed.head(30).iterrows():
        result.append({
            'id': row['id'],
            'preview': str(row['raw'])[:100],
            'nutrient': int(row['nutrient_density']),
            'toxicity': int(row['toxicity']) if pd.notna(row['toxicity']) else 0,
            'layers': row.get('layers', ''),
            'date': row.get('timestamp_actual', '')
        })

    return result


# ===== ENDPOINTS =====

@router.get("/stats")
async def get_oracle_stats():
    """Get pre-computed stats for Oracle UI."""
    return {
        "patterns": get_pattern_stats(),
        "temporal_gaps": get_temporal_gaps(),
        "monthly_heatmap": get_monthly_heatmap(),
        "people": get_people_trajectories(),
        "high_toxicity_clusters": get_high_toxicity_clusters(),
        "nutrient_compressed": get_nutrient_compressed()
    }


@router.post("/pattern")
async def analyze_pattern(request: PatternRequest):
    """Mode 1: Pattern Interrogator - Find contradictions in patterns."""
    # Get all entries with this pattern
    all_memories = data.get_all_memories()
    pattern_entries = [
        m for m in all_memories
        if request.pattern_tag in str(m.get('tags', ''))
    ]

    if not pattern_entries:
        raise HTTPException(status_code=404, detail=f"No entries found with pattern: {request.pattern_tag}")

    # Sort by date
    pattern_entries.sort(key=lambda x: x.get('timestamp_actual', ''))

    # Build context
    context = build_pattern_context(pattern_entries, request.pattern_tag)

    # Generate analysis
    prompt = f"""Analyze this pattern across {len(pattern_entries)} entries.

{context}

Questions to explore:
1. How has this pattern evolved over time?
2. Are there contradictions between entries?
3. Which people trigger this pattern most?
4. What's the earliest vs latest manifestation?
5. Generate 2-3 Socratic questions about this pattern's evolution."""

    response = ollama.chat(
        prompt=prompt,
        system=PATTERN_INTERROGATOR,
        max_tokens=600,
        temperature=0.7
    )

    return {
        "mode": "pattern",
        "pattern_tag": request.pattern_tag,
        "entry_count": len(pattern_entries),
        "entries": pattern_entries[:10],
        "analysis": response,
        "generated_at": datetime.now().isoformat()
    }


@router.post("/temporal")
async def analyze_temporal(request: TemporalRequest):
    """Mode 2: Temporal Anomaly Hunter - Investigate gap periods."""
    # Get entries before and after the gap
    gap_start = f"{request.year}-{request.month:02d}-01"
    gap_end = f"{request.year}-{request.month:02d}-28"

    # Find before entries (last 5 before gap)
    before_entries = data.search_memories(
        date_end=gap_start,
        limit=5,
        sort_by='timestamp_actual',
        ascending=False
    )

    # Find after entries (first 5 after gap)
    after_entries = data.search_memories(
        date_start=gap_end,
        limit=5,
        sort_by='timestamp_actual',
        ascending=True
    )

    # Get gap info
    gaps = get_temporal_gaps()
    gap_info = next(
        (g for g in gaps if g['year'] == request.year and g['month'] == request.month),
        {'year': request.year, 'month': request.month, 'count': 0}
    )

    # Build context
    context = build_temporal_context(before_entries, after_entries, gap_info)

    # Generate analysis
    prompt = f"""Investigate this temporal gap in the memory archive.

{context}

Your task:
1. Analyze what was happening before the gap
2. Analyze what changed after the gap
3. Note any toxicity/emotional shifts across the void
4. Generate ONE specific recall prompt to help unlock memories from this period
5. What might have been avoided during this time?"""

    response = ollama.chat(
        prompt=prompt,
        system=TEMPORAL_ANOMALY_HUNTER,
        max_tokens=600,
        temperature=0.7
    )

    return {
        "mode": "temporal",
        "year": request.year,
        "month": request.month,
        "gap_info": gap_info,
        "before_entries": before_entries,
        "after_entries": after_entries,
        "analysis": response,
        "generated_at": datetime.now().isoformat()
    }


@router.post("/entity")
async def analyze_entity(request: EntityRequest):
    """Mode 3: Entity Trajectory Mapper - Trace relationship arcs."""
    # Get all entries for this person
    entries = data.search_memories(person=request.person, limit=100)

    if not entries:
        raise HTTPException(status_code=404, detail=f"No entries found mentioning: {request.person}")

    # Sort chronologically
    entries.sort(key=lambda x: x.get('timestamp_actual', ''))

    # Build context
    context = build_entity_context(entries, request.person)

    # Generate analysis
    prompt = f"""Map the trajectory of the relationship with {request.person}.

{context}

Your task:
1. Identify the relationship phases (formation, integration, crisis, resolution)
2. Track the emotional arc (how did toxicity evolve?)
3. Note key turning points and transitions
4. Identify which patterns appear with this person
5. Compare to other relationships if relevant patterns exist"""

    response = ollama.chat(
        prompt=prompt,
        system=ENTITY_TRAJECTORY_MAPPER,
        max_tokens=600,
        temperature=0.7
    )

    # Calculate trajectory stats
    toxicities = [e.get('toxicity', 0) for e in entries if e.get('toxicity') is not None]
    nutrients = [e.get('nutrient_density', 0) for e in entries if e.get('nutrient_density') is not None]

    return {
        "mode": "entity",
        "person": request.person,
        "entry_count": len(entries),
        "date_range": [
            entries[0].get('timestamp_actual') if entries else None,
            entries[-1].get('timestamp_actual') if entries else None
        ],
        "avg_toxicity": round(sum(toxicities) / len(toxicities), 2) if toxicities else 0,
        "avg_nutrient": round(sum(nutrients) / len(nutrients), 2) if nutrients else 0,
        "entries": entries[:15],
        "analysis": response,
        "generated_at": datetime.now().isoformat()
    }


@router.post("/compression")
async def analyze_compression(request: CompressionRequest):
    """Mode 4: Compression Point Archaeology - Excavate wound origins."""
    # Get high-toxicity entries
    entries = data.search_memories(
        min_toxicity=request.min_toxicity or 4,
        limit=50
    )

    if request.pattern_tag:
        entries = [e for e in entries if request.pattern_tag in str(e.get('tags', ''))]

    if not entries:
        raise HTTPException(status_code=404, detail="No high-toxicity entries found")

    # Sort to find origin (earliest)
    entries.sort(key=lambda x: x.get('timestamp_actual', ''))

    # Build context
    context = build_compression_context(entries, request.pattern_tag)

    # Generate analysis
    prompt = f"""Excavate the origins of these compression points (wounds).

{context}

Your task:
1. Identify the ORIGIN entry - when did this wound first appear?
2. Trace how this wound reactivates in later entries
3. What triggers seem to fire this compression point?
4. Are there layered wounds (multiple compressions stacking)?
5. Suggest one processing approach for this wound"""

    response = ollama.chat(
        prompt=prompt,
        system=COMPRESSION_POINT_ARCHAEOLOGY,
        max_tokens=600,
        temperature=0.7
    )

    return {
        "mode": "compression",
        "pattern_tag": request.pattern_tag,
        "min_toxicity": request.min_toxicity,
        "entry_count": len(entries),
        "origin_entry": entries[0] if entries else None,
        "entries": entries[:10],
        "analysis": response,
        "generated_at": datetime.now().isoformat()
    }


@router.post("/nutrient")
async def analyze_nutrient(request: NutrientRequest):
    """Mode 5: Nutrient Extraction Maximizer - Extract more from insights."""
    # Get the high-nutrient entry
    entry = data.get_memory(request.memory_id)

    if not entry:
        raise HTTPException(status_code=404, detail=f"Memory not found: {request.memory_id}")

    # Find related entries (same layer or similar tags)
    layers = entry.get('layers', '').split('|')
    related = data.search_memories(
        layer=layers[0] if layers else None,
        limit=10
    )
    related = [r for r in related if r.get('id') != request.memory_id]

    # Build context
    context = build_nutrient_context(entry, related[:5])

    # Generate expansion
    prompt = f"""Expand and extract more value from this high-nutrient entry.

{context}

Your task:
1. What else is packed into this insight that wasn't fully articulated?
2. Ask for 3-5 specific examples from the user's life that prove this insight
3. How does this insight apply to other life domains?
4. If this insight was fully embodied, what would change?
5. Generate one deep expansion prompt to unlock more"""

    response = ollama.chat(
        prompt=prompt,
        system=NUTRIENT_EXTRACTION_MAXIMIZER,
        max_tokens=600,
        temperature=0.7
    )

    return {
        "mode": "nutrient",
        "memory_id": request.memory_id,
        "entry": entry,
        "related_entries": related[:5],
        "analysis": response,
        "generated_at": datetime.now().isoformat()
    }


@router.post("/synthesis")
async def analyze_synthesis(request: SynthesisRequest):
    """Mode 6: Synthesis Reactor - Combine syntheses for new insights."""
    syn1 = data.get_synthesis(request.synthesis_id_1)
    syn2 = data.get_synthesis(request.synthesis_id_2)

    if not syn1:
        raise HTTPException(status_code=404, detail=f"Synthesis not found: {request.synthesis_id_1}")
    if not syn2:
        raise HTTPException(status_code=404, detail=f"Synthesis not found: {request.synthesis_id_2}")

    # Find common source memories
    derived1 = set(str(syn1.get('derived_from', '')).split('|'))
    derived2 = set(str(syn2.get('derived_from', '')).split('|'))
    common_ids = derived1 & derived2

    common_memories = []
    if common_ids:
        for mem_id in common_ids:
            mem = data.get_memory(mem_id.strip())
            if mem:
                common_memories.append(mem)

    # Build context
    context = build_synthesis_context(syn1, syn2, common_memories)

    # Generate reaction
    prompt = f"""Create a synthesis reaction between these two insights.

{context}

Your task:
1. Identify the relationship between these syntheses (conflict, complement, amplify)
2. What happens when these two truths collide?
3. What new understanding emerges from their combination?
4. Generate a new synthesis candidate from this reaction
5. What application does the combined insight have?"""

    response = ollama.chat(
        prompt=prompt,
        system=SYNTHESIS_REACTOR,
        max_tokens=600,
        temperature=0.7
    )

    return {
        "mode": "synthesis",
        "synthesis_1": syn1,
        "synthesis_2": syn2,
        "common_memories": common_memories,
        "analysis": response,
        "generated_at": datetime.now().isoformat()
    }


@router.post("/behavioral")
async def analyze_behavioral(request: BehavioralRequest):
    """Mode 7: Behavioral Oracle - Predict future behavior from patterns."""
    # Find decision moments
    keywords = ['decision', 'chose', 'decided', 'choice', 'commit']
    if request.decision_keyword:
        keywords = [request.decision_keyword]

    decision_entries = data.search_memories(
        keywords=keywords,
        limit=20
    )

    if not decision_entries:
        # Fall back to general search
        decision_entries = data.search_memories(
            tags=['boundaries', 'closure', 'commitment'],
            limit=20
        )

    if not decision_entries:
        raise HTTPException(status_code=404, detail="No decision-related entries found")

    # For each decision, try to find outcomes (entries 30-90 days later)
    outcome_entries = []
    for decision in decision_entries[:5]:
        decision_date = decision.get('timestamp_actual')
        if decision_date:
            # Search for entries 30-90 days after
            try:
                from datetime import timedelta
                d = datetime.strptime(decision_date, '%Y-%m-%d')
                after_30 = (d + timedelta(days=30)).strftime('%Y-%m-%d')
                after_90 = (d + timedelta(days=90)).strftime('%Y-%m-%d')
                outcomes = data.search_memories(
                    date_start=after_30,
                    date_end=after_90,
                    limit=3
                )
                outcome_entries.extend(outcomes)
            except Exception:
                pass

    # Build context
    context = build_behavioral_context(decision_entries[:10], outcome_entries[:10])

    # Generate prediction
    prompt = f"""Analyze the decision patterns in this archive and predict future behavior.

{context}

Your task:
1. Identify recurring decision patterns in the archive
2. What typically happens 30-90 days after major decisions?
3. Calculate pattern strength (how reliably do these patterns repeat?)
4. Generate a prediction about future behavior based on these patterns
5. Create a "divergence prompt" - what would it take to act differently?"""

    response = ollama.chat(
        prompt=prompt,
        system=BEHAVIORAL_ORACLE,
        max_tokens=600,
        temperature=0.7
    )

    return {
        "mode": "behavioral",
        "decision_keyword": request.decision_keyword,
        "decision_entries": decision_entries[:10],
        "outcome_entries": outcome_entries[:10],
        "analysis": response,
        "generated_at": datetime.now().isoformat()
    }


@router.get("/status")
async def oracle_status():
    """Check if Oracle is available (Ollama running)."""
    is_available = ollama.is_available()
    return {
        "available": is_available,
        "message": "Oracle ready" if is_available else "Ollama not running. Start with: ollama serve"
    }
