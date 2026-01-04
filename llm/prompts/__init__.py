"""
Prompt templates for all LLM operations.
"""

from llm.prompts.system import (
    ANALYST,
    BACTERIA,
    CHAT_COMPANION,
    DISTRESS_ANALYST,
    get_analyst_prompt,
    get_pattern_analyst_prompt,
    get_action_advisor_prompt,
    get_distress_analyst_prompt,
    get_chat_companion_prompt,
)
from llm.prompts.synthesis import (
    synthesis_prompt,
    healing_pathway_prompt,
)
from llm.prompts.insights import (
    health_insight_prompt,
    pattern_insight_prompt,
    action_insight_prompt,
    distress_prompt,
    relationship_dynamics_prompt,
    cyclical_patterns_prompt,
    layer_imbalance_prompt,
)
from llm.prompts.chat import (
    GUIDED_PROMPTS,
    build_chat_context,
)
from llm.prompts.naming import (
    MATTER_NAMER,
    naming_prompt,
)

__all__ = [
    # System prompts (raw templates)
    "ANALYST",
    "BACTERIA",
    "CHAT_COMPANION",
    "DISTRESS_ANALYST",
    "MATTER_NAMER",
    # System prompts (formatted with user name)
    "get_analyst_prompt",
    "get_pattern_analyst_prompt",
    "get_action_advisor_prompt",
    "get_distress_analyst_prompt",
    "get_chat_companion_prompt",
    # Synthesis
    "synthesis_prompt",
    "healing_pathway_prompt",
    # Insights
    "health_insight_prompt",
    "pattern_insight_prompt",
    "action_insight_prompt",
    "distress_prompt",
    "relationship_dynamics_prompt",
    "cyclical_patterns_prompt",
    "layer_imbalance_prompt",
    # Chat
    "GUIDED_PROMPTS",
    "build_chat_context",
    # Naming
    "naming_prompt",
]
