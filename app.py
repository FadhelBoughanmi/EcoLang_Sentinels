
from __future__ import annotations

from pathlib import Path

import pandas as pd
import streamlit as st
import plotly.express as px

from ecolang.recommender import (
    BENCHMARK_COLUMNS,
    COMBINED_IMPACT,
    IMPACT_COLUMNS,
    LATENCY_COLUMN,
    THROUGHPUT_COLUMN,
    available_lengths,
    combined_impact,
    latest_snapshot,
    prepare_data,
    rank_models,
    pareto_analysis,
)


# ============================================================
# NIVEAUX DE QUALITÉ
# ============================================================

QUALITY_LEVELS = {
    "Minimal (exclut les 25 % les plus faibles)": 0.25,
    "Standard (au moins la médiane)": 0.50,
    "Élevé (top 25 %)": 0.75,
    "Très élevé (top 10 %)": 0.90,
}


# ============================================================
# CONFIGURATION STREAMLIT
# ============================================================

st.set_page_config(
    page_title="EcoLang",
    page_icon="🌱",
    layout="wide",
)



# ============================================================
# IDENTITÉ VISUELLE ECOLANG — DARK AI / GREEN SUSTAINABILITY
# ============================================================
st.markdown("""
<style>
:root {
  --eco-bg: #0b1412;
  --eco-panel: #111f1b;
  --eco-card: #172721;
  --eco-card-hover: #1c332a;
  --eco-green: #36c98f;
  --eco-green-soft: #1e4a38;
  --eco-text: #edf5f0;
  --eco-muted: #9aafa5;
  --eco-border: rgba(148, 181, 164, .16);
}
html, body, [data-testid="stAppViewContainer"] {
  background: radial-gradient(ellipse at 12% 0%, rgba(36, 111, 77, .15), transparent 34%), var(--eco-bg);
  color: var(--eco-text);
}
[data-testid="stHeader"] { background: rgba(11,20,18,.82); }
[data-testid="stToolbar"] { right: 1rem; }
[data-testid="stSidebar"] {
  background: linear-gradient(180deg, #102019 0%, #0d1915 100%);
  border-right: 1px solid var(--eco-border);
}
[data-testid="stSidebar"] > div:first-child { background: transparent; }
.block-container { padding-top: 2rem; padding-bottom: 3rem; max-width: 1500px; }
h1, h2, h3 { color: var(--eco-text) !important; letter-spacing: -.025em; }
h1 { font-weight: 750 !important; }
h2, h3 { font-weight: 680 !important; }
p, label, .stMarkdown, [data-testid="stCaptionContainer"] { color: var(--eco-muted); }
[data-testid="stMetric"] {
  background: linear-gradient(145deg, rgba(27,49,40,.96), rgba(19,37,30,.96));
  border: 1px solid var(--eco-border);
  border-radius: 16px;
  padding: 17px 18px;
  box-shadow: 0 8px 24px rgba(0,0,0,.12);
}
[data-testid="stMetricLabel"] { color: #a9c0b4 !important; }
[data-testid="stMetricValue"] { color: #f1faf5 !important; font-weight: 750; }
[data-testid="stMetricDelta"] { font-weight: 650; }
[data-testid="stVerticalBlockBorderWrapper"] {
  border-color: var(--eco-border) !important;
  border-radius: 16px !important;
}
[data-testid="stAlert"] { border-radius: 13px; border: 1px solid var(--eco-border); }
.stButton > button, .stDownloadButton > button {
  border-radius: 11px;
  border: 1px solid rgba(54,201,143,.42);
  background: linear-gradient(135deg, #27a875, #21865f);
  color: #f4fff9;
  font-weight: 700;
  min-height: 2.7rem;
  transition: all .18s ease;
}
.stButton > button:hover, .stDownloadButton > button:hover {
  border-color: #61e3ad;
  background: linear-gradient(135deg, #32bd87, #26966a);
  color: white;
  transform: translateY(-1px);
}
.stButton > button:focus, .stDownloadButton > button:focus { box-shadow: 0 0 0 .2rem rgba(54,201,143,.2); }
[data-baseweb="select"] > div, [data-baseweb="input"] > div,
[data-baseweb="textarea"] > div {
  background: #14231d !important;
  border-color: rgba(148,181,164,.24) !important;
  border-radius: 10px !important;
}
[data-baseweb="popover"] { background: #14231d !important; }
[data-baseweb="menu"] { background: #14231d !important; }
[data-testid="stDataFrame"], [data-testid="stTable"] {
  border: 1px solid var(--eco-border);
  border-radius: 13px;
  overflow: hidden;
}
[data-testid="stExpander"] {
  border: 1px solid var(--eco-border);
  border-radius: 13px;
  background: rgba(23,39,33,.55);
}
hr { border-color: var(--eco-border) !important; }
.eco-brand {
  display:flex; align-items:center; gap:11px; padding: 12px 10px 17px;
  border-bottom:1px solid var(--eco-border); margin-bottom:18px;
}
.eco-logo {
  width:42px; height:42px; display:grid; place-items:center; border-radius:13px;
  color:#092016; font-size:23px; font-weight:900;
  background:linear-gradient(145deg,#63e6ae,#24a873);
  box-shadow:0 5px 20px rgba(54,201,143,.22);
}
.eco-brand-name { color:#f0faf4; font-size:21px; font-weight:800; line-height:1.05; }
.eco-brand-sub { color:#8eaa9b; font-size:10px; letter-spacing:.12em; text-transform:uppercase; margin-top:5px; }
.eco-hero {
  padding: 23px 26px; border-radius: 19px; margin: 5px 0 22px;
  background: radial-gradient(circle at 90% 15%, rgba(54,201,143,.18), transparent 30%),
              linear-gradient(115deg, #172c23, #12221c 72%);
  border:1px solid rgba(80,177,132,.22);
}
.eco-eyebrow { color:#62dca7; text-transform:uppercase; font-size:11px; font-weight:800; letter-spacing:.16em; }
.eco-hero-title { color:#f3fbf6; font-size:clamp(25px,3vw,36px); font-weight:800; letter-spacing:-.04em; margin:8px 0 6px; }
.eco-hero-copy { color:#a9c0b4; font-size:14px; max-width:760px; line-height:1.6; }
.eco-section-label { color:#61d9a4; font-size:11px; font-weight:800; text-transform:uppercase; letter-spacing:.14em; margin: 8px 0 7px; }
[data-testid="stRadio"] label { color:#d6e5dc !important; }
[data-testid="stRadio"] [role="radiogroup"] { gap:5px; }
[data-testid="stRadio"] [role="radio"] { padding:9px 10px; border-radius:10px; accent-color: var(--eco-green); transition:background .15s ease,border .15s ease; }
[data-testid="stRadio"] [role="radio"][aria-checked="true"] { background: rgba(54,201,143,.15) !important; border: 1px solid rgba(54,201,143,.48) !important; }
[data-testid="stRadio"] [role="radio"][aria-checked="true"] svg { color: #36c98f !important; fill: #36c98f !important; }
[data-testid="stRadio"] [role="radio"][aria-checked="true"] > div:first-child { border-color:#36c98f !important; background:#36c98f !important; }
[data-testid="stRadio"] input[type="radio"] { accent-color:#36c98f !important; }
[data-testid="stRadio"] [role="radio"] > div:first-child { border-color:rgba(148,181,164,.55) !important; }
.stButton > button[kind="secondary"] { background:rgba(54,201,143,.08); color:#bfe8d3; }
.eco-recommend-card { background:radial-gradient(circle at 90% 10%,rgba(54,201,143,.19),transparent 35%),linear-gradient(130deg,#173329,#10231b); border:1px solid rgba(54,201,143,.38); border-radius:18px; padding:23px 25px; margin:12px 0 22px; }
.eco-recommend-kicker { color:#61d9a4; font-size:11px; font-weight:800; letter-spacing:.14em; text-transform:uppercase; }
.eco-recommend-name { color:#f3fbf6; font-size:clamp(23px,2.5vw,32px); font-weight:800; margin:7px 0 13px; }
.eco-recommend-note { color:#a9c0b4; font-size:13px; line-height:1.6; }
.eco-mini-label { color:#a9c0b4; font-size:12px; }
.eco-mini-value { color:#f3fbf6; font-size:22px; font-weight:800; margin-top:3px; }
.eco-positive { color:#61d9a4; font-weight:800; }
.eco-negative { color:#ffb36b; font-weight:800; }
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h2 { color:#edf5f0 !important; }
[data-testid="stRadio"] [role="radio"]:hover { background:rgba(54,201,143,.08); }
@media (max-width: 768px) {
  .block-container { padding: 1rem 1rem 2rem; }
  .eco-hero { padding:18px; }
}
.stCheckbox label [data-testid="stCheckbox"] { accent-color: var(--eco-green); }
[data-testid="stCheckbox"] input { accent-color:#36c98f !important; }
[data-testid="stCheckbox"] label span { color:#d6e5dc !important; }
.eco-insight { background:linear-gradient(120deg,rgba(31,77,57,.48),rgba(19,39,31,.72)); border:1px solid rgba(54,201,143,.25); border-left:3px solid #36c98f; border-radius:12px; padding:14px 17px; color:#c7dbd0; line-height:1.6; margin:12px 0; }
.eco-export-card { background:linear-gradient(145deg,#172b23,#12221c); border:1px solid rgba(148,181,164,.2); border-radius:15px; padding:18px; min-height:150px; }
.eco-export-title { color:#f0faf4; font-size:17px; font-weight:800; margin:7px 0; }
.eco-export-copy { color:#a9c0b4; font-size:13px; line-height:1.55; }
[data-testid="stDownloadButton"] button { width:100%; }
@media (max-width: 768px) { [data-testid="stMetric"] { padding:13px; } }
</style>
""", unsafe_allow_html=True)


# ============================================================
# CHARGEMENT AUTOMATIQUE DU DATASET
# ============================================================

# Le CSV doit se trouver dans le même dossier que app.py.
DATASET_PATH = Path(__file__).resolve().parent / "master_environmental_dataset.csv"


@st.cache_data(show_spinner="Chargement du dataset EcoLang...")
def load_local_dataset(path_string: str, modified_ns: int, file_size: int) -> pd.DataFrame:
    """Charge et met en cache le CSV local. Les métadonnées invalident le cache si le fichier change."""
    return pd.read_csv(path_string, low_memory=False)


@st.cache_data(show_spinner="Lecture du fichier CSV...")
def load_uploaded_dataset(file_bytes: bytes) -> pd.DataFrame:
    """Charge un CSV fourni ponctuellement par l'utilisateur."""
    from io import BytesIO
    return pd.read_csv(BytesIO(file_bytes), low_memory=False)


# Le dataset est chargé en arrière-plan pour alimenter toutes les pages,
# mais les informations de chargement ne sont affichées que sur Accueil.
if not DATASET_PATH.is_file():
    st.error(
        "Le dataset local est introuvable. Placez "
        "master_environmental_dataset.csv dans le même dossier que app.py."
    )
    st.stop()

try:
    stat = DATASET_PATH.stat()
    data = load_local_dataset(
        str(DATASET_PATH),
        stat.st_mtime_ns,
        stat.st_size,
    )
except (UnicodeDecodeError, OSError, pd.errors.ParserError) as error:
    st.error(f"Impossible de lire le dataset local : {error}")
    st.stop()

# L'import facultatif est volontairement réservé à la page Accueil.
# La sélection est conservée en session lorsque l'utilisateur navigue.
if "ecolang_uploaded_dataset" not in st.session_state:
    st.session_state.ecolang_uploaded_dataset = None


# ============================================================
# VÉRIFICATION DES DONNÉES
# ============================================================

required_identity = [
    column
    for column in ("Model",)
    if column not in data.columns
]

if required_identity:
    st.error(
        "Colonne obligatoire absente : "
        + ", ".join(required_identity)
    )
    st.stop()


# Nettoyage des noms, nombres, dates et doublons
data = prepare_data(data)

# Dernier snapshot disponible
current = latest_snapshot(data)


# ============================================================
# BENCHMARKS DISPONIBLES
# ============================================================

benchmarks = [
    column
    for column in BENCHMARK_COLUMNS
    if (
        column in current.columns
        and pd.to_numeric(
            current[column],
            errors="coerce",
        ).notna().any()
    )
]

if not benchmarks:
    st.error(
        "Aucun benchmark qualité pris en charge "
        "n'a été trouvé dans le CSV."
    )
    st.stop()


# ============================================================
# IMPACTS DISPONIBLES
# ============================================================

impacts = [
    column
    for column in IMPACT_COLUMNS
    if column in data.columns
]

if all(
    column in data.columns
    for column in IMPACT_COLUMNS
):
    impacts.append(COMBINED_IMPACT)

if not impacts:
    st.error(
        "Aucune métrique d'impact prise en charge "
        "n'a été trouvée dans le CSV."
    )
    st.stop()


# ============================================================
# LONGUEURS DISPONIBLES
# ============================================================

length_column = (
    "length"
    if "length" in data.columns
    else "Query Length"
)

if length_column not in data.columns:
    st.error(
        "Colonne de longueur de sortie absente "
        "(attendu : 'length' ou 'Query Length')."
    )
    st.stop()


length_values = available_lengths(
    data,
    length_column,
)

if not length_values:
    st.error(
        "Aucune longueur de sortie exploitable "
        "n'a été trouvée."
    )
    st.stop()


# ============================================================
# DATE DU SNAPSHOT
# ============================================================



# ============================================================
# NAVIGATION PRINCIPALE
# ============================================================

PAGES = [
    "Accueil",
    "Recommandation",
    "Analyse de Pareto",
    "Évolution historique",
    "Simulateur environnemental",
    "Rapports et exports",
]

with st.sidebar:
    st.markdown("""
    <div class="eco-brand">
      <div class="eco-logo">🌿</div>
      <div>
        <div class="eco-brand-name">EcoLang</div>
        <div class="eco-brand-sub">Sustainable AI</div>
      </div>
    </div>
    <div class="eco-section-label">Workspace</div>
    """, unsafe_allow_html=True)
    st.header("Navigation")
    active_page = st.radio(
        "Ouvrir une fonctionnalité",
        PAGES,
        index=0,
        label_visibility="collapsed",
        key="ecolang_active_page",
    )

def navigate_to(page_name: str) -> None:
    """Change la page active avant le prochain rendu Streamlit."""
    st.session_state["ecolang_active_page"] = page_name


page_descriptions = {
    "Accueil": "Vue d'ensemble du projet et accès aux différentes fonctionnalités.",
    "Recommandation": "Trouver le modèle qui respecte tes exigences de qualité et de performance avec un impact environnemental réduit.",
    "Analyse de Pareto": "Identifier les modèles non dominés selon la qualité, le carbone, l'énergie et l'eau.",
    "Évolution historique": "Suivre les variations des estimations environnementales au fil des snapshots.",
    "Simulateur environnemental": "Projeter l'impact de plusieurs volumes de requêtes et comparer deux modèles.",
    "Rapports et exports": "Télécharger une synthèse de décision et le classement des modèles admissibles.",
}
st.markdown(f"""
<div class="eco-hero">
  <div class="eco-eyebrow">EcoLang · Sustainable AI intelligence</div>
  <div class="eco-hero-title">{active_page}</div>
  <div class="eco-hero-copy">{page_descriptions[active_page]}</div>
</div>
""", unsafe_allow_html=True)

if active_page == "Accueil":
    # Accueil volontairement épuré : les détails techniques du dataset
    # restent masqués, car ils ne sont pas nécessaires à l'utilisateur final.
    st.markdown("""
    <div style="padding: 4px 0 18px 0;">
      <div style="font-size:23px;font-weight:750;color:#edf5f0;">
        Bienvenue dans EcoLang
      </div>
      <div style="color:#9aafa5;font-size:15px;line-height:1.65;margin-top:8px;max-width:850px;">
        Choisissez une fonctionnalité dans le menu pour analyser, comparer et
        sélectionner des modèles d'intelligence artificielle plus respectueux
        de l'environnement.
      </div>
    </div>
    """, unsafe_allow_html=True)

    st.subheader("Explorer les fonctionnalités")
    quick_pages = [
        ("Recommandation", "brain", "Identifier le modèle adapté à vos exigences."),
        ("Analyse de Pareto", "git-branch", "Explorer les compromis entre qualité et impacts."),
        ("Évolution historique", "chart-line", "Consulter les tendances environnementales."),
        ("Simulateur environnemental", "calculator", "Projeter les impacts selon votre volume de requêtes."),
        ("Rapports et exports", "file-text", "Télécharger les résultats de vos analyses."),
    ]
    quick_cols = st.columns(3)
    for idx, (page_name, page_icon, page_desc) in enumerate(quick_pages):
        with quick_cols[idx % 3]:
            with st.container(border=True):
                st.markdown(f"### {page_name}")
                st.caption(page_desc)
                st.button(
                    "Ouvrir",
                    key=f"home_open_{idx}",
                    use_container_width=True,
                    on_click=navigate_to,
                    args=(page_name,),
                )

# ============================================================
# BARRE LATÉRALE : CRITÈRES DE SÉLECTION
# ============================================================

# Les critères avancés ne sont affichés que sur les pages qui les utilisent.
# Accueil et exports simples restent visuellement légers.
task = benchmarks[0]
selected_length = length_values[0]
impact_column = impacts[0]
min_score = 0.0
max_latency = None
min_throughput = None
quality_values = pd.Series(dtype=float)
score_min = score_max = 0.0

with st.sidebar:
    if active_page in ("Recommandation", "Analyse de Pareto", "Rapports et exports"):
        st.header("Critères de sélection")
        task = st.selectbox(
            "Tâche / benchmark", benchmarks,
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
        impact_column = st.selectbox(
            "Impact à minimiser", impacts,
            index=impacts.index("Mean Combined Carbon (gCO2e)")
            if "Mean Combined Carbon (gCO2e)" in impacts else 0,
        )
        pool = current.loc[current[length_column].astype(str) == str(selected_length)].copy()
        quality_values = pd.to_numeric(pool[task], errors="coerce").dropna()
        if quality_values.empty:
            st.warning("Aucune valeur disponible pour ce benchmark et cette longueur dans le dernier snapshot.")
            min_score = 0.0
        else:
            score_min, score_max = float(quality_values.min()), float(quality_values.max())
            level_label = st.selectbox("Niveau de qualité exigé", list(QUALITY_LEVELS), index=1)
            default_score = float(quality_values.quantile(QUALITY_LEVELS[level_label]))
            min_score = st.number_input(
                "Score minimal du benchmark", min_value=score_min, max_value=score_max,
                value=min(max(default_score, score_min), score_max),
                help="Seuil appliqué uniquement au benchmark sélectionné.",
            )
        if LATENCY_COLUMN in pool.columns:
            latency_values = pd.to_numeric(pool[LATENCY_COLUMN], errors="coerce").dropna()
            use_latency_limit = st.checkbox("Imposer une latence maximale", value=False)
            if use_latency_limit and not latency_values.empty:
                max_latency = st.number_input(
                    "Latence maximale (secondes)", min_value=float(latency_values.min()),
                    max_value=float(latency_values.max()),
                    value=float(latency_values.quantile(.75)),
                )
        if THROUGHPUT_COLUMN in pool.columns:
            throughput_values = pd.to_numeric(pool[THROUGHPUT_COLUMN], errors="coerce").dropna()
            use_throughput_limit = st.checkbox("Imposer un débit minimal", value=False)
            if use_throughput_limit and not throughput_values.empty:
                min_throughput = st.number_input(
                    "Débit minimal (tokens/s)", min_value=0.0,
                    max_value=float(throughput_values.max()),
                    value=float(throughput_values.quantile(.25)),
                )
    elif active_page in ("Évolution historique", "Simulateur environnemental"):
        st.header("Paramètres de la vue")
        selected_length = st.selectbox("Longueur de sortie", length_values)
        st.caption("Les autres critères ne sont pas nécessaires pour cette fonctionnalité.")


# ============================================================
# MOTEUR DE RECOMMANDATION
# ============================================================

try:

    ranked, reference = rank_models(
        data=data,
        benchmark=task,
        min_score=float(min_score),
        length_column=length_column,
        length_value=selected_length,
        max_latency=max_latency,
        impact_column=impact_column,
        min_throughput=min_throughput,
    )

except ValueError as error:

    st.error(str(error))
    st.stop()


if ranked.empty:
    recommendation = None
    reference = None
    reference_impact = None
    recommended_impact = None
    savings_percent = None
else:
    # Ces résultats communs sont calculés pour toutes les pages qui en ont besoin.
    # Avant le correctif, ils n'étaient initialisés que sur la page Recommandation,
    # ce qui provoquait des NameError dans Historique et Rapports/exports.
    recommendation = ranked.iloc[0]
    reference_impact = float(reference[impact_column])
    recommended_impact = float(recommendation[impact_column])
    savings_percent = (
        (reference_impact - recommended_impact) / reference_impact * 100
        if reference_impact > 0 else 0.0
    )


# ============================================================
if active_page == "Recommandation":
    if recommendation is None:
        st.warning("Aucun modèle ne respecte les critères actuels. Réduisez le seuil ou retirez une contrainte.")
        st.stop()
    # MODÈLE RECOMMANDÉ
    # ============================================================

    st.subheader("Résultat de l'analyse")
    rec_score = float(recommendation[task])
    rec_impact_display = float(recommendation[impact_column])
    rec_composite_display = float(combined_impact(pd.DataFrame([recommendation]))[0]) if impact_column != COMBINED_IMPACT else rec_impact_display
    st.markdown(f"""
    <div class="eco-recommend-card">
      <div class="eco-recommend-kicker">✦ Modèle recommandé · meilleur impact admissible</div>
      <div class="eco-recommend-name">{recommendation['Model']}</div>
      <div class="eco-recommend-note">Sélectionné selon le benchmark, le seuil de qualité et les contraintes de performance définis.</div>
      <div style="display:flex;gap:38px;flex-wrap:wrap;margin-top:18px;">
        <div><div class="eco-mini-label">Score · {task}</div><div class="eco-mini-value">{rec_score:,.3f}</div></div>
        <div><div class="eco-mini-label">Impact optimisé · par requête</div><div class="eco-mini-value">{rec_impact_display:,.4g}</div></div>
        <div><div class="eco-mini-label">Modèles admissibles</div><div class="eco-mini-value">{len(ranked):,}</div></div>
      </div>
      <div class="eco-recommend-note" style="margin-top:13px;">Seuil appliqué : {task} ≥ {float(min_score):g} · Longueur de sortie : {selected_length}</div>
    </div>
    """.replace(',', ' '), unsafe_allow_html=True)


    # ============================================================
    # COMPARAISON BASELINE VS ECOLANG
    # ============================================================

    st.subheader("Comparaison Baseline vs EcoLang")
    st.caption(
        "Comparaison sur le même benchmark, le même snapshot et la même longueur "
        "de sortie. Le Baseline maximise le score de qualité parmi les modèles "
        "comparables. EcoLang minimise simultanément le carbone, l'énergie et "
        "l'eau parmi les modèles qui respectent le seuil de qualité sélectionné."
    )

    # On conserve uniquement les modèles pour lesquels les quatre valeurs
    # nécessaires sont disponibles : score qualité + carbone + énergie + eau.
    comparison_pool = current.loc[
        current[length_column].astype(str) == str(selected_length)
    ].copy()

    comparison_required = ["Model", task, *IMPACT_COLUMNS]
    missing_comparison_columns = [
        column
        for column in comparison_required
        if column not in comparison_pool.columns
    ]

    if missing_comparison_columns:
        st.warning(
            "Comparaison Baseline vs EcoLang indisponible. Colonnes absentes : "
            + ", ".join(missing_comparison_columns)
        )
    else:
        for column in [task, *IMPACT_COLUMNS]:
            comparison_pool[column] = pd.to_numeric(
                comparison_pool[column],
                errors="coerce",
            )

        comparison_pool = comparison_pool.dropna(
            subset=[task, *IMPACT_COLUMNS]
        )
        comparison_pool = comparison_pool.loc[
            (comparison_pool[list(IMPACT_COLUMNS)] >= 0).all(axis=1)
        ].copy()

        # Éviter de compter plusieurs fois la même API du même modèle.
        identity_columns = ["Model"]
        if "API ID" in comparison_pool.columns:
            identity_columns.append("API ID")

        comparison_pool = comparison_pool.drop_duplicates(
            subset=identity_columns,
            keep="last",
        )

        # L'indice composite normalise chaque ressource par sa médiane dans
        # le même groupe comparable, puis calcule la moyenne des trois ratios.
        # Il ne s'agit pas d'une unité physique.
        if comparison_pool.empty:
            st.warning(
                "Aucun modèle ne possède simultanément un score qualité "
                "et les trois métriques environnementales pour cette longueur."
            )
        else:
            comparison_pool[COMBINED_IMPACT] = combined_impact(comparison_pool)

            # Baseline : meilleur score qualité parmi les modèles comparables,
            # sans filtre qualité minimum ni filtre de performance.
            baseline = comparison_pool.sort_values(
                by=task,
                ascending=False,
                kind="stable",
            ).iloc[0]

            # EcoLang : respecter le seuil qualité choisi par l'utilisateur,
            # puis minimiser l'indice environnemental composite.
            ecolang_candidates = comparison_pool.loc[
                (comparison_pool[task] >= float(min_score))
                & comparison_pool[COMBINED_IMPACT].notna()
            ].copy()

            if ecolang_candidates.empty:
                st.warning(
                    "Aucun modèle ne respecte le seuil de qualité sélectionné "
                    "avec les trois métriques environnementales disponibles."
                )
            else:
                ecolang_model = ecolang_candidates.sort_values(
                    by=COMBINED_IMPACT,
                    ascending=True,
                    kind="stable",
                ).iloc[0]

                baseline_col, eco_col = st.columns(2)
                with baseline_col:
                    st.markdown(f"""<div style="background:#182521;border:1px solid rgba(148,181,164,.2);border-radius:15px;padding:17px 19px;">
                    <div style="color:#a9c0b4;font-size:11px;font-weight:800;letter-spacing:.12em;text-transform:uppercase;">Baseline · référence qualité</div>
                    <div style="color:#f3fbf6;font-size:21px;font-weight:800;margin:7px 0;">{baseline['Model']}</div>
                    <div style="color:#d6e5dc;">Score : <b>{float(baseline[task]):,.3f}</b></div></div>""".replace(',', ' '), unsafe_allow_html=True)
                with eco_col:
                    st.markdown(f"""<div style="background:linear-gradient(135deg,#173329,#11251d);border:1px solid rgba(54,201,143,.38);border-radius:15px;padding:17px 19px;">
                    <div style="color:#61d9a4;font-size:11px;font-weight:800;letter-spacing:.12em;text-transform:uppercase;">EcoLang · compromis environnemental</div>
                    <div style="color:#f3fbf6;font-size:21px;font-weight:800;margin:7px 0;">{ecolang_model['Model']}</div>
                    <div style="color:#d6e5dc;">Score : <b>{float(ecolang_model[task]):,.3f}</b></div></div>""".replace(',', ' '), unsafe_allow_html=True)

                st.write(
                    f"Indice environnemental composite du modèle EcoLang : "
                    f"**{ecolang_model[COMBINED_IMPACT]:.3f}** "
                    "(plus bas = meilleur compromis relatif entre les trois ressources)."
                )

                reduction_rows = []
                for metric in IMPACT_COLUMNS:
                    baseline_value = float(baseline[metric])
                    ecolang_value = float(ecolang_model[metric])

                    if baseline_value > 0:
                        reduction = (
                            (baseline_value - ecolang_value)
                            / baseline_value
                            * 100
                        )
                        reduction_text = f"{reduction:.2f} %"
                    else:
                        reduction_text = "Non calculable (Baseline ≤ 0)"

                    reduction_rows.append(
                        {
                            "Indicateur": metric,
                            "Baseline": baseline_value,
                            "EcoLang": ecolang_value,
                            "Réduction estimée": reduction_text,
                        }
                    )

                st.dataframe(
                    pd.DataFrame(reduction_rows),
                    hide_index=True,
                    use_container_width=True,
                )
                st.caption(
                    "La sélection EcoLang minimise simultanément les trois impacts "
                    "grâce à un indice composite : moyenne des ratios carbone/médiane, "
                    "énergie/médiane et eau/médiane calculés sur les modèles comparables. "
                    "Les pourcentages affichés restent des réductions séparées par "
                    "ressource. Les valeurs sont des estimations par requête, pas "
                    "des mesures en direct."
                )


    # ============================================================
if active_page == "Analyse de Pareto":
    # ANALYSE DE PARETO
    # ============================================================

    st.subheader("Analyse de Pareto")
    st.caption(
        "L'analyse de Pareto recherche les modèles qui offrent les meilleurs "
        "compromis entre qualité et consommation environnementale. "
        "Elle maximise le benchmark sélectionné et minimise simultanément "
        "le carbone, l'énergie et l'eau."
    )

    if not all(column in current.columns for column in IMPACT_COLUMNS):
        st.warning(
            "Analyse Pareto indisponible : le dataset doit contenir les trois "
            "métriques environnementales (carbone, énergie et eau)."
        )
    else:
        apply_pareto_quality_filter = st.checkbox(
            "Appliquer le seuil de qualité sélectionné à l'analyse Pareto",
            value=True,
            help=(
                "Si cette option est activée, seuls les modèles dont le score "
                "est supérieur ou égal au seuil de qualité de la barre latérale "
                "sont comparés."
            ),
        )

        pareto_min_score = (
            float(min_score) if apply_pareto_quality_filter else None
        )

        try:
            pareto_all, pareto_frontier = pareto_analysis(
                data=data,
                benchmark=task,
                length_column=length_column,
                length_value=selected_length,
                min_score=pareto_min_score,
            )
        except ValueError as error:
            st.warning(f"Analyse Pareto impossible : {error}")
            pareto_all = pd.DataFrame()
            pareto_frontier = pd.DataFrame()

        if pareto_all.empty:
            st.info(
                "Aucun modèle comparable n'a été trouvé pour ce benchmark "
                "et cette longueur de sortie. Vérifiez la disponibilité des "
                "métriques environnementales."
            )
        else:
            pareto_count = len(pareto_frontier)
            dominated_count = len(pareto_all) - pareto_count

            pareto_metrics = st.columns(3)
            pareto_metrics[0].metric(
                "Modèles comparés",
                len(pareto_all),
            )
            pareto_metrics[1].metric(
                "Modèles Pareto-optimaux",
                pareto_count,
            )
            pareto_metrics[2].metric(
                "Modèles dominés",
                dominated_count,
            )

            st.write(
                "**Modèles Pareto-optimaux :** aucun de ces modèles ne peut être "
                "amélioré sur au moins un des quatre critères sans dégrader "
                "au moins un autre critère."
            )

            # Choisir la ressource à afficher sur l'axe horizontal.
            pareto_axis_labels = {
                IMPACT_COLUMNS[0]: "Carbone (gCO2e)",
                IMPACT_COLUMNS[1]: "Énergie (Wh)",
                IMPACT_COLUMNS[2]: "Eau (mL)",
            }
            selected_pareto_axis = st.selectbox(
                "Ressource à comparer avec la qualité",
                options=list(IMPACT_COLUMNS),
                format_func=lambda column: pareto_axis_labels[column],
                key="pareto_x_axis",
            )

            pareto_chart = pareto_all[
                ["Model", task, selected_pareto_axis, "Pareto optimal"]
            ].copy()
            pareto_chart["Statut Pareto"] = pareto_chart[
                "Pareto optimal"
            ].map(
                {
                    True: "Pareto optimal",
                    False: "Dominé",
                }
            )

            st.markdown("**Frontière de Pareto — qualité vs ressource sélectionnée**")
            pareto_chart = pareto_chart.rename(columns={
                "Model": "Modèle", task: "Score qualité", selected_pareto_axis: "Impact par requête"
            })
            pareto_chart["Statut Pareto"] = pareto_chart["Statut Pareto"].replace({
                "Pareto optimal": "Pareto-optimal", "Dominé": "Dominé"
            })
            fig_pareto = px.scatter(
                pareto_chart, x="Impact par requête", y="Score qualité",
                color="Statut Pareto", symbol="Statut Pareto",
                hover_name="Modèle",
                hover_data={"Impact par requête": ":.6g", "Score qualité": ":.4g", "Statut Pareto": True},
                color_discrete_map={"Pareto-optimal": "#36c98f", "Dominé": "#81958b"},
                symbol_map={"Pareto-optimal": "diamond", "Dominé": "circle"},
                template="plotly_dark",
            )
            fig_pareto.update_layout(
                paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(17,31,27,.72)",
                font_color="#c7dbd0", legend_title_text="Statut Pareto",
                margin=dict(l=15,r=15,t=20,b=15), height=470,
                xaxis_title=f"{pareto_axis_labels[selected_pareto_axis]} — plus bas = mieux",
                yaxis_title=f"{task} — plus haut = mieux",
            )
            fig_pareto.update_traces(marker=dict(size=11, line=dict(width=1,color="#0b1412")))
            st.plotly_chart(fig_pareto, use_container_width=True, config={"displaylogo":False})
            st.caption(
                "Un point Pareto-optimal n'est pas nécessairement le meilleur "
                "sur chaque ressource prise séparément : il représente un compromis "
                "non dominé sur les quatre objectifs. Le graphique affiche une "
                "projection en deux dimensions de cette analyse à quatre objectifs."
            )

            pareto_display_columns = [
                column
                for column in (
                    "Model",
                    "Company",
                    task,
                    *IMPACT_COLUMNS,
                    "Pareto optimal",
                )
                if column in pareto_all.columns
            ]

            st.markdown("**Modèles Pareto-optimaux**")
            if pareto_frontier.empty:
                st.info("Aucun modèle Pareto-optimal dans ce groupe.")
            else:
                st.dataframe(
                    pareto_frontier[pareto_display_columns],
                    hide_index=True,
                    use_container_width=True,
                )

            dominated_models = pareto_all.loc[~pareto_all["Pareto optimal"].astype(bool), pareto_display_columns].copy()
            with st.expander(f"Afficher les modèles dominés ({len(dominated_models)})"):
                if dominated_models.empty:
                    st.info("Aucun modèle dominé dans cette sélection.")
                else:
                    st.dataframe(dominated_models, hide_index=True, use_container_width=True)
            with st.expander("Afficher tous les modèles comparés"):
                st.dataframe(pareto_all[pareto_display_columns], hide_index=True, use_container_width=True)

            st.caption(
                "Les lignes incomplètes sur le benchmark ou sur l'une des trois "
                "métriques environnementales sont exclues. Les consommations "
                "proviennent des estimations du dataset et ne sont pas des mesures "
                "en direct."
            )


    # ============================================================
if active_page == "Évolution historique":
    # ANALYSE TEMPORELLE DES IMPACTS
    # ============================================================

    st.subheader("Tendances environnementales")
    st.caption(
        "Suivez l'évolution historique des estimations d'un modèle. "
        "Les valeurs sont regroupées par date et par modèle pour la longueur "
        "de sortie sélectionnée. Si plusieurs API sont associées au même modèle, "
        "la courbe affiche leur moyenne quotidienne."
    )

    trend_metric_labels = {
        IMPACT_COLUMNS[0]: "Carbone (gCO₂e / requête)",
        IMPACT_COLUMNS[1]: "Énergie (Wh / requête)",
        IMPACT_COLUMNS[2]: "Eau (mL / requête)",
    }

    trend_data = data.copy()
    trend_data[length_column] = trend_data[length_column].astype(str)
    trend_data = trend_data.loc[
        trend_data[length_column] == str(selected_length)
    ].copy()

    if "SnapshotDate" in trend_data.columns:
        trend_data["SnapshotDate"] = pd.to_datetime(
            trend_data["SnapshotDate"], errors="coerce"
        )

    available_trend_metrics = [
        column for column in IMPACT_COLUMNS if column in trend_data.columns
    ]

    if "SnapshotDate" not in trend_data.columns or not available_trend_metrics:
        st.info(
            "L'analyse temporelle nécessite la colonne SnapshotDate "
            "et au moins une métrique environnementale."
        )
    else:
        trend_models = sorted(
            trend_data["Model"].dropna().astype(str).unique().tolist()
        )
        trend_models = [
            model for model in trend_models
            if trend_data.loc[
                trend_data["Model"].astype(str) == model,
                available_trend_metrics,
            ].notna().any(axis=None)
        ]

        if not trend_models:
            st.info("Aucun modèle ne possède de données historiques exploitables.")
        else:
            trend_col1, trend_col2 = st.columns(2)
            with trend_col1:
                trend_model = st.selectbox(
                    "Modèle à analyser",
                    options=trend_models,
                    index=(
                        trend_models.index(str(recommendation["Model"]))
                        if recommendation is not None
                        and str(recommendation["Model"]) in trend_models
                        else 0
                    ),
                    key="temporal_model",
                )
            with trend_col2:
                trend_metric = st.selectbox(
                    "Indicateur environnemental",
                    options=available_trend_metrics,
                    format_func=lambda column: trend_metric_labels.get(column, column),
                    key="temporal_metric",
                )

            model_history = trend_data.loc[
                trend_data["Model"].astype(str) == trend_model,
                ["SnapshotDate", trend_metric],
            ].copy()
            model_history[trend_metric] = pd.to_numeric(
                model_history[trend_metric], errors="coerce"
            )
            model_history = model_history.dropna(
                subset=["SnapshotDate", trend_metric]
            )

            # Plusieurs API / infrastructures peuvent exister pour un même modèle.
            # La moyenne quotidienne évite de privilégier arbitrairement une ligne.
            model_history = (
                model_history.groupby("SnapshotDate", as_index=False)[trend_metric]
                .mean()
                .sort_values("SnapshotDate")
            )

            if model_history.empty:
                st.info("Aucune observation historique disponible pour cette sélection.")
            else:
                first_value = float(model_history.iloc[0][trend_metric])
                latest_value = float(model_history.iloc[-1][trend_metric])
                variation = (
                    (latest_value - first_value) / first_value * 100
                    if first_value != 0 else None
                )

                trend_kpis = st.columns(3)
                first_date = model_history.iloc[0]["SnapshotDate"].strftime("%d/%m/%Y")
                last_date = model_history.iloc[-1]["SnapshotDate"].strftime("%d/%m/%Y")
                trend_kpis[0].metric(
                    "Première observation", f"{first_value:,.4g}".replace(",", " "),
                    help=f"Date : {first_date}",
                )
                trend_kpis[1].metric(
                    "Dernière observation", f"{latest_value:,.4g}".replace(",", " "),
                    help=f"Date : {last_date}",
                )
                trend_kpis[2].metric(
                    "Variation sur la période",
                    f"{variation:+.2f} %" if variation is not None else "Non calculable",
                    delta=(
                        f"{variation:+.2f} %"
                        if variation is not None else None
                    ),
                    delta_color="inverse",
                )

                model_history["Moyenne mobile (7 observations)"] = model_history[trend_metric].rolling(7, min_periods=1).mean()
                fig_history = px.line(
                    model_history, x="SnapshotDate", y=[trend_metric, "Moyenne mobile (7 observations)"],
                    color_discrete_sequence=["#71b9ed", "#36c98f"], template="plotly_dark",
                    labels={"SnapshotDate":"Date du snapshot", "value":trend_metric, "variable":"Série"},
                )
                fig_history.update_layout(
                    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(17,31,27,.72)",
                    font_color="#c7dbd0", height=450, margin=dict(l=15,r=15,t=25,b=15),
                    legend_title_text="Courbe", hovermode="x unified",
                )
                fig_history.update_traces(connectgaps=False)
                st.plotly_chart(fig_history, use_container_width=True, config={"displaylogo":False})
                direction = "augmenté" if variation is not None and variation > 0 else "diminué" if variation is not None and variation < 0 else "est resté stable"
                if variation is not None:
                    st.markdown(
                        f'<div class="eco-insight"><b>Lecture automatique :</b> l’indicateur {direction} de '
                        f'<b>{abs(variation):.2f} %</b> entre le {first_date} et le {last_date}. '
                        'La moyenne mobile aide à lire la tendance sans effacer les observations originales. '
                        'Une variation dans le dataset ne prouve pas, à elle seule, une évolution de l’efficacité réelle.</div>',
                        unsafe_allow_html=True,
                    )
                with st.expander("Consulter les observations historiques"):
                    st.dataframe(model_history.rename(columns={"SnapshotDate":"Date"}), hide_index=True, use_container_width=True)
                st.caption(
                    f"{len(model_history)} dates disponibles pour {trend_model}. "
                    "Une variation négative signifie une baisse de l'impact estimé ; "
                    "une variation positive signifie une hausse. Cette évolution "
                    "décrit les estimations du dataset et ne prouve pas, à elle seule, "
                    "une amélioration de l'efficacité réelle du modèle."
                )


    # ============================================================
if active_page == "Recommandation":
    # INDICATEURS PRINCIPAUX
    # ============================================================

    metric_columns = st.columns(4)

    metric_columns[0].metric(
        "Modèle recommandé",
        str(recommendation["Model"]),
    )

    metric_columns[1].metric(
        impact_column,
        f"{recommended_impact:,.4g}".replace(",", " "),
    )

    metric_columns[2].metric(
        "Modèle médian admissible",
        str(reference["Model"]),
    )

    metric_columns[3].metric(
        "Réduction vs médiane",
        f"{savings_percent:.1f} %",
    )


    # ============================================================
    # EXPLICATION DE LA RECOMMANDATION
    # ============================================================

    st.caption(
        "Référence : modèle admissible d'impact médian, "
        "pour le même benchmark, la même longueur "
        "et les mêmes contraintes de performance. "
        "Les valeurs sont des estimations par requête."
    )

    if impact_column == COMBINED_IMPACT:

        st.caption(
            "Impact combiné : moyenne du carbone, de l'énergie "
            "et de l'eau, chacun rapporté à la médiane des modèles "
            "(1,0 = impact médian)."
        )

    st.caption(
        f"Score du modèle recommandé : "
        f"{recommendation[task]:g} — "
        f"meilleur score disponible : {score_max:g}. "
        "Un impact très bas peut aller avec un score modeste : "
        "comparez les niveaux d'exigence ci-dessous."
    )

    if min_throughput is not None:

        st.caption(
            f"Débit minimal imposé : {min_throughput:g} tokens/s."
        )

    if max_latency is not None:

        st.caption(
            f"Latence maximale imposée : {max_latency:g} secondes."
        )


    # ============================================================
    # RECOMMANDATION SELON LE NIVEAU D'EXIGENCE
    # ============================================================

    st.subheader(
        "Recommandation selon le niveau d'exigence"
    )

    ladder = []

    for label, share in QUALITY_LEVELS.items():

        threshold = float(
            quality_values.quantile(share)
        )

        level_ranked, _ = rank_models(
            data=data,
            benchmark=task,
            min_score=threshold,
            length_column=length_column,
            length_value=selected_length,
            max_latency=max_latency,
            impact_column=impact_column,
            min_throughput=min_throughput,
        )

        if not level_ranked.empty:

            top = level_ranked.iloc[0]

            ladder.append(
                {
                    "Niveau d'exigence": label,
                    "Score minimal": threshold,
                    "Modèle recommandé": top["Model"],
                    "Son score": top[task],
                    "Son impact": top[impact_column],
                    "Modèles admissibles": len(level_ranked),
                }
            )


    if ladder:

        st.dataframe(
            pd.DataFrame(ladder),
            hide_index=True,
            use_container_width=True,
        )


    # ============================================================
    # IMPACT ET INCERTITUDE
    # ============================================================

    optional_metrics = [
        column
        for column in (
            "Mean Combined Energy (Wh)",
            "Mean Combined Carbon (gCO2e)",
            "Mean Combined Water (Site & Source, mL)",
            "Std Combined Carbon (gCO2e)",
            LATENCY_COLUMN,
            THROUGHPUT_COLUMN,
        )
        if column in ranked.columns
    ]

    if optional_metrics:

        st.subheader(
            "Impact et incertitude du modèle recommandé"
        )

        st.dataframe(
            recommendation[optional_metrics].to_frame(
                "Estimation par requête"
            ),
            use_container_width=True,
        )


    # ============================================================
    # TABLEAU DES MODÈLES ADMISSIBLES
    # ============================================================

    st.subheader("Modèles admissibles")

    display_columns = [
        column
        for column in (
            "Model",
            "Company",
            "API ID",
            task,
            LATENCY_COLUMN,
            THROUGHPUT_COLUMN,
            impact_column,
            "Mean Combined Energy (Wh)",
            "Mean Combined Water (Site & Source, mL)",
            "SnapshotDate",
        )
        if column in ranked.columns
    ]

    # Éviter les colonnes dupliquées
    display_columns = list(
        dict.fromkeys(display_columns)
    )

    st.dataframe(
        ranked[display_columns].head(20),
        hide_index=True,
        use_container_width=True,
    )


    # ============================================================
    # GRAPHIQUE QUALITÉ / IMPACT
    # ============================================================

    chart_columns = [
        task,
        impact_column,
    ]

    if "Company" in ranked.columns:
        chart_columns.append("Company")

    st.subheader("Compromis qualité / impact")

    st.scatter_chart(
        ranked[chart_columns],
        x=impact_column,
        y=task,
        color=(
            "Company"
            if "Company" in chart_columns
            else None
        ),
    )

    st.caption(
        "Le jeu de données fournit des estimations modélisées, "
        "pas des mesures en direct. Les benchmarks ne sont pas "
        "interchangeables ; leur couverture peut varier selon le modèle."
    )


    # ============================================================
if active_page == "Simulateur environnemental":
    # SIMULATEUR D'IMPACT ENVIRONNEMENTAL
    # ============================================================

    st.subheader("Simulateur d'impact environnemental")
    st.caption(
        "Estimez l'impact cumulé d'un volume de requêtes à partir des valeurs "
        "environnementales par requête du dernier snapshot et de la longueur "
        "de sortie sélectionnée. Les résultats sont des projections, pas des "
        "mesures physiques en temps réel."
    )

    simulation_pool = current.loc[
        current[length_column].astype(str) == str(selected_length)
    ].copy()

    simulation_required = ["Model", *IMPACT_COLUMNS]
    simulation_missing = [
        column for column in simulation_required
        if column not in simulation_pool.columns
    ]

    if simulation_missing:
        st.warning(
            "Simulateur indisponible. Colonnes absentes : "
            + ", ".join(simulation_missing)
        )
    else:
        for metric in IMPACT_COLUMNS:
            simulation_pool[metric] = pd.to_numeric(
                simulation_pool[metric], errors="coerce"
            )

        simulation_pool = simulation_pool.dropna(
            subset=simulation_required
        ).copy()
        simulation_pool = simulation_pool.loc[
            (simulation_pool[list(IMPACT_COLUMNS)] >= 0).all(axis=1)
        ].copy()

        simulation_identity = ["Model"]
        if "API ID" in simulation_pool.columns:
            simulation_identity.append("API ID")
        simulation_pool = simulation_pool.drop_duplicates(
            subset=simulation_identity, keep="last"
        ).reset_index(drop=True)

        if simulation_pool.empty:
            st.info(
                "Aucun modèle ne possède les trois métriques environnementales "
                "pour cette longueur de sortie."
            )
        else:
            # Créer un libellé unique pour distinguer les différentes API d'un modèle.
            simulation_labels = []
            for row_index, row in simulation_pool.iterrows():
                label = str(row["Model"])
                if "API ID" in simulation_pool.columns and pd.notna(row.get("API ID")):
                    label += f" — {row['API ID']}"
                elif "Company" in simulation_pool.columns and pd.notna(row.get("Company")):
                    label += f" — {row['Company']}"
                if label in simulation_labels:
                    label += f" (ligne {row_index + 1})"
                simulation_labels.append(label)

            simulation_pool["_simulation_label"] = simulation_labels
            label_to_index = {
                label: index
                for index, label in enumerate(simulation_labels)
            }

            sim_col1, sim_col2 = st.columns(2)
            with sim_col1:
                simulation_model_a = st.selectbox(
                    "Modèle de référence",
                    options=simulation_labels,
                    index=0,
                    key="simulation_model_a",
                    help="Le modèle A sert de référence pour la comparaison."
                )
            with sim_col2:
                simulation_model_b = st.selectbox(
                    "Modèle à comparer",
                    options=simulation_labels,
                    index=min(1, len(simulation_labels) - 1),
                    key="simulation_model_b",
                    help="Comparez ses impacts cumulés à ceux du modèle de référence."
                )

            simulation_requests = st.number_input(
                "Nombre de requêtes à simuler",
                min_value=1,
                max_value=1_000_000_000,
                value=100_000,
                step=1_000,
                help="Le calcul multiplie chaque estimation par requête par ce nombre."
            )

            row_a = simulation_pool.iloc[label_to_index[simulation_model_a]]
            row_b = simulation_pool.iloc[label_to_index[simulation_model_b]]
            request_count = int(simulation_requests)

            metric_labels = {
                IMPACT_COLUMNS[0]: ("Carbone", "gCO₂e"),
                IMPACT_COLUMNS[1]: ("Énergie", "Wh"),
                IMPACT_COLUMNS[2]: ("Eau", "mL"),
            }

            st.markdown("**Impact estimé pour le volume de requêtes choisi**")
            comparison_rows = []
            result_columns = st.columns(3)
            for column_index, metric in enumerate(IMPACT_COLUMNS):
                metric_name, unit = metric_labels[metric]
                total_a = float(row_a[metric]) * request_count
                total_b = float(row_b[metric]) * request_count
                with result_columns[column_index]:
                    st.metric(
                        f"{metric_name} — {unit}",
                        f"{total_b:,.0f} {unit}".replace(",", " "),
                        delta=(
                            f"{((total_a - total_b) / total_a * 100):.1f} % vs référence"
                            if total_a > 0
                            else "Référence nulle : comparaison en % impossible"
                        ),
                        delta_color=("normal" if total_b <= total_a else "inverse"),
                    )
                reduction = (
                    (total_a - total_b) / total_a * 100
                    if total_a > 0 else None
                )
                comparison_rows.append({
                    "Indicateur": metric_name,
                    "Unité": unit,
                    "Modèle de référence (A)": total_a,
                    "Modèle comparé (B)": total_b,
                    "Réduction de B vs A": (
                        f"{reduction:.2f} %" if reduction is not None
                        else "Non calculable (référence ≤ 0)"
                    ),
                })

            st.markdown("**Détail de la comparaison**")
            st.dataframe(
                pd.DataFrame(comparison_rows),
                hide_index=True,
                use_container_width=True,
            )

            st.caption(
                f"Calcul basé sur {request_count:,} requêtes, la longueur de sortie "
                f"« {selected_length} » et le dernier snapshot disponible. "
                "Chaque total = estimation par requête × nombre de requêtes. "
                "La simulation suppose que toutes les requêtes ont le même profil "
                "de longueur et que les estimations du dataset restent constantes."
            )


    # ============================================================
if active_page == "Rapports et exports":
    if recommendation is None or reference is None:
        st.warning("Impossible de générer le rapport : aucun modèle admissible avec les critères actuels.")
        st.stop()

    # EXPORT DU RAPPORT DE DÉCISION
    # ============================================================

    st.subheader("Exporter le rapport de décision")
    st.caption(
        "Téléchargez une synthèse reproductible de la recommandation "
        "et le classement complet des modèles admissibles."
    )

    # Construire un rapport textuel à partir des paramètres réellement utilisés.
    report_date = None
    if "SnapshotDate" in current.columns:
        parsed_dates = pd.to_datetime(current["SnapshotDate"], errors="coerce")
        if parsed_dates.notna().any():
            report_date = parsed_dates.max().strftime("%d/%m/%Y")

    report_lines = [
        "ECOLANG — RAPPORT DE RECOMMANDATION",
        "=" * 42,
        f"Date du snapshot : {report_date or 'non disponible'}",
        f"Benchmark / tâche : {task}",
        f"Longueur de sortie : {selected_length}",
        f"Seuil minimal de qualité : {float(min_score):.4g}",
        f"Impact optimisé : {impact_column}",
        f"Latence maximale : {max_latency if max_latency is not None else 'aucune contrainte'}",
        f"Débit minimal : {min_throughput if min_throughput is not None else 'aucune contrainte'}",
        "",
        "RECOMMANDATION",
        "-" * 20,
        f"Modèle recommandé : {recommendation['Model']}",
        f"Score ({task}) : {float(recommendation[task]):.4g}",
        f"Impact optimisé par requête : {recommended_impact:.6g}",
        f"Modèle de référence médian : {reference['Model']}",
        f"Impact de référence : {reference_impact:.6g}",
        f"Écart relatif vs référence : {savings_percent:.2f} %",
        f"Nombre de modèles admissibles : {len(ranked)}",
        "",
        "MÉTRIQUES ENVIRONNEMENTALES PAR REQUÊTE",
    ]

    for metric in IMPACT_COLUMNS:
        if metric in recommendation.index:
            value = pd.to_numeric(
                pd.Series([recommendation[metric]]), errors="coerce"
            ).iloc[0]
            if pd.notna(value):
                report_lines.append(f"{metric} : {float(value):.8g}")

    report_lines.extend([
        "",
        "MÉTHODE ET LIMITES",
        "- La recommandation minimise l'impact sélectionné parmi les modèles qui respectent les contraintes.",
        "- La référence est le modèle admissible dont l'impact est le plus proche de la médiane du groupe.",
        "- Les impacts sont des estimations issues du dataset, pas des mesures physiques en temps réel.",
        "- Les résultats dépendent du snapshot, du benchmark et de la longueur de sortie sélectionnés.",
        "- Les benchmarks ne sont pas interchangeables et ne couvrent pas nécessairement tous les modèles.",
    ])

    report_text = "\n".join(report_lines)
    ranked_csv = ranked.to_csv(index=False).encode("utf-8-sig")
    report_bytes = report_text.encode("utf-8")

    st.markdown("### Contenu de votre export")
    preview_cols = st.columns(3)
    preview_cols[0].metric("Modèle recommandé", str(recommendation["Model"]))
    preview_cols[1].metric("Modèles admissibles", f"{len(ranked):,}".replace(",", " "))
    preview_cols[2].metric("Benchmark", task)
    st.caption("Les fichiers sont générés à partir des filtres actuellement sélectionnés : benchmark, longueur de sortie, seuil de qualité et contraintes de performance.")
    with st.expander("Aperçu du rapport de décision", expanded=False):
        st.code(report_text, language="text")

    export_col1, export_col2 = st.columns(2)
    with export_col1:
        st.download_button(
            label="Télécharger le rapport de décision (.txt)",
            data=report_bytes,
            file_name="ecolang_rapport_decision.txt",
            mime="text/plain; charset=utf-8",
            use_container_width=True,
        )
    with export_col2:
        st.download_button(
            label="Télécharger le classement (.csv)",
            data=ranked_csv,
            file_name="ecolang_modeles_admissibles.csv",
            mime="text/csv",
            use_container_width=True,
        )

    # PDF facultatif : génération en mémoire, sans fichier temporaire.
    try:
        from io import BytesIO
        from reportlab.lib import colors
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import mm
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
        pdf_buffer = BytesIO()
        pdf_doc = SimpleDocTemplate(pdf_buffer, pagesize=A4, rightMargin=18*mm, leftMargin=18*mm, topMargin=18*mm, bottomMargin=18*mm)
        styles = getSampleStyleSheet()
        styles.add(ParagraphStyle(name="EcoTitle", parent=styles["Title"], textColor=colors.HexColor("#176b4b"), spaceAfter=8))
        styles.add(ParagraphStyle(name="EcoBody", parent=styles["BodyText"], leading=14, spaceAfter=5))
        story = [Paragraph("EcoLang — Rapport de décision", styles["EcoTitle"]),
                 Paragraph("Synthèse générée à partir des paramètres actifs de l’application.", styles["EcoBody"]),
                 Spacer(1, 5*mm)]
        pdf_rows = [["Paramètre", "Valeur"], ["Snapshot", report_date or "Non disponible"],
                    ["Benchmark", str(task)], ["Longueur de sortie", str(selected_length)],
                    ["Modèle recommandé", str(recommendation["Model"])],
                    ["Score qualité", f"{float(recommendation[task]):.4g}"],
                    ["Impact optimisé", f"{recommended_impact:.6g}"],
                    ["Modèles admissibles", str(len(ranked))]]
        pdf_table = Table(pdf_rows, colWidths=[55*mm, 115*mm], repeatRows=1)
        pdf_table.setStyle(TableStyle([
            ("BACKGROUND",(0,0),(-1,0),colors.HexColor("#176b4b")),
            ("TEXTCOLOR",(0,0),(-1,0),colors.white), ("GRID",(0,0),(-1,-1),.35,colors.HexColor("#cbd8d0")),
            ("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.white,colors.HexColor("#f1f6f3")]),
            ("PADDING",(0,0),(-1,-1),7), ("VALIGN",(0,0),(-1,-1),"TOP")]))
        story.extend([pdf_table, Spacer(1, 6*mm), Paragraph("Méthode et limites", styles["Heading2"])])
        for line in report_lines[report_lines.index("MÉTHODE ET LIMITES")+1:]:
            story.append(Paragraph(line.replace("&", "&amp;"), styles["EcoBody"]))
        pdf_doc.build(story)
        pdf_bytes = pdf_buffer.getvalue()
        st.download_button("Télécharger le rapport professionnel (.pdf)", data=pdf_bytes,
                           file_name="ecolang_rapport_decision.pdf", mime="application/pdf", use_container_width=True)
    except ImportError:
        st.info("L’export PDF nécessite reportlab. Installez-le avec : pip install reportlab")


st.markdown("""
<div style="border-top:1px solid rgba(148,181,164,.16); margin-top:42px; padding-top:16px; color:#789286; font-size:11px; display:flex; justify-content:space-between; gap:12px; flex-wrap:wrap;">
  <span>🌿 EcoLang · Sustainable AI decision support · Dark UI V4</span>
  <span>Environmental values are dataset-based estimates, not live measurements.</span>
</div>
""", unsafe_allow_html=True)
