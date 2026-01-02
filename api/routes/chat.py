"""
Chat routes - conversational interface with memory context.

Supports:
- Smart context injection (LLM analyzes message to find relevant memories)
- Slash commands (/help, /search, /memory, etc.)
- @ mentions (@person:dylan, @layer:work, @toxic, etc.)
- Persistent focus filters for conversations
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, List, Dict
import sys
import json
from pathlib import Path
from datetime import date

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from llm import ollama
from llm.prompts.system import CHAT_COMPANION
from llm.prompts.chat import GUIDED_PROMPTS, build_chat_context, format_guided_prompt
from llm.prompts.context import context_analyzer_prompt, parse_date_hints
from llm.commands import (
    parse_message, mentions_to_filters, format_help,
    format_memory, format_synthesis, format_pool_state,
    format_stats, format_memory_list, COMMANDS
)
from data.access import data
from operations import observe_pool, feed_memory
from models import TimestampConfidence, DecayState
import pandas as pd

router = APIRouter()

# Session-level focus filters (in-memory, per-session)
# In production, this would be stored in a session store
_session_focus: Dict[str, Dict] = {}


class ChatMessage(BaseModel):
    role: str  # "user" or "assistant"
    content: str


class ChatRequest(BaseModel):
    messages: List[ChatMessage]
    context_filter: Optional[Dict] = None
    memory_limit: Optional[int] = 20
    session_id: Optional[str] = "default"
    smart_context: Optional[bool] = True  # Enable LLM context analysis


class GuidedPromptRequest(BaseModel):
    params: Dict[str, str] = {}


class FeedRequest(BaseModel):
    raw: str
    layers: Optional[str] = "self"
    tags: Optional[str] = ""
    toxicity: Optional[int] = 2
    nutrient_density: Optional[int] = 3


def get_session_focus(session_id: str) -> Dict:
    """Get focus filters for a session."""
    return _session_focus.get(session_id, {})


def set_session_focus(session_id: str, focus: Dict) -> None:
    """Set focus filters for a session."""
    _session_focus[session_id] = focus


def clear_session_focus(session_id: str) -> None:
    """Clear focus filters for a session."""
    if session_id in _session_focus:
        del _session_focus[session_id]


def analyze_message_context(message: str) -> Dict:
    """
    Use LLM to analyze message and extract relevant context filters.

    Returns filter dict for smart memory retrieval.
    """
    # Get data stats for context hints
    stats = data.get_memory_stats()

    # Build analyzer prompt
    system = context_analyzer_prompt(
        people=stats.get('people', []),
        sample_tags=stats.get('tags', [])
    )

    try:
        response = ollama.chat(
            prompt=f"Analyze this message: {message}",
            system=system,
            max_tokens=300,
            temperature=0.3,
            json_mode=True
        )

        # Parse JSON response
        analysis = json.loads(response)
        return analysis
    except (json.JSONDecodeError, Exception):
        # Fallback to no filters
        return {}


def build_smart_context(
    analysis: Dict,
    mention_filters: Dict,
    session_focus: Dict,
    memory_limit: int = 20
) -> tuple[List[Dict], List[Dict], str]:
    """
    Build context based on analysis, mentions, and focus.

    Returns (memories, syntheses, context_string)
    """
    # Merge filters: mentions > analysis > session focus
    filters = {**session_focus}

    # Apply analysis filters
    if analysis.get('keywords'):
        filters['keywords'] = analysis['keywords']
    if analysis.get('people'):
        filters['person'] = analysis['people'][0]
    if analysis.get('layers'):
        filters['layer'] = analysis['layers'][0]
    if analysis.get('tags'):
        filters['tags'] = analysis['tags']
    if analysis.get('min_toxicity'):
        filters['min_toxicity'] = analysis['min_toxicity']
    if analysis.get('max_toxicity'):
        filters['max_toxicity'] = analysis['max_toxicity']
    if analysis.get('min_nutrient'):
        filters['min_nutrient'] = analysis['min_nutrient']

    # Parse date hints
    if analysis.get('date_hints'):
        date_start, date_end = parse_date_hints(analysis['date_hints'])
        if date_start:
            filters['date_start'] = date_start
        if date_end:
            filters['date_end'] = date_end

    # Override with explicit mentions
    filters.update(mention_filters)

    # Fetch specific memories if IDs provided
    memory_ids = filters.pop('memory_ids', None)
    synthesis_ids = filters.pop('synthesis_ids', None)

    # Search memories - use semantic search when keywords/natural language present
    keywords = filters.get('keywords')
    if keywords and not memory_ids:
        # Use semantic search for natural language queries
        try:
            memories = data.semantic_search(
                query=' '.join(keywords) if isinstance(keywords, list) else str(keywords),
                limit=memory_limit,
                layer=filters.get('layer'),
                min_toxicity=filters.get('min_toxicity'),
                max_toxicity=filters.get('max_toxicity'),
                min_nutrient=filters.get('min_nutrient'),
                date_start=filters.get('date_start'),
                date_end=filters.get('date_end')
            )
        except Exception:
            # Fallback to keyword search
            memories = data.search_memories(
                keywords=keywords,
                layer=filters.get('layer'),
                tags=filters.get('tags'),
                person=filters.get('person'),
                date_start=filters.get('date_start'),
                date_end=filters.get('date_end'),
                min_toxicity=filters.get('min_toxicity'),
                max_toxicity=filters.get('max_toxicity'),
                min_nutrient=filters.get('min_nutrient'),
                limit=memory_limit
            )
    else:
        # Standard search for filtered/ID-based queries
        memories = data.search_memories(
            keywords=keywords,
            layer=filters.get('layer'),
            tags=filters.get('tags'),
            person=filters.get('person'),
            date_start=filters.get('date_start'),
            date_end=filters.get('date_end'),
            min_toxicity=filters.get('min_toxicity'),
            max_toxicity=filters.get('max_toxicity'),
            min_nutrient=filters.get('min_nutrient'),
            ids=memory_ids,
            limit=memory_limit
        )

    # Search syntheses
    syntheses = data.search_syntheses(
        keywords=filters.get('keywords'),
        ids=synthesis_ids,
        limit=10
    )

    # Get pool state
    pool_state = data.get_current_pool_state()

    # Build context string
    context = build_chat_context(
        memories=memories,
        syntheses=syntheses,
        pool_state=pool_state,
        memory_limit=memory_limit
    )

    return memories, syntheses, context


def handle_command(command: str, args: List[str], session_id: str) -> Dict:
    """
    Handle a slash command and return response.

    Returns dict with 'response' and optional 'data' fields.
    """
    if command == 'help':
        return {'response': format_help(), 'type': 'command'}

    elif command == 'clear':
        return {'response': 'Chat cleared.', 'type': 'clear'}

    elif command == 'pool':
        try:
            state = observe_pool()
            return {'response': format_pool_state(state.to_dict()), 'type': 'command'}
        except Exception:
            state = data.get_current_pool_state()
            return {'response': format_pool_state(state), 'type': 'command'}

    elif command == 'stats':
        stats = data.get_memory_stats()
        return {'response': format_stats(stats), 'type': 'command'}

    elif command == 'memory':
        if not args:
            return {'response': 'Usage: /memory mm_001', 'type': 'error'}
        memory_id = args[0]
        if not memory_id.startswith('mm_'):
            memory_id = f'mm_{memory_id}'
        memory = data.get_memory(memory_id)
        if not memory:
            return {'response': f'Memory {memory_id} not found', 'type': 'error'}
        return {'response': format_memory(memory), 'type': 'command', 'data': memory}

    elif command == 'synthesis':
        if not args:
            return {'response': 'Usage: /synthesis so_001', 'type': 'error'}
        syn_id = args[0]
        if not syn_id.startswith('so_'):
            syn_id = f'so_{syn_id}'
        syn = data.get_synthesis(syn_id)
        if not syn:
            return {'response': f'Synthesis {syn_id} not found', 'type': 'error'}
        return {'response': format_synthesis(syn), 'type': 'command', 'data': syn}

    elif command == 'search':
        if not args:
            return {'response': 'Usage: /search [keywords]', 'type': 'error'}
        keywords = args
        memories = data.search_memories(keywords=keywords, limit=10)
        return {
            'response': format_memory_list(memories, f"Search: {' '.join(keywords)}"),
            'type': 'command',
            'data': memories
        }

    elif command == 'recent':
        count = int(args[0]) if args and args[0].isdigit() else 10
        memories = data.search_memories(limit=count)
        return {
            'response': format_memory_list(memories, "Recent memories"),
            'type': 'command',
            'data': memories
        }

    elif command == 'toxic':
        count = int(args[0]) if args and args[0].isdigit() else 10
        memories = data.search_memories(min_toxicity=4, limit=count)
        return {
            'response': format_memory_list(memories, "High-toxicity memories"),
            'type': 'command',
            'data': memories
        }

    elif command == 'growth':
        count = int(args[0]) if args and args[0].isdigit() else 10
        memories = data.search_memories(min_nutrient=4, limit=count)
        return {
            'response': format_memory_list(memories, "High-nutrient memories"),
            'type': 'command',
            'data': memories
        }

    elif command == 'layers':
        stats = data.get_memory_stats()
        layers = stats.get('layers', {})
        lines = ["Layer distribution:"]
        for layer, count in sorted(layers.items(), key=lambda x: -x[1]):
            lines.append(f"  {layer}: {count}")
        return {'response': '\n'.join(lines), 'type': 'command'}

    elif command == 'people':
        stats = data.get_memory_stats()
        people = stats.get('people', [])
        return {
            'response': f"People in your memories:\n  {', '.join(people) if people else 'None detected'}",
            'type': 'command'
        }

    elif command == 'focus':
        if not args:
            current = get_session_focus(session_id)
            if current:
                return {
                    'response': f"Current focus: {current}",
                    'type': 'command'
                }
            return {'response': 'No focus set. Usage: /focus layer:work', 'type': 'command'}

        # Parse focus filter
        focus_str = ' '.join(args)
        parts = focus_str.split(':')
        if len(parts) != 2:
            return {'response': 'Usage: /focus layer:work OR /focus person:dylan', 'type': 'error'}

        focus_type, focus_value = parts[0].lower(), parts[1]
        focus = {}
        if focus_type in ['layer', 'layers']:
            focus['layer'] = focus_value
        elif focus_type in ['person', 'people']:
            focus['person'] = focus_value
        elif focus_type in ['tag', 'tags']:
            focus['tags'] = [focus_value]
        else:
            return {'response': f'Unknown focus type: {focus_type}', 'type': 'error'}

        set_session_focus(session_id, focus)
        return {'response': f'Focus set: {focus}', 'type': 'command'}

    elif command == 'unfocus':
        clear_session_focus(session_id)
        return {'response': 'Focus cleared.', 'type': 'command'}

    elif command == 'feed':
        if not args:
            return {'response': 'Usage: /feed [memory text]', 'type': 'error'}
        raw_text = ' '.join(args)
        try:
            memory = feed_memory(
                timestamp_actual=date.today(),
                timestamp_confidence=TimestampConfidence.EXACT,
                source_type='chat',
                raw=raw_text,
                layers='self',
                tags='quick-capture',
                toxicity=2,
                nutrient_density=3,
                decay_state=DecayState.FRESH
            )
            return {
                'response': f'Memory added: {memory.id}',
                'type': 'command',
                'data': memory.to_dict()
            }
        except Exception as e:
            return {'response': f'Failed to add memory: {str(e)}', 'type': 'error'}

    return {'response': f'Unknown command: /{command}', 'type': 'error'}


@router.post("/")
async def chat(request: ChatRequest):
    """
    Main chat endpoint with smart context injection.

    Features:
    - Slash commands (/help, /search, etc.)
    - @ mentions for context (@person:name, @toxic, etc.)
    - LLM-powered context analysis
    - Session-level focus filters
    """
    if not request.messages:
        raise HTTPException(status_code=400, detail="Messages cannot be empty")

    session_id = request.session_id or "default"
    last_message = request.messages[-1].content

    # Parse message for commands and mentions
    parsed = parse_message(last_message)

    # Handle slash commands
    if parsed.command:
        result = handle_command(parsed.command, parsed.command_args, session_id)

        # Special handling for /clear
        if result.get('type') == 'clear':
            return {
                'response': result['response'],
                'type': 'clear',
                'context_used': None,
                'generated_at': pd.Timestamp.now().isoformat()
            }

        return {
            'response': result['response'],
            'type': result.get('type', 'command'),
            'data': result.get('data'),
            'context_used': None,
            'generated_at': pd.Timestamp.now().isoformat()
        }

    # Convert mentions to filters
    mention_filters = mentions_to_filters(parsed.mentions)

    # Get session focus
    session_focus = get_session_focus(session_id)

    # Smart context analysis
    analysis = {}
    if request.smart_context and parsed.clean_text:
        analysis = analyze_message_context(parsed.clean_text)

    # Build context
    memories, syntheses, context = build_smart_context(
        analysis=analysis,
        mention_filters=mention_filters,
        session_focus=session_focus,
        memory_limit=request.memory_limit or 20
    )

    # Build system prompt
    focus_note = ""
    if session_focus:
        focus_note = f"\n\nCurrent focus: {session_focus}"
    if parsed.mentions:
        focus_note += f"\nExplicit context attached: {list(parsed.mentions.keys())}"

    system = f"""{CHAT_COMPANION}{focus_note}

---

MEMORY CONTEXT:

{context}"""

    # Prepare messages (use clean text for the last message)
    chat_messages = []
    for i, msg in enumerate(request.messages):
        if i == len(request.messages) - 1:
            # Use clean text for last message (without @ mentions)
            chat_messages.append({"role": msg.role, "content": parsed.clean_text or msg.content})
        else:
            chat_messages.append({"role": msg.role, "content": msg.content})

    # Call LLM
    response = ollama.chat_with_history(
        messages=chat_messages,
        system=system,
        max_tokens=600,
        temperature=0.7
    )

    pool_state = data.get_current_pool_state()

    # Build detailed context info for transparency
    context_details = {
        "memories": [
            {
                "id": m.get('id'),
                "date": m.get('timestamp_actual'),
                "layers": m.get('layers'),
                "toxicity": m.get('toxicity'),
                "nutrient": m.get('nutrient_density'),
                "preview": m.get('raw', '')[:100] + ('...' if len(m.get('raw', '')) > 100 else '')
            }
            for m in memories[:10]  # First 10 for display
        ],
        "syntheses": [
            {
                "id": s.get('id'),
                "type": s.get('type'),
                "label": s.get('label')
            }
            for s in syntheses[:5]
        ],
        "total_memories": len(memories),
        "total_syntheses": len(syntheses),
    }

    return {
        "response": response,
        "type": "chat",
        "context_used": {
            "memory_count": len(memories),
            "synthesis_count": len(syntheses),
            "pool_health": pool_state.get('health', 'unknown'),
            "filters_applied": {
                "analysis": analysis,
                "mentions": dict(parsed.mentions),  # Ensure it's serializable
                "mention_filters": mention_filters,
                "session_focus": session_focus
            },
            "details": context_details
        },
        "generated_at": pd.Timestamp.now().isoformat()
    }


@router.get("/guided-prompts")
async def get_guided_prompts():
    """Get available guided prompt templates."""
    prompts = []
    for key, prompt_data in GUIDED_PROMPTS.items():
        prompts.append({
            "key": key,
            "label": prompt_data["label"],
            "description": prompt_data["description"],
            "params": prompt_data["params"],
            "template": prompt_data["template"]
        })

    return {"prompts": prompts}


@router.post("/guided/{prompt_key}")
async def run_guided_prompt(prompt_key: str, request: GuidedPromptRequest):
    """Execute a guided prompt with parameters."""
    if prompt_key not in GUIDED_PROMPTS:
        raise HTTPException(status_code=404, detail=f"Guided prompt '{prompt_key}' not found")

    prompt_data = GUIDED_PROMPTS[prompt_key]

    # Validate required params
    for param in prompt_data["params"]:
        if param not in request.params:
            raise HTTPException(
                status_code=400,
                detail=f"Missing required parameter: {param}"
            )

    # Format the prompt
    formatted = format_guided_prompt(prompt_key, request.params)
    if not formatted:
        raise HTTPException(status_code=400, detail="Failed to format prompt")

    # Analyze prompt for context
    analysis = analyze_message_context(formatted)

    # Build smart context
    memories, syntheses, context = build_smart_context(
        analysis=analysis,
        mention_filters={},
        session_focus={},
        memory_limit=25
    )

    system = f"""{CHAT_COMPANION}

---

MEMORY CONTEXT:

{context}"""

    # Run as single-turn chat
    response = ollama.chat(
        prompt=formatted,
        system=system,
        max_tokens=600,
        temperature=0.7
    )

    pool_state = data.get_current_pool_state()

    return {
        "prompt_key": prompt_key,
        "prompt_used": formatted,
        "response": response,
        "params": request.params,
        "context_used": {
            "memory_count": len(memories),
            "synthesis_count": len(syntheses),
            "pool_health": pool_state.get('health', 'unknown'),
            "analysis": analysis
        },
        "generated_at": pd.Timestamp.now().isoformat()
    }


@router.get("/status")
async def chat_status():
    """Check if chat is available (Ollama running)."""
    is_available = ollama.is_available()

    return {
        "available": is_available,
        "message": "Chat ready" if is_available else "Ollama not running. Start with: ollama serve"
    }


@router.get("/commands")
async def list_commands():
    """List all available slash commands."""
    return {
        "commands": [
            {"name": name, **info}
            for name, info in COMMANDS.items()
        ]
    }


@router.get("/focus")
async def get_focus(session_id: str = "default"):
    """Get current session focus."""
    focus = get_session_focus(session_id)
    return {"focus": focus, "session_id": session_id}


@router.post("/focus")
async def set_focus(session_id: str = "default", focus: Dict = None):
    """Set session focus."""
    if focus:
        set_session_focus(session_id, focus)
    return {"focus": get_session_focus(session_id), "session_id": session_id}


@router.delete("/focus")
async def delete_focus(session_id: str = "default"):
    """Clear session focus."""
    clear_session_focus(session_id)
    return {"focus": None, "session_id": session_id}


@router.post("/debug-parse")
async def debug_parse(message: str):
    """Debug endpoint to test message parsing."""
    parsed = parse_message(message)
    filters = mentions_to_filters(parsed.mentions)
    return {
        "original": parsed.original,
        "clean_text": parsed.clean_text,
        "command": parsed.command,
        "command_args": parsed.command_args,
        "mentions": parsed.mentions,
        "is_command_only": parsed.is_command_only,
        "converted_filters": filters
    }


@router.get("/context-data")
async def get_context_data():
    """Get available context data for autocomplete."""
    stats = data.get_memory_stats()
    memories = data.search_memories(limit=100)
    syntheses = data.get_all_syntheses()

    # Get all unique memory IDs
    memory_ids = [m.get('id', '') for m in memories]
    synthesis_ids = [s.get('id', '') for s in syntheses]

    # Get unique tags
    all_tags = set()
    for m in memories:
        tags_str = m.get('tags', '')
        if tags_str:
            for tag in str(tags_str).split(','):
                tag = tag.strip()
                if tag and not tag.startswith('pattern:'):
                    all_tags.add(tag)

    return {
        "people": stats.get('people', []),
        "layers": list(stats.get('layers', {}).keys()),
        "tags": list(all_tags)[:50],
        "memory_ids": memory_ids[:50],
        "synthesis_ids": synthesis_ids[:20],
    }
