# src/services/translator.py
from transformers import pipeline
from src.config import TRANSLATION_MODEL, HF_TOKEN

def translate_text(text: str, model_name: str = TRANSLATION_MODEL) -> str:
    """
    Translates text using a Hugging Face pipeline.
    """
    try:
        translator = pipeline("translation", model=model_name, token=HF_TOKEN)
        result = translator(text)
        return result[0]['translation_text']
    except Exception as e:
        print(f"Error during translation: {e}")
        return "[Translation Failed]"