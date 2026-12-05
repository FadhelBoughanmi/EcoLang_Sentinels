from __future__ import annotations

import pandas as pd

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
LATENCY_COLUMN = "First AnswerToken (s)"


def rank_models(
    data: pd.DataFrame,
    benchmark: str,
    min_score: float,
    length_column: str,
    length_value: str,
    max_latency: float | None,
    impact_column: str,
) -> tuple[pd.DataFrame, pd.Series]:
    """Return latest eligible model snapshots ordered by impact and the worst-impact reference."""
    required = ["Model", benchmark, impact_column, length_column]
    if max_latency is not None:
        required.append(LATENCY_COLUMN)
    missing = [column for column in required if column not in data.columns]
    if missing:
        raise ValueError("Colonnes nécessaires absentes : " + ", ".join(missing))

    candidates = data.loc[data[length_column].astype(str) == str(length_value)].copy()
    if candidates.empty:
        return candidates, pd.Series(dtype="object")

    if "SnapshotDate" in candidates.columns:
        snapshot_dates = pd.to_datetime(candidates["SnapshotDate"], errors="coerce")
        if snapshot_dates.notna().any():
            candidates = candidates.assign(_snapshot_order=snapshot_dates).dropna(subset=["_snapshot_order"])
            candidates = candidates.sort_values("_snapshot_order", kind="stable")
        else:
            raise ValueError("La colonne SnapshotDate ne contient aucune date exploitable.")

    identity_columns = ["Model"]
    if "API ID" in candidates.columns:
        identity_columns.append("API ID")
    candidates = candidates.drop_duplicates(subset=identity_columns, keep="last")

    numeric_columns = [benchmark, impact_column]
    if max_latency is not None:
        numeric_columns.append(LATENCY_COLUMN)
    for column in numeric_columns:
        candidates[column] = pd.to_numeric(candidates[column], errors="coerce")
    candidates = candidates.dropna(subset=numeric_columns)
    candidates = candidates.loc[candidates[benchmark] >= min_score]
    if max_latency is not None:
        candidates = candidates.loc[candidates[LATENCY_COLUMN] <= max_latency]

    ranked = candidates.sort_values(impact_column, ascending=True, kind="stable").reset_index(drop=True)
    if ranked.empty:
        return ranked, pd.Series(dtype="object")
    reference = ranked.iloc[-1]
    return ranked, reference
