"""
Centralized Ollama client for all LLM operations.
"""

import requests
from datetime import datetime
from typing import Optional


class OllamaClient:
    """
    Centralized handler for all Ollama LLM calls.

    Features:
    - Automatic datetime context injection
    - Configurable model and endpoint
    - Support for single-turn and multi-turn conversations
    - Health checking
    """

    def __init__(
        self,
        url: str = "http://localhost:11434/api/chat",
        model: str = "llama3.2",
        default_temperature: float = 0.7,
        default_max_tokens: int = 500,
        timeout: int = 60
    ):
        self.url = url
        self.model = model
        self.default_temperature = default_temperature
        self.default_max_tokens = default_max_tokens
        self.timeout = timeout

    def _get_datetime_context(self) -> str:
        """Generate current datetime context string."""
        return f"Current date and time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"

    def _build_system_message(self, system: Optional[str]) -> str:
        """Build system message with datetime context."""
        datetime_context = self._get_datetime_context()
        if system:
            return f"{datetime_context}\n\n{system}"
        return datetime_context

    def chat(
        self,
        prompt: str,
        system: Optional[str] = None,
        max_tokens: Optional[int] = None,
        temperature: Optional[float] = None,
        json_mode: bool = False
    ) -> str:
        """
        Single-turn chat completion.

        Args:
            prompt: User message
            system: Optional system prompt (datetime context auto-injected)
            max_tokens: Max tokens to generate (default: 500)
            temperature: Sampling temperature (default: 0.7)
            json_mode: If True, request JSON output format

        Returns:
            Assistant response text

        Raises:
            RuntimeError: If Ollama call fails
        """
        messages = [
            {"role": "system", "content": self._build_system_message(system)},
            {"role": "user", "content": prompt}
        ]

        payload = {
            "model": self.model,
            "messages": messages,
            "stream": False,
            "options": {
                "temperature": temperature or self.default_temperature,
                "num_predict": max_tokens or self.default_max_tokens,
            }
        }

        if json_mode:
            payload["format"] = "json"

        try:
            resp = requests.post(self.url, json=payload, timeout=self.timeout)
            resp.raise_for_status()
            result = resp.json()
            return result["message"]["content"].strip()
        except requests.exceptions.Timeout:
            raise RuntimeError(f"Ollama request timed out after {self.timeout}s")
        except requests.exceptions.ConnectionError:
            raise RuntimeError("Cannot connect to Ollama. Is it running? Start with: ollama serve")
        except Exception as e:
            raise RuntimeError(f"Ollama failed: {e}")

    def chat_with_history(
        self,
        messages: list[dict],
        system: Optional[str] = None,
        max_tokens: Optional[int] = None,
        temperature: Optional[float] = None
    ) -> str:
        """
        Multi-turn chat with conversation history.

        Args:
            messages: List of {"role": "user"|"assistant", "content": str}
            system: Optional system prompt
            max_tokens: Max tokens to generate
            temperature: Sampling temperature

        Returns:
            Assistant response text
        """
        full_messages = [
            {"role": "system", "content": self._build_system_message(system)}
        ]
        full_messages.extend(messages)

        payload = {
            "model": self.model,
            "messages": full_messages,
            "stream": False,
            "options": {
                "temperature": temperature or self.default_temperature,
                "num_predict": max_tokens or self.default_max_tokens,
            }
        }

        try:
            resp = requests.post(self.url, json=payload, timeout=self.timeout)
            resp.raise_for_status()
            result = resp.json()
            return result["message"]["content"].strip()
        except requests.exceptions.Timeout:
            raise RuntimeError(f"Ollama request timed out after {self.timeout}s")
        except requests.exceptions.ConnectionError:
            raise RuntimeError("Cannot connect to Ollama. Is it running? Start with: ollama serve")
        except Exception as e:
            raise RuntimeError(f"Ollama failed: {e}")

    def is_available(self) -> bool:
        """Check if Ollama service is available."""
        try:
            # Use the tags endpoint for a quick health check
            health_url = self.url.replace("/api/chat", "/api/tags")
            resp = requests.get(health_url, timeout=5)
            return resp.status_code == 200
        except Exception:
            return False


# Singleton instance for easy imports
ollama = OllamaClient()
