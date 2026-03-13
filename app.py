"""
app.py — Point d'entrée principal Health-InsurTech
Gère : configuration de la page, authentification, consentement RGPD, navigation.
"""

import datetime
import streamlit as st
from utils.auth import check_password, is_authenticated, logout, log_event

# ── Configuration de la page ────────────────────────────────────────────────
st.set_page_config(
    page_title="Health-InsurTech",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ── Page de connexion avec consentement RGPD ────────────────────────────────
def show_login():
    st.markdown("""
    <div style='text-align:center; padding: 2rem 0 1rem;'>
        <h1 style='color:#1F4E79;'>🏥 Health-InsurTech</h1>
        <p style='color:#555;'>Estimation éthique de vos frais médicaux</p>
    </div>
    """, unsafe_allow_html=True)

    # Bandeau consentement RGPD obligatoire
    with st.expander("📋 Politique de confidentialité & Consentement RGPD", expanded=True):
        st.markdown("""
**Responsable du traitement :** Health-InsurTech

**Données collectées :** Uniquement des données non-identifiantes nécessaires à la simulation
(âge, IMC, nombre d'enfants, statut fumeur, région). Aucune donnée directement identifiante n'est traitée.

**Finalité :** Simulation du tarif d'assurance santé à titre informatif uniquement.

**Durée de conservation :** Données de simulation : durée de la session uniquement.
Logs d'accès : 12 mois maximum.

**Vos droits :** Accès, rectification, suppression, opposition, portabilité (Art. 15-22 RGPD).
Contact : dpo@health-insurtech.fr

**Base légale :** Consentement explicite (Art. 6.1.a & Art. 9.2.a RGPD).
        """)
        consent = st.checkbox(
            "✅ J'ai lu et j'accepte la politique de confidentialité "
            "et le traitement de mes données à des fins de simulation."
        )

    st.markdown("---")
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown("#### Connexion")
        username = st.text_input("Nom d'utilisateur")
        password = st.text_input("Mot de passe", type="password")

        if st.button("Se connecter", use_container_width=True):
            if not consent:
                st.error("⚠️ Vous devez accepter la politique de confidentialité.")
                log_event("LOGIN_REFUSED", "consent_not_given")
            elif check_password(username, password):
                st.session_state["authenticated"] = True
                st.session_state["username"] = username
                st.session_state["consent_given"] = True
                st.session_state["consent_timestamp"] = datetime.datetime.now().isoformat()
                log_event("LOGIN_SUCCESS", f"user={username}")
                st.rerun()
            else:
                st.error("❌ Identifiants incorrects.")
                log_event("LOGIN_FAILED", f"user={username}")

        st.info("💡 Comptes démo : `admin / admin123` ou `demo / demo2024`")


# ── Sidebar de navigation ────────────────────────────────────────────────────
# Streamlit génère automatiquement le menu des pages depuis le dossier pages/
# On ajoute uniquement les infos utilisateur et le bouton de déconnexion
def show_sidebar():
    with st.sidebar:
        st.markdown("### 🏥 Health-InsurTech")
        st.caption(f"Connecté : **{st.session_state.get('username', '')}**")
        st.markdown("---")
        if st.button("🚪 Se déconnecter"):
            logout()
            st.rerun()


# ── Page d'accueil ────────────────────────────────────────────────────────────
def show_home():
    st.title("🏥 Health-InsurTech")
    st.markdown("### Bienvenue sur la plateforme d'estimation éthique des frais médicaux")

    col1, col2, col3, col4 = st.columns(4)
    col1.info("📊 **Exploration**\nAnalyse et visualisation des données")
    col2.info("🤖 **Modèle**\nRégression interprétable & analyse des biais")
    col3.info("💶 **Simulateur**\nEstimez vos frais en temps réel")
    col4.info("🔒 **RGPD**\nDonnées protégées, modèle transparent")

    st.markdown("---")
    st.markdown("""
    #### À propos de ce projet
    Cette application démontre comment construire un outil d'IA **éthique et transparent** :
    - Les données personnelles identifiantes sont **supprimées dès le chargement** (pseudonymisation)
    - Le modèle utilise uniquement des variables **non-discriminantes**
    - Les prédictions sont **expliquées** (coefficients, importance des variables)
    - Une **analyse des biais** est disponible dans l'onglet Modèle
    """)


# ── Point d'entrée ────────────────────────────────────────────────────────────
if not is_authenticated():
    show_login()
else:
    show_sidebar()
    show_home()
