from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BASE_DIR.parent


class Config:
    DATABASE_PATH = str(BASE_DIR / "smart_irrigation.db")
    MODEL_PATH = str(PROJECT_ROOT / "ai_model" / "model.pkl")
    HISTORY_LIMIT = 50
    FRONTEND_DIR = PROJECT_ROOT / "frontend"
