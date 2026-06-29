# app/services/meteo.py
import requests
import pandas as pd
from datetime import datetime, timedelta
import holidays


def get_jour_info(date_cible: datetime) -> tuple:
    """Retourne (semaine, est_ferie)"""
    semaine   = date_cible.isocalendar().week
    us_hol    = holidays.US(state='NY', years=date_cible.year)
    est_ferie = 1 if date_cible.date() in us_hol else 0
    return semaine, est_ferie


def get_meteo_jour(lat: float, lon: float, date_cible: datetime) -> dict:
    """Météo pour un jour exact"""
    aujourd_hui  = datetime.now().date()
    date_cible_d = date_cible.date()
    delta        = (date_cible_d - aujourd_hui).days

    if 0 <= delta <= 16:
        try:
            params = {
                "latitude"     : lat,
                "longitude"    : lon,
                "daily"        : "temperature_2m_mean,precipitation_sum",
                "timezone"     : "America/New_York",
                "forecast_days": 16,
            }
            resp  = requests.get(
                "https://api.open-meteo.com/v1/forecast",
                params=params, timeout=15
            )
            daily         = pd.DataFrame(resp.json().get("daily", {}))
            daily['date'] = pd.to_datetime(daily['time']).dt.date
            jour          = daily[daily['date'] == date_cible_d]

            if jour.empty:
                return _fallback_historique(lat, lon, date_cible)

            return {
                'temp_moyenne' : round(float(jour['temperature_2m_mean'].values[0]), 2),
                'precipitation': round(float(jour['precipitation_sum'].values[0]), 2),
                'source'       : 'forecast'
            }
        except Exception:
            return _fallback_historique(lat, lon, date_cible)
    else:
        return _fallback_historique(lat, lon, date_cible)


def _fallback_historique(lat: float, lon: float, date_cible: datetime) -> dict:
    """Même jour année précédente depuis archive"""
    try:
        ref    = date_cible.replace(year=date_cible.year - 1)
        params = {
            "latitude"  : lat,
            "longitude" : lon,
            "start_date": ref.strftime("%Y-%m-%d"),
            "end_date"  : ref.strftime("%Y-%m-%d"),
            "daily"     : "temperature_2m_mean,precipitation_sum",
            "timezone"  : "America/New_York",
        }
        resp = requests.get(
            "https://archive.open-meteo.com/v1/archive",
            params=params, timeout=15
        )
        data = pd.DataFrame(resp.json().get("daily", {}))

        if data.empty or 'temperature_2m_mean' not in data.columns:
            return {'temp_moyenne': 15.0, 'precipitation': 5.0, 'source': 'défaut'}

        return {
            'temp_moyenne' : round(float(data['temperature_2m_mean'].values[0]), 2),
            'precipitation': round(float(data['precipitation_sum'].values[0]), 2),
            'source'       : 'historique'
        }
    except Exception:
        return {'temp_moyenne': 15.0, 'precipitation': 5.0, 'source': 'défaut'}