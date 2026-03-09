import httpx
import os
import random

class STTService:
    def __init__(self):
        self.api_key = os.getenv("GROQ_API_KEY")
        self.client = httpx.AsyncClient()

    async def transcribe(self, audio_bytes) -> str:
        """Transcribe audio using Groq Whisper API. Falls back to mock if it fails."""
        try:
            # Send audio to Groq's Whisper endpoint
            response = await self.client.post(
                "https://api.groq.com/openai/v1/audio/transcriptions",
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                },
                files={
                    "file": ("audio.webm", bytes(audio_bytes), "audio/webm"),
                },
                data={
                    "model": "whisper-large-v3",
                    "language": "en",
                },
                timeout=30,
            )
            response.raise_for_status()
            text = response.json().get("text", "").strip()

            if text:
                print(f"🎤 Whisper transcribed: \"{text}\"")
                return text
            else:
                print("⚠️ Whisper returned empty text, using fallback")
                return self._fallback()

        except Exception as e:
            print(f"⚠️ Whisper STT failed ({e}), using fallback")
            return self._fallback()

    def _fallback(self) -> str:
        """Fallback mock phrases if Whisper is unavailable"""
        demo_phrases = [
            "book cardiologist appointment tomorrow",
            "cancel my appointment",
            "reschedule to Friday",
            "check doctor availability"
        ]
        return random.choice(demo_phrases)
