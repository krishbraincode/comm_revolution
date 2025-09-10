# src/main.py
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.responses import StreamingResponse
import io

from src.graph.builder import create_translation_graph
from src.services.geolocation import get_nearest_atc_language

app = FastAPI(
    title="ATC Real-Time Voice Translation",
    description="An API for real-time speech-to-speech translation for aviation.",
    version="1.0.0"
)

# Initialize the translation graph
translation_graph = create_translation_graph()

@app.post("/translate-voice/")
async def translate_voice(
    lat: float = Form(...),
    lon: float = Form(...),
    source_language: str = Form(...), # e.g., 'en-US'
    file: UploadFile = File(...)
):
    """
    Receives an audio file and geolocation, translates it, and returns the translated audio.
    """
    if not file.content_type.startswith("audio/"):
        raise HTTPException(status_code=400, detail="Invalid file type. Please upload an audio file.")

    # 1. Get ATC language based on geo-location
    atc_language = get_nearest_atc_language(lat, lon)
    
    # 2. Read audio content
    audio_content = await file.read()

    # 3. Prepare initial state for the graph
    initial_state = {
        "messages": [audio_content],
        "pilot_language": source_language,
        "atc_language": atc_language
    }

    # 4. Run the graph to get the translated audio
    final_state = translation_graph.invoke(initial_state)
    translated_audio_bytes = final_state['messages'][-1]

    if not translated_audio_bytes:
        raise HTTPException(status_code=500, detail="Translation process failed.")

    # 5. Stream the audio back to the client
    return StreamingResponse(io.BytesIO(translated_audio_bytes), media_type="audio/mpeg")

@app.get("/")
def read_root():
    return {"message": "Welcome to the ATC Voice Translation API"}