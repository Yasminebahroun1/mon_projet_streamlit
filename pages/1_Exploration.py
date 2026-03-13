"""
1_Exploration.py — Dashboard d'exploration des données
Corrélations IMC / Âge / Frais médicaux.
"""

import streamlit as st
from utils.auth import is_authenticated
from utils.data_loader import load_data
from utils import visualization as viz

if not is_authenticated():
    st.warning("🔒 Veuillez vous connecter depuis la page d'accueil.")
    st.stop()

DATA_PATH = "data/raw/insurance_data.csv"
df = load_data(DATA_PATH)

st.title("📊 Exploration des données")
st.caption("Visualisation des corrélations entre l'IMC, l'âge et les frais médicaux.")

# ── Métriques globales ──────────────────────────────────────────────────────
col1, col2, col3, col4 = st.columns(4)
col1.metric("Nombre de clients", f"{len(df):,}")
col2.metric("Frais moyens / an", f"{df['charges'].mean():,.0f} €")
col3.metric("IMC moyen", f"{df['bmi'].mean():.1f}")
col4.metric("% Fumeurs", f"{(df['smoker'] == 'yes').mean() * 100:.0f}%")

st.markdown("---")

# ── Graphiques ──────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4 = st.tabs(["IMC & Frais", "Âge & Frais", "Distribution", "Par région"])

with tab1:
    st.plotly_chart(viz.scatter_bmi_charges(df), use_container_width=True)

with tab2:
    st.plotly_chart(viz.scatter_age_charges(df), use_container_width=True)

with tab3:
    st.plotly_chart(viz.histogram_charges(df), use_container_width=True)

with tab4:
    st.plotly_chart(viz.bar_region_charges(df), use_container_width=True)
