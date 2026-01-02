"""
Ingest routes - raw memory text parsing and ingestion.

Flow:
1. POST /analyze - Quick extraction + context retrieval
2. POST /parse - Full LLM parsing with context
3. POST /save - Save confirmed entries to pool
4. GET /status - Check availability
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
import sys
import json
import re
from pathlib import Path
from datetime import date

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from llm import ollama
from llm.prompts.ingest import (
    ingest_prompt,
    quick_extract_prompt,
    QUICK_EXTRACT_SYSTEM
)
from data.access import data
from operations import feed_memory
from models import TimestampConfidence, DecayState

router = APIRouter()


class AnalyzeRequest(BaseModel):
    raw_text: str
    source_hint: Optional[str] = None
    date_hint: Optional[str] = None


class ParseRequest(BaseModel):
    raw_text: str
    source_hint: Optional[str] = None
    date_hint: Optional[str] = None
    context_memory_ids: Optional[List[str]] = None


class MemoryEntry(BaseModel):
    timestamp_actual: str
    timestamp_confidence: str = "fuzzy"
    source_type: str = "note"
    raw: str
    layers: str = "self"
    tags: str = ""
    toxicity: int = 2
    nutrient_density: int = 3
    decay_state: str = "fresh"
    pool_reaction: Optional[str] = None
    linked_matter: Optional[str] = None


class SaveRequest(BaseModel):
    entries: List[MemoryEntry]


@router.post("/analyze")
async def analyze_text(request: AnalyzeRequest) -> Dict[str, Any]:
    """
    Step 1: Quick analysis of raw text to retrieve relevant context.

    Returns extracted entities and matching context memories.
    """
    try:
        # Get known people for matching
        people = data.get_people()

        # Quick entity extraction using LLM
        extraction = {}
        try:
            response = ollama.chat(
                prompt=quick_extract_prompt(request.raw_text, people),
                system=QUICK_EXTRACT_SYSTEM,
                max_tokens=400,
                temperature=0.3,
                json_mode=True
            )
            extraction = json.loads(response)
        except json.JSONDecodeError:
            # Try to extract JSON from response
            json_match = re.search(r'\{[\s\S]*\}', response if 'response' in dir() else '{}')
            if json_match:
                try:
                    extraction = json.loads(json_match.group(0))
                except Exception:
                    pass
        except Exception:
            pass

        # Fallback: basic keyword extraction if LLM failed
        if not extraction.get("keywords"):
            words = request.raw_text.lower().split()
            # Filter common words
            stopwords = {'the', 'a', 'an', 'is', 'was', 'were', 'be', 'been', 'being',
                        'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would',
                        'could', 'should', 'may', 'might', 'must', 'shall', 'can',
                        'to', 'of', 'in', 'for', 'on', 'with', 'at', 'by', 'from',
                        'as', 'into', 'through', 'during', 'before', 'after', 'above',
                        'below', 'between', 'under', 'again', 'further', 'then', 'once',
                        'here', 'there', 'when', 'where', 'why', 'how', 'all', 'each',
                        'few', 'more', 'most', 'other', 'some', 'such', 'no', 'nor',
                        'not', 'only', 'own', 'same', 'so', 'than', 'too', 'very',
                        'just', 'and', 'but', 'if', 'or', 'because', 'until', 'while',
                        'about', 'against', 'up', 'down', 'out', 'off', 'over', 'i',
                        'me', 'my', 'myself', 'we', 'our', 'ours', 'you', 'your',
                        'he', 'him', 'his', 'she', 'her', 'it', 'its', 'they', 'them',
                        'their', 'what', 'which', 'who', 'whom', 'this', 'that', 'these',
                        'those', 'am', 'are', 'been', 'being', 'have', 'having'}
            keywords = [w for w in words if len(w) > 3 and w not in stopwords]
            extraction["keywords"] = list(set(keywords))[:10]

        # Find people mentioned in text
        mentioned_people = extraction.get("people_mentioned", [])
        text_lower = request.raw_text.lower()

        # Also check against known people
        for person in people:
            if person.lower() in text_lower and person not in mentioned_people:
                mentioned_people.append(person)

        # Search for relevant context using semantic search
        search_keywords = extraction.get("keywords", [])[:5]
        context_memories = []

        # Primary search: semantic search on full text or keywords
        search_query = ' '.join(search_keywords) if search_keywords else request.raw_text[:200]
        try:
            context_memories = data.semantic_search(
                query=search_query,
                limit=8
            )
        except Exception:
            # Fallback to keyword search if semantic unavailable
            if search_keywords:
                context_memories = data.search_memories(
                    keywords=search_keywords,
                    limit=8
                )

        # Search by person if mentioned
        if mentioned_people:
            person_memories = data.search_memories(
                person=mentioned_people[0],
                limit=5
            )
            # Merge without duplicates
            existing_ids = {m['id'] for m in context_memories}
            for m in person_memories:
                if m['id'] not in existing_ids:
                    context_memories.append(m)

        # Add some recent memories for temporal context
        recent_memories = data.search_memories(limit=3)
        existing_ids = {m['id'] for m in context_memories}
        for m in recent_memories:
            if m['id'] not in existing_ids:
                context_memories.append(m)

        # Limit total context
        context_memories = context_memories[:10]

        return {
            "extraction": extraction,
            "people_detected": mentioned_people,
            "context_memories": [
                {
                    "id": m.get("id"),
                    "date": m.get("timestamp_actual"),
                    "layers": m.get("layers"),
                    "preview": m.get("raw", "")[:150] + ("..." if len(m.get("raw", "")) > 150 else ""),
                    "toxicity": m.get("toxicity"),
                    "nutrient": m.get("nutrient_density"),
                    "tags": m.get("tags")
                }
                for m in context_memories
            ],
            "known_people": people
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/parse")
async def parse_text(request: ParseRequest) -> Dict[str, Any]:
    """
    Step 2: Full LLM parsing of raw text with context.

    Returns structured memory entries and pattern analysis.
    """
    try:
        # Get context memories
        context_memories = []
        if request.context_memory_ids:
            # Use specified context
            for mem_id in request.context_memory_ids:
                mem = data.get_memory(mem_id)
                if mem:
                    context_memories.append(mem)
        else:
            # Auto-retrieve context
            analyze_result = await analyze_text(AnalyzeRequest(
                raw_text=request.raw_text,
                source_hint=request.source_hint,
                date_hint=request.date_hint
            ))
            # Get full memory data for context entries
            for ctx in analyze_result.get("context_memories", []):
                mem = data.get_memory(ctx["id"])
                if mem:
                    context_memories.append(mem)

        # Get people list
        people = data.get_people()

        # Build prompts
        system, user_prompt = ingest_prompt(
            raw_text=request.raw_text,
            context_memories=context_memories,
            people=people,
            source_hint=request.source_hint,
            date_hint=request.date_hint
        )

        # Call LLM
        response = ollama.chat(
            prompt=user_prompt,
            system=system,
            max_tokens=2000,
            temperature=0.5,
            json_mode=True
        )

        # Parse response
        result = None
        try:
            result = json.loads(response)
        except json.JSONDecodeError:
            # Try to extract JSON from response
            json_match = re.search(r'\{[\s\S]*\}', response)
            if json_match:
                try:
                    result = json.loads(json_match.group(0))
                except json.JSONDecodeError:
                    pass

        if not result:
            raise ValueError("Could not parse LLM response as JSON")

        # Validate and set defaults for entries
        entries = result.get("entries", [])
        validated_entries = []
        original_raw = request.raw_text.strip()

        for entry in entries:
            entry_raw = entry.get("raw", "")

            # Fallback: if single entry and LLM significantly shortened the text, use original
            if len(entries) == 1 and len(entry_raw) < len(original_raw) * 0.5:
                entry_raw = original_raw

            validated = {
                "timestamp_actual": entry.get("timestamp_actual", date.today().isoformat()),
                "timestamp_confidence": entry.get("timestamp_confidence", "fuzzy"),
                "source_type": entry.get("source_type", request.source_hint or "note"),
                "raw": entry_raw,
                "layers": entry.get("layers", "self"),
                "tags": entry.get("tags", ""),
                "toxicity": min(5, max(0, int(entry.get("toxicity", 2)))),
                "nutrient_density": min(5, max(0, int(entry.get("nutrient_density", 3)))),
                "decay_state": entry.get("decay_state", "fresh"),
                "linked_matter": entry.get("linked_matter", ""),
                "suggested_pool_reaction": entry.get("suggested_pool_reaction", "")
            }
            validated_entries.append(validated)

        return {
            "entries": validated_entries,
            "pattern_analysis": result.get("pattern_analysis", {
                "reinforcement": [],
                "contradiction": [],
                "evolution": [],
                "new_patterns": []
            }),
            "detected_entities": result.get("detected_entities", {
                "people": [],
                "dates_mentioned": [],
                "locations": []
            }),
            "context_used": len(context_memories),
            "raw_text_length": len(request.raw_text),
            "original_raw_text": original_raw
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/save")
async def save_entries(request: SaveRequest) -> Dict[str, Any]:
    """
    Step 3: Save confirmed entries to the pool.

    Returns list of created memory IDs.
    """
    saved_ids = []
    errors = []

    for i, entry in enumerate(request.entries):
        try:
            # Parse timestamp confidence
            try:
                confidence = TimestampConfidence(entry.timestamp_confidence)
            except ValueError:
                confidence = TimestampConfidence.FUZZY

            # Parse decay state
            try:
                decay = DecayState(entry.decay_state)
            except ValueError:
                decay = DecayState.FRESH

            # Parse date
            try:
                timestamp = date.fromisoformat(entry.timestamp_actual)
            except ValueError:
                timestamp = date.today()

            # Clamp toxicity and nutrient values
            toxicity = min(5, max(0, entry.toxicity))
            nutrient = min(5, max(0, entry.nutrient_density))

            # Feed to pool
            memory = feed_memory(
                timestamp_actual=timestamp,
                timestamp_confidence=confidence,
                source_type=entry.source_type,
                raw=entry.raw,
                layers=entry.layers,
                tags=entry.tags,
                toxicity=toxicity,
                nutrient_density=nutrient,
                decay_state=decay,
                pool_reaction=entry.pool_reaction,
                linked_matter=entry.linked_matter
            )

            saved_ids.append(memory.id)
        except Exception as e:
            errors.append({"index": i, "error": str(e)})

    return {
        "success": len(errors) == 0,
        "saved_count": len(saved_ids),
        "saved_ids": saved_ids,
        "errors": errors
    }


@router.get("/status")
async def ingest_status() -> Dict[str, Any]:
    """Check if ingestion is available (Ollama running)."""
    is_available = ollama.is_available()
    stats = data.get_memory_stats()

    return {
        "available": is_available,
        "message": "Ingest ready" if is_available else "Ollama not running - start with: ollama serve",
        "pool_stats": {
            "total_memories": stats.get("total", 0),
            "people_count": len(stats.get("people", [])),
            "tag_count": len(stats.get("tags", []))
        }
    }
