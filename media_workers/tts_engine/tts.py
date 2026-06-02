import os
import requests
from loguru import logger

class TTSEngine:
    """
    Text-to-Speech engine supporting:
    - Matcha-TTS (self-hosted open-source model)
    - ElevenLabs (cloud paid API)
    - gTTS (Google TTS - fallback, free)
    """
    def __init__(self):
        self.engine_type = os.getenv("TTS_ENGINE", "gtts").lower()
        self.matcha_url = os.getenv("MATCHA_TTS_URL", "http://matcha-tts:5001")
        self.elevenlabs_key = os.getenv("ELEVENLABS_API_KEY", "")

    def synthesize(self, text: str, output_path: str):
        logger.info(f"Synthesizing text with {self.engine_type} engine...")
        if self.engine_type == "matcha":
            self._synthesize_matcha(text, output_path)
        elif self.engine_type == "elevenlabs":
            self._synthesize_elevenlabs(text, output_path)
        else:
            self._synthesize_gtts(text, output_path)

    def _synthesize_matcha(self, text: str, output_path: str):
        try:
            # Gửi request đến container Matcha-TTS self-hosted
            response = requests.post(
                f"{self.matcha_url}/synthesize",
                json={"text": text, "speaking_rate": 1.0},
                timeout=120
            )
            response.raise_for_status()
            with open(output_path, "wb") as f:
                f.write(response.content)
            logger.info("Successfully synthesized audio via Matcha-TTS")
        except Exception as e:
            logger.warning(f"Matcha-TTS synthesis failed: {e}. Falling back to gTTS.")
            self._synthesize_gtts(text, output_path)

    def _synthesize_elevenlabs(self, text: str, output_path: str):
        if not self.elevenlabs_key:
            logger.warning("ElevenLabs API Key missing. Falling back to gTTS.")
            return self._synthesize_gtts(text, output_path)
        try:
            # Gọi API ElevenLabs (ví dụ dùng giọng Rachel)
            url = "https://api.elevenlabs.io/v1/text-to-speech/21m00Tcm4TlvDq8ikWAM"
            headers = {
                "Accept": "audio/mpeg",
                "Content-Type": "application/json",
                "xi-api-key": self.elevenlabs_key
            }
            data = {
                "text": text,
                "model_id": "eleven_monolingual_v1",
                "voice_settings": {
                    "stability": 0.5,
                    "similarity_boost": 0.5
                }
            }
            response = requests.post(url, json=data, headers=headers, timeout=60)
            response.raise_for_status()
            with open(output_path, "wb") as f:
                f.write(response.content)
            logger.info("Successfully synthesized audio via ElevenLabs")
        except Exception as e:
            logger.warning(f"ElevenLabs synthesis failed: {e}. Falling back to gTTS.")
            self._synthesize_gtts(text, output_path)

    def _synthesize_gtts(self, text: str, output_path: str):
        try:
            from gtts import gTTS
            tts = gTTS(text=text, lang="vi")
            tts.save(output_path)
            logger.info("Successfully synthesized audio via gTTS")
        except Exception as e:
            logger.error(f"gTTS synthesis failed: {e}")
            raise e
