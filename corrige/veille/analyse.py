"""
analyse.py – ÉTAPE 5 : superviser les prix (variations, KPI, alertes).

Entrée : la table prix_gazole relue avec stockage.lire_prix().
Chaque fonction prend un DataFrame et renvoie un NOUVEAU DataFrame :
on peut les tester une par une et les enchaîner dans main.py.

    calculer_variations()  ajoute la colonne « variation » (prix - prix précédent)
    extraire_changements() garde uniquement les lignes où le prix a changé
    calculer_kpi()         indicateurs par station
    detecter_alertes()     variations d'au moins SEUIL_ALERTE (hausse ou baisse)
    exporter_alertes()     écrit les alertes dans sorties/alertes.csv (fourni)
"""
from pathlib import Path

import pandas as pd

from veille.config import DOSSIER_SORTIES, SEUIL_ALERTE


def calculer_variations(prix: pd.DataFrame) -> pd.DataFrame:
    """Ajoute l'écart avec le prix précédent de la MÊME station.

    groupby("station_id")["gazole_prix"].diff() calcule, station par station,
    prix(ligne) - prix(ligne précédente). La 1re ligne de chaque station n'a pas
    de prix précédent → NaN.

    Retour
    ------
    Copie de prix, triée par station puis par date, avec la colonne « variation ».
    """
    prix = prix.sort_values(["station_id", "gazole_maj"]).copy()   # ordre chronologique par station
    prix["variation"] = prix.groupby("station_id")["gazole_prix"].diff()   # 📌 Rappel J3 : groupby
    return prix


def extraire_changements(prix: pd.DataFrame) -> pd.DataFrame:
    """Garde les vrais changements de prix et ajoute deux colonnes utiles.

    Colonnes ajoutées :
        variation_abs : amplitude du changement, sans le signe ;
        heure         : heure de la mise à jour (UTC), pour le graphique ④.
    """
    changements = prix.dropna(subset=["variation"]).copy()    # copy() : tableau indépendant
    changements["variation_abs"] = changements["variation"].abs()
    changements["heure"] = changements["gazole_maj"].dt.hour   # 📌 Rappel J3 : accesseur .dt
    return changements


def calculer_kpi(changements: pd.DataFrame) -> pd.DataFrame:
    """Indicateurs par station, de la plus active à la moins active.

    Colonnes : station_id, ville, nb_changements, variation_moy (hausse + /
    baisse -), variation_max (plus gros écart en valeur absolue).
    """
    kpi = (changements
           .groupby(["station_id", "ville"])
           .agg(nb_changements=("variation", "size"),      # 📌 Rappel J3 : agrégation nommée
                variation_moy=("variation", "mean"),
                variation_max=("variation_abs", "max"))
           .sort_values("nb_changements", ascending=False)
           .reset_index())                                 # station_id et ville redeviennent des colonnes
    return kpi


def detecter_alertes(changements: pd.DataFrame, seuil: float = SEUIL_ALERTE) -> pd.DataFrame:
    """Renvoie les changements d'au moins `seuil` euros, à la hausse comme à la baisse.

    Paramètres
    ----------
    changements : pd.DataFrame
        Sortie de extraire_changements().
    seuil : float
        0.03 = 3 centimes.
    """
    alertes = changements[changements["variation_abs"] >= seuil]   # 📌 Rappel J2 : filtre booléen
    return alertes[["station_id", "ville", "gazole_maj", "gazole_prix", "variation"]]


def exporter_alertes(alertes: pd.DataFrame,
                     fichier: Path = DOSSIER_SORTIES / "alertes.csv") -> Path:
    """Écrit les alertes dans un fichier CSV, de la plus forte à la plus faible.

    Le fichier sert à la restitution : quelle station, à quelle heure, de combien ?
    Format « français » pour Excel : séparateur ; et virgule décimale.

    Paramètres
    ----------
    alertes : pd.DataFrame
        Sortie de detecter_alertes().
    fichier : Path
        Chemin du CSV (par défaut sorties/alertes.csv).

    Retour
    ------
    Path : chemin du fichier écrit.
    """
    export = alertes.copy()
    export["variation_cts"] = (export["variation"] * 100).round(1)      # € → centimes
    export["heure"] = export["gazole_maj"].dt.strftime("%H:%M")           # 📌 Rappel J3 : accesseur .dt
    # Tri sur l'écart SANS le signe : les plus fortes hausses et baisses en premier
    export = export.sort_values("variation_cts", key=lambda s: s.abs(), ascending=False)
    colonnes = ["station_id", "ville", "gazole_maj", "heure", "gazole_prix", "variation_cts"]
    fichier.parent.mkdir(parents=True, exist_ok=True)                    # crée sorties/ si besoin
    export[colonnes].to_csv(fichier, index=False, sep=";", decimal=",",
                            encoding="utf-8-sig")      # utf-8-sig : accents lus correctement par Excel
    return fichier


def resumer(prix: pd.DataFrame, changements: pd.DataFrame, alertes: pd.DataFrame) -> dict:
    """Chiffres clés de la supervision, rangés dans un dictionnaire.

    Retour
    ------
    dict : {"stations": …, "changements": …, "variation_moy_cts": …, "alertes": …}
    """
    return {
        "stations": prix["station_id"].nunique(),
        "changements": len(changements),
        "variation_moy_cts": round(changements["variation_abs"].mean() * 100, 2),
        "alertes": len(alertes),
    }


if __name__ == "__main__":
    # Test du module seul (sans base) :  python -m veille.analyse
    exemple = pd.DataFrame({
        "station_id": [1, 1, 1, 2, 2],
        "ville": ["Lyon"] * 3 + ["Bron"] * 2,
        "gazole_maj": pd.to_datetime(["2026-12-01 06:00", "2026-12-02 07:00", "2026-12-03 17:00",
                                      "2026-12-01 06:00", "2026-12-02 16:00"]),
        "gazole_prix": [1.700, 1.705, 1.745, 1.650, 1.640],
    })
    variations = calculer_variations(exemple)
    changements = extraire_changements(variations)
    print(calculer_kpi(changements))
    print(detecter_alertes(changements))      # attendu : 1 alerte (+4 cts à Lyon le 3 décembre)
