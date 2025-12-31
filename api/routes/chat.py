"""
Chat routes - conversational interface with memory context.
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, List, Dict
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from llm import ollama
from llm.prompts.system import CHAT_COMPANION
from llm.prompts.chat import GUIDED_PROMPTS, build_chat_context, format_guided_prompt
from operations import observe_pool
import pandas as pd

router = APIRouter()

DATA_DIR = Path(__file__).parent.parent.parent / "data"


class ChatMessage(BaseModel):
    role: str  # "user" or "assistant"
    content: str


class ChatRequest(BaseModel):
    messages: List[ChatMessage]
    context_filter: Optional[Dict] = None  # {layer, date_range, person}
    memory_limit: Optional[int] = 20


class GuidedPromptRequest(BaseModel):
    params: Dict[str, str] = {}


def load_memory_context(
    limit: int = 20,
    layer: str = None,
    person: str = None,
    date_start: str = None,
    date_end: str = None
) -> List[dict]:
    """Load memories with optional filtering for chat context."""
    matter_path = DATA_DIR / "memory_matter.csv"

    if not matter_path.exists():
        return []

    df = pd.read_csv(matter_path)
    if df.empty:
        return []

    # Apply filters
    if layer:
        df = df[df['layers'].str.contains(layer, na=False, case=False)]

    if person:
        df = df[
            df['raw'].str.contains(person, na=False, case=False) |
            df['tags'].str.contains(person, na=False, case=False)
        ]

    if date_start:
        df = df[df['timestamp_actual'] >= date_start]

    if date_end:
        df = df[df['timestamp_actual'] <= date_end]

    # Sort by recency and limit
    df = df.sort_values(by='timestamp_actual', ascending=False).head(limit)

    return df.to_dict(orient='records')


def load_synthesis_context(limit: int = 10) -> List[dict]:
    """Load recent syntheses for chat context."""
    synthesis_path = DATA_DIR / "synthesis_outputs.csv"

    if not synthesis_path.exists():
        return []

    df = pd.read_csv(synthesis_path)
    if df.empty:
        return []

    df = df.sort_values(by='harvest_date', ascending=False).head(limit)
    return df.to_dict(orient='records')


def get_pool_state_context() -> dict:
    """Get current pool state for chat context."""
    try:
        state = observe_pool()
        return state.to_dict()
    except:
        return {
            "health": "unknown",
            "matter_count": 0,
            "distress_signals": "Unable to observe"
        }


@router.post("/")
async def chat(request: ChatRequest):
    """
    Main chat endpoint with memory context injection.

    The assistant has access to your memories, syntheses, and pool state
    to provide grounded, personalized responses.
    """
    if not request.messages:
        raise HTTPException(status_code=400, detail="Messages cannot be empty")

    # Load context based on filters
    filters = request.context_filter or {}
    memories = load_memory_context(
        limit=request.memory_limit or 20,
        layer=filters.get('layer'),
        person=filters.get('person'),
        date_start=filters.get('date_start'),
        date_end=filters.get('date_end')
    )
    syntheses = load_synthesis_context()
    pool_state = get_pool_state_context()

    # Build context string
    context = build_chat_context(
        memories=memories,
        syntheses=syntheses,
        pool_state=pool_state,
        memory_limit=request.memory_limit or 20
    )

    # Build system prompt with context
    system = f"""{CHAT_COMPANION}

---

MEMORY CONTEXT:

{context}"""

    # Convert messages to Ollama format
    chat_messages = [
        {"role": msg.role, "content": msg.content}
        for msg in request.messages
    ]

    # Call LLM with conversation history
    response = ollama.chat_with_history(
        messages=chat_messages,
        system=system,
        max_tokens=600,
        temperature=0.7
    )

    return {
        "response": response,
        "context_used": {
            "memory_count": len(memories),
            "synthesis_count": len(syntheses),
            "pool_health": pool_state.get('health', 'unknown'),
            "filters_applied": filters
        },
        "generated_at": pd.Timestamp.now().isoformat()
    }


@router.get("/guided-prompts")
async def get_guided_prompts():
    """
    Get available guided prompt templates.

    Each prompt has a label, description, template, and required parameters.
    """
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
    """
    Execute a guided prompt with parameters.

    Builds the prompt from the template and runs it with full memory context.
    """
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

    # Load full context
    memories = load_memory_context(limit=25)
    syntheses = load_synthesis_context()
    pool_state = get_pool_state_context()

    context = build_chat_context(
        memories=memories,
        syntheses=syntheses,
        pool_state=pool_state,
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

    return {
        "prompt_key": prompt_key,
        "prompt_used": formatted,
        "response": response,
        "params": request.params,
        "context_used": {
            "memory_count": len(memories),
            "synthesis_count": len(syntheses),
            "pool_health": pool_state.get('health', 'unknown')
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
