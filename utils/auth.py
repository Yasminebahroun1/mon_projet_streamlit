"""
auth.py
Authentification (hashage SHA-256) et journalisation anonymisée (RGPD).
"""

import hashlib
import logging
import streamlit as st

# ── Journalisation ──────────────────────────────────────────────────────────
LOG_FILE = "app_audit.log"
logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)


def log_event(event: str, details: str = "") -> None:
    """Journalise un événement sans donnée personnelle sensible."""
    logging.info(f"{event} | {details}")


# ── Utilisateurs (mots de passe hashés SHA-256) ─────────────────────────────
USERS: dict[str, str] = {
    "admin": hashlib.sha256("admin123".encode()).hexdigest(),
    "demo":  hashlib.sha256("demo2024".encode()).hexdigest(),
}


def check_password(username: str, password: str) -> bool:
    """Vérifie les identifiants en comparant les hashs SHA-256."""
    hashed = hashlib.sha256(password.encode()).hexdigest()
    return USERS.get(username) == hashed


def is_authenticated() -> bool:
    return st.session_state.get("authenticated", False)


def logout() -> None:
    log_event("LOGOUT", f"user={st.session_state.get('username', '')}")
    for key in ["authenticated", "username", "consent_given", "consent_timestamp"]:
        st.session_state.pop(key, None)
