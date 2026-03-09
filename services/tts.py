import edge_tts
import io

# Voice mapping per language
VOICE_MAP = {
    "English": "en-US-JennyNeural",
    "Hindi": "hi-IN-SwaraNeural",
    "Tamil": "ta-IN-PallaviNeural",
}

class TTSService:
    async def generate(self, text: str, lang: str) -> bytes:
        """Generate real speech audio using Microsoft Edge TTS"""
        try:
            voice = VOICE_MAP.get(lang, "en-US-JennyNeural")
            communicate = edge_tts.Communicate(text, voice)

            audio_buffer = io.BytesIO()
            async for chunk in communicate.stream():
                if chunk["type"] == "audio":
                    audio_buffer.write(chunk["data"])

            audio_buffer.seek(0)
            audio_data = audio_buffer.read()

            if len(audio_data) > 0:
                print(f"🔊 TTS generated {len(audio_data)//1024}KB audio [{voice}]")
                return audio_data
            else:
                print("⚠️ TTS returned empty audio, using fallback")
                return self._fallback_tone()

        except Exception as e:
            print(f"⚠️ TTS failed ({e}), using fallback tone")
            return self._fallback_tone()

    def _fallback_tone(self) -> bytes:
        """Generate a simple tone as fallback"""
        import numpy as np
        import wave

        sample_rate = 16000
        duration = 0.5
        t = np.linspace(0, duration, int(sample_rate * duration), endpoint=False)
        note = np.sin(t * 440 * 2 * np.pi) * 0.3
        audio_data = (note * 32767).astype(np.int16)

        buffer = io.BytesIO()
        with wave.open(buffer, 'wb') as wav_file:
            wav_file.setnchannels(1)
            wav_file.setsampwidth(2)
            wav_file.setframerate(sample_rate)
            wav_file.writeframes(audio_data.tobytes())
        buffer.seek(0)
        return buffer.read()
