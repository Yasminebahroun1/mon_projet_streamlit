# Health-InsurTech — Mini Projet Contrôle Continu

> Prédire les frais de santé de manière éthique avec Streamlit & Scikit-learn.

## Structure du projet

```
mon_projet_streamlit/
├── app.py                        # Point d'entrée principal
├── pages/
│   ├── 1_Exploration.py          # Dashboard d'exploration
│   ├── 2_Modele.py               # Modèle ML & analyse des biais
│   └── 3_Resultats.py            # Simulateur + Confidentialité
├── .streamlit/
│   ├── config.toml               # Configuration Streamlit
│   └── secrets.toml              # Secrets (NE PAS committer)
├── data/
│   ├── raw/                      # Données brutes
│   │   └── insurance_data.csv
│   └── processed/                # Données nettoyées (généré)
├── models/
│   └── model.pkl                 # Meilleur modèle sauvegardé
├── utils/
│   ├── __init__.py
│   ├── auth.py                   # Authentification + logs
│   ├── data_loader.py            # Chargement + pseudonymisation
│   ├── preprocessing.py          # Encodage + split train/test
│   └── visualization.py         # Graphiques Plotly réutilisables
├── assets/                       # Images, logos, CSS
├── tests/
│   └── test_utils.py             # Tests unitaires (pytest)
├── requirements.txt
├── .gitignore
└── README.md
```

---

## Installation et lancement local

```bash
# 1. Installer les dépendances
pip install -r requirements.txt

# 2. Lancer l'application
streamlit run app.py
```

Accès : **http://localhost:8501**
Comptes démo : `admin / admin123` · `demo / demo2024`

---

## Lancer les tests

```bash
python -m pytest tests/ -v
```

---

## Déploiement Streamlit Cloud

1. Pousser le projet sur GitHub
2. Aller sur [share.streamlit.io](https://share.streamlit.io)
3. Sélectionner le dépôt, fichier principal : `app.py`
4. Dans **Settings > Secrets**, coller le contenu de `.streamlit/secrets.toml`
5. Cliquer **Deploy**

URL publique HTTPS générée automatiquement.

---

## Conformité RGPD & Éthique

| Mesure | Détail |
|--------|--------|
| Pseudonymisation | Colonnes sensibles supprimées dès le chargement |
| Minimisation | Seules 5 variables non-identifiantes utilisées |
| Consentement | Bandeau obligatoire avant toute utilisation |
| Logs anonymes | Aucune donnée personnelle dans `app_audit.log` |
| Authentification | Hash SHA-256, accès restreint |
| Transparence | Coefficients et structure du modèle affichés |
| Analyse des biais | Résidus par sous-groupe (fumeurs, région) |
