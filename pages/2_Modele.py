"""
2_Modele.py — Modélisation interprétable & analyse des biais.
Régression Linéaire + Arbre de Décision, métriques, biais par sous-groupe.
"""

import streamlit as st
import pandas as pd
import numpy as np
import joblib
import os
from sklearn.linear_model import LinearRegression
from sklearn.tree import DecisionTreeRegressor, export_text
from sklearn.metrics import mean_absolute_error, r2_score

from utils.auth import is_authenticated
from utils.data_loader import load_data
from utils.preprocessing import encode_features, split_data
from utils import visualization as viz

if not is_authenticated():
    st.warning("🔒 Veuillez vous connecter depuis la page d'accueil.")
    st.stop()

DATA_PATH  = "data/raw/insurance_data.csv"
MODEL_PATH = "models/model.pkl"


@st.cache_resource(show_spinner="Entraînement des modèles...")
def get_models():
    df = load_data(DATA_PATH)
    X_enc, y, le_smoker, le_region = encode_features(df)
    X_train, X_test, y_train, y_test = split_data(X_enc, y)

    lr = LinearRegression()
    lr.fit(X_train, y_train)

    dt = DecisionTreeRegressor(max_depth=4, random_state=42)
    dt.fit(X_train, y_train)

    y_pred_lr = lr.predict(X_test)
    y_pred_dt = dt.predict(X_test)

    metrics = {
        "lr": {"mae": mean_absolute_error(y_test, y_pred_lr),
               "r2":  r2_score(y_test, y_pred_lr)},
        "dt": {"mae": mean_absolute_error(y_test, y_pred_dt),
               "r2":  r2_score(y_test, y_pred_dt)},
    }

    # Sauvegarde du meilleur modèle
    best = lr if metrics["lr"]["r2"] >= metrics["dt"]["r2"] else dt
    os.makedirs("models", exist_ok=True)
    joblib.dump({"model": best, "le_smoker": le_smoker, "le_region": le_region}, MODEL_PATH)

    return lr, dt, le_smoker, le_region, X_test, y_test, y_pred_lr, y_pred_dt, metrics


lr, dt, le_smoker, le_region, X_test, y_test, y_pred_lr, y_pred_dt, metrics = get_models()

st.title("🤖 Modèle & Analyse des biais")

# ── Comparaison des modèles ──────────────────────────────────────────────────
st.markdown("### Comparaison des modèles")
col1, col2 = st.columns(2)

with col1:
    st.markdown("#### Régression Linéaire")
    st.metric("MAE", f"{metrics['lr']['mae']:,.0f} €")
    st.metric("R²",  f"{metrics['lr']['r2']:.3f}")
    coef_df = pd.DataFrame({
        "Variable":        ["Âge", "IMC", "Enfants", "Fumeur (oui=1)", "Région (encodée)"],
        "Coefficient (€)": [round(c, 2) for c in lr.coef_]
    }).sort_values("Coefficient (€)", ascending=False)
    st.markdown("**Coefficients — impact sur les frais :**")
    st.dataframe(coef_df, use_container_width=True, hide_index=True)

with col2:
    st.markdown("#### Arbre de Décision (max_depth=4)")
    st.metric("MAE", f"{metrics['dt']['mae']:,.0f} €")
    st.metric("R²",  f"{metrics['dt']['r2']:.3f}")
    st.markdown("**Importance des variables :**")
    feat_labels = ["Âge", "IMC", "Enfants", "Fumeur", "Région"]
    st.plotly_chart(
        viz.bar_feature_importance(dt.feature_importances_, feat_labels),
        use_container_width=True
    )

# ── Analyse des biais ────────────────────────────────────────────────────────
st.markdown("---")
st.markdown("### ⚖️ Analyse des biais")

df_test = X_test.copy()
df_test["charges_reel"] = y_test.values
df_test["pred_lr"]      = y_pred_lr
df_test["erreur_lr"]    = df_test["charges_reel"] - df_test["pred_lr"]
df_test["smoker_label"] = df_test["smoker_enc"].map({0: "Non-fumeur", 1: "Fumeur"})

col3, col4 = st.columns(2)
with col3:
    bias = (
        df_test.groupby("smoker_label")[["erreur_lr"]]
        .mean().reset_index()
        .rename(columns={"smoker_label": "Statut", "erreur_lr": "Erreur moyenne (€)"})
    )
    st.markdown("**Erreur moyenne par statut fumeur (Régression Linéaire)**")
    st.dataframe(bias, use_container_width=True, hide_index=True)

    diff = abs(bias["Erreur moyenne (€)"].iloc[0] - bias["Erreur moyenne (€)"].iloc[1])
    if diff > 1000:
        st.warning("⚠️ Biais détecté : écart significatif entre fumeurs et non-fumeurs.")
    else:
        st.success("✅ Pas de biais majeur détecté entre les deux groupes.")

with col4:
    st.markdown("**Mesures d'atténuation mises en place**")
    st.info("""
- Surveillance des résidus par sous-groupe (fumeurs, région)
- Le **sexe** est exclu du modèle (variable potentiellement discriminante)
- Rapport d'équité affiché dans ce tableau de bord
- Calibration régulière du modèle recommandée
- Remplacement possible de `smoker` par un indicateur de risque agrégé
    """)

# ── Structure de l'arbre ────────────────────────────────────────────────────
st.markdown("---")
st.markdown("### Structure de l'arbre de décision")
tree_text = export_text(dt, feature_names=["age", "bmi", "children", "smoker_enc", "region_enc"])
display_text = tree_text[:2500] + "\n[tronqué...]" if len(tree_text) > 2500 else tree_text
st.code(display_text, language="text")

st.caption(f"Meilleur modèle sauvegardé dans `{MODEL_PATH}`")
