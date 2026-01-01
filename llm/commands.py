"""
Chat command system for slash commands and @ mentions.

Slash commands (/command) perform actions and return results.
@ mentions (@type:value) attach context to the current message.
"""

import re
from typing import Optional, Dict, List, Any, Tuple
from dataclasses import dataclass, field


@dataclass
class ParsedMessage:
    """Result of parsing a chat message for commands and mentions."""
    # Original message
    original: str
    # Message with commands/mentions stripped
    clean_text: str
    # Detected slash command (only first one)
    command: Optional[str] = None
    command_args: List[str] = field(default_factory=list)
    # @ mentions for context attachment
    mentions: Dict[str, List[str]] = field(default_factory=dict)
    # Whether this is a pure command (no conversational text)
    is_command_only: bool = False


# Slash command definitions
COMMANDS = {
    'help': {
        'description': 'Show available commands',
        'usage': '/help',
        'args': [],
    },
    'clear': {
        'description': 'Clear chat history',
        'usage': '/clear',
        'args': [],
    },
    'pool': {
        'description': 'Show current pool state',
        'usage': '/pool',
        'args': [],
    },
    'stats': {
        'description': 'Show memory statistics',
        'usage': '/stats',
        'args': [],
    },
    'memory': {
        'description': 'View a specific memory',
        'usage': '/memory mm_001',
        'args': ['id'],
    },
    'synthesis': {
        'description': 'View a specific synthesis',
        'usage': '/synthesis so_001',
        'args': ['id'],
    },
    'search': {
        'description': 'Search memories by keyword',
        'usage': '/search relationship patterns',
        'args': ['query'],
    },
    'recent': {
        'description': 'Show recent memories',
        'usage': '/recent [count]',
        'args': ['count'],
    },
    'focus': {
        'description': 'Set context filter for conversation',
        'usage': '/focus layer:work OR /focus person:dylan OR /focus tag:crisis',
        'args': ['filter'],
    },
    'unfocus': {
        'description': 'Clear context filters',
        'usage': '/unfocus',
        'args': [],
    },
    'toxic': {
        'description': 'Show high-toxicity memories',
        'usage': '/toxic [count]',
        'args': ['count'],
    },
    'growth': {
        'description': 'Show high-nutrient memories',
        'usage': '/growth [count]',
        'args': ['count'],
    },
    'layers': {
        'description': 'Show layer distribution',
        'usage': '/layers',
        'args': [],
    },
    'people': {
        'description': 'Show people in your memories',
        'usage': '/people',
        'args': [],
    },
    'feed': {
        'description': 'Quick-add a new memory',
        'usage': '/feed [text]',
        'args': ['text'],
    },
}

# @ mention patterns
MENTION_PATTERNS = {
    'memory': r'@(?:mm|memory):(\w+)',      # @mm:001 or @memory:mm_001
    'synthesis': r'@(?:so|synthesis):(\w+)',  # @so:001 or @synthesis:so_001
    'layer': r'@layer:(\w+)',                 # @layer:work
    'person': r'@person:(\w+)',               # @person:dylan
    'tag': r'@tag:([\w-]+)',                  # @tag:crisis
    'toxic': r'@toxic\b',                     # @toxic
    'growth': r'@growth\b',                   # @growth
    'recent': r'@recent\b',                   # @recent
}


def parse_message(message: str) -> ParsedMessage:
    """
    Parse a message for commands and @ mentions.

    Args:
        message: Raw user input

    Returns:
        ParsedMessage with extracted commands and mentions
    """
    result = ParsedMessage(original=message, clean_text=message)

    # Check for slash command at start
    if message.strip().startswith('/'):
        parts = message.strip().split(maxsplit=1)
        cmd = parts[0][1:].lower()  # Remove '/' prefix

        if cmd in COMMANDS:
            result.command = cmd
            if len(parts) > 1:
                # Parse command arguments
                result.command_args = parts[1].split()
            result.clean_text = ''
            result.is_command_only = True
            return result

    # Extract @ mentions
    clean = message
    mentions: Dict[str, List[str]] = {}

    for mention_type, pattern in MENTION_PATTERNS.items():
        matches = re.findall(pattern, message, re.IGNORECASE)
        if matches:
            if mention_type in ['toxic', 'growth', 'recent']:
                # Boolean flags
                mentions[mention_type] = [True]
            else:
                mentions[mention_type] = matches
            # Remove from clean text
            clean = re.sub(pattern, '', clean, flags=re.IGNORECASE)

    result.mentions = mentions
    result.clean_text = clean.strip()
    result.is_command_only = False

    return result


def mentions_to_filters(mentions: Dict[str, List[str]]) -> Dict[str, Any]:
    """
    Convert @ mentions to context filters.

    Args:
        mentions: Dict of mention types to values

    Returns:
        Filter dict for data access
    """
    filters = {}

    if 'memory' in mentions:
        # Normalize IDs
        filters['memory_ids'] = [
            m if m.startswith('mm_') else f'mm_{m}'
            for m in mentions['memory']
        ]

    if 'synthesis' in mentions:
        filters['synthesis_ids'] = [
            s if s.startswith('so_') else f'so_{s}'
            for s in mentions['synthesis']
        ]

    if 'layer' in mentions:
        filters['layer'] = mentions['layer'][0]

    if 'person' in mentions:
        filters['person'] = mentions['person'][0]

    if 'tag' in mentions:
        filters['tags'] = mentions['tag']

    if 'toxic' in mentions:
        filters['min_toxicity'] = 4

    if 'growth' in mentions:
        filters['min_nutrient'] = 4

    if 'recent' in mentions:
        from datetime import datetime, timedelta
        filters['date_start'] = (datetime.now() - timedelta(days=14)).strftime('%Y-%m-%d')

    return filters


def format_help() -> str:
    """Format help text for all commands."""
    lines = ["Available commands:", ""]

    for cmd, info in COMMANDS.items():
        lines.append(f"  {info['usage']}")
        lines.append(f"    {info['description']}")
        lines.append("")

    lines.append("@ Mentions (attach context inline):")
    lines.append("  @mm:001 or @memory:mm_001 - Attach specific memory")
    lines.append("  @so:001 or @synthesis:so_001 - Attach synthesis")
    lines.append("  @layer:work - Filter by layer")
    lines.append("  @person:dylan - Filter by person")
    lines.append("  @tag:crisis - Filter by tag")
    lines.append("  @toxic - Include high-toxicity memories")
    lines.append("  @growth - Include high-nutrient memories")
    lines.append("  @recent - Include only recent memories")

    return '\n'.join(lines)


def format_memory(memory: Dict) -> str:
    """Format a memory for display."""
    return f"""Memory: {memory.get('id', '?')}
Date: {memory.get('timestamp_actual', '?')}
Layers: {memory.get('layers', '?')}
Tags: {memory.get('tags', '')}
Toxicity: {memory.get('toxicity', '?')} | Nutrient: {memory.get('nutrient_density', '?')}

{memory.get('raw', '')}

Pool reaction: {memory.get('pool_reaction', 'None')}"""


def format_synthesis(synthesis: Dict) -> str:
    """Format a synthesis for display."""
    return f"""Synthesis: {synthesis.get('id', '?')}
Type: {synthesis.get('type', '?')}
Label: {synthesis.get('label', '?')}
Concentration: {synthesis.get('concentration', '?')}
Derived from: {synthesis.get('derived_from', '?')}
Harvest date: {synthesis.get('harvest_date', '?')}

Description: {synthesis.get('description', '')}

Application: {synthesis.get('application', '')}"""


def format_pool_state(state: Dict) -> str:
    """Format pool state for display."""
    return f"""Pool State
Health: {state.get('health', 'unknown')}
Matter count: {state.get('matter_count', 0)}
Active synthesis: {state.get('active_synthesis', 'None')}
Distress signals: {state.get('distress_signals', 'None')}
Contamination: {state.get('contamination', 'None')}"""


def format_stats(stats: Dict) -> str:
    """Format statistics for display."""
    lines = [
        f"Total memories: {stats.get('total', 0)}",
        f"Average toxicity: {stats.get('avg_toxicity', 0)}",
        f"Average nutrient: {stats.get('avg_nutrient', 0)}",
        "",
        "Layer distribution:"
    ]

    layers = stats.get('layers', {})
    for layer, count in sorted(layers.items(), key=lambda x: -x[1]):
        lines.append(f"  {layer}: {count}")

    if stats.get('date_range'):
        lines.append("")
        lines.append(f"Date range: {stats['date_range']['earliest']} to {stats['date_range']['latest']}")

    if stats.get('people'):
        lines.append("")
        lines.append(f"People mentioned: {', '.join(stats['people'][:10])}")

    return '\n'.join(lines)


def format_memory_list(memories: List[Dict], title: str = "Memories") -> str:
    """Format a list of memories for display."""
    if not memories:
        return f"{title}: None found"

    lines = [f"{title} ({len(memories)} found):", ""]

    for m in memories[:10]:
        date = m.get('timestamp_actual', '?')
        tox = m.get('toxicity', '?')
        raw = m.get('raw', '')[:80]
        if len(m.get('raw', '')) > 80:
            raw += '...'
        lines.append(f"[{m.get('id')}] {date} (tox:{tox}) - {raw}")

    if len(memories) > 10:
        lines.append(f"... and {len(memories) - 10} more")

    return '\n'.join(lines)
