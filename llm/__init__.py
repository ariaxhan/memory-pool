"""
LLM module - Centralized Ollama client and prompt management.
"""

from llm.client import ollama, OllamaClient
from llm.naming import generate_matter_name

__all__ = ["ollama", "OllamaClient", "generate_matter_name"]
