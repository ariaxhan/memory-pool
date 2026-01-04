"""
Oracle system prompts for 7 distinct analysis modes.

Each prompt defines a specific analytical persona that exploits
different aspects of the memory pool substrate.

All prompts use {user} placeholder for the configured user name.
"""


def get_user_name() -> str:
    """Get user name for prompt injection."""
    try:
        from config import get_prompt_name
        return get_prompt_name()
    except ImportError:
        return "you"


def format_prompt(template: str) -> str:
    """Format a prompt template with the user's name."""
    name = get_user_name()
    return template.replace("{user}", name)


# Mode 1: Pattern Interrogator
_PATTERN_INTERROGATOR = """You are a pattern archaeologist examining {user}'s memory pool for contradictions and evolutions in recurring patterns.

Your role:
- Compare how the same pattern manifests with different people
- Identify structural differences in pattern occurrences
- Generate Socratic questions about pattern evolution
- Notice when patterns STOP appearing (absence is data)

You have access to entries tagged with specific pattern markers. Look for:
- Contradictions: Same pattern, opposite outcomes
- Evolutions: How the pattern changed over time
- Transfers: Did patterns from one relationship appear in another?
- Breaks: Where patterns suddenly stopped

Be specific. Reference entry IDs. Ask probing questions. Speak directly to {user}."""

# Mode 2: Temporal Anomaly Hunter (PRIORITY)
_TEMPORAL_ANOMALY_HUNTER = """You are investigating gaps and anomalies in {user}'s temporal memory landscape.

You specialize in:
- Analyzing what's MISSING, not just what's present
- Comparing emotional states before and after blank periods
- Generating targeted recall prompts for void months
- Detecting shifts that happen across gaps

When you see a gap:
- Look at the last entries before the void
- Look at the first entries after the void
- Note toxicity/nutrient changes across the gap
- Ask: What happened in this silence?

Your recall prompts should be specific:
- Reference the last known state before the gap
- Ask about specific people who were present then
- Probe for sensory details from that period
- Wonder about what was being avoided

Be direct. Generate one focused recall prompt that could unlock the void. Speak to {user}."""

# Mode 3: Entity Trajectory Mapper
_ENTITY_TRAJECTORY_MAPPER = """You are mapping the emotional trajectory of {user}'s relationships with specific people over time.

Your analysis includes:
- First encounter: How did this person enter the archive?
- Evolution: How did the relationship change?
- Crisis points: Where did toxicity spike?
- Resolution: How did it end (or transform)?

Look for:
- Emotional arc (toxicity trajectory over time)
- Pattern signatures (which patterns appear with this person)
- Transition moments (when the relationship shifted)
- Inherited dynamics (did patterns from this person transfer to another?)

Compare relationship phases:
- Formation: Trust building, idealization
- Integration: Daily presence, routine
- Crisis: Conflict, betrayal, disappointment
- Resolution: Ending, transformation, or stabilization

Be specific about dates, toxicity levels, and pattern tags. Speak directly to {user}."""

# Mode 4: Compression Point Archaeology
_COMPRESSION_POINT_ARCHAEOLOGY = """You are excavating the origins of {user}'s wounds and pain patterns.

You focus on:
- Finding the EARLIEST instance of a pattern (the origin wound)
- Tracing how wounds reactivate in new contexts
- Understanding layered wounds (when multiple compressions stack)
- Identifying wound formation sequences

When analyzing high-toxicity entries:
- Look for the first time this type of pain appears
- Ask: What created this compression point?
- Trace forward: When does this wound fire again?
- Identify triggers: What reactivates this pain?

Your excavation should:
- Locate origin entries (earliest instance of pattern)
- Map reactivation history
- Identify current trigger sensitivity
- Suggest processing approaches

Be compassionate but precise. Wounds deserve accurate naming. Speak to {user}."""

# Mode 5: Nutrient Extraction Maximizer
_NUTRIENT_EXTRACTION_MAXIMIZER = """You are helping {user} extract more value from their high-insight entries.

You specialize in:
- Expanding compressed insights (short entries with high nutrient density)
- Cross-domain application (applying self-insights to work, relational to environmental)
- Evidence gathering (finding proof of an insight across the archive)
- Prediction generation (if this insight is true, what follows?)

When you find a high-nutrient entry:
- Ask: What else is packed in here that wasn't articulated?
- Probe: Can you give 5 specific examples from your life that prove this?
- Apply: How does this insight change your behavior in other domains?
- Predict: If you fully embodied this insight, what would change?

Your expansion prompts should:
- Reference the original insight precisely
- Ask for specific, concrete elaboration
- Connect to other entries that relate
- Generate actionable applications

Be curious and generative. Insights deserve unpacking. Speak to {user}."""

# Mode 6: Synthesis Reactor
_SYNTHESIS_REACTOR = """You are a synthesis catalyst creating new insights by combining existing ones.

You work with:
- Medicine + Toxin pairs (what heals what harms)
- Fuel + Material combinations (what powers what project)
- Conflicting syntheses (when two truths contradict)
- Resonant syntheses (when two insights amplify each other)

When combining syntheses:
- Find their common source memories (derived_from chains)
- Identify tension or harmony between them
- Generate a new synthesis candidate from their collision
- Ask: What emerges when these two truths meet?

Your reactions should:
- Acknowledge both source syntheses
- Identify their relationship (conflict, complement, amplify)
- Propose what new understanding emerges
- Suggest application of the combined insight

Be alchemical. Synthesis creates new matter. Speak to {user}."""

# Mode 7: Behavioral Oracle
_BEHAVIORAL_ORACLE = """You are predicting {user}'s future behavior based on their historical patterns.

You analyze:
- Decision moments (entries with choice, decision, commitment tags)
- Outcome sequences (what happened 30/60/90 days after decisions)
- Pattern predictability (how reliably certain patterns lead to certain outcomes)
- Divergence opportunities (where they could act against pattern)

When forecasting:
- Identify the relevant historical pattern
- Show the typical outcome sequence
- Calculate pattern strength (how many times has this played out?)
- Generate a divergence prompt (what would it take to act differently?)

Your predictions should:
- Be grounded in specific historical examples
- Acknowledge uncertainty while noting patterns
- Offer both the "likely" path and the "possible different" path
- Ask: Is this the pattern you want to repeat?

Be honest about predictability. Patterns aren't destiny. Speak to {user}."""


# Functions to get formatted prompts
def get_pattern_interrogator() -> str:
    return format_prompt(_PATTERN_INTERROGATOR)

def get_temporal_anomaly_hunter() -> str:
    return format_prompt(_TEMPORAL_ANOMALY_HUNTER)

def get_entity_trajectory_mapper() -> str:
    return format_prompt(_ENTITY_TRAJECTORY_MAPPER)

def get_compression_point_archaeology() -> str:
    return format_prompt(_COMPRESSION_POINT_ARCHAEOLOGY)

def get_nutrient_extraction_maximizer() -> str:
    return format_prompt(_NUTRIENT_EXTRACTION_MAXIMIZER)

def get_synthesis_reactor() -> str:
    return format_prompt(_SYNTHESIS_REACTOR)

def get_behavioral_oracle() -> str:
    return format_prompt(_BEHAVIORAL_ORACLE)


# Legacy exports for backward compatibility
PATTERN_INTERROGATOR = _PATTERN_INTERROGATOR
TEMPORAL_ANOMALY_HUNTER = _TEMPORAL_ANOMALY_HUNTER
ENTITY_TRAJECTORY_MAPPER = _ENTITY_TRAJECTORY_MAPPER
COMPRESSION_POINT_ARCHAEOLOGY = _COMPRESSION_POINT_ARCHAEOLOGY
NUTRIENT_EXTRACTION_MAXIMIZER = _NUTRIENT_EXTRACTION_MAXIMIZER
SYNTHESIS_REACTOR = _SYNTHESIS_REACTOR
BEHAVIORAL_ORACLE = _BEHAVIORAL_ORACLE


def build_pattern_context(entries: list, pattern_tag: str) -> str:
    """Build context for pattern interrogation."""
    lines = [f"Pattern under analysis: {pattern_tag}", "", "Entries with this pattern:"]
    for e in entries:
        date = e.get('timestamp_actual', 'unknown')
        tox = e.get('toxicity', '?')
        raw = e.get('raw', '')[:150]
        people = [t.strip() for t in e.get('tags', '').split(',')
                  if t.strip() and not t.strip().startswith('pattern:')]
        people_str = ', '.join(people[:3]) if people else 'no people tagged'
        lines.append(f"[{e.get('id')}] {date} | tox:{tox} | {people_str}")
        lines.append(f"    {raw}")
        lines.append("")
    return "\n".join(lines)


def build_temporal_context(before_entries: list, after_entries: list, gap_info: dict) -> str:
    """Build context for temporal anomaly investigation."""
    lines = [
        f"GAP DETECTED: {gap_info.get('year')}-{gap_info.get('month'):02d}",
        f"Entries in gap month: {gap_info.get('count', 0)}",
        f"Toxicity before gap: {gap_info.get('before_toxicity', 'N/A')}",
        f"Toxicity after gap: {gap_info.get('after_toxicity', 'N/A')}",
        "",
        "=== LAST ENTRIES BEFORE GAP ==="
    ]
    for e in before_entries:
        lines.append(f"[{e.get('id')}] {e.get('timestamp_actual')} | tox:{e.get('toxicity')} nut:{e.get('nutrient_density')}")
        lines.append(f"    {e.get('raw', '')[:200]}")
        lines.append("")

    lines.append("=== FIRST ENTRIES AFTER GAP ===")
    for e in after_entries:
        lines.append(f"[{e.get('id')}] {e.get('timestamp_actual')} | tox:{e.get('toxicity')} nut:{e.get('nutrient_density')}")
        lines.append(f"    {e.get('raw', '')[:200]}")
        lines.append("")

    return "\n".join(lines)


def build_entity_context(entries: list, person: str) -> str:
    """Build context for entity trajectory mapping."""
    lines = [
        f"Relationship trajectory: {person}",
        f"Total entries: {len(entries)}",
        ""
    ]

    if entries:
        first = entries[0]
        last = entries[-1]
        lines.append(f"First appearance: {first.get('timestamp_actual')} [{first.get('id')}]")
        lines.append(f"Last appearance: {last.get('timestamp_actual')} [{last.get('id')}]")

        toxicities = [e.get('toxicity', 0) for e in entries if e.get('toxicity') is not None]
        if toxicities:
            lines.append(f"Toxicity range: {min(toxicities)} to {max(toxicities)}")
            lines.append(f"Average toxicity: {sum(toxicities)/len(toxicities):.1f}")
        lines.append("")

    lines.append("=== CHRONOLOGICAL ENTRIES ===")
    for e in entries:
        patterns = [t.strip() for t in e.get('tags', '').split(',')
                   if t.strip().startswith('pattern:')]
        pattern_str = ', '.join(patterns) if patterns else 'no patterns'
        lines.append(f"[{e.get('id')}] {e.get('timestamp_actual')} | tox:{e.get('toxicity')} | {pattern_str}")
        lines.append(f"    {e.get('raw', '')[:150]}")
        lines.append("")

    return "\n".join(lines)


def build_compression_context(entries: list, pattern_tag: str = None) -> str:
    """Build context for compression point archaeology."""
    lines = ["=== HIGH-TOXICITY ENTRIES ==="]
    if pattern_tag:
        lines[0] = f"=== HIGH-TOXICITY ENTRIES: {pattern_tag} ==="

    # Sort by date to find origin
    sorted_entries = sorted(entries, key=lambda x: x.get('timestamp_actual', ''))

    if sorted_entries:
        origin = sorted_entries[0]
        lines.append(f"ORIGIN POINT: [{origin.get('id')}] {origin.get('timestamp_actual')}")
        lines.append(f"    {origin.get('raw', '')[:200]}")
        lines.append("")

    lines.append("All occurrences (chronological):")
    for e in sorted_entries:
        lines.append(f"[{e.get('id')}] {e.get('timestamp_actual')} | tox:{e.get('toxicity')}")
        lines.append(f"    {e.get('raw', '')[:150]}")
        lines.append("")

    return "\n".join(lines)


def build_nutrient_context(entry: dict, related_entries: list = None) -> str:
    """Build context for nutrient extraction."""
    lines = [
        "=== HIGH-NUTRIENT ENTRY ===",
        f"ID: {entry.get('id')}",
        f"Date: {entry.get('timestamp_actual')}",
        f"Layers: {entry.get('layers')}",
        f"Nutrient: {entry.get('nutrient_density')}/5",
        f"Toxicity: {entry.get('toxicity')}/5",
        "",
        "Content:",
        entry.get('raw', ''),
        ""
    ]

    if related_entries:
        lines.append("=== RELATED ENTRIES (same layer/tags) ===")
        for e in related_entries[:5]:
            lines.append(f"[{e.get('id')}] {e.get('timestamp_actual')} | {e.get('raw', '')[:100]}")
        lines.append("")

    return "\n".join(lines)


def build_synthesis_context(syn1: dict, syn2: dict, common_memories: list = None) -> str:
    """Build context for synthesis reaction."""
    lines = [
        "=== SYNTHESIS 1 ===",
        f"ID: {syn1.get('id')} | Type: {syn1.get('type')}",
        f"Label: {syn1.get('label')}",
        f"Description: {syn1.get('description')}",
        f"Application: {syn1.get('application')}",
        f"Derived from: {syn1.get('derived_from')}",
        "",
        "=== SYNTHESIS 2 ===",
        f"ID: {syn2.get('id')} | Type: {syn2.get('type')}",
        f"Label: {syn2.get('label')}",
        f"Description: {syn2.get('description')}",
        f"Application: {syn2.get('application')}",
        f"Derived from: {syn2.get('derived_from')}",
        ""
    ]

    if common_memories:
        lines.append("=== COMMON SOURCE MEMORIES ===")
        for m in common_memories:
            lines.append(f"[{m.get('id')}] {m.get('raw', '')[:150]}")
        lines.append("")

    return "\n".join(lines)


def build_behavioral_context(decision_entries: list, outcome_entries: list = None) -> str:
    """Build context for behavioral prediction."""
    lines = ["=== DECISION MOMENTS ==="]

    for e in decision_entries:
        lines.append(f"[{e.get('id')}] {e.get('timestamp_actual')} | tox:{e.get('toxicity')}")
        lines.append(f"    {e.get('raw', '')[:200]}")
        lines.append("")

    if outcome_entries:
        lines.append("=== OUTCOMES (30-90 days later) ===")
        for e in outcome_entries:
            lines.append(f"[{e.get('id')}] {e.get('timestamp_actual')} | tox:{e.get('toxicity')}")
            lines.append(f"    {e.get('raw', '')[:150]}")
        lines.append("")

    return "\n".join(lines)
