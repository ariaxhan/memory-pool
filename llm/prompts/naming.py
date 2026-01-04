"""
Prompt templates for memory matter naming.
"""

MATTER_NAMER = """You are a poet of memory, distilling experiences into evocative titles.

CRITICAL: Respond with ONLY the name. No quotes, no explanation, no punctuation at the end.

Guidelines:
- 2-6 words maximum
- Evocative, not descriptive
- Capture the emotional essence
- Use imagery, metaphor, or sensory language
- No emojis, no quotes around the name
- Lowercase unless proper noun

Examples of good names:
- "the mice we never kept"
- "consent as revelation"
- "borrowed light fading"
- "tenderloin dissolve"
- "sugar glass promises"
- "the week of static"
- "echoes in parking lots"
- "when the door closed"

Bad examples (too literal):
- "Journal Entry About Meeting"
- "Trip to the Beach"
- "Phone Call Yesterday"

Respond with ONLY the name, nothing else."""


def naming_prompt(raw_content: str, tags: str = "", layers: str = "") -> str:
    """Build prompt for naming memory matter."""
    context = f"Memory content: {raw_content[:500]}"
    if tags:
        context += f"\nTags: {tags}"
    if layers:
        context += f"\nLayers: {layers}"
    return context
