# Mini-projet Jour 5 – Veille des prix du gazole (version scripts et modules)

**Question métier :** comment évoluent les prix du gazole dans le Rhône, et quelles stations faut-il surveiller ?
Le programme collecte les prix (API carburants), les stocke **sans doublons** dans MySQL, puis produit un tableau de bord. Il peut se lancer chaque jour, sans intervention, avec le Planificateur de tâches.

## Arborescence

```
corrige/
├── main.py              ← point d'entrée : enchaîne les étapes
├── lancer_veille.exemple.bat ← modèle de lanceur pour le Planificateur de tâches Windows
├── data/historique/     ← 7 collectes simulées (1er au 7 décembre 2026)
├── sorties/             ← créé automatiquement : veille.log, figures/, alertes.csv, carburants.db
└── veille/              ← le package : un module par étape
    ├── __init__.py
    ├── config.py          paramètres (constantes)
    ├── journal.py         journal d'exécution (logging)
    ├── extraction.py      ÉTAPE 1 – API ou collecte simulée
    ├── transformation.py  ÉTAPE 2 – nettoyage pandas
    ├── stockage.py        ÉTAPE 3 – base MySQL, INSERT IGNORE
    ├── historique.py      ÉTAPE 4 – rejouer l'historique (Path.glob)
    ├── analyse.py         ÉTAPE 5 – variations, KPI, alertes
    └── visualisation.py   ÉTAPE 6 – tableau de bord 2 × 2
```

## Les règles d'écriture du projet

| Règle | Pourquoi |
|---|---|
| Uniquement des **fonctions**, aucune classe | On reste dans les notions des Jours 1 à 4. On *utilise* des objets fournis par les bibliothèques (`DataFrame`, `Path`, moteur SQLAlchemy, figure Matplotlib), on n'en crée pas. |
| Une fonction = une tâche, avec **paramètres** en entrée et **`return`** en sortie | On peut tester chaque fonction seule ; aucune variable globale modifiée en cachette. |
| Paramètres réglables dans `config.py`, en MAJUSCULES | Un seul fichier à modifier pour changer de département ou de seuil. |
| Une **docstring** par module et par fonction (Paramètres / Retour) | Le code s'explique lui-même : `help(transformer)` affiche la docstring. |
| **Annotations de type** : `def transformer(stations: list[dict]) -> pd.DataFrame` | Indiquent ce qu'on attend et ce qu'on renvoie. Python ne les vérifie pas : c'est de la documentation, que VS Code exploite (autocomplétion). |
| Repères `📌 Rappel Jx` | Renvoient à la notion vue les jours précédents. |
| Bloc `if __name__ == "__main__":` en bas des modules | Code de test exécuté seulement quand on lance le module lui-même, jamais lors d'un `import`. |
| Imports absolus `from veille.xxx import yyy` | Lancer depuis le dossier du projet : `python main.py` ou `python -m veille.xxx`. |

## Installation

```bash
pip install -r ../requirements.txt
```
Mot de passe MySQL : donné au lancement, **après la commande** (`python main.py tout MonMotDePasse`), lu avec **`sys.argv`** dans `main.py`. L'utilisateur (`formation`) est réglé dans `veille/config.py` (`MYSQL_UTILISATEUR`).
Sans MySQL : dans `veille/config.py`, mettre `UTILISER_MYSQL = False` (base SQLite `sorties/carburants.db`).
Sans Internet : `MODE_SECOURS = True` simule une collecte à partir du 7 décembre.

## Lancement (terminal ouvert dans ce dossier, `.venv` activé)

| Commande | Effet |
|---|---|
| `python main.py historique ****` | Charge les 7 fichiers de `data/historique/` (avec MySQL, ajouter le mot de passe `****` après chaque commande) |
| `python main.py collecte` | Une collecte (API → base) – commande utilisée par le Planificateur |
| `python main.py rapport` | Analyse + `sorties/figures/supervision.png` + `sorties/alertes.csv` (liste des alertes, s'ouvre dans Excel) |
| `python main.py tout` | Les trois, dans l'ordre |
| `python -m veille.transformation` | Teste un module seul (même principe pour les autres) |

Résultats attendus en mode secours : `historique` → 37 stations, 168 lignes (37 insérées le 1er décembre, puis 18 à 26 par jour) ; `tout` → environ 178 lignes, environ 140 changements, une douzaine d’alertes (la collecte simulée est tirée au hasard). Relancer `python main.py historique` : « 0 insérées » pour chaque fichier.

## Planification (Windows)

1. Copier `lancer_veille.exemple.bat` sous le nom `lancer_veille.bat`, puis vérifier le chemin de Python et remplacer `ADAPTER` par le mot de passe MySQL dans `lancer_veille.bat` (écrit en clair : ne jamais publier ce fichier).
2. Double-cliquer sur `lancer_veille.bat` : une ligne « Collecte » doit apparaître dans `sorties/veille.log`.
3. Créer la tâche : `schtasks /Create /TN "VeilleCarburants" /SC DAILY /ST 07:00 /TR "C:\chemin\vers\lancer_veille.bat"`
4. Tester : `schtasks /Run /TN "VeilleCarburants"`, puis relire le journal.
