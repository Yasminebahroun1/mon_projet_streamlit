"""
visualization.py
Fonctions de visualisation Plotly réutilisables.
"""

import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

COLORS = {"yes": "#E24B4A", "no": "#1D9E75"}
LAYOUT = dict(plot_bgcolor="white", paper_bgcolor="white")


def scatter_bmi_charges(df: pd.DataFrame):
    fig = px.scatter(
        df, x="bmi", y="charges", color="smoker",
        color_discrete_map=COLORS,
        labels={"bmi": "IMC (kg/m²)", "charges": "Frais (€)", "smoker": "Fumeur"},
        title="Corrélation IMC — Frais médicaux",
        opacity=0.7, hover_data=["age", "children"]
    )
    fig.update_layout(**LAYOUT)
    return fig


def scatter_age_charges(df: pd.DataFrame):
    import numpy as np
    fig = px.scatter(
        df, x="age", y="charges", color="smoker",
        color_discrete_map=COLORS,
        labels={"age": "Âge", "charges": "Frais (€)", "smoker": "Fumeur"},
        title="Corrélation Âge — Frais médicaux",
        opacity=0.65
    )
    # Droite de tendance globale (régression linéaire simple, sans statsmodels)
    x_vals = df["age"].values
    y_vals = df["charges"].values
    m, b = np.polyfit(x_vals, y_vals, 1)
    x_line = np.array([x_vals.min(), x_vals.max()])
    fig.add_scatter(x=x_line, y=m * x_line + b,
                    mode="lines", name="Tendance",
                    line=dict(color="#555555", width=2, dash="dash"))
    fig.update_layout(**LAYOUT)
    return fig


def histogram_charges(df: pd.DataFrame):
    fig = px.histogram(
        df, x="charges", color="smoker", nbins=50, barmode="overlay",
        color_discrete_map=COLORS,
        labels={"charges": "Frais médicaux annuels (€)", "smoker": "Fumeur"},
        title="Distribution des frais médicaux par statut fumeur",
        opacity=0.75
    )
    fig.update_layout(**LAYOUT)
    return fig


def bar_region_charges(df: pd.DataFrame):
    region_avg = (
        df.groupby("region")["charges"].mean()
        .reset_index().sort_values("charges", ascending=False)
    )
    fig = px.bar(
        region_avg, x="region", y="charges",
        labels={"region": "Région", "charges": "Frais moyens (€)"},
        color="charges", color_continuous_scale="Blues",
        title="Frais moyens par région"
    )
    fig.update_layout(**LAYOUT, coloraxis_showscale=False)
    return fig


def bar_feature_importance(importances, feature_names):
    imp_df = pd.DataFrame({"Variable": feature_names, "Importance": importances})
    imp_df = imp_df.sort_values("Importance", ascending=False)
    fig = px.bar(
        imp_df, x="Importance", y="Variable", orientation="h",
        color="Importance", color_continuous_scale="Blues"
    )
    fig.update_layout(**LAYOUT, coloraxis_showscale=False,
                      height=250, margin=dict(l=0, r=0, t=0, b=0))
    return fig
