from pathlib import Path
import os
from dotenv import load_dotenv

load_dotenv()
BASE_DIR = Path(__file__).resolve().parent

DATA_DIR = BASE_DIR / "data"

RAW_DATA = DATA_DIR / "raw"
PROCESSED_DATA = DATA_DIR / "processed"

LOG_DIR = BASE_DIR / "logs"

NEO4J_URI = os.getenv("NEO4J_URI")
NEO4J_USER = os.getenv("NEO4J_USER")
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD")

CMAPSS_PATH = RAW_DATA / "cmapss"

AI4I_PATH = RAW_DATA / "ai4i"

SOP_PATH = RAW_DATA / "sops"

EQUIPMENT_PATH = RAW_DATA / "equipment"

SPARES_PATH = RAW_DATA / "spares"