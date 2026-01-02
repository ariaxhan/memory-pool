"""
Memory matter naming using LLM.
"""

from llm.client import ollama
from llm.prompts.naming import MATTER_NAMER, naming_prompt


def generate_matter_name(
    raw_content: str,
    tags: str = "",
    layers: str = "",
    fallback: str = "unnamed matter"
) -> str:
    """
    Generate an evocative name for memory matter using LLM.

    Args:
        raw_content: The raw memory content
        tags: Comma-separated tags
        layers: Pipe-separated layers
        fallback: Fallback name if LLM fails

    Returns:
        Generated name string
    """
    if not ollama.is_available():
        return fallback

    try:
        prompt = naming_prompt(raw_content, tags, layers)
        response = ollama.chat(
            prompt,
            system=MATTER_NAMER,
            max_tokens=50,
            temperature=0.8  # Higher creativity for evocative names
        )

        # Clean up response
        name = response.strip().strip('"\'').strip()

        # Validate reasonable length
        if len(name) < 2 or len(name) > 100:
            return fallback

        return name

    except Exception as e:
        print(f"[naming] Failed to generate name: {e}")
        return fallback
