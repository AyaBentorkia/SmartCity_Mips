# app/models/schema.py
from pydantic import BaseModel, validator
from datetime import datetime


class ModelInput(BaseModel):
    zone      : str
    category  : str
    period    : str    # YYYY-MM-DD
    latitude  : float
    longitude : float

    @validator('zone')
    def zone_upper(cls, v):
        return v.upper().strip()

    @validator('period')
    def period_valid(cls, v):
        try:
            datetime.strptime(v, "%Y-%m-%d")
        except ValueError:
            raise ValueError("Format invalide — attendu : YYYY-MM-DD")
        return v


class ModelOutput(BaseModel):
    zone        : str
    category    : str
    period      : str
    semaine     : int
    probabilite : float
    risque      : str
    meteo       : dict
    est_ferie   : int
    explication : str