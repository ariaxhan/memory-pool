"""
Prompts for synthesis generation and healing pathways.
"""


def get_user_name() -> str:
    """Get user name for prompt injection."""
    try:
        from config import get_prompt_name
        return get_prompt_name()
    except ImportError:
        return "you"


def synthesis_prompt(matter_text: str) -> str:
    """
    Build synthesis prompt from formatted memory matter.

    Args:
        matter_text: Pre-formatted memory matter string with IDs, dates, layers, etc.

    Returns:
        User prompt for synthesis generation
    """
    return f"""Synthesize these memory entries into a single output:

{matter_text}

Extract the core pattern or insight. What medicine, material, fuel, or toxin emerges from this matter?"""


def healing_pathway_prompt(synthesis: dict, source_memories: list[str]) -> str:
    """
    Generate healing pathway prompt for high-toxicity synthesis.

    Args:
        synthesis: Synthesis dict with type, label, description, application
        source_memories: List of raw memory content strings

    Returns:
        User prompt for healing pathway generation
    """
    user = get_user_name()
    memories_text = "\n".join([f"- {mem}" for mem in source_memories[:5]])

    return f"""Help process this difficult synthesis:

Synthesis: {synthesis.get('label', 'Unknown')}
Type: {synthesis.get('type', 'unknown')}
Description: {synthesis.get('description', '')}
Application: {synthesis.get('application', '')}
Concentration: {synthesis.get('concentration', 0)}/5

Source experiences:
{memories_text}

What specific steps can {user} take to metabolize this pain into growth? Consider:
- Immediate actions (today/this week)
- Ongoing practices
- Conversations to have
- Boundaries to set
- Ways to honor what happened while moving forward

Give 3-5 concrete, actionable healing steps. Be specific to this situation, not generic advice."""
