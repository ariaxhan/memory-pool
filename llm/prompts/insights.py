"""
Prompts for insight generation - health, patterns, actions, and new insight types.

All prompts use {user} placeholder for the configured user name.
"""


def get_user_name() -> str:
    """Get user name for prompt injection."""
    try:
        from config import get_prompt_name
        return get_prompt_name()
    except ImportError:
        return "you"


def health_insight_prompt(memories: list[str], tags: list[str] = None) -> str:
    """
    Build health insight prompt from recent memories.

    Args:
        memories: List of raw memory content strings
        tags: Optional list of tags for context

    Returns:
        User prompt for health insight generation
    """
    user = get_user_name()
    memories_text = "\n".join([f"- {mem}" for mem in memories[:10]])

    return f"""{user}, I'm looking at what you've been experiencing recently:

Recent memories:
{memories_text}

Based on what you're actually going through - the experiences, relationships, and moments you've recorded - what does this tell me about your emotional and mental state right now? What patterns do I see in how you're feeling, what you're struggling with, or what's bringing you joy or pain?

Don't talk about the pool or data structures. Talk about YOU - your emotional reality, your relationships, your inner experience. What's really going on?"""


def pattern_insight_prompt(
    memories: list[str],
    tags: list[str] = None,
    patterns: list[str] = None,
    syntheses: list[str] = None
) -> str:
    """
    Build pattern insight prompt from memories and metadata.

    Args:
        memories: List of raw memory content strings
        tags: List of all tags (for theme detection)
        patterns: List of pattern:* tags specifically
        syntheses: List of synthesis labels

    Returns:
        User prompt for pattern insight generation
    """
    user = get_user_name()
    memories_text = "\n".join([f"- {mem}" for mem in memories[:10]])
    patterns_text = ", ".join(patterns[:5]) if patterns else "none identified yet"
    themes_text = ", ".join(tags[:8]) if tags else "none identified yet"

    return f"""{user}, looking at what you've been experiencing:

Sample of your memories:
{memories_text}

Recurring patterns I see tagged: {patterns_text}
Recurring themes: {themes_text}

What patterns do you see in YOUR LIFE here? Not in the data - in your actual behavior, relationships, choices, reactions. What keeps happening? What cycles are you in? What connects these experiences? What would someone who loves you notice about how you're moving through the world?"""


def action_insight_prompt(
    memories: list[str],
    high_toxicity: list[str] = None,
    syntheses: list[str] = None
) -> str:
    """
    Build action insight prompt for practical recommendations.

    Args:
        memories: List of recent memory content strings
        high_toxicity: List of high-toxicity memory content
        syntheses: List of synthesis descriptions

    Returns:
        User prompt for action insight generation
    """
    user = get_user_name()
    memories_text = "\n".join([f"- {mem}" for mem in memories[:6]])
    toxic_text = "\n".join([f"- {mem}" for mem in (high_toxicity or [])[:3]]) or "None recently"
    syntheses_text = "\n".join([f"- {syn}" for syn in (syntheses or [])[:3]]) or "None yet"

    return f"""{user}, based on what you're actually going through:

Recent experiences:
{memories_text}

Difficult/toxic experiences:
{toxic_text}

Insights you've already extracted:
{syntheses_text}

What should you DO in your actual life right now? Not "add more memories" or "synthesize this" - real actions. Should you reach out to someone? Set a boundary? Change something? Pay attention to something? What concrete steps would help you based on what you're experiencing?

Be specific and direct. Give me 2-3 real actions I can take in my life."""


def distress_prompt(distress_memories: list[str], crisis_tags: list[str] = None) -> str:
    """
    Build distress analysis prompt for crisis/pain focus.

    Args:
        distress_memories: List of high-toxicity memory content
        crisis_tags: List of crisis-related tags

    Returns:
        User prompt for distress analysis
    """
    user = get_user_name()
    distress_text = "\n".join([f"- {mem}" for mem in distress_memories[:8]])
    crisis_themes = ", ".join(set(crisis_tags[:10])) if crisis_tags else "none tagged"

    return f"""{user}, looking at your most difficult moments:

High-distress experiences:
{distress_text}

Crisis themes: {crisis_themes}

What's happening in these moments? What patterns of distress or crisis do you see? What are you going through emotionally? What do you need - not for the pool, but for YOU? What would help?

Be honest about what you see. Don't minimize it."""


# --- NEW INSIGHT PROMPTS ---


def relationship_dynamics_prompt(
    person: str,
    memories: list[dict],
    earliest_date: str = None,
    latest_date: str = None
) -> str:
    """
    Build relationship dynamics prompt for specific person analysis.

    Args:
        person: Name of person to analyze
        memories: List of memory dicts with 'raw', 'timestamp_actual', 'toxicity', 'nutrient_density'
        earliest_date: Earliest memory date
        latest_date: Most recent memory date

    Returns:
        User prompt for relationship dynamics analysis
    """
    user = get_user_name()
    memories_text = "\n".join([
        f"- [{m.get('timestamp_actual', 'unknown')}] (tox:{m.get('toxicity', '?')}/nut:{m.get('nutrient_density', '?')}) {m.get('raw', '')}"
        for m in memories[:15]
    ])

    time_span = ""
    if earliest_date and latest_date:
        time_span = f"Time span: {earliest_date} to {latest_date}"

    return f"""{user}, let's look at your relationship with {person}:

Memories involving {person}:
{memories_text}

{time_span}

What do you see in this relationship? Consider:
- The arc: How has it evolved over time?
- Patterns: What dynamics keep repeating?
- Emotional charge: Where is the toxicity? Where is the nourishment?
- Your role: What part do you play in these patterns?
- What this relationship is teaching you

Be honest about both the light and shadow. What does {person} represent in your life?"""


def cyclical_patterns_prompt(
    month: int,
    month_name: str,
    memories_by_year: dict[int, list[str]]
) -> str:
    """
    Build cyclical patterns prompt for seasonal analysis.

    Args:
        month: Month number (1-12)
        month_name: Month name string
        memories_by_year: Dict of year -> list of memory content strings

    Returns:
        User prompt for cyclical pattern analysis
    """
    user = get_user_name()
    years_text = []
    for year in sorted(memories_by_year.keys()):
        memories = memories_by_year[year]
        mem_text = "\n".join([f"  - {m}" for m in memories[:3]])
        years_text.append(f"{year}:\n{mem_text}")

    all_years = "\n\n".join(years_text) if years_text else "No memories found for this month across years."

    return f"""{user}, let's look at what {month_name} means in your life:

Memories from {month_name} across different years:

{all_years}

What patterns do you see? Consider:
- Recurring themes or events at this time of year
- Emotional patterns that repeat seasonally
- What this month tends to bring up for you
- How you might prepare or what to expect

What is {month_name} teaching you about yourself through its repetition?"""


def layer_imbalance_prompt(
    layer_stats: dict[str, int],
    total_memories: int,
    dominant_layer: str,
    neglected_layers: list[str],
    recent_memories: list[str] = None
) -> str:
    """
    Build layer imbalance prompt for life domain analysis.

    Args:
        layer_stats: Dict of layer -> count
        total_memories: Total memory count
        dominant_layer: Most common layer
        neglected_layers: Layers with lowest representation
        recent_memories: Optional recent memory sample

    Returns:
        User prompt for layer imbalance analysis
    """
    user = get_user_name()
    stats_text = "\n".join([f"- {layer}: {count} memories ({count*100//total_memories}%)"
                           for layer, count in sorted(layer_stats.items(), key=lambda x: -x[1])])

    neglected_text = ", ".join(neglected_layers) if neglected_layers else "none significantly"

    recent_text = ""
    if recent_memories:
        recent_text = f"""

Recent memories sample:
{chr(10).join([f'- {m}' for m in recent_memories[:5]])}"""

    return f"""{user}, let's look at where your attention and energy are going:

Life domain distribution ({total_memories} total memories):
{stats_text}

Dominant focus: {dominant_layer}
Potentially neglected: {neglected_text}
{recent_text}

What does this balance reveal about your life right now? Consider:
- Why might {dominant_layer} be getting so much attention?
- What might be suffering from neglect?
- Is this imbalance intentional or unconscious?
- What would a healthier balance look like for you specifically?
- What small shift could you make this week?

Be specific about what this pattern suggests about your current life situation."""
