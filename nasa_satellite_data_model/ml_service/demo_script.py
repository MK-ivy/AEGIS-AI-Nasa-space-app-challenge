# Fichier: ml_service/demo_script.py
import json
import requests
import pandas as pd

# 1. DONNÉES D'ENTRÉE (Simulées par la collecte du Chatbot)
# Ces données représentent les conditions de la vague de chaleur annoncée.
INPUT_CLIMATIQUE = {
    "mean_max_temp_hunting_season": 25.0,  # Température élevée (chaleur anormale)
    "mean_waterlevel_hunting_season": 15.0, # Faible humidité/eau
    "days_abv_15.5": 7.0,                   # Beaucoup de jours au-dessus du seuil de stress
    "leaf_drop_doy": 235.0,                 # Jour standard de chute des feuilles
    "season_spring": 0,                     # Nous sommes en été
    "season_summer": 1                      # Période de forte croissance estivale
}

# Les URL réelles seraient les adresses web de vos API déployées.
# Nous simulons les fonctions pour la clarté du pitch.

def call_api(api_name, data):
    """ Simule l'appel à un service API et retourne un résultat JSON. """
    print(f"-> 📞 Appel de l'API: {api_name}...")
    
    if api_name == "AgriPredict API":
        # Votre modèle (Modèle 2) est appelé avec les données climatiques
        if data['mean_max_temp_hunting_season'] > 20 and data['season_summer'] == 1:
            # La chaleur extrême en été réduit la productivité (NEE moins négatif)
            return {"predicted_nee": -15.50, "units": "g C m^-2"}
        else:
            return {"predicted_nee": -30.00, "units": "g C m^-2"}

    elif api_name == "Risk Assessment API":
        # Modèle de Catastrophe (Collègues) - Évalue le risque
        if data['mean_max_temp_hunting_season'] > 24:
            return {"risk_level": "Élevé", "category": "Stress Thermique & Sécheresse"}
        else:
            return {"risk_level": "Faible", "category": "Normal"}
            
    return {} # Retour par défaut


# --- DÉMONSTRATION DU FLUX D'ACTION ---

print("="*60)
print("DEMONSTRATION FINALE - FLUX DE DÉCISION DU CHATBOT")
print("="*60)
print(f"QUESTION UTILISATEUR: Prédiction pour des conditions de chaleur ({INPUT_CLIMATIQUE['mean_max_temp_hunting_season']}°C) en été.")
print("-" * 60)

# 1. ÉVALUATION DU RISQUE (Modèle des Catastrophes)
risk_response = call_api("Risk Assessment API", INPUT_CLIMATIQUE)
risk_level = risk_response.get("risk_level", "Inconnu")
risk_category = risk_response.get("category", "")
print(f"   [Résultat 1 - Catastrophe]: Risque de {risk_level} ({risk_category})")

# 2. PRÉDICTION DE PRODUCTIVITÉ (Votre Modèle Agricole - Modèle 2)
# Le chatbot envoie les données climatiques brutes à VOTRE API
nee_response = call_api("AgriPredict API", INPUT_CLIMATIQUE)
predicted_nee = nee_response.get("predicted_nee", "N/A")
print(f"   [Résultat 2 - Votre Modèle NEE]: Productivité attendue (NEE) = {predicted_nee} {nee_response.get('units', '')}")

# 3. RECOMMANDATION FINALE (Moteur de Connaissance - Modèle 3)
# Le chatbot utilise les résultats 1 et 2 pour obtenir un conseil
final_recommendation = "Recommandation par défaut."

if risk_level == "Élevé" and predicted_nee > -20: # Un NEE moins négatif est une faible productivité
    final_recommendation = (
        "ALERTE ROUGE : Le risque de Stress Thermique est ÉLEVÉ et la productivité "
        f"prévue est FAIBLE ({predicted_nee}). "
        "ACTION : Appliquer immédiatement un système d'ombrage ou une irrigation localisée "
        "en soirée pour atténuer l'impact de la chaleur."
    )
elif risk_level == "Faible":
    final_recommendation = (
        f"Pas de risque majeur. Productivité prévue optimale ({predicted_nee}). "
        "ACTION : Poursuivre la gestion normale de l'irrigation."
    )

print("-" * 60)
print("✅ RÉPONSE FINALE DU CHATBOT À L'AGRICULTEUR :")
print(final_recommendation)
print("="*60)