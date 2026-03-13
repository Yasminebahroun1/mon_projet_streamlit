"""
data_loader.py
Chargement et pseudonymisation du dataset.
Les colonnes directement identifiantes sont supprimées dès l'import (privacy-by-design).
"""

import pandas as pd
import streamlit as st

# Colonnes sensibles à supprimer (RGPD — pseudonymisation)
SENSITIVE_COLS = [
    "nom", "prenom", "date_naissance", "email", "telephone",
    "numero_secu_sociale", "adresse_ip", "ville", "code_postal"
]

# Colonnes utiles pour la modélisation
MODEL_COLS = ["age", "bmi", "children", "smoker", "region", "charges"]


@st.cache_data(show_spinner="Chargement des données...")
def load_data(filepath: str) -> pd.DataFrame:
    """
    Charge le CSV, supprime les colonnes sensibles et retourne
    uniquement les variables nécessaires à la modélisation.
    """
    df = pd.read_csv(filepath)
    df = df.drop(columns=[c for c in SENSITIVE_COLS if c in df.columns], errors="ignore")
    df = df[MODEL_COLS].dropna()
    return df
