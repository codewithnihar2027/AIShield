"""Project configuration and environment variables."""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env file if it exists
load_dotenv()

class Config:
    """Centralized configuration for AIShield."""

    # src/config.py -> parents[0] is src, parents[1] is AI_Shield
    PROJECT_ROOT = Path(__file__).resolve().parents[1]

    # Detector paths
    MODEL_PATH = os.getenv("MODEL_PATH", str(PROJECT_ROOT / "src" / "detector" / "models" / "detector_pipeline.joblib"))
    DATA_PATH = os.getenv("DATA_PATH", str(PROJECT_ROOT / "src" / "detector" / "data_cleaned.csv"))

    # History path
    HISTORY_FILE = os.getenv("HISTORY_FILE", str(PROJECT_ROOT / "results" / "history.json"))

    # Logging
    LOG_FILE = os.getenv("LOG_FILE", str(PROJECT_ROOT / "results" / "firewall.log"))
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

config = Config()