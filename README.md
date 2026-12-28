# Veille des prix du gazole

Mini-projet pédagogique d'analyse de données avec Python : collecter les prix du gazole dans le Rhône, les stocker sans doublons dans une base, puis produire un tableau de bord et une liste d'alertes.

## Contenu

| Dossier ou fichier | Rôle |
|---|---|
| `enonce/` | Version à compléter (`# TODO` et `___`), avec sa feuille de route |
| `corrige/` | Version complète et annotée |
| `requirements.txt` | Bibliothèques à installer |

## Démarrage rapide (Windows, sans MySQL)

1. Ouvrir un terminal dans ce dossier, puis créer l'environnement et installer les bibliothèques :

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

2. Dans `corrige/veille/config.py`, mettre `UTILISER_MYSQL = False` (base SQLite, rien à installer).
3. Lancer le projet :

```bash
cd corrige
python main.py tout
```

Résultats : `sorties/figures/supervision.png` et `sorties/alertes.csv`.

Pour utiliser MySQL, voir le README de chaque dossier.

## Données

- `data/historique/` : 7 collectes **fictives**, simulées pour l'exercice.
- Collecte en direct : API « Prix des carburants en France – flux instantané », [data.economie.gouv.fr](https://data.economie.gouv.fr).
