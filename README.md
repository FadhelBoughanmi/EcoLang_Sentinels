# EcoLang 

## Installation

1. Sauvegardez votre version actuelle du projet.
2. Remplacez le fichier `app.py` et le dossier `ecolang/` par ceux fournis dans le pack.
3. Placez `master_environmental_dataset.csv` dans le même dossier que `app.py`.
4. Installez les dépendances :

   ```bash
   pip install -r requirements.txt
   ```

5. Lancez l'application :

   ```bash
   streamlit run app.py
   ```

## Remarques importantes

- Les valeurs environnementales sont des estimations provenant du dataset ; elles ne correspondent pas à des mesures en temps réel.
- La moyenne mobile est une aide à la lecture et ne remplace pas les observations.
