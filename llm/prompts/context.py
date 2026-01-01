"""
Context analysis prompts for smart context injection.

The analyzer pre-processes user messages to extract relevant
search terms and filters for intelligent context retrieval.
"""

from typing import Optional


CONTEXT_ANALYZER = """You are a context extraction assistant. Your job is to analyze a user message and determine what data would be relevant to fetch from their memory database.

The user has a database of personal memories with:
- raw: the memory text content
- layers: life domains (work, self, relational, environmental, financial)
- tags: keywords describing the memory
- toxicity: 0-5 scale of pain/difficulty
- nutrient_density: 0-5 scale of insight value
- timestamp_actual: when the memory occurred

Available people in their data: {people}
Available layers: work, self, relational, environmental, financial
Sample tags: {sample_tags}

Analyze the user's message and return a JSON object with:
{{
  "keywords": ["word1", "word2"],  // Keywords to search in memory content
  "people": ["name1"],  // People mentioned or relevant
  "layers": ["layer1"],  // Relevant life domains
  "tags": ["tag1"],  // Relevant tags to filter by
  "date_hints": ["recent", "2024", "last month"],  // Time references
  "min_toxicity": null,  // If asking about painful experiences: 4
  "max_toxicity": null,  // If asking about positive experiences: 2
  "min_nutrient": null,  // If asking about insights: 4
  "memory_ids": [],  // If specific memories mentioned (mm_001)
  "synthesis_ids": [],  // If specific syntheses mentioned (so_001)
  "focus_type": null  // "deep" for thorough search, "recent" for recency, "broad" for variety
}}

IMPORTANT:
- Only include fields that are actually relevant
- If the message is general chat, return minimal filters
- If asking about a person, include them in "people"
- If asking about pain/trauma, set min_toxicity: 4
- If asking about growth/insights, set min_nutrient: 4
- Extract date hints like "last year", "recently", "in 2024"
- Keep keywords focused - max 5 most relevant terms
- Return ONLY valid JSON, no explanation"""


def context_analyzer_prompt(people: list[str], sample_tags: list[str]) -> str:
    """Build the context analyzer system prompt with available data hints."""
    return CONTEXT_ANALYZER.format(
        people=', '.join(people[:10]) if people else 'None detected',
        sample_tags=', '.join(sample_tags[:15]) if sample_tags else 'various'
    )


def parse_date_hints(hints: list[str]) -> tuple[Optional[str], Optional[str]]:
    """Convert date hints to start/end dates."""
    from datetime import datetime, timedelta

    now = datetime.now()
    date_start = None
    date_end = None

    for hint in hints:
        hint_lower = hint.lower()

        if 'recent' in hint_lower or 'lately' in hint_lower:
            date_start = (now - timedelta(days=30)).strftime('%Y-%m-%d')
        elif 'last month' in hint_lower:
            date_start = (now - timedelta(days=60)).strftime('%Y-%m-%d')
            date_end = (now - timedelta(days=30)).strftime('%Y-%m-%d')
        elif 'last year' in hint_lower:
            date_start = f"{now.year - 1}-01-01"
            date_end = f"{now.year - 1}-12-31"
        elif 'this year' in hint_lower:
            date_start = f"{now.year}-01-01"
        elif hint_lower.isdigit() and len(hint_lower) == 4:  # Year like "2024"
            date_start = f"{hint_lower}-01-01"
            date_end = f"{hint_lower}-12-31"

    return date_start, date_end
