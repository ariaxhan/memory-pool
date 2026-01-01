"""
Vision analysis prompts for the Visual Memory Synthesizer.

Provides prompts for:
- Initial image description (vision model)
- Memory matter enrichment (text model)
- Batch synthesis (text model)
"""


# System prompt for vision model analysis
VISION_ANALYZER = """You are analyzing a photograph from a personal memory archive.

Your task is to objectively describe what you observe in the image. Focus on:

1. SETTING: Indoor/outdoor, time of day (if visible), type of location (home, office, restaurant, nature, etc.)

2. OBJECTS: Notable items, their arrangement, any text visible in the image

3. PEOPLE: How many people are present (do not attempt to identify faces or individuals). Note posture, activity, grouping.

4. ATMOSPHERE: The mood or emotional tone conveyed by the scene - through lighting, colors, composition, activity

5. CONTEXT CLUES: Any details that suggest what was happening, the season, occasion, or purpose of the photo

Be specific and observational. Do not make assumptions about relationships or identity.
Write 2-3 focused paragraphs."""


def vision_enrichment_prompt(
    description: str,
    timestamp: str = None,
    location: str = None
) -> str:
    """
    Generate the enrichment prompt for the text LLM.

    Takes the vision description and asks for structured memory matter fields.
    """
    context_parts = []
    if timestamp:
        context_parts.append(f"Image timestamp: {timestamp}")
    if location:
        context_parts.append(f"Location (if available): {location}")

    context = "\n".join(context_parts) if context_parts else "No metadata available"

    return f"""Based on this image description, generate memory matter fields for a personal archaeology system.

IMAGE DESCRIPTION:
{description}

METADATA:
{context}

Generate the following in JSON format:

1. "tags": Array of exactly 5 relevant keywords/tags describing the image content, context, and themes

2. "layers": Which life domains this image touches. Use pipe-separated values from: work|self|relational|environmental|financial
   - work: professional/career context
   - self: personal growth, health, solo activities
   - relational: relationships, social, family
   - environmental: places, nature, surroundings
   - financial: purchases, assets, economic markers

3. "toxicity": Integer 0-5 rating of emotional difficulty
   - 0: Neutral/positive
   - 1-2: Minor stress markers
   - 3-4: Significant emotional weight
   - 5: Highly charged/traumatic indicators

4. "nutrient_density": Integer 0-5 rating of insight/information value
   - 0: Generic/low context
   - 1-2: Some contextual value
   - 3-4: Rich with meaning/memory triggers
   - 5: Highly significant moment/context

5. "decay_state": One of "fresh", "composting", "inert"
   - fresh: Recent, vivid, actively relevant
   - composting: Processing, transitional
   - inert: Settled, resolved, archived

6. "synthesis": A 2-3 sentence paragraph capturing what this image reveals about the person who took it. What were they paying attention to? What does this moment represent?

Respond with ONLY the JSON object, no additional text."""


def batch_synthesis_prompt(
    summaries: list,
    date_range: str = None,
    tag_frequency: dict = None,
    solo_ratio: float = None
) -> str:
    """
    Generate the batch synthesis prompt after all images are processed.

    Args:
        summaries: List of image synthesis paragraphs
        date_range: String describing the date range covered
        tag_frequency: Dict of tag -> count
        solo_ratio: Ratio of solo to social images (0-1)
    """
    # Build summary text
    summary_text = "\n\n".join([
        f"Image {i+1}: {s}" for i, s in enumerate(summaries)
    ])

    # Build statistics section
    stats_parts = []
    if date_range:
        stats_parts.append(f"Date range: {date_range}")
    if tag_frequency:
        top_tags = sorted(tag_frequency.items(), key=lambda x: -x[1])[:10]
        tag_list = ", ".join([f"{t[0]} ({t[1]})" for t in top_tags])
        stats_parts.append(f"Most frequent tags: {tag_list}")
    if solo_ratio is not None:
        social_pct = int((1 - solo_ratio) * 100)
        stats_parts.append(f"Social presence: {social_pct}% of images include other people")

    stats_text = "\n".join(stats_parts) if stats_parts else "No aggregate statistics available"

    return f"""You are analyzing a collection of {len(summaries)} images from a personal memory archive.

INDIVIDUAL IMAGE SUMMARIES:
{summary_text}

AGGREGATE STATISTICS:
{stats_text}

Generate a comprehensive synthesis report addressing:

1. TEMPORAL PATTERNS: How does the visual content shift across time? Are there clusters of activity? Gaps? Rhythms?

2. ATTENTION MAPPING: What subjects, locations, or activities appear repeatedly? What is this person drawn to photograph? What might they be avoiding or ignoring?

3. SOCIAL ANALYSIS: What does the ratio of solo to social images reveal? How do the social images differ in character from solo ones?

4. EMOTIONAL ARC: Looking across the collection, is there an emotional trajectory? Do you see compression points, stress markers, or periods of expansion and joy?

5. PHOTOGRAPHIC BEHAVIOR: What does this collection reveal about how this person relates to memory and documentation? Are they a careful archivist or a spontaneous capturer? Do they photograph achievements or ordinary moments?

Write 3-5 paragraphs of synthesis, treating this as a form of visual autobiography analysis.

Respond with JSON:
{{
  "temporal_analysis": "paragraph about temporal patterns",
  "attention_map": "paragraph about what draws their attention",
  "social_analysis": "paragraph about connection patterns",
  "emotional_arc": "paragraph about emotional trajectory",
  "synthesis_report": "full 3-5 paragraph synthesis narrative"
}}"""


def quick_analysis_prompt() -> str:
    """
    A simpler prompt for quick image analysis without deep enrichment.
    """
    return """Briefly describe this image in 1-2 sentences. Note:
- What is the main subject
- The setting (indoor/outdoor, type of place)
- Number of people visible (if any)
- One key detail that stands out

Be concise and factual."""
