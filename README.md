# Travel Recommendation App

**Projet realise par Kenza Lounis**

Ce projet est une application desktop Python permettant de rechercher et consulter des destinations de voyage. L'application propose une interface graphique avec inscription, connexion, filtres de recherche, favoris, historique et recommandations selon l'humeur de l'utilisateur.

## Objectif

L'objectif du projet est de manipuler une base de donnees de destinations touristiques et de proposer une experience utilisateur simple pour explorer les resultats selon plusieurs criteres : pays, budget, duree, note, saison, type de destination et activites.

## Fonctionnalites

- Inscription et connexion utilisateur.
- Interface graphique avec PySide6.
- Recherche de destinations avec filtres.
- Affichage sous forme de cartes.
- Page detail pour chaque destination.
- Favoris par utilisateur.
- Historique de recherche.
- Recommandations selon l'humeur.
- Stockage local avec SQLite.

## Structure

```text
main.py             Menu principal
connexion.py        Fenetre de connexion
inscription.py      Fenetre d'inscription
travel_gui.py       Interface principale et logique de recherche
ParsingData.py      Preparation/import des donnees
data.zip            Donnees du projet
images.zip          Images associees aux destinations
requirments.txt     Note d'installation initiale
```

## Installation

Installer les dependances Python :

```bash
pip install pandas PySide6
```

Extraire les archives si necessaire :

```text
data.zip
images.zip
```

Puis lancer :

```bash
python main.py
```

## Competences travaillees

- Programmation Python.
- Interface graphique avec PySide6.
- Manipulation de donnees avec SQLite.
- Requetes SQL avec filtres dynamiques.
- Gestion d'etat utilisateur : favoris, historique, profil.
- Organisation d'une application desktop.

