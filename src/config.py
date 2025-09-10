# src/config.py
import os
from dotenv import load_dotenv
import torch

load_dotenv()

# GCP Configuration
GCP_PROJECT_ID = os.getenv("GCP_PROJECT_ID")
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

# Hugging Face Configuration
HF_TOKEN = os.getenv("HF_TOKEN")

# Model Configuration
S2ST_MODEL_ID = "facebook/seamless-m4t-v2-large"
DEVICE = "cuda:0" if torch.cuda.is_available() else "cpu"
print(f"Using device: {DEVICE}")

# Geolocation is still needed to determine the target language
# This would be a lookup against an ATC database in a real system
ATC_LOCATIONS = {
    "es-ES": {"lat_range": (36.0, 44.0), "lon_range": (-9.5, 3.5)}, # Spain
    "fr-FR": {"lat_range": (42.0, 51.0), "lon_range": (-5.0, 8.0)},   # France
    "de-DE": {"lat_range": (47.0, 55.0), "lon_range": (5.0, 15.0)},   # Germany
}