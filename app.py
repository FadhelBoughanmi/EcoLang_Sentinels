from __future__ import annotations

import pandas as pd
import streamlit as st

from ecolang.recommender import (
    BENCHMARK_COLUMNS,
    IMPACT_COLUMNS,
    LATENCY_COLUMN,
    rank_models,
)

st.set_page_config(page_title="EcoLang", page_icon="🌱", layout="wide")
st.title("🌱 EcoLang")
st.caption("Choisir un modèle adapté, en rendant visible son impact environnemental estimé.")

uploaded_file = st.file_uploader(
    "Importer le jeu de données du hackathon",
    type=["csv"],
    help="Le fichier master_environmental_dataset.csv n'est pas stocké dans ce dépôt.",
)
if uploaded_file is None:
    st.info("Importez master_environmental_dataset.csv pour comparer les modèles.")
    st.stop()

try:
    data = pd.read_csv(uploaded_file)
except (UnicodeDecodeError, OSError, pd.errors.ParserError) as error:
    st.error(f"Lecture du CSV impossible : {error}")
    st.stop()

required_identity = [column for column in ("Model",) if column not in data.columns]
if required_identity:
    st.error("Colonne obligatoire absente : " + ", ".join(required_identity))
    st.stop()

benchmarks = [
    column
    for column in BENCHMARK_COLUMNS
    if column in data.columns and pd.to_numeric(data[column], errors="coerce").notna().any()
]
impacts = [column for column in IMPACT_COLUMNS if column in data.columns]
if not benchmarks:
    st.error("Aucun benchmark qualité pris en charge n'a été trouvé dans le CSV.")
    st.stop()
if not impacts:
    st.error("Aucune métrique d'impact prise en charge n'a été trouvée dans le CSV.")
    st.stop()

length_column = "length" if "length" in data.columns else "Query Length"
if length_column not in data.columns:
    st.error("Colonne de longueur de sortie absente (attendu : 'length' ou 'Query Length').")
    st.stop()
length_values = data[length_column].dropna().astype(str).drop_duplicates().tolist()
if not length_values:
    st.error("Aucune longueur de sortie exploitable n'a été trouvée.")
    st.stop()

with st.sidebar:
    st.header("Critères de sélection")
    task = st.selectbox(
        "Tâche / benchmark",
        benchmarks,
        format_func=lambda column: {
            "Artificial Analysis Intelligence Index": "Usage général — Intelligence Index",
            "LiveCodeBench": "Programmation — LiveCodeBench",
            "HumanEval": "Programmation — HumanEval",
            "GPQA Diamond": "Raisonnement — GPQA Diamond",
            "AIME 2025": "Mathématiques — AIME 2025",
            "IFBench": "Suivi d'instructions — IFBench",
        }.get(column, column),
    )
    selected_length = st.selectbox("Longueur de sortie", length_values)
    impact_column = st.selectbox("Impact à minimiser", impacts, index=impacts.index("Mean Combined Carbon (gCO2e)") if "Mean Combined Carbon (gCO2e)" in impacts else 0)

    quality_values = pd.to_numeric(data[task], errors="coerce").dropna()
    score_min = float(quality_values.min())
    score_max = float(quality_values.max())
    default_score = float(quality_values.quantile(0.25))
    min_score = st.number_input(
        "Score minimal du benchmark",
        min_value=score_min,
        max_value=score_max,
        value=min(max(default_score, score_min), score_max),
        help="Le seuil porte uniquement sur le benchmark sélectionné.",
    )

    max_latency = None
    if LATENCY_COLUMN in data.columns:
        use_latency_limit = st.checkbox("Imposer une latence maximale", value=False)
        if use_latency_limit:
            latency_values = pd.to_numeric(data[LATENCY_COLUMN], errors="coerce").dropna()
            if not latency_values.empty:
                max_latency = st.number_input(
                    "Latence maximale (secondes)",
                    min_value=float(latency_values.min()),
                    max_value=float(latency_values.max()),
                    value=float(latency_values.quantile(0.75)),
                )

try:
    ranked, reference = rank_models(
        data=data,
        benchmark=task,
        min_score=float(min_score),
        length_column=length_column,
        length_value=selected_length,
        max_latency=max_latency,
        impact_column=impact_column,
    )
except ValueError as error:
    st.error(str(error))
    st.stop()

if ranked.empty:
    st.warning("Aucun modèle ne respecte tous les critères. Essayez un seuil de qualité moins strict ou retirez la limite de latence.")
    st.stop()

recommendation = ranked.iloc[0]
reference_impact = float(reference[impact_column])
recommended_impact = float(recommendation[impact_column])
savings_percent = (
    (reference_impact - recommended_impact) / reference_impact * 100
    if reference_impact > 0
    else 0.0
)

st.subheader("Recommandation")
st.write(
    f"**{recommendation['Model']}** — meilleur impact parmi les modèles respectant "
    f"le seuil **{task} ≥ {min_score:g}** et les contraintes sélectionnées."
)
metric_columns = st.columns(4)
metric_columns[0].metric("Modèle recommandé", str(recommendation["Model"]))
metric_columns[1].metric(impact_column, f"{recommended_impact:.4g}")
metric_columns[2].metric("Référence admissible", str(reference["Model"]))
metric_columns[3].metric("Réduction estimée", f"{savings_percent:.1f} %")
st.caption(
    "Référence : candidat admissible ayant l'impact le plus élevé, pour le même benchmark, "
    "la même longueur et la même limite de latence. Les valeurs sont des estimations par requête."
)

optional_metrics = [
    column
    for column in (
        "Mean Combined Energy (Wh)",
        "Mean Combined Carbon (gCO2e)",
        "Mean Combined Water (Site & Source, mL)",
        "Std Combined Carbon (gCO2e)",
    )
    if column in ranked.columns
]
if optional_metrics:
    st.subheader("Impact et incertitude du modèle recommandé")
    st.dataframe(recommendation[optional_metrics].to_frame("Estimation par requête"), use_container_width=True)

st.subheader("Modèles admissibles")
display_columns = [
    column
    for column in (
        "Model",
        "Company",
        "API ID",
        task,
        LATENCY_COLUMN,
        impact_column,
        "Mean Combined Energy (Wh)",
        "Mean Combined Water (Site & Source, mL)",
        "SnapshotDate",
    )
    if column in ranked.columns
]
st.dataframe(ranked[display_columns].head(20), hide_index=True, use_container_width=True)

chart_columns = [task, impact_column]
if "Company" in ranked.columns:
    chart_columns.append("Company")
st.subheader("Compromis qualité / impact")
st.scatter_chart(ranked[chart_columns], x=impact_column, y=task, color="Company" if "Company" in chart_columns else None)
st.caption(
    "Le jeu de données fournit des estimations modélisées, pas des mesures en direct. "
    "Les benchmarks ne sont pas interchangeables ; leur couverture peut varier selon le modèle."
)
