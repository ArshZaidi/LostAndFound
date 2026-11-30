from pathlib import Path

BASE_DIR = Path(__file__).parent
STATIC_DIR = BASE_DIR / "static"

APP_NAME = "Foundry"
APP_TAGLINE = "Every lost thing, found."

BACKEND_BASE_URL = "http://localhost:8000"
API_TIMEOUT = 12.0

STORAGE_NS = "foundry.v1"

# Campus anchor (used by Leaflet + seed coordinates)
CAMPUS_CENTER = [28.5450, 77.1926]
CAMPUS_ZOOM = 16