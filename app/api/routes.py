# app/api/routes.py
from datetime import datetime
from fastapi import APIRouter, HTTPException
from app.models.schema import ModelInput, ModelOutput
from app.services.prediction import predire

router = APIRouter(prefix="/api", tags=["incidents"])


@router.post("/predict", response_model=ModelOutput)
async def predict(request: ModelInput):
    try:
        date_cible = datetime.strptime(request.period, "%Y-%m-%d")

        result = predire(
            zone       = request.zone,
            category   = request.category,
            date_cible = date_cible,
            latitude   = request.latitude,
            longitude  = request.longitude,
        )
        return result

    except ValueError as e:
        print(f"[DEBUG] ValueError: {e}")  # ← ça t'affichera exactement le message
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur inattendue : {str(e)}")