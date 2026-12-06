# EcoLang

EcoLang est une application Streamlit pour comparer des modèles d'intelligence artificielle selon leur qualité, leur latence, leur débit et leur impact environnemental estimé.

## Fonctionnalités

- **Recommandation** : classement des modèles selon un niveau de qualité minimum, une longueur de réponse, une latence maximale et un débit minimal.
- **Analyse de Pareto** : graphique interactif comparant qualité et émissions de carbone, consommation d'énergie ou utilisation d'eau.
- **Évolution historique** : dates des premières et dernières observations, moyenne mobile sur 7 observations et tableau historique.
- **Simulateur environnemental** : projection des impacts pour plusieurs volumes de requêtes.
- **Rapports et exports** : aperçu du rapport, export TXT/CSV et génération de PDF.

## Prérequis

- Python 3.10 ou supérieur
- Un fichier `master_environmental_dataset.csv`

Le dataset doit être placé à la racine du projet, dans le même dossier que `app.py`.

## Installation

Sauvegardez éventuellement votre configuration locale avant l'installation.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Sur Windows, activez l'environnement virtuel avec :

```bash
.venv\Scripts\activate
```

## Lancement

Placez `master_environmental_dataset.csv` à la racine du projet, puis lancez :

```bash
streamlit run app.py
```

## Tests

```bash
python tests/test_recommender.py
```

## Structure du projet

```text
.
├── app.py
├── ecolang/
│   ├── __init__.py
│   └── recommender.py
├── tests/
│   └── test_recommender.py
├── requirements.txt
└── master_environmental_dataset.csv
```

## Limites

Les valeurs environnementales sont des estimations provenant du dataset et ne constituent pas des mesures en temps réel.

La moyenne mobile sur 7 observations facilite la lecture de l'évolution, mais ne remplace pas les observations individuelles.

## Présentation

Une présentation Canva est disponible à cette adresse : https://canva.link/2a85whhn8fw6mft
