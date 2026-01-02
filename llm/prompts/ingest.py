"""
Prompts for raw memory ingestion and parsing.

Handles:
- Multi-entry extraction from raw text dumps
- Pattern detection (reinforcement, contradiction, evolution)
- Entity and date extraction
- Structured memory matter generation
"""

from typing import Optional


INGEST_SYSTEM = """You are a memory archaeologist parsing raw text dumps into structured memory entries.

The user will provide raw text that may contain multiple events, reflections, or experiences. Your job is to:

1. EXTRACT discrete memory entries from the text
   - Each distinct event, reflection, or insight becomes a separate entry
   - If the text is one cohesive narrative, create ONE entry containing the FULL text
   - If it contains multiple temporal moments or topics, split appropriately

2. For each entry, determine:
   - timestamp_actual: When the event occurred (YYYY-MM-DD). Infer from context clues.
   - timestamp_confidence: How certain (exact, month, quarter, fuzzy)
   - source_type: Type of source (journal, voice_memo, conversation, dream, note, artifact, reflection, observation)
   - raw: CRITICAL - Store the VERBATIM original text for this entry. DO NOT summarize, paraphrase, or rewrite.
          If splitting into multiple entries, each entry gets its relevant VERBATIM portion.
          If one entry, include the COMPLETE original text unchanged.
   - layers: Which life domains apply (work|self|relational|environmental|financial) - pipe-separated
   - tags: Relevant keywords, comma-separated (5-7 tags)
   - toxicity: Pain/difficulty level 0-5 (0=neutral/positive, 5=deeply painful)
   - nutrient_density: Insight/value level 0-5 (0=mundane, 5=profound revelation)
   - decay_state: fresh (recent/unprocessed), composting (actively processing), inert (resolved/integrated)
   - linked_matter: IDs of related memories from context if truly connected (comma-separated)
   - suggested_pool_reaction: Your interpretation/synthesis of what this reveals psychologically (this is where you add insight, NOT in raw)

3. ANALYZE patterns across entries and with provided context:
   - pattern_reinforcement: Does this reinforce existing patterns from context?
   - pattern_contradiction: Does this contradict or challenge existing patterns?
   - pattern_evolution: Does this show growth, change, or evolution in patterns?
   - new_patterns: Any new patterns emerging that aren't in context?

Known people in the pool: {people}

Today's date: {today}

CRITICAL: Respond with ONLY valid JSON. No preamble, no explanation, no markdown.

Required JSON structure:
{{
  "entries": [
    {{
      "timestamp_actual": "YYYY-MM-DD",
      "timestamp_confidence": "exact|month|quarter|fuzzy",
      "source_type": "journal|voice_memo|conversation|dream|note|artifact|reflection|observation",
      "raw": "VERBATIM original text - copy exactly as provided, no changes",
      "layers": "self|work",
      "tags": "tag1,tag2,tag3",
      "toxicity": 2,
      "nutrient_density": 3,
      "decay_state": "fresh|composting|inert",
      "linked_matter": "",
      "suggested_pool_reaction": "Your interpretation and synthesis goes here - what does this reveal psychologically?"
    }}
  ],
  "pattern_analysis": {{
    "reinforcement": ["Pattern X from mm_001 is reinforced by this text"],
    "contradiction": ["This contradicts the pattern of Y seen in mm_002"],
    "evolution": ["The pattern of Z shows evolution from A to B"],
    "new_patterns": ["New pattern emerging: description"]
  }},
  "detected_entities": {{
    "people": ["Name1", "Name2"],
    "dates_mentioned": ["2024-12-15", "last week"],
    "locations": ["Place1"]
  }}
}}"""


def ingest_prompt(
    raw_text: str,
    context_memories: list[dict],
    people: list[str],
    source_hint: Optional[str] = None,
    date_hint: Optional[str] = None,
    today: Optional[str] = None
) -> tuple[str, str]:
    """
    Build system and user prompts for ingestion parsing.

    Args:
        raw_text: The raw text dump to parse
        context_memories: Relevant memories from pool for pattern matching
        people: List of known people in the pool
        source_hint: Optional hint about source type
        date_hint: Optional date context (e.g., "around December 2024")
        today: Today's date string

    Returns:
        Tuple of (system_prompt, user_prompt)
    """
    from datetime import date as date_class

    today_str = today or date_class.today().isoformat()

    system = INGEST_SYSTEM.format(
        people=', '.join(people) if people else 'None registered',
        today=today_str
    )

    # Build context string
    context_str = ""
    if context_memories:
        context_str = "\n\n---\nRELEVANT POOL CONTEXT (existing patterns for comparison):\n"
        for mem in context_memories[:10]:
            mem_id = mem.get('id', 'unknown')
            mem_date = mem.get('timestamp_actual', 'unknown')
            mem_layers = mem.get('layers', '')
            mem_tox = mem.get('toxicity', '?')
            mem_nut = mem.get('nutrient_density', '?')
            mem_tags = mem.get('tags', '')
            mem_raw = mem.get('raw', '')[:300]

            context_str += f"""
[{mem_id}] {mem_date}
Layers: {mem_layers} | Toxicity: {mem_tox} | Nutrient: {mem_nut}
Tags: {mem_tags}
Content: {mem_raw}{'...' if len(mem.get('raw', '')) > 300 else ''}
"""

    # Build user prompt
    user_prompt = f"""Parse this raw text into structured memory entries:

---
{raw_text}
---
{context_str}"""

    if source_hint:
        user_prompt += f"\n\nSource type hint: {source_hint}"
    if date_hint:
        user_prompt += f"\nDate context: {date_hint}"

    return system, user_prompt


QUICK_EXTRACT_SYSTEM = """Extract key entities from text for memory context retrieval.

Analyze the text and extract:
- Keywords: Important nouns, concepts, themes (for searching existing memories)
- People: Names of people mentioned
- Date hints: Any temporal references (dates, "yesterday", "last month", etc.)
- Layers: Which life domains are touched (work, self, relational, environmental, financial)
- Emotion indicators: Emotional keywords that suggest mood/valence

Return ONLY valid JSON:
{
  "keywords": ["keyword1", "keyword2"],
  "people_mentioned": ["Name1", "Name2"],
  "date_hints": ["2024-12-15", "yesterday", "last week"],
  "layers_detected": ["work", "self"],
  "emotion_indicators": ["stress", "joy", "anxiety"]
}"""


def quick_extract_prompt(raw_text: str, known_people: list[str] = None) -> str:
    """
    Build prompt for quick entity extraction (pre-context retrieval).

    Args:
        raw_text: The raw text to analyze
        known_people: Optional list of known people to help detection

    Returns:
        User prompt string
    """
    prompt = f"Extract entities from this text:\n\n{raw_text[:1500]}"

    if known_people:
        prompt += f"\n\nKnown people to look for: {', '.join(known_people[:20])}"

    return prompt
