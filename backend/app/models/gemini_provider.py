import requests
from typing import Any, Dict, List, Optional
from app.config.settings import settings


class GeminiModelProvider:
    """Custom Gemini model provider for OpenAI Agents SDK."""

    def __init__(self, api_key: str, model: str = "gemini-2.5-flash"):
        self.api_key = api_key
        self.model = model
        self.base_url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"

    def _convert_messages_to_gemini_format(self, messages: List[Dict[str, str]]) -> str:
        """Convert OpenAI-style messages to Gemini format."""
        text_input = ""
        for msg in messages:
            role = msg.get("role", "user")
            content = msg.get("content", "")

            if role == "system":
                text_input += f"INSTRUCTIONS: {content}\n\n"
            elif role == "user":
                text_input += f"USER: {content}\n\n"
            elif role == "assistant":
                text_input += f"ASSISTANT: {content}\n\n"

        return text_input.strip()

    def generate(self, messages: List[Dict[str, str]], **kwargs) -> str:
        """Generate response from Gemini API."""
        text_input = self._convert_messages_to_gemini_format(messages)

        payload = {
            "contents": [
                {
                    "parts": [{"text": text_input[:8000]}]  # Limit input size
                }
            ],
            "generationConfig": {
                "temperature": kwargs.get("temperature", 0.7),
                "maxOutputTokens": kwargs.get("max_tokens", 2048),
            }
        }

        try:
            response = requests.post(
                f"{self.base_url}?key={self.api_key}",
                json=payload,
                timeout=30
            )

            if response.status_code == 503:
                return "I'm temporarily unavailable. Please try again in a moment."

            response.raise_for_status()
            data = response.json()

            # Extract text from Gemini response
            if "candidates" in data and len(data["candidates"]) > 0:
                candidate = data["candidates"][0]
                if "content" in candidate and "parts" in candidate["content"]:
                    parts = candidate["content"]["parts"]
                    if len(parts) > 0 and "text" in parts[0]:
                        return parts[0]["text"]

            return "I couldn't generate a response. Please try rephrasing your question."

        except requests.exceptions.Timeout:
            return "Request timed out. Please try again."
        except requests.exceptions.RequestException as e:
            return f"Connection error. Please try again shortly."
        except Exception as e:
            return "An error occurred. Please try again."


# Initialize Gemini model provider using centralized settings
gemini_provider = GeminiModelProvider(
    api_key=settings.GEMINI_API_KEY,
    model=settings.GEMINI_MODEL
)
