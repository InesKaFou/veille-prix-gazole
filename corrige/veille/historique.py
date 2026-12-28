"""
historique.py – ÉTAPE 4 : rejouer les 7 jours d'historique simulé.

Le dossier data/historique/ contient un fichier par jour :
    collecte_2026-12-01.json … collecte_2026-12-07.json

Plutôt que d'écrire les 7 noms à la main, on demande à Python de les trouver
avec Path.glob (diapo « Lister des fichiers avec Path.glob »), puis on
réutilise TELLES QUELLES les fonctions des étapes 1 à 3 :
    lire_fichier_collecte() → transformer() → charger().

C'est tout l'intérêt des modules : une fonction écrite une fois sert partout.
"""
import logging
from datetime import date
from pathlib import Path

import pandas as pd

from veille.config import DOSSIER_HISTO
from veille.extraction import lire_fichier_collecte
from veille.stockage import charger
from veille.transformation import transformer


def lister_fichiers(dossier: Path = DOSSIER_HISTO, motif: str = "collecte_*.json") -> list[Path]:
    """Renvoie les fichiers du dossier correspondant au motif, triés par nom.

    Pièges évités :
        - glob ne garantit pas l'ordre → sorted() ;
        - glob renvoie un générateur (parcourable une seule fois) → sorted()
          le transforme en liste réutilisable.
    Les noms au format AAAA-MM-JJ se trient dans l'ordre chronologique.
    """
    return sorted(dossier.glob(motif))


def date_depuis_nom(fichier: Path) -> date:
    """Extrait la date de collecte du nom du fichier.

    Exemple : collecte_2026-12-01.json → .stem = 'collecte_2026-12-01'
              → '2026-12-01' → date(2026, 12, 1)
    """
    texte = fichier.stem.replace("collecte_", "")
    return pd.Timestamp(texte).date()


def rejouer_historique(engine, insert_ignore: str,
                       dossier: Path = DOSSIER_HISTO) -> list[tuple[str, int, int]]:
    """Charge en base chaque fichier d'historique, du plus ancien au plus récent.

    Paramètres
    ----------
    engine, insert_ignore : renvoyés par stockage.connexion().
    dossier : Path
        Dossier contenant les fichiers collecte_AAAA-MM-JJ.json.

    Retour
    ------
    list de tuples (nom du fichier, lignes lues, lignes insérées) – un par fichier.
    Relancer la fonction doit donner « 0 insérées » partout : la clé primaire
    protège l'historique des doublons.
    """
    bilan = []
    for fichier in lister_fichiers(dossier):
        stations = lire_fichier_collecte(fichier)
        df = transformer(stations, date_collecte=date_depuis_nom(fichier))
        nb_inserees = charger(df, engine, insert_ignore)
        logging.info("%s : %d lues, %d insérées", fichier.name, len(df), nb_inserees)
        bilan.append((fichier.name, len(df), nb_inserees))
    return bilan


if __name__ == "__main__":
    # Test du module seul :  python -m veille.historique
    fichiers = lister_fichiers()
    print(len(fichiers), "fichiers trouvés")
    for f in fichiers:
        print(f.name, "→", date_depuis_nom(f))
