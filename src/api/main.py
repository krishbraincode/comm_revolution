# src/api/main.py
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.responses import StreamingResponse
import io
from src.services.s2st_translator import S2STranslator, get_lang_code
from src.config import ATC_LOCATIONS

app = FastAPI(
    title="Direct S2ST ATC Voice Translation",
    description="An API for low-latency, direct speech-to-speech translation for aviation.",
    version="2.0.0"
)

# Initialize the translator service. This is a heavy object, so we create it once at startup.
translator = S2STranslator()

def get_atc_language_from_geo(lat: float, lon: float) -> str:
    """Finds ATC language from mock database based on location."""
    for lang, coords in ATC_LOCATIONS.items():
        if coords["lat_range"][0] <= lat <= coords["lat_range"][1] and \
           coords["lon_range"][0] <= lon <= coords["lon_range"][1]:
            return lang
    return "en-US" # Default

@app.post("/translate-direct/")
async def translate_direct(
    lat: float = Form(...),
    lon: float = Form(...),
    audio_file: UploadFile = File(...)
):
    """
    Receives an audio file and geolocation, performs direct S2ST,
    and returns the translated audio. The source language is auto-detected.
    """
    if not audio_file.content_type.startswith("audio/"):
        raise HTTPException(status_code=400, detail="Please upload a valid audio file.")

    # 1. Determine target language from aircraft location
    target_ietf_tag = get_atc_language_from_geo(lat, lon)
    target_lang_code = get_lang_code(target_ietf_tag)
    
    # 2. Get audio content
    audio_content = await audio_file.read()

    # 3. Perform translation
    translated_audio_bytes = translator.translate_audio(audio_content, target_lang=target_lang_code)

    if not translated_audio_bytes:
        raise HTTPException(status_code=500, detail="Translation process failed.")

    # 4. Stream the translated audio back to the client
    return StreamingResponse(io.BytesIO(translated_audio_bytes), media_type="audio/wav")

@app.get("/")
def root():
    return {"message": "Welcome to the Direct S2ST ATC Voice Translation API"}