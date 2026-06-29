# app/config/setting.py
from pathlib import Path
from pydantic_settings import BaseSettings

BASE_DIR = Path(__file__).resolve().parent.parent

class Settings(BaseSettings):
    # model_path   : Path = BASE_DIR / "models_ml" / "calibrated_lgbm.pkl"
    model_path   : Path = BASE_DIR / "models_ml" / "calibrated_xgb.pkl"
    borough_enc  : Path = BASE_DIR / "models_ml" / "le_borough.pkl"
    category_enc : Path = BASE_DIR / "models_ml" / "le_category.pkl"

    seuil_eleve  : float = 0.75
    seuil_modere : float = 0.50
    seuil_faible : float = 0.25

    class Config:
        env_file = ".env"
        extra = "ignore"
        protected_namespaces = ()

settings = Settings()