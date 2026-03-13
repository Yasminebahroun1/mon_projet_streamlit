"""
test_utils.py — Tests unitaires pour les fonctions utilitaires.
Lancement : python -m pytest tests/
"""

import sys
import os
import hashlib
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from utils.auth import check_password, USERS
from utils.preprocessing import encode_features, split_data


# ── Tests auth ───────────────────────────────────────────────────────────────
def test_check_password_correct():
    assert check_password("admin", "admin123") is True

def test_check_password_wrong():
    assert check_password("admin", "wrongpassword") is False

def test_check_password_unknown_user():
    assert check_password("unknown_user", "any_password") is False

def test_passwords_are_hashed():
    """Les mots de passe ne doivent jamais être stockés en clair."""
    for _, stored_hash in USERS.items():
        assert len(stored_hash) == 64, "Le hash SHA-256 doit faire 64 caractères"
        assert stored_hash != "admin123", "Mot de passe en clair détecté !"


# ── Tests preprocessing ──────────────────────────────────────────────────────
def make_sample_df():
    return pd.DataFrame({
        "age":      [25, 40, 55, 30],
        "bmi":      [22.0, 28.5, 35.0, 19.0],
        "children": [0, 2, 1, 3],
        "smoker":   ["no", "yes", "no", "yes"],
        "region":   ["southwest", "southeast", "northwest", "northeast"],
        "charges":  [3000.0, 15000.0, 8000.0, 20000.0],
    })

def test_encode_features_shape():
    df = make_sample_df()
    X_enc, y, le_smoker, le_region = encode_features(df)
    assert X_enc.shape == (4, 5), f"Attendu (4, 5), obtenu {X_enc.shape}"
    assert len(y) == 4

def test_encode_features_columns():
    df = make_sample_df()
    X_enc, y, _, _ = encode_features(df)
    expected_cols = {"age", "bmi", "children", "smoker_enc", "region_enc"}
    assert set(X_enc.columns) == expected_cols

def test_split_data_sizes():
    df = make_sample_df()
    X_enc, y, _, _ = encode_features(df)
    # Utiliser tout le dataset sans split pour ce petit exemple
    X_train, X_test, y_train, y_test = split_data(X_enc, y, test_size=0.25)
    assert len(X_train) + len(X_test) == len(X_enc)

def test_smoker_encoding_binary():
    df = make_sample_df()
    X_enc, _, le_smoker, _ = encode_features(df)
    unique_vals = set(X_enc["smoker_enc"].unique())
    assert unique_vals.issubset({0, 1}), "smoker_enc doit être binaire (0 ou 1)"
