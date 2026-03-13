"""
3_Resultats.py — Simulateur de tarif en temps réel + page Confidentialité.
"""

import streamlit as st
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.tree import DecisionTreeRegressor
from sklearn.metrics import mean_absolute_error, r2_score

from utils.auth import is_authenticated, log_event
from utils.data_loader import load_data
from utils.preprocessing import encode_features, split_data

if not is_authenticated():
    st.warning("🔒 Veuillez vous connecter depuis la page d'accueil.")
    st.stop()

DATA_PATH = "data/raw/insurance_data.csv"


@st.cache_resource(show_spinner="Chargement du modèle...")
def get_models_for_sim():
    df = load_data(DATA_PATH)
    X_enc, y, le_smoker, le_region = encode_features(df)
    X_train, X_test, y_train, y_test = split_data(X_enc, y)

    lr = LinearRegression()
    lr.fit(X_train, y_train)

    dt = DecisionTreeRegressor(max_depth=4, random_state=42)
    dt.fit(X_train, y_train)

    return lr, dt, le_smoker, le_region, df


lr, dt, le_smoker, le_region, df = get_models_for_sim()

tab_sim, tab_conf = st.tabs(["💶 Simulateur", "🔒 Confidentialité"])

# ── Simulateur ───────────────────────────────────────────────────────────────
with tab_sim:
    st.title("💶 Simulateur de tarif")
    st.caption("Estimez vos frais médicaux annuels. Aucune donnée n'est conservée après la session.")

    col1, col2 = st.columns(2)
    with col1:
        age      = st.slider("Âge", 18, 64, 35, help="Votre âge actuel (18–64 ans)")
        bmi      = st.slider("IMC (kg/m²)", 15.0, 55.0, 28.0, step=0.1,
                             help="Indice de Masse Corporelle. Normale : 18.5–24.9")
        children = st.slider("Nombre d'enfants à charge", 0, 5, 0)
    with col2:
        smoker       = st.selectbox("Fumeur ?", ["Non", "Oui"],
                                    help="Le tabagisme est un facteur de risque majeur")
        region       = st.selectbox("Région (US)", ["southwest", "southeast", "northwest", "northeast"])
        model_choice = st.radio("Modèle", ["Régression Linéaire", "Arbre de Décision"], horizontal=True)

    if st.button("🔍 Simuler mes frais", use_container_width=True):
        smoker_val  = "yes" if smoker == "Oui" else "no"
        smoker_enc  = le_smoker.transform([smoker_val])[0]
        region_enc  = le_region.transform([region])[0]
        X_input     = np.array([[age, bmi, children, smoker_enc, region_enc]])

        pred = (lr if model_choice == "Régression Linéaire" else dt).predict(X_input)[0]
        pred = max(pred, 0)

        st.markdown("---")
        c1, c2, c3 = st.columns(3)
        c1.metric("Estimation annuelle",   f"{pred:,.0f} €")
        c2.metric("Estimation mensuelle",  f"{pred/12:,.0f} €")
        c3.metric("Modèle utilisé",        model_choice.split()[0])

        median_charges = df["charges"].median()
        ratio = pred / median_charges
        if ratio < 0.8:
            risk_label, risk_icon = "Faible", "🟢"
        elif ratio < 1.3:
            risk_label, risk_icon = "Moyen",  "🟡"
        else:
            risk_label, risk_icon = "Élevé",  "🔴"

        direction = "en dessous" if ratio < 1 else "au-dessus"
        st.info(
            f"{risk_icon} **Niveau de risque estimé : {risk_label}** — "
            f"Votre estimation est {direction} de la médiane nationale "
            f"({median_charges:,.0f} €/an)."
        )

        factors = pd.DataFrame({
            "Facteur":       ["Statut fumeur", "IMC", "Âge", "Nb. enfants", "Région"],
            "Votre valeur":  [smoker, f"{bmi:.1f}", str(age), str(children), region],
            "Impact estimé": [
                "🔴 Très élevé" if smoker == "Oui" else "🟢 Neutre",
                "🔴 Élevé"      if bmi > 30 else ("🟡 Modéré" if bmi > 25 else "🟢 Faible"),
                "🟡 Modéré"     if age > 45 else "🟢 Faible",
                "🟡 Modéré"     if children >= 3 else "🟢 Faible",
                "🟡 Modéré",
            ]
        })
        st.markdown("#### Facteurs d'influence")
        st.dataframe(factors, use_container_width=True, hide_index=True)

        log_event("SIMULATION_RUN",
                  f"model={model_choice[:2]}, smoker={smoker}, age_range={'<40' if age < 40 else '>=40'}")
        st.caption("⚠️ Simulation à titre indicatif uniquement. Ne constitue pas un devis contractuel.")

# ── Confidentialité ──────────────────────────────────────────────────────────
with tab_conf:
    st.title("🔒 Confidentialité & Conformité RGPD")
    st.markdown("""
### Protection de vos données

Cette application respecte le **RGPD (UE 2016/679)**.

#### Données utilisées pour la simulation
Uniquement des variables non-identifiantes : âge, IMC, enfants, statut fumeur, région.

#### Ce que nous ne conservons pas
- Aucun nom, email, téléphone, numéro de sécurité sociale
- Aucune donnée de simulation après la session
- Aucune adresse IP dans les journaux

#### Journalisation (logs)
Horodatage, type d'action, statut — sans donnée personnelle. Conservation : **12 mois maximum**.

#### Vos droits (Art. 15–22 RGPD)
- Droit d'accès, de rectification, d'effacement, d'opposition, de portabilité

📧 Contact DPO : dpo@health-insurtech.fr

---
#### Accessibilité (RGAA / WCAG 2.1 — Niveau AA)
| # | Critère | Mise en œuvre |
|---|---------|--------------|
| 1 | Contraste suffisant (1.4.3) | Ratio ≥ 4.5:1 sur tous les textes |
| 2 | Étiquettes de formulaire (1.3.1) | Chaque champ a un `label` + texte `help=` |
| 3 | Navigation clavier (2.1.1) | Toute l'interface accessible sans souris |
    """)
