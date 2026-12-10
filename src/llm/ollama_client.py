import os

import requests


class OllamaError(RuntimeError):
    """Ollama is unavailable or returned an unusable reply."""


class OllamaClient:
    def __init__(self, model: str | None = None, base_url: str | None = None):
        self.model = model or os.getenv("OLLAMA_MODEL", "llama3.2:3b")
        self.base_url = base_url or os.getenv("OLLAMA_URL", "http://localhost:11434")

    def generate(self, prompt: str) -> str:
        try:
            response = requests.post(
                f"{self.base_url}/api/generate",
                json={"model": self.model, "prompt": prompt, "stream": False},
                timeout=120,
            )
            response.raise_for_status()
            return response.json()["response"]
        except (requests.RequestException, ValueError, KeyError) as exc:
            raise OllamaError(f"Ollama request failed: {exc}") from exc

    def chat(self, messages: list[dict]) -> str:
        """Multi-turn conversation: messages = [{"role": ..., "content": ...}]."""
        try:
            response = requests.post(
                f"{self.base_url}/api/chat",
                json={"model": self.model, "messages": messages, "stream": False},
                timeout=120,
            )
            response.raise_for_status()
            return response.json()["message"]["content"]
        except (requests.RequestException, ValueError, KeyError) as exc:
            raise OllamaError(f"Ollama request failed: {exc}") from exc