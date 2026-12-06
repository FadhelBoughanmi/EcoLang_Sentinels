
from __future__ import annotations

import pandas as pd
from pandas.api.types import is_numeric_dtype


# ============================================================
# CONSTANTES
# ============================================================

BENCHMARK_COLUMNS = (
    "Artificial Analysis Intelligence Index",
    "LiveCodeBench",
    "HumanEval",
    "GPQA Diamond",
    "AIME 2025",
    "IFBench",
)

IMPACT_COLUMNS = (
    "Mean Combined Carbon (gCO2e)",
    "Mean Combined Energy (Wh)",
    "Mean Combined Water (Site & Source, mL)",
)

COMBINED_IMPACT = "Impact combiné (carbone + énergie + eau)"

LATENCY_COLUMN = "First AnswerToken (s)"
THROUGHPUT_COLUMN = "MedianTokens/s"

LENGTH_ORDER = ("Short", "Medium", "Long", "Extra Long")


# Noms réels du CSV -> noms utilisés dans EcoLang
BENCHMARK_ALIASES = {
    "LiveCodeBench (Coding)": "LiveCodeBench",
    "HumanEval (Coding)": "HumanEval",
    "GPQA Diamond (Scientific Reasoning)": "GPQA Diamond",
    "AIME 2025 (Competition Math)": "AIME 2025",
    "IFBench (Instruction Following)": "IFBench",
}

_DEDUP_KEYS = (
    "SnapshotDate",
    "Model",
    "API ID",
    "Host",
    "Hardware",
    "length",
    "Query Length",
)


# ============================================================
# CONVERSION NUMÉRIQUE
# ============================================================

def to_number(series: pd.Series) -> pd.Series:
    """
    Convertit une série en nombres.
    Accepte également les valeurs écrites sous forme '85%'.
    """
    if is_numeric_dtype(series):
        return series

    return pd.to_numeric(
        series.astype(str).str.strip().str.rstrip("%"),
        errors="coerce",
    )


# ============================================================
# PRÉPARATION DU DATASET
# ============================================================

def prepare_data(data: pd.DataFrame) -> pd.DataFrame:
    """
    Prépare le dataset :
    - normalisation des noms de benchmarks ;
    - conversion des métriques en nombres ;
    - conversion des dates ;
    - suppression des doublons.
    """
    data = data.rename(columns=BENCHMARK_ALIASES).copy()

    numeric_columns = (
        *BENCHMARK_COLUMNS,
        *IMPACT_COLUMNS,
        LATENCY_COLUMN,
        THROUGHPUT_COLUMN,
    )

    for column in numeric_columns:
        if column in data.columns:
            data[column] = to_number(data[column])

    if "SnapshotDate" in data.columns:
        data["SnapshotDate"] = pd.to_datetime(
            data["SnapshotDate"],
            errors="coerce",
        )

    keys = [
        column
        for column in _DEDUP_KEYS
        if column in data.columns
    ]

    if keys:
        data = data.drop_duplicates(
            subset=keys,
            keep="last",
        )

    return data


# ============================================================
# DERNIER SNAPSHOT
# ============================================================

def latest_snapshot(data: pd.DataFrame) -> pd.DataFrame:
    """
    Retourne uniquement les données du snapshot le plus récent.
    """
    if "SnapshotDate" not in data.columns:
        return data.copy()

    dates = pd.to_datetime(
        data["SnapshotDate"],
        errors="coerce",
    )

    if not dates.notna().any():
        return data.copy()

    return data.loc[dates == dates.max()].copy()


# ============================================================
# LONGUEURS DISPONIBLES
# ============================================================

def available_lengths(
    data: pd.DataFrame,
    length_column: str,
) -> list[str]:
    """
    Retourne les catégories de longueur présentes
    dans le dernier snapshot.
    """
    if length_column not in data.columns:
        return []

    current = latest_snapshot(data)

    found = (
        current[length_column]
        .dropna()
        .astype(str)
        .drop_duplicates()
        .tolist()
    )

    return sorted(
        found,
        key=lambda value: (
            LENGTH_ORDER.index(value)
            if value in LENGTH_ORDER
            else len(LENGTH_ORDER)
        ),
    )


# ============================================================
# CALCUL DE L'IMPACT COMBINÉ
# ============================================================

def combined_impact(frame: pd.DataFrame) -> pd.Series:
    """
    Calcule un indice environnemental comparatif.

    Formule :
    moyenne(
        carbone / médiane carbone,
        énergie / médiane énergie,
        eau / médiane eau
    )

    Un indice inférieur à 1 indique un impact inférieur
    à la médiane du groupe comparé.

    Cet indice est relatif et ne représente pas une unité physique.
    Les trois métriques sont nécessaires.
    """
    parts = []

    for column in IMPACT_COLUMNS:
        if column not in frame.columns:
            raise ValueError(
                f"Colonne environnementale absente : {column}"
            )

        values = to_number(frame[column])
        median = values.median()

        if pd.isna(median) or median <= 0:
            normalized = pd.Series(
                float("nan"),
                index=frame.index,
            )
        else:
            normalized = values / median

        parts.append(normalized)

    return pd.concat(
        parts,
        axis=1,
    ).mean(
        axis=1,
        skipna=False,
    )


# ============================================================
# MOTEUR DE RECOMMANDATION
# ============================================================

def rank_models(
    data: pd.DataFrame,
    benchmark: str,
    min_score: float,
    length_column: str,
    length_value: str,
    max_latency: float | None,
    impact_column: str,
    min_throughput: float | None = None,
) -> tuple[pd.DataFrame, pd.Series]:
    """
    Classe les modèles admissibles par impact environnemental croissant.

    Critères :
    1. Benchmark qualité >= min_score
    2. Latence <= max_latency, si activée
    3. Débit >= min_throughput, si activé
    4. Impact environnemental à minimiser

    Retourne :
    - ranked : classement des modèles admissibles ;
    - reference : modèle admissible situé à la médiane du classement.
    """

    # --------------------------------------------------------
    # Vérification des colonnes nécessaires
    # --------------------------------------------------------

    impact_inputs = (
        list(IMPACT_COLUMNS)
        if impact_column == COMBINED_IMPACT
        else [impact_column]
    )

    required_columns = [
        "Model",
        benchmark,
        length_column,
        *impact_inputs,
    ]

    if max_latency is not None:
        required_columns.append(LATENCY_COLUMN)

    if min_throughput is not None:
        required_columns.append(THROUGHPUT_COLUMN)

    missing = [
        column
        for column in required_columns
        if column not in data.columns
    ]

    if missing:
        raise ValueError(
            "Colonnes nécessaires absentes : "
            + ", ".join(missing)
        )

    # --------------------------------------------------------
    # Récupération du dernier snapshot
    # --------------------------------------------------------

    candidates = latest_snapshot(data)

    candidates = candidates.loc[
        candidates[length_column].astype(str)
        == str(length_value)
    ].copy()

    if candidates.empty:
        return candidates, pd.Series(dtype="object")

    # --------------------------------------------------------
    # Éviter les doublons par modèle et API
    # --------------------------------------------------------

    identity_columns = ["Model"]

    if "API ID" in candidates.columns:
        identity_columns.append("API ID")

    candidates = candidates.drop_duplicates(
        subset=identity_columns,
        keep="last",
    )

    # --------------------------------------------------------
    # Validation des impacts environnementaux
    # --------------------------------------------------------

    if impact_column == COMBINED_IMPACT:
        for column in IMPACT_COLUMNS:
            candidates[column] = to_number(candidates[column])
        candidates = candidates.loc[
            (candidates[list(IMPACT_COLUMNS)] >= 0).all(axis=1)
        ].copy()
        candidates[COMBINED_IMPACT] = combined_impact(candidates)
    else:
        candidates[impact_column] = to_number(candidates[impact_column])
        candidates = candidates.loc[
            candidates[impact_column] >= 0
        ].copy()

    # --------------------------------------------------------
    # Conversion des critères en valeurs numériques
    # --------------------------------------------------------

    numeric_columns = [
        benchmark,
        impact_column,
    ]

    if max_latency is not None:
        numeric_columns.append(LATENCY_COLUMN)

    if min_throughput is not None:
        numeric_columns.append(THROUGHPUT_COLUMN)

    for column in numeric_columns:
        candidates[column] = to_number(
            candidates[column]
        )

    # --------------------------------------------------------
    # Suppression des valeurs manquantes nécessaires
    # --------------------------------------------------------

    candidates = candidates.dropna(
        subset=numeric_columns
    )

    # --------------------------------------------------------
    # Filtre qualité
    # --------------------------------------------------------

    candidates = candidates.loc[
        candidates[benchmark] >= min_score
    ]

    # --------------------------------------------------------
    # Filtre latence maximale
    # --------------------------------------------------------

    if max_latency is not None:
        candidates = candidates.loc[
            candidates[LATENCY_COLUMN] <= max_latency
        ]

    # --------------------------------------------------------
    # Filtre débit minimal
    # --------------------------------------------------------

    if min_throughput is not None:
        candidates = candidates.loc[
            candidates[THROUGHPUT_COLUMN] >= min_throughput
        ]

    # --------------------------------------------------------
    # Classement par impact croissant
    # --------------------------------------------------------

    ranked = candidates.sort_values(
        by=impact_column,
        ascending=True,
        kind="stable",
    ).reset_index(drop=True)

    if ranked.empty:
        return ranked, pd.Series(dtype="object")

    # --------------------------------------------------------
    # Modèle de référence : médiane des candidats admissibles
    # --------------------------------------------------------

    reference = ranked.iloc[
        len(ranked) // 2
    ]

    return ranked, reference


# ============================================================
# ANALYSE DE PARETO
# ============================================================

def pareto_analysis(
    data: pd.DataFrame,
    benchmark: str,
    length_column: str,
    length_value: str,
    min_score: float | None = None,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Analyse les compromis entre qualité et impacts environnementaux.

    Objectifs :
    - maximiser le benchmark de qualité ;
    - minimiser le carbone, l'énergie et l'eau.

    Un modèle est dominé s'il existe au moins un autre modèle qui :
    - possède un score de qualité supérieur ou égal ;
    - possède des valeurs carbone, énergie et eau inférieures
      ou égales ;
    - est strictement meilleur sur au moins un de ces critères.

    Paramètres :
    - data : dataset déjà préparé avec prepare_data ;
    - benchmark : benchmark de qualité à maximiser ;
    - length_column : colonne de catégorie de longueur ;
    - length_value : catégorie choisie (Short, Medium, Long, Extra Long) ;
    - min_score : seuil qualité facultatif.

    Retourne :
    - analyzed : tous les modèles comparables, avec la colonne
      "Pareto optimal" (True/False) ;
    - frontier : uniquement les modèles Pareto-optimaux.

    Les lignes sans benchmark ou sans l'une des trois métriques
    environnementales sont exclues de cette analyse.
    """

    required_columns = [
        "Model",
        benchmark,
        length_column,
        *IMPACT_COLUMNS,
    ]

    missing = [
        column for column in required_columns
        if column not in data.columns
    ]

    if missing:
        raise ValueError(
            "Colonnes nécessaires à l'analyse Pareto absentes : "
            + ", ".join(missing)
        )

    # Utiliser le snapshot le plus récent et la longueur choisie.
    candidates = latest_snapshot(data)

    candidates = candidates.loc[
        candidates[length_column].astype(str) == str(length_value)
    ].copy()

    if candidates.empty:
        empty = candidates.copy()
        empty["Pareto optimal"] = pd.Series(dtype=bool)
        return empty, empty.copy()

    # Garder une seule ligne par modèle/API, comme dans rank_models.
    identity_columns = ["Model"]
    if "API ID" in candidates.columns:
        identity_columns.append("API ID")

    candidates = candidates.drop_duplicates(
        subset=identity_columns,
        keep="last",
    )

    # Convertir les quatre objectifs en valeurs numériques.
    objective_columns = [benchmark, *IMPACT_COLUMNS]
    for column in objective_columns:
        candidates[column] = to_number(candidates[column])

    # Une comparaison Pareto n'est valide que si tous les objectifs
    # sont disponibles pour chaque modèle comparé.
    candidates = candidates.dropna(subset=objective_columns).copy()

    if min_score is not None:
        candidates = candidates.loc[
            candidates[benchmark] >= min_score
        ].copy()

    # Les consommations environnementales négatives ne sont pas valides.
    candidates = candidates.loc[
        (candidates[list(IMPACT_COLUMNS)] >= 0).all(axis=1)
    ].copy()

    candidates = candidates.reset_index(drop=True)

    if candidates.empty:
        candidates["Pareto optimal"] = pd.Series(dtype=bool)
        return candidates, candidates.copy()

    # Matrice des objectifs : qualité est à maximiser, impacts à minimiser.
    quality = candidates[benchmark].to_numpy(dtype=float)
    impacts = candidates[list(IMPACT_COLUMNS)].to_numpy(dtype=float)

    is_pareto = []
    for i in range(len(candidates)):
        # Un autre modèle domine i s'il est au moins aussi bon partout
        # et strictement meilleur sur au moins un objectif.
        at_least_as_good_quality = quality >= quality[i]
        no_worse_impacts = (impacts <= impacts[i]).all(axis=1)

        strictly_better_somewhere = (
            (quality > quality[i])
            | (impacts < impacts[i]).any(axis=1)
        )

        dominates_i = (
            at_least_as_good_quality
            & no_worse_impacts
            & strictly_better_somewhere
        )

        # Exclure la comparaison de la ligne avec elle-même.
        dominates_i[i] = False
        is_pareto.append(not dominates_i.any())

    candidates["Pareto optimal"] = is_pareto

    analyzed = candidates.sort_values(
        by=["Pareto optimal", benchmark],
        ascending=[False, False],
        kind="stable",
    ).reset_index(drop=True)

    frontier = analyzed.loc[
        analyzed["Pareto optimal"]
    ].copy().reset_index(drop=True)

    return analyzed, frontier
