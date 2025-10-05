

from fastapi import FastAPI
from pydantic import BaseModel
import pandas as pd
import uvicorn
import joblib
import json
import os # Ajout de os pour les chemins

# --- 1. SCHÉMA D'ENTRÉE (Le Contrat de l'API) ---
# Utilise des underscores (_) au lieu de points (.)
class PredictionInput(BaseModel):
    mean_max_temp_hunting_season: float
    mean_waterlevel_hunting_season: float
    days_abv_15_5: float 
    leaf_drop_doy: float
    season_spring: int
    season_summer: int

# --- 2. INITIALISATION ET CHARGEMENT DU MODÈLE (Chargement Réel) ---
app = FastAPI(title="NASA AgriPredict API")

# Chemins des artefacts
ARTIFACTS_DIR = 'ml_service/artifacts'
MODEL_PATH = os.path.join(ARTIFACTS_DIR, 'agricultural_model.pkl')
FEATURES_PATH = os.path.join(ARTIFACTS_DIR, 'features_order.json')

model = None
FEATURE_ORDER = []

try:
    # 1. Charger le modèle entraîné
    model = joblib.load(MODEL_PATH)
    
    # 2. Charger l'ordre des features (contrat d'API)
    with open(FEATURES_PATH, 'r') as f:
        FEATURE_ORDER = json.load(f)
    
    print("INFO: Modèle et caractéristiques chargés avec succès pour l'API.")

except Exception as e:
    print(f"FATAL ERROR: Impossible de charger les artefacts. L'API utilisera des valeurs par défaut. Erreur: {e}")
    # En cas d'échec du chargement, on réutilise la logique de simulation pour ne pas planter
    FEATURE_ORDER = [
        'mean_max_temp_hunting_season', 'mean_waterlevel_hunting_season', 
        'days_abv_15_5', 'leaf_drop_doy', 'season_spring', 'season_summer'
    ]


# --- 3. LOGIQUE DE PRÉDICTION (Utilisation du Modèle Réel) ---
def get_prediction_logic(data: dict) -> float:
    
    if model is None:
       
        if data['season_summer'] == 1 and data['mean_max_temp_hunting_season'] > 20.0:
            return -25.0
        return -30.0
        
    # Utilisation du VRAI Modèle
    df_input = pd.DataFrame([data], columns=FEATURE_ORDER)
    predicted_value = model.predict(df_input)[0] 
    
    return predicted_value


# --- 4. POINT D'ACCÈS DE L'API ---
@app.post("/predict_nee")
def predict_nee(data: PredictionInput):
    """
    Accepte les données climatiques et retourne la prédiction du NEE.
    """
    try:
        predicted_value = get_prediction_logic(data.dict())
        
        return {
            "prediction_status": "success",
            "predicted_nee": round(predicted_value, 2),
            "units": "g C m^-2"
        }
    except Exception as e:
        return {"prediction_status": "error", "message": str(e)}