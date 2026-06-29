# app/services/prediction.py
import numpy as np
import pandas as pd
import joblib
from datetime import datetime
from app.config.setting import settings
from app.services.meteo import get_jour_info, get_meteo_jour

# Chargement modèle et encodeurs — une seule fois au démarrage
xgb        = joblib.load(settings.model_path)
le_borough  = joblib.load(settings.borough_enc)
le_category = joblib.load(settings.category_enc)


def get_risque(proba: float) -> str:
    if proba >= settings.seuil_eleve:
        return "Risque Élevé"
    elif proba >= settings.seuil_modere:
        return "Risque Modéré"
    elif proba >= settings.seuil_faible:
        return "Risque Faible"
    else:
        return "Très Faible"


def build_explication(
    zone       : str,
    category   : str,
    probabilite: float,
    risque     : str,
    meteo      : dict,
    est_ferie  : int,
) -> str:
    temp   = meteo["temp_moyenne"]
    precip = meteo["precipitation"]
    source = meteo["source"]

    if temp < 0:
        meteo_desc = f"des températures négatives ({temp:.1f}°C)"
    elif temp < 10:
        meteo_desc = f"des températures froides ({temp:.1f}°C)"
    elif temp < 20:
        meteo_desc = f"des températures modérées ({temp:.1f}°C)"
    else:
        meteo_desc = f"des températures élevées ({temp:.1f}°C)"

    if precip < 5:
        precip_desc = "un temps sec"
    elif precip < 20:
        precip_desc = "de légères précipitations"
    elif precip < 50:
        precip_desc = "des précipitations modérées"
    else:
        precip_desc = "de fortes précipitations"

    feries_desc = (
        "Ce jour est un jour férié, ce qui peut influencer l'activité des services."
        if est_ferie else
        "Aucun jour férié ce jour."
    )

    if risque == "Risque Élevé":
        synthese = (
            f"Le niveau de risque pour les incidents de type « {category} » "
            f"dans la zone {zone} est élevé ({probabilite:.1f}%). "
        )
    elif risque == "Risque Modéré":
        synthese = (
            f"Un risque modéré ({probabilite:.1f}%) est estimé pour les incidents "
            f"de type « {category} » dans la zone {zone}. "
        )
    elif risque == "Risque Faible":
        synthese = (
            f"Le risque d'apparition d'incidents « {category} » dans la zone {zone} "
            f"est faible ({probabilite:.1f}%). "
        )
    else:
        synthese = (
            f"Le risque d'incidents « {category} » dans la zone {zone} "
            f"est très faible ({probabilite:.1f}%). "
        )

    meteo_phrase = (
        f"Les conditions météorologiques ({source}) indiquent {meteo_desc} "
        f"avec {precip_desc} ({precip:.1f} mm). "
    )

    return synthese + meteo_phrase + feries_desc


def predire(
    zone      : str,
    category  : str,
    date_cible: datetime,
    latitude  : float,
    longitude : float,
) -> dict:

    # Validation
    if zone not in le_borough.classes_:
        raise ValueError(f"Zone invalide. Valeurs acceptées : {list(le_borough.classes_)}")
    if category not in le_category.classes_:
        raise ValueError(f"Catégorie invalide. Valeurs acceptées : {list(le_category.classes_)}")

    # Infos jour
    semaine, est_ferie = get_jour_info(date_cible)

    mois         = date_cible.month
    jour_semaine = date_cible.weekday()
    jour_mois    = date_cible.day
    is_weekend   = 1 if jour_semaine >= 5 else 0

    saison = (
        0 if mois in [12, 1, 2] else
        1 if mois in [3, 4, 5]  else
        2 if mois in [6, 7, 8]  else 3
    )

    # Météo jour exact
    meteo = get_meteo_jour(latitude, longitude, date_cible)

    # Construction features — même ordre que l'entraînement
    X_pred = pd.DataFrame([{
        'borough_enc'  : le_borough.transform([zone])[0],
        'category_enc' : le_category.transform([category])[0],
        'jour_semaine' : jour_semaine,
        'jour_mois'    : jour_mois,
        'semaine_sin'  : np.sin(2 * np.pi * semaine / 52),
        'semaine_cos'  : np.cos(2 * np.pi * semaine / 52),
        'mois_sin'     : np.sin(2 * np.pi * mois / 12),
        'mois_cos'     : np.cos(2 * np.pi * mois / 12),
        'temp_moyenne' : meteo['temp_moyenne'],
        'precipitation': meteo['precipitation'],
        'est_ferie'    : est_ferie,
        'is_weekend'   : is_weekend,
        'saison'       : saison,
    }])

    # Prédiction
    proba_raw = float(xgb.predict_proba(X_pred)[0][1])
    proba     = round(proba_raw * 100, 1)
    risque    = get_risque(proba_raw)

    explication = build_explication(
        zone        = zone,
        category    = category,
        probabilite = proba,
        risque      = risque,
        meteo       = meteo,
        est_ferie   = est_ferie,
    )

    return {
        'zone'        : zone,
        'category'    : category,
        'period'      : date_cible.strftime('%Y-%m-%d'),
        'semaine'     : int(semaine),
        'probabilite' : proba,
        'risque'      : risque,
        'meteo'       : meteo,
        'est_ferie'   : est_ferie,
        'explication' : explication,
    }