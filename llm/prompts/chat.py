"""
Chat prompts and guided prompt templates.
"""

from typing import Optional


# Guided prompt templates with placeholders
GUIDED_PROMPTS = {
    "relationship": {
        "label": "Analyze relationship",
        "description": "Explore patterns with a specific person",
        "template": "Analyze my relationship with {person}. What patterns do you see? How has it evolved?",
        "params": ["person"],
    },
    "time_period": {
        "label": "Explore time period",
        "description": "Understand what was happening during a specific time",
        "template": "What was happening in my life during {period}? What themes emerge from that time?",
        "params": ["period"],
    },
    "layer_focus": {
        "label": "Life domain deep-dive",
        "description": "Explore a specific area of life",
        "template": "What do my {layer} memories reveal about me? What patterns and struggles do you see?",
        "params": ["layer"],
    },
    "toxicity_high": {
        "label": "Process pain",
        "description": "Understand your most difficult experiences",
        "template": "Help me understand my most painful experiences. What do they have in common? What am I carrying?",
        "params": [],
    },
    "growth": {
        "label": "Find growth",
        "description": "See evidence of personal development",
        "template": "Where have I grown the most? Show me evidence from my memories. What progress have I made?",
        "params": [],
    },
    "recurring": {
        "label": "Find patterns",
        "description": "Identify recurring themes",
        "template": "What themes keep appearing in my life? What cycles am I in? What keeps coming back?",
        "params": [],
    },
    "contrast": {
        "label": "Compare periods",
        "description": "Contrast two time periods in your life",
        "template": "Compare {period1} to {period2}. How was I different? What changed?",
        "params": ["period1", "period2"],
    },
    "unprocessed": {
        "label": "Find unprocessed",
        "description": "Identify experiences needing attention",
        "template": "What memories seem unprocessed or unresolved? What am I avoiding or not fully facing?",
        "params": [],
    },
}


def build_chat_context(
    memories: list[dict],
    syntheses: list[dict] = None,
    pool_state: dict = None,
    memory_limit: int = 20
) -> str:
    """
    Build context block for chat conversations.

    Args:
        memories: List of memory dicts with 'raw', 'timestamp_actual', 'toxicity', etc.
        syntheses: Optional list of synthesis dicts
        pool_state: Optional pool state dict
        memory_limit: Max memories to include

    Returns:
        Formatted context string for system prompt injection
    """
    sections = []

    # Memory context
    if memories:
        mem_lines = []
        for m in memories[:memory_limit]:
            date = m.get('timestamp_actual', 'unknown')
            tox = m.get('toxicity', '?')
            nut = m.get('nutrient_density', '?')
            layers = m.get('layers', '')
            raw = m.get('raw', '')[:200]  # Truncate long memories
            mem_lines.append(f"[{date}] layers:{layers} tox:{tox} nut:{nut} | {raw}")

        sections.append(f"""RECENT MEMORIES ({len(memories)} total, showing {min(len(memories), memory_limit)}):
{chr(10).join(mem_lines)}""")

    # Synthesis context
    if syntheses:
        syn_lines = []
        for s in syntheses[:10]:
            syn_type = s.get('type', 'unknown')
            label = s.get('label', 'Untitled')
            desc = s.get('description', '')[:100]
            syn_lines.append(f"[{syn_type}] {label}: {desc}")

        sections.append(f"""RECENT SYNTHESES:
{chr(10).join(syn_lines)}""")

    # Pool state context
    if pool_state:
        health = pool_state.get('health', 'unknown')
        matter_count = pool_state.get('matter_count', 0)
        distress = pool_state.get('distress_signals', 'none')
        sections.append(f"""POOL STATE:
Health: {health}
Matter count: {matter_count}
Distress signals: {distress}""")

    if not sections:
        return "No memory context available."

    return "\n\n".join(sections)


def format_guided_prompt(prompt_key: str, params: dict) -> Optional[str]:
    """
    Format a guided prompt with parameters.

    Args:
        prompt_key: Key from GUIDED_PROMPTS
        params: Dict of parameter values

    Returns:
        Formatted prompt string or None if invalid
    """
    if prompt_key not in GUIDED_PROMPTS:
        return None

    template = GUIDED_PROMPTS[prompt_key]["template"]
    required_params = GUIDED_PROMPTS[prompt_key]["params"]

    # Check all required params are provided
    for param in required_params:
        if param not in params:
            return None

    try:
        return template.format(**params)
    except KeyError:
        return None
