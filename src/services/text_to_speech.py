# src/services/text_to_speech.py
from elevenlabs import generate, play, set_api_key
from src.config import ELEVENLABS_API_KEY

set_api_key(ELEVENLABS_API_KEY)

def convert_text_to_speech(text: str) -> bytes:
    """
    Converts text to speech using ElevenLabs API and returns the audio as bytes.
    """
    try:
        # In a real app, you might choose different voices based on context
        audio = generate(
            text=text,
            voice="Adam", # Example voice
            model="eleven_multilingual_v2"
        )
        return audio
    except Exception as e:
        print(f"Error during text-to-speech conversion: {e}")
        return b""