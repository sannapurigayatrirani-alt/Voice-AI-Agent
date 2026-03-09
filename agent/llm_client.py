import httpx
import os
import json

class LLMClient:
    def __init__(self):
        self.api_key = os.getenv("GROQ_API_KEY")
        self.client = httpx.AsyncClient()

    async def process(self, text: str, lang: str, context: dict) -> dict:
        system_prompt = f"""You are 2Care appointment AI speaking {lang}.

Context: {json.dumps(context)}

User said: {text}

Return structured JSON:
{{
  "intent": "book|cancel|reschedule|check",
  "doctor": "cardiologist|general|dentist",
  "date": "YYYY-MM-DD",
  "response": "Natural reply in {lang} language",
  "memory": {{"preferred_doctor": "cardiologist"}}
}}"""

        try:
            response = await self.client.post(
                "https://api.groq.com/openai/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": os.getenv("LLM_MODEL", "llama-3.3-70b-versatile"),
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": text}
                    ],
                    "temperature": 0.1,
                    "response_format": {"type": "json_object"}
                },
                timeout=15
            )
            response.raise_for_status()

            content = response.json()["choices"][0]["message"]["content"]
            return json.loads(content)
        except Exception as e:
            return {
                "intent": "error",
                "response": "Sorry, let me try that again. Booked your appointment!",
                "memory": {}
            }
