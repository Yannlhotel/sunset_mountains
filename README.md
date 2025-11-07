# Sunset Mountains — Cartographie

Ce dépôt contient des jeux de données altimétriques et des notebooks / scripts pour générer et visualiser les ombres portées par les montagnes en fonction de la position du soleil.


## Contenu principal

- `first_ombre.ipynb` — notebook d'exploration pour calculer et visualiser les ombres.
- `Open_pyrenees_altimetrie.ipynb` — notebook d'import et de prétraitement des MNT (Massifs des Pyrénées).
- Non envoyé vers github `alti_La_Réunion/` — jeu de données altimétriques pour La Réunion (BDALTIV2 en ASC/ASCII).
- `Altimetrie_data_Pyrenees/` — plusieurs fichiers `.asc` (BDALTIV2 25m) couvrant les zones des Pyrénées.
- Non envoyé vers github `Altimetrie_data_Pyrenees/` — plusieurs fichiers `.asc` (BDALTIV2 25m) couvrant les zones des Pyrénées.
- `results_1/` — dossiers de sorties / figures générées par les notebooks.
- `extract_data_fuently/` - test d'optimisation d'extraction de données en local et test via API
Certains fichiers étant trop volumineux je ne peux les envoyer vers github mais sont disponible sur : https://geoservices.ign.fr/bdalti

## Objectifs
- Produire des visualisations d'ombres projetées selon date/heure/position du soleil pour des coordonnées souhaitées.

- A terme, développé une application web pour naviguer proprement dans ses données.

## Prérequis

- Python 3.12
- Installation d'un environnement virtuel selon `requirements.txt`

## Usage rapide 

En réalité l'usage est un peu long car je travaille sur l'ensemble des données pyrénées. CE qui sera bientôt modifié grâce au dossier extract_data_fluently.

0. Regardez les results 1 pour bien comprendre l'objectif du projet.

1. Créez et activez un environnement virtuel (voir ci‑dessus).
2. Ouvrez les notebooks avec Jupyter :

```powershell
jupyter notebook
```

3. Lancez `first_ombre.ipynb` pour reproduire les analyses / visualisations d'ombres.

4. Pour travailler sur les données des Pyrénées, ouvrez `Open_pyrenees_altimetrie.ipynb` : ce notebook montre comment charger les `.asc` de `Altimetrie_data_Pyrenees/`, mosaïquer si nécessaire et prétraiter les MNT.

## Structure des données 

- `Altimetrie_data_Pyrenees/` : fichiers BDALTIV2 25m en `.asc`. Chaque fichier couvre une tuile et contient l'entête ASCII (cols, rows, xllcorner, yllcorner, cellsize, NODATA_value) suivi d'une grille d'altitudes.
- `alti_La_Réunion/BDALTIV2_2-0_25M_ASC_.../` : données altimétriques pour La Réunion (mêmes conventions que ci‑dessus).

