"""
Vision client for multimodal image analysis using Ollama.
Uses llama3.2-vision for image understanding.
"""

import base64
import requests
from datetime import datetime
from pathlib import Path
from typing import Optional


class VisionClient:
    """
    Client for vision model operations via Ollama.

    Uses llama3.2-vision for image analysis with longer timeout
    since vision processing is slower than text.
    """

    def __init__(
        self,
        url: str = "http://localhost:11434/api/chat",
        model: str = "llama3.2-vision",
        timeout: int = 180
    ):
        self.url = url
        self.model = model
        self.timeout = timeout

    def _get_datetime_context(self) -> str:
        """Generate current datetime context string."""
        return f"Current date and time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"

    def analyze_image(
        self,
        image_base64: str,
        prompt: str,
        system: Optional[str] = None,
        json_mode: bool = False,
        temperature: float = 0.3,
        max_tokens: int = 1000
    ) -> str:
        """
        Analyze an image with the vision model.

        Args:
            image_base64: Base64 encoded image data
            prompt: User prompt describing what to analyze
            system: Optional system prompt for context
            json_mode: If True, request JSON output format
            temperature: Sampling temperature (lower = more deterministic)
            max_tokens: Maximum tokens to generate

        Returns:
            Model response text

        Raises:
            RuntimeError: If vision call fails
        """
        # Build system message with datetime
        system_content = self._get_datetime_context()
        if system:
            system_content = f"{system_content}\n\n{system}"

        messages = [
            {"role": "system", "content": system_content},
            {
                "role": "user",
                "content": prompt,
                "images": [image_base64]
            }
        ]

        payload = {
            "model": self.model,
            "messages": messages,
            "stream": False,
            "options": {
                "temperature": temperature,
                "num_predict": max_tokens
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
            raise RuntimeError(
                f"Vision request timed out after {self.timeout}s. "
                "Image may be too large or model is processing slowly."
            )
        except requests.exceptions.ConnectionError:
            raise RuntimeError(
                "Cannot connect to Ollama. Is it running? Start with: ollama serve"
            )
        except Exception as e:
            raise RuntimeError(f"Vision analysis failed: {e}")

    def analyze_image_file(
        self,
        image_path: Path,
        prompt: str,
        system: Optional[str] = None,
        json_mode: bool = False,
        temperature: float = 0.3,
        max_tokens: int = 1000
    ) -> str:
        """
        Analyze an image file directly.

        Args:
            image_path: Path to image file
            prompt: User prompt
            system: Optional system prompt
            json_mode: Request JSON output
            temperature: Sampling temperature
            max_tokens: Max tokens to generate

        Returns:
            Model response text
        """
        with open(image_path, "rb") as f:
            image_data = f.read()

        image_base64 = base64.b64encode(image_data).decode("utf-8")

        return self.analyze_image(
            image_base64=image_base64,
            prompt=prompt,
            system=system,
            json_mode=json_mode,
            temperature=temperature,
            max_tokens=max_tokens
        )

    def is_available(self) -> bool:
        """Check if vision model is available in Ollama."""
        try:
            tags_url = self.url.replace("/api/chat", "/api/tags")
            resp = requests.get(tags_url, timeout=5)
            if resp.status_code != 200:
                return False

            models = resp.json().get("models", [])
            model_names = [m.get("name", "").split(":")[0] for m in models]
            return self.model.split(":")[0] in model_names
        except Exception:
            return False


# Singleton instance
vision = VisionClient()
