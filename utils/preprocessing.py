"""
preprocessing.py
Encodage et séparation train/test pour la modélisation.
"""

import pandas as pd
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split


def encode_features(df: pd.DataFrame):
    """
    Encode les variables catégorielles (smoker, region).
    Retourne X encodé, y, et les encodeurs pour la prédiction.
    """
    X = df.drop(columns=["charges"]).copy()
    y = df["charges"]

    le_smoker = LabelEncoder()
    le_region = LabelEncoder()

    X["smoker_enc"] = le_smoker.fit_transform(X["smoker"])
    X["region_enc"] = le_region.fit_transform(X["region"])

    X_enc = X[["age", "bmi", "children", "smoker_enc", "region_enc"]]

    return X_enc, y, le_smoker, le_region


def split_data(X, y, test_size: float = 0.2, random_state: int = 42):
    """Sépare les données en ensembles d'entraînement et de test."""
    return train_test_split(X, y, test_size=test_size, random_state=random_state)
