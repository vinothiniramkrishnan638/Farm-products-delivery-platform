import os
import json
import logging
import httpx
from typing import Optional

logger = logging.getLogger("village_fresh.llm")

class LLMClient:
    def __init__(self):
        self.api_key = os.getenv("GEMINI_API_KEY", "").strip()
        self.model_name = os.getenv("AI_MODEL_NAME", "gemini-1.5-flash").strip()
        self.endpoint = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model_name}:generateContent"

    def is_configured(self) -> bool:
        return bool(self.api_key and self.api_key != "your_gemini_api_key_here")

    def generate_response(self, system_prompt: str, user_prompt: str) -> Optional[str]:
        """
        Calls Gemini API with the given system and user prompts.
        Returns the raw string output or None if unconfigured/failed.
        """
        if not self.is_configured():
            return None

        payload = {
            "system_instruction": {
                "parts": [{"text": system_prompt}]
            },
            "contents": [
                {
                    "role": "user",
                    "parts": [{"text": user_prompt}]
                }
            ],
            "generationConfig": {
                "temperature": 0.4,
                "topP": 0.9,
                "maxOutputTokens": 800
            }
        }

        url = f"{self.endpoint}?key={self.api_key}"
        try:
            with httpx.Client(timeout=10.0) as client:
                response = client.post(url, json=payload)
                if response.status_code == 200:
                    data = response.json()
                    candidates = data.get("candidates", [])
                    if candidates and "content" in candidates[0]:
                        parts = candidates[0]["content"].get("parts", [])
                        if parts:
                            return parts[0].get("text", "").strip()
                else:
                    logger.warning("Gemini API error (%d): %s", response.status_code, response.text)
        except Exception as e:
            logger.error("Error communicating with Gemini API: %s", str(e))

        return None
