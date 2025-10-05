# Fichier : ml_service/api_predict.py

import uvicorn
import pickle
import numpy as np
import pandas as pd
from fastapi import FastAPI
from pydantic import BaseModel
import sys

# -------------------------------------------------------------
# 1. INITIALISATION DE L'API ET CHARGEMENT DU MODÈLE
# -------------------------------------------------------------

app = FastAPI(title="NASA Agri NDVI Predictor", version="1.1 - Imputation Ready")

MODEL_PATH = '../artifacts/model.pkl'
MODEL = None
FEATURES = []
IMPUTATION_MEDIANS = {} # Dictionnaire pour stocker les médianes

try:
    with open(MODEL_PATH, 'rb') as file:
        model_data = pickle.load(file)
        MODEL = model_data['model']
        FEATURES = model_data['features']
        # CHARGEMENT DES MÉDIANES SAUVEGARDÉES
        IMPUTATION_MEDIANS = model_data.get('imputation_medians', {}) 
        print(f"Modèle chargé avec succès depuis {MODEL_PATH}")
        print(f"Caractéristiques attendues par le modèle : {len(FEATURES)}")
        print(f"Mediane d'imputation chargée : {len(IMPUTATION_MEDIANS)}")
except FileNotFoundError:
    print(f"ERREUR : Le fichier modèle n'a pas été trouvé à {MODEL_PATH}.")
    print("Veuillez d'abord exécuter 'python train_and_save.py'.")
    # Terminer l'exécution si le modèle n'est pas là
    sys.exit()
except Exception as e:
    print(f"ERREUR lors du chargement du modèle : {e}")
    sys.exit()

# Création dynamique du modèle de données Pydantic (pour la validation)
class FeaturesModel(BaseModel):
    # Les champs sont définis comme optionnels pour permettre la valeur 'null' (None)
    # qui sera gérée par l'imputation ci-dessous
    pass

for feature in FEATURES:
    # Tous les champs attendent un float, et on les marque comme optionnels pour que l'imputation fonctionne
    setattr(FeaturesModel, feature, (float | None, None)) 


# -------------------------------------------------------------
# 2. DÉFINITION DES ROUTES DE L'API
# -------------------------------------------------------------

@app.get("/")
def home():
    """Route de base pour vérifier que l'API est en cours d'exécution."""
    return {"status": "ok", "message": "Le service de prédiction NDVI est actif."}

@app.post("/predict")
def predict(data: FeaturesModel):
    """Effectue une prédiction de CCAN_NDVI_2015 en utilisant les données fournies."""
    if MODEL is None:
        return {"error": "Le modèle de prédiction n'est pas chargé."}
        
    try:
        # Convertir les données d'entrée en DataFrame
        input_data = pd.DataFrame([data.model_dump()], columns=FEATURES)

        # ÉTAPE CLÉ : Imputation des NaN de la requête en utilisant les médianes sauvegardées
        if IMPUTATION_MEDIANS:
             # fillna utilise le dictionnaire pour remplacer les NaN (les valeurs manquantes)
             input_data.fillna(IMPUTATION_MEDIANS, inplace=True) 
        
        # Vérification finale après imputation (au cas où il y aurait eu un problème)
        if input_data.isnull().values.any():
            return {"error": "Les données d'entrée contiennent encore des valeurs manquantes non gérées."}

        # Faire la prédiction
        prediction = MODEL.predict(input_data)

        # Retourner le résultat
        return {
            "prediction": float(prediction[0]),
            "feature_count": len(FEATURES)
        }
    
    except Exception as e:
        return {"error": f"Erreur de prédiction : {e}"}

# -------------------------------------------------------------
# 3. LANCEMENT DU SERVEUR
# -------------------------------------------------------------

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)