import sys
from pathlib import Path

import pandas as pd

from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]

# Ajouter la racine du projet au chemin Python
ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT_DIR))

from ecolang.recommender import (
    prepare_data,
    latest_snapshot,
    available_lengths,
    rank_models,
    IMPACT_COLUMNS,
    COMBINED_IMPACT,
    THROUGHPUT_COLUMN,
)

DATASET_PATH = ROOT_DIR / "master_environmental_dataset.csv"

if not DATASET_PATH.exists():
    raise FileNotFoundError(
        f"Dataset introuvable : {DATASET_PATH}"
    )

data = pd.read_csv(DATASET_PATH, low_memory=False)

# Préparation
data = prepare_data(data)
current = latest_snapshot(data)

print("Nombre de lignes après nettoyage :", len(data))
print("Dernier snapshot :", current["SnapshotDate"].max())

# Vérifier les longueurs
length_column = "length"
print("Longueurs disponibles :", available_lengths(data, length_column))

# Choisir un benchmark disponible
benchmark = "LiveCodeBench"
length = "Medium"

pool = current[current[length_column].astype(str) == length]
scores = pd.to_numeric(pool[benchmark], errors="coerce").dropna()

if scores.empty:
    raise ValueError("Aucun score disponible pour ce benchmark.")

# Tester la recommandation
ranked, reference = rank_models(
    data=data,
    benchmark=benchmark,
    min_score=float(scores.quantile(0.50)),
    length_column=length_column,
    length_value=length,
    max_latency=None,
    impact_column=COMBINED_IMPACT,
    min_throughput=None,
)

print("\nNombre de modèles admissibles :", len(ranked))

if not ranked.empty:
    print("\nModèle recommandé :", ranked.iloc[0]["Model"])
    print("Score qualité :", ranked.iloc[0][benchmark])
    print("Débit :", ranked.iloc[0][THROUGHPUT_COLUMN])
    print("\nTop 5 :")
    print(
        ranked[
            ["Model", benchmark, THROUGHPUT_COLUMN, COMBINED_IMPACT]
        ].head()
    )
else:
    print("Aucun modèle admissible.")
