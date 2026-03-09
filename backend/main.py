from fastapi import FastAPI, WebSocket
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import asyncio, time, os, json, numpy as np
from dotenv import load_dotenv

load_dotenv()
app = FastAPI(title="2Care Voice AI")

app.add_middleware(
    CORSMiddleware, 
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"], 
    allow_headers=["*"],
)

print("🚀 2Care Voice AI Starting...")

# Services
from agent.llm_client import LLMClient
from services.stt import STTService
from services.tts import TTSService
from services.language_detector import LanguageDetector
from memory.session_memory import SessionMemory
from scheduler.appointment_engine import AppointmentEngine

llm_client = LLMClient()
stt_service = STTService()
tts_service = TTSService()
lang_detector = LanguageDetector()
session_memory = SessionMemory()
appointment_engine = AppointmentEngine()

@app.get("/")
async def root():
    return {"status": "✅ 2Care Voice AI Ready", "test_url": "/frontend/test_client.html"}

@app.get("/frontend/test_client.html")
async def serve_frontend():
    return FileResponse(os.path.join(os.path.dirname(__file__), "..", "frontend", "test_client.html"))

@app.get("/appointments")
async def list_appointments():
    """View all confirmed appointments"""
    return {"appointments": appointment_engine.get_all_appointments()}

@app.websocket("/ws/voice")
async def websocket_voice(websocket: WebSocket):
    await websocket.accept()
    session_id = f"session_{int(time.time())}"

    try:
        audio_buffer = bytearray()
        while True:
            # Receive audio
            data = await websocket.receive_bytes()
            audio_buffer.extend(data)

            if len(audio_buffer) > 8000:  # Process batch
                total_start = time.time()

                # STT
                text = await stt_service.transcribe(audio_buffer)

                # Send recognized text to client
                await websocket.send_text(json.dumps({
                    "type": "stt",
                    "text": f"🎤 You said: \"{text}\""
                }))

                # Language
                detected_lang = lang_detector.detect(text)

                # Memory
                context = await session_memory.get_session(session_id)

                # LLM Agent
                agent_response = await llm_client.process(text, detected_lang, context)

                # Send AI response text to client
                await websocket.send_text(json.dumps({
                    "type": "llm",
                    "text": f"🤖 AI: {agent_response.get('response', '')}",
                    "intent": agent_response.get("intent", "unknown")
                }))

                # Execute appointment action
                action_result = await appointment_engine.execute_action(agent_response)

                # Send appointment result to client
                await websocket.send_text(json.dumps({
                    "type": "appointment",
                    "text": action_result["message"],
                    "success": action_result.get("success", False),
                    "appointment": action_result.get("appointment")
                }))

                # Update memory
                await session_memory.update_session(session_id, agent_response.get("memory", {}))

                # TTS
                audio_response = await tts_service.generate(agent_response["response"], detected_lang)

                total_latency = (time.time() - total_start) * 1000
                print(f"⏱️ Latency: {total_latency:.0f}ms | {agent_response['response'][:60]}")

                # Send latency info
                await websocket.send_text(json.dumps({
                    "type": "latency",
                    "text": f"⏱️ Response time: {total_latency:.0f}ms"
                }))

                # Send audio back
                await websocket.send_bytes(audio_response)
                audio_buffer.clear()

    except Exception as e:
        print(f"Connection closed: {e}")

if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8000))
    uvicorn.run("main:app", host="0.0.0.0", port=port, reload=True)
