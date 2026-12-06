ECOLANG DARK UI V4

Installation :
1. Sauvegardez votre version actuelle.
2. Remplacez app.py et le dossier ecolang/ par ceux du pack.
3. Conservez master_environmental_dataset.csv dans le même dossier que app.py.
4. Installez les dépendances : pip install -r requirements.txt
5. Lancez : streamlit run app.py

Améliorations V4 :
- Pareto : graphique interactif, survol des modèles, distinction visuelle des statuts et tableau des modèles dominés.
- Historique : dates de première/dernière observation, moyenne mobile sur 7 observations, interprétation et tableau historique.
- Exports : aperçu du rapport, TXT, CSV et PDF professionnel.
- Simulateur et recommandation : logique et calculs existants conservés.

Les valeurs environnementales sont des estimations provenant du dataset, pas des mesures en temps réel.
La moyenne mobile est une aide de lecture et ne remplace pas les observations.
