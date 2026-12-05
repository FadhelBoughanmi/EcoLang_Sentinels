# EcoLang

Prototype de recommandation de modèles LLM à moindre impact environnemental pour MindShift 3.0.

## Objectif

Aider un utilisateur à choisir, pour une longueur de réponse donnée, un modèle qui respecte un seuil de qualité et une contrainte facultative de latence, puis minimiser l'impact environnemental estimé. La référence affichée est le modèle admissible ayant l'impact le plus élevé pour les mêmes critères.

## Démarrer

```bash
python -m venv .venv
source .venv/bin/activate  # Windows : .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

Dans l'application, importer `master_environmental_dataset.csv`. Le fichier n'est pas inclus dans le dépôt. Sélectionner le benchmark correspondant à la tâche, la longueur de sortie, le score minimal, l'éventuelle latence maximale et la métrique environnementale à minimiser.

## Tests

```bash
python -m unittest discover -s tests -v
```

## Méthode et limites

Les résultats utilisent les estimations du jeu de données et non des mesures en direct. Les candidats sont filtrés selon le benchmark choisi et les contraintes, puis ramenés à leur instantané le plus récent par modèle et identifiant API pour la longueur sélectionnée. L'application compare les candidats admissibles et indique les économies estimées par rapport au candidat admissible le plus impactant. Les benchmarks ne sont pas interchangeables : choisir un benchmark pertinent pour la tâche. Les valeurs manquantes sont exclues des comparaisons concernées. L'incertitude fournie par le dataset doit être considérée lors de l'interprétation.

## Données externes

Aucune donnée externe n'est requise par le prototype. Les résultats dépendent du CSV fourni par l'organisation du hackathon.

## Licence

MIT — voir le fichier `LICENSE`.