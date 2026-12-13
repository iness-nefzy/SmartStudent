# SmartStudent — Assistant intelligent pour étudiants

SmartStudent est une application web locale qui analyse quatre indicateurs scolaires, estime un risque d'échec par **régression logistique** et identifie des profils d'habitudes par **K-Means**. Elle fournit un tableau de bord et des recommandations personnalisées.


## 1. Fonctionnalités

- Saisie : moyenne actuelle (/20), absences (nombre sur la période), révision (h/jour) et sommeil (h/nuit).
- Estimation de la probabilité d'échec, avec trois niveaux indicatifs : faible (< 30 %), modéré (30 à < 70 %), élevé (≥ 70 %).
- Attribution d'un groupe K-Means et comparaison aux moyennes de ce groupe.
- Conseils selon les indicateurs saisis, au moyen de règles simples.
- Tableau de bord violet et responsive, graphiques de distribution des clusters, résultats de classification, indicateurs d’évaluation et comparaison des habitudes.
- Deux profils d'exemple pour faciliter la démonstration.

## 2. Technologies et dépendances

**Lancement rapide sous Windows :** extraire tous les fichiers, puis double-cliquer sur `Lancer_SmartStudent.bat`. Le tableau de bord s’ouvre automatiquement dans le navigateur. Python 3 doit être installé, mais aucun package externe ni environnement virtuel n’est nécessaire. Garder la fenêtre du serveur ouverte. Alternative : exécuter `py app.py` puis ouvrir http://127.0.0.1:8000. Les paramètres des deux modèles entraînés sont fournis dans `models/portable.json`. Leur inférence (standardisation, sigmoïde, distance aux centroïdes) est réalisée en Python standard. Cette version fonctionne même si Windows bloque les DLL de SciPy ou scikit-learn. Il n'est pas nécessaire de modifier la protection Windows.

Les dépendances ci-dessous sont nécessaires uniquement pour le notebook, le réentraînement et les tests Data Mining :

- Python 3.11 ou plus récent (recommandé : 3.11–3.13).
- pandas et NumPy : préparation des données.
- scikit-learn : régression logistique, K-Means, standardisation et évaluation.
- Matplotlib : visualisations du notebook.
- joblib : export des modèles.
- Jupyter Notebook et ipykernel : partie Data Mining.
- HTML, CSS et JavaScript natifs pour l'interface ; serveur HTTP local fourni par la bibliothèque standard Python (aucun framework web ou npm requis).

## 3. Installation (notebook et réentraînement uniquement)

Décompresser l'archive puis ouvrir un terminal **dans le dossier SmartStudent** (celui qui contient app.py et requirements.txt).

### Windows (PowerShell)

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Si l'activation est bloquée par PowerShell, utiliser directement `.\.venv\Scripts\python.exe` à la place de `python` dans les commandes.

### Linux / macOS

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## 4. Commandes et lancement

| Commande | Rôle |
|---|---|
| `python -m src.data` | Régénérer le CSV (1 200 observations, graine 42). Facultatif : le CSV est déjà fourni. |
| `python -m src.train` | Entraîner les modèles et exporter les métriques, le fichier joblib et les paramètres JSON. |
| `python app.py` | Démarrer l'application web avec les paramètres de modèles déjà exportés. |
| `python app.py --port 8080` | Utiliser un autre port si 8000 est occupé. |
| `python -m notebook` | Ouvrir Jupyter pour consulter/exécuter le notebook. |
| `python -m unittest discover -s tests -v` | Lancer les tests automatisés. |

### Utilisation de l'application

1. Sous Windows, double-cliquer sur `Lancer_SmartStudent.bat` ou exécuter `python app.py`.
2. Le lanceur ouvre automatiquement **http://127.0.0.1:8000**, sinon ouvrir cette adresse dans Chrome, Firefox ou Edge.
3. Remplir les quatre champs, puis cliquer sur **Analyser mon profil**.
4. Consulter le score, le niveau de risque, le profil K-Means, la comparaison et les conseils.
5. Tester les boutons **Exemple régulier** et **Exemple à risque** pour comparer deux scénarios.
6. Arrêter le serveur avec Ctrl+C dans le terminal.

| Exemple | Moyenne | Absences | Révision h/j | Sommeil h/n |
|---|---:|---:|---:|---:|
| Habitudes régulières | 15 | 2 | 3,5 | 8 |
| Habitudes à renforcer | 7 | 12 | 0,5 | 5 |

Ne pas ouvrir directement index.html : le serveur fournit l'API de prédiction.

### Utilisation du notebook

1. Exécuter `python -m notebook` à la racine du projet.
2. Ouvrir `notebooks/SmartStudent_DataMining.ipynb`.
3. Sélectionner le noyau Python 3 de l'environnement virtuel si demandé.
4. Dans Jupyter, choisir **Run → Run All Cells**.
5. Examiner les statistiques, la matrice de confusion, la ROC, la silhouette, la projection PCA et les prédictions de démonstration.

Le notebook contient déjà les sorties de toutes les cellules. Si Windows bloque les bibliothèques scientifiques, consulter le notebook tel quel ou le réexécuter dans un environnement Python autorisé disposant de ces dépendances. Un réentraînement réussi actualise aussi les paramètres JSON de l'application.

## 5. Méthodologie Data Mining

### Données

Le fichier `data/students.csv` contient 1 200 étudiants fictifs, quatre variables explicatives et une cible binaire `echec` (1 si note finale simulée < 10/20, sinon 0). La note finale n'est pas incluse dans les entrées. La génération est documentée dans `src/data.py`. La cible dépend de la moyenne actuelle, des habitudes et d'un bruit aléatoire.

### Classification supervisée : régression logistique

- Exploration, vérification des valeurs manquantes et suppression des doublons.
- Séparation stratifiée 80 % apprentissage / 20 % test.
- Standardisation ajustée uniquement sur les données d'apprentissage.
- Régression logistique, estimation de probabilité et évaluation sur les 240 observations de test.

### Clustering non supervisé : K-Means

- Standardisation des mêmes variables, sans utiliser `echec`.
- Comparaison des valeurs k = 2 à 6 par score de silhouette sur l'apprentissage.
- Choix du k maximisant ce score ; évaluation sur le test.
- Caractérisation des groupes par les moyennes des variables et visualisation PCA.

### Résultats de référence

Résultats obtenus avec la graine 42 sur les données synthétiques fournies ; ils peuvent varier légèrement selon les versions des bibliothèques.

| Indicateur | Valeur |
|---|---:|
| Exactitude | 81,7 % |
| Précision (échec) | 76,2 % |
| Rappel (échec) | 72,7 % |
| F1-score (échec) | 74,4 % |
| ROC-AUC | 0,903 |
| Nombre de clusters retenu | 2 |
| Silhouette (apprentissage) | 0,397 |
| Silhouette (test) | 0,393 |

Les conseils sont générés par des règles métier ; ils ne sont pas appris par K-Means.

## 6. Architecture du projet

```text
SmartStudent/
├── Lancer_SmartStudent.bat          # Lanceur Windows à double-cliquer
├── app.py                            # Serveur web et API
├── requirements.txt                  # Dépendances Python
├── README.md
├── .gitignore
├── data/
│   └── students.csv                  # Données synthétiques
├── notebooks/
│   └── SmartStudent_DataMining.ipynb # Exploration, modèles, graphiques
├── src/
│   ├── __init__.py
│   ├── data.py                       # Génération des données
│   ├── train.py                      # Apprentissage et évaluation
│   ├── predict.py                    # Prédiction avec scikit-learn
│   ├── common.py                     # Validation et conseils
│   └── portable.py                   # Inférence sans dépendances
├── models/
│   ├── metrics.json                  # Résultats de référence
│   ├── portable.json                 # Paramètres des modèles entraînés
│   └── smartstudent.joblib           # Généré par le réentraînement
├── static/
│   ├── index.html
│   ├── style.css
│   └── app.js
├── tests/
│   └── test_smartstudent.py
└── docs/
    └── screenshots/
        └── README.md                 # Guide des captures
```

L'interface envoie les valeurs à `POST /api/predict`, le serveur calcule les prédictions à partir des paramètres de modèles entraînés avec scikit-learn, puis renvoie le résultat JSON. `GET /api/metrics` fournit les métriques de test. Aucun compte ni base de données n'est nécessaire. Le serveur est destiné à la démonstration locale, pas à un déploiement en production.

## 7. Démo et captures d'écran

### Profil avec des habitudes régulières — risque faible

L'étudiant fictif saisit une moyenne de 15/20, 2 absences, 3,5 heures de révision par jour et 8 heures de sommeil. Le modèle estime un risque d'échec simulé de **0,7 %** et l'associe au groupe « Habitudes régulières ».

![Analyse du profil régulier](docs/screenshots/02-risque-faible.png)

### Profil avec des habitudes à renforcer — risque élevé

L'étudiant fictif saisit une moyenne de 7/20, 12 absences, 0,5 heure de révision par jour et 5 heures de sommeil. Le modèle estime un risque d'échec simulé de **97,9 %** et l'associe au groupe « Habitudes à renforcer ». L'application affiche des conseils adaptés aux indicateurs.

![Analyse du profil à risque](docs/screenshots/03-risque-eleve.png)

### Régression logistique : évaluation

Visualisation extraite directement des sorties du notebook : matrice de confusion et courbe ROC sur le jeu de test.

![Matrice de confusion et courbe ROC](docs/screenshots/04-regression-logistique.png)

### K-Means : sélection et visualisation des groupes

La comparaison des valeurs de k par silhouette conduit à deux groupes. La projection PCA permet de visualiser leur répartition.

![Inertie et silhouette](docs/screenshots/06-selection-k.png)

![Projection PCA de K-Means](docs/screenshots/05-kmeans.png)

Les deux captures de l'application proviennent de la démonstration locale ; les graphiques Data Mining sont extraits des résultats enregistrés dans le notebook. Les scores concernent des données synthétiques.

