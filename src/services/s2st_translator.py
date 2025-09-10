# src/services/s2st_translator.py
import torch
import torchaudio
from transformers import SeamlessM4TModel, SeamlessM4TProcessor
from src.config import S2ST_MODEL_ID, HF_TOKEN, DEVICE
import io

class S2STranslator:
    """
    A service to handle direct Speech-to-Speech Translation
    using Meta's SeamlessM4T model.
    """
    def __init__(self):
        print("Loading SeamlessM4T model...")
        self.processor = SeamlessM4TProcessor.from_pretrained(S2ST_MODEL_ID, token=HF_TOKEN)
        self.model = SeamlessM4TModel.from_pretrained(S2ST_MODEL_ID, token=HF_TOKEN).to(DEVICE)
        print("Model loaded successfully.")

    def translate_audio(self, audio_bytes: bytes, target_lang: str = "spa") -> bytes:
        """
        Translates audio from a source language to a target language.

        Args:
            audio_bytes: The raw bytes of the input audio file (e.g., WAV).
            target_lang: The 3-letter language code for the target language (e.g., 'spa' for Spanish).

        Returns:
            The raw bytes of the translated audio in WAV format.
        """
        if self.model.device.type == "cpu":
            print("Warning: Running on CPU. Translation will be very slow.")

        try:
            # 1. Decode the input audio bytes and resample to 16kHz as required by the model
            waveform, orig_freq = torchaudio.load(io.BytesIO(audio_bytes))
            resampler = torchaudio.transforms.Resample(orig_freq, 16000)
            resampled_waveform = resampler(waveform)

            # 2. Process the audio for the model. Source language is auto-detected.
            audio_inputs = self.processor(
                audios=resampled_waveform,
                return_tensors="pt",
                sampling_rate=16000
            ).to(DEVICE)

            # 3. Generate translated audio. This is the core S2ST step.
            # `generate_speech=True` is the key to getting audio output.
            audio_array_from_audio = self.model.generate(
                **audio_inputs,
                tgt_lang=target_lang,
                generate_speech=True
            )[0].cpu().numpy().squeeze()

            # 4. Convert the output numpy array back to WAV audio bytes
            buffer = io.BytesIO()
            # The model's output sample rate is 16kHz
            torchaudio.save(buffer, torch.from_numpy(audio_array_from_audio).unsqueeze(0), 16000, format="wav")
            buffer.seek(0)
            
            return buffer.read()

        except Exception as e:
            print(f"An error occurred during S2ST translation: {e}")
            return b""

# Helper to map IETF language tags (e.g., 'es-ES') to SeamlessM4T 3-letter codes
def get_lang_code(ietf_tag: str) -> str:
    lang_map = {
        "en-US": "eng", "es-ES": "spa", "fr-FR": "fra",
        "de-DE": "deu", "ru-RU": "rus", "zh-CN": "cmn",
        "ja-JP": "jpn", "ar-SA": "arb"
        # Add other necessary mappings
    }
    return lang_map.get(ietf_tag.split('-')[0], "eng") # Default to English