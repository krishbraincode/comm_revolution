# src/services/speech_to_text.py
from google.cloud import speech

def transcribe_audio(audio_content: bytes, language_code: str = "en-US") -> str:
    """
    Transcribes a short audio file using Google Cloud Speech-to-Text.
    """
    client = speech.SpeechClient()

    audio = speech.RecognitionAudio(content=audio_content)
    config = speech.RecognitionConfig(
        encoding=speech.RecognitionConfig.AudioEncoding.LINEAR16,
        sample_rate_hertz=16000,
        language_code=language_code,
        model="latest_long", # Use a model that's good for conversations
    )

    try:
        response = client.recognize(config=config, audio=audio)
        if response.results:
            return response.results[0].alternatives[0].transcript
    except Exception as e:
        print(f"Error during transcription: {e}")
        return ""
    return ""