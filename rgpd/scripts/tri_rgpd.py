"""Procédures de tri RGPD de la base du projet (S51).

Groupe : Flandres-Immo-RGPD
Membres : Taima, Amaury, Hassan, Franck

Lancement (le secret est lu dans l'environnement, jamais écrit ici) :
    Windows PowerShell :  $env:SEL_PSEUDO="votre-secret" ; python scripts/tri_rgpd.py --base donnees/projet.db --date 2026-12-14
    macOS / Linux :       SEL_PSEUDO="votre-secret" python scripts/tri_rgpd.py --base donnees/projet.db --date 2026-12-14

Ce qui est déjà écrit : les paramètres, la vérification du secret, les fonctions utilitaires
(lire, ecrire_table, colonne_existe, tracer) et l'ordre d'exécution.
Ce que vous écrivez : le corps des fonctions p1_ à p6_, dans l'ordre.

Règle d'or : le script doit être rejouable. Au second passage, P1 à P5 affichent 0 ligne modifiée.
"""
import argparse
import hashlib
import hmac
import os
import re
import sqlite3
from datetime import date, datetime
from dotenv import load_dotenv

import pandas as pd

load_dotenv()

# =====================================================================
# Règles de la PME (page 2 du brief) : à modifier ici seulement
# =====================================================================
DUREE_CLIENTS_ANS = 3   # à compter du dernier contact émanant de la personne
DUREE_JOURNAL_ANS = 1   # journaux de connexion
AGE_CONSENTEMENT = 15   # en dessous, le consentement seul n'est pas valable

# Vos motifs et listes de mots (mercredi) : testez-les sur regex101 avant
RE_EMAIL = re.compile(
    r"(?<![\w.+-])[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}(?![A-Z0-9.-])",
    re.IGNORECASE,
)
RE_TEL = re.compile(
    r"(?<!\d)(?:\+33[ .-]?[1-9](?:[ .-]?\d{2}){4}|"
    r"0[1-9](?:[ .-]?\d{2}){4})(?!\d)"
)
RE_IBAN = re.compile(
    r"(?<![A-Z0-9])[A-Z]{2}\d{2}(?:[ ]?[A-Z0-9]){11,30}(?![A-Z0-9])",
    re.IGNORECASE,
)
MOTS_SENSIBLES = [
    "diabétique",
    "enceinte",
    "arrêt maladie",
    "malvoyante",
    "chimiothérapie",
    "délégué syndical",
    "militant écologiste",
    "pratiquant",
    "shabbat",
    "ramadan",
]
MOTS_EXCESSIFS = [
    "énervant",
    "pénible",
    "mauvais payeur",
    "se méfier",
    "radin",
    "ne vaut pas la peine",
    "très désagréable",
    "à éviter",
]


# =====================================================================
# Fonctions utilitaires : déjà écrites, ne pas modifier
# =====================================================================
def lire(con, requete, parametres=()):
    """Exécute une requête SELECT et renvoie un DataFrame (marche avec sqlite3 et duckdb)."""
    cur = con.execute(requete, parametres)
    colonnes = [d[0] for d in cur.description]
    return pd.DataFrame(cur.fetchall(), columns=colonnes)


def ecrire_table(con, df, nom_table):
    """Remplace complètement la table nom_table par le contenu de df."""
    if isinstance(con, sqlite3.Connection):
        df.to_sql(nom_table, con, if_exists="replace", index=False)
    else:  # duckdb
        con.register("df_temp", df)
        con.execute(f"CREATE OR REPLACE TABLE {nom_table} AS SELECT * FROM df_temp")
        con.unregister("df_temp")


def colonne_existe(con, table, colonne):
    """Vrai si la colonne existe encore (utile pour rendre P2 rejouable)."""
    return colonne in lire(con, f"SELECT * FROM {table} LIMIT 0").columns


def tracer(con, procedure, nb_lignes):
    """Affiche le résultat et l'enregistre dans la table journal_tri (preuve pour le DPO)."""
    con.execute("CREATE TABLE IF NOT EXISTS journal_tri (horodatage TEXT, procedure TEXT, lignes_modifiees INTEGER)")
    con.execute("INSERT INTO journal_tri VALUES (?, ?, ?)",
                (datetime.now().isoformat(timespec="seconds"), procedure, int(nb_lignes)))
    print(f"  {procedure:<50} {nb_lignes:>5} ligne(s)")


def date_limite(ref, annees):
    """Date de référence moins n années, au format AAAA-MM-JJ (le 29/02 devient le 28/02)."""
    try:
        return date(ref.year - annees, ref.month, ref.day).isoformat()
    except ValueError:
        return date(ref.year - annees, ref.month, 28).isoformat()


# =====================================================================
# Vos procédures : remplacez chaque TODO, puis exécutez et commitez
# =====================================================================
def p1_doublons(con):
    """P1 · Supprimer les fiches en double d'une même personne.

    1. Lire id_client, email et les colonnes qui vous servent à choisir la fiche à garder.
    2. Construire une clé de comparaison fiable (attention : deux personnes peuvent avoir le même nom).
    3. Trier pour que la fiche à garder arrive en premier, puis repérer les autres.
    4. Supprimer les autres fiches de la table clients.
    5. tracer(con, "P1 doublons supprimés", nombre)
    """
    clients = lire(
        con,
        "SELECT id_client, email, nb_achats, commentaire_conseiller, "
        "date_dernier_contact FROM clients",
    )
    print("Shape", clients.shape)
    clients["_email_key"] = (
        clients["email"].fillna("").astype(str).str.strip().str.casefold()
    )
    clients["_nb_achats"] = pd.to_numeric(clients["nb_achats"], errors="coerce").fillna(0)
    clients["_commentaire_renseigne"] = (
        clients["commentaire_conseiller"].fillna("").astype(str).str.strip().ne("")
    )
    clients["_date_dernier_contact"] = pd.to_datetime(
        clients["date_dernier_contact"], errors="coerce"
    )

    classes = clients.sort_values(
        [
            "_email_key",
            "_nb_achats",
            "_commentaire_renseigne",
            "_date_dernier_contact",
            "id_client",
        ],
        ascending=[True, False, False, False, True],
        na_position="last",
        kind="mergesort",
    )
    doublons = classes.loc[
        classes["_email_key"].ne("") & classes.duplicated("_email_key"),
        "id_client",
    ]

    for id_client in doublons:
        con.execute("DELETE FROM clients WHERE id_client = ?", (id_client,))
    nb = len(doublons)
    tracer(con, "P1 doublons supprimés", nb)


def p2_minimisation(con, ref):
    """P2 · Remplacer la date de naissance par une tranche d'âge et corriger les consentements.

    1. Si la colonne date_naissance n'existe plus : tracer 0 et sortir (rejouabilité).
    2. Calculer l'âge exact à la date ref, puis la tranche d'âge.
    3. Ajouter la colonne tranche_age et la remplir.
    4. Passer à 'non' les consentements des moins de AGE_CONSENTEMENT ans, et les consentements vides.
    5. Supprimer la colonne date_naissance.
    6. Tracer les deux résultats séparément.
    """
    if not colonne_existe(con, "clients", "date_naissance"):
        tracer(con, "P2 date de naissance déjà remplacée", 0)
        return

    clients = lire(
        con,
        "SELECT id_client, date_naissance, consentement_newsletter FROM clients",
    )
    naissances = pd.to_datetime(clients["date_naissance"], errors="coerce")
    age = (
        ref.year
        - naissances.dt.year
        - (
            (naissances.dt.month > ref.month)
            | ((naissances.dt.month == ref.month) & (naissances.dt.day > ref.day))
        )
    )
    tranches = pd.cut(
        age,
        bins=[0, 15, 18, 25, 35, 50, 65, 200],
        labels=["0-14", "15-17", "18-24", "25-34", "35-49", "50-64", "65-199"],
        right=False,
    )

    con.execute("ALTER TABLE clients ADD COLUMN tranche_age TEXT")
    nb_tranches = 0
    nb_consentements = 0
    for id_client, tranche, age_client, consentement in zip(
        clients["id_client"], tranches, age, clients["consentement_newsletter"]
    ):
        valeur_tranche = None if pd.isna(tranche) else str(tranche)
        if valeur_tranche is not None:
            con.execute(
                "UPDATE clients SET tranche_age = ? WHERE id_client = ?",
                (valeur_tranche, id_client),
            )
            nb_tranches += 1

        consentement_vide = pd.isna(consentement) or str(consentement).strip() == ""
        mineur_sans_consentement_non = (
            not pd.isna(age_client)
            and age_client < AGE_CONSENTEMENT
            and str(consentement).strip().lower() != "non"
        )
        if consentement_vide or mineur_sans_consentement_non:
            con.execute(
                "UPDATE clients SET consentement_newsletter = ? WHERE id_client = ?",
                ("non", id_client),
            )
            nb_consentements += 1

    con.execute("ALTER TABLE clients DROP COLUMN date_naissance")
    tracer(con, "P2 dates de naissance remplacées", nb_tranches)
    tracer(con, "P2 consentements invalides retirés", nb_consentements)


def p3_commentaires(con):
    """P3 · Nettoyer commentaire_conseiller.

    1. Lire les commentaires non vides.
    2. Commentaire contenant un mot de MOTS_SENSIBLES ou MOTS_EXCESSIFS : le vider.
    3. Sinon : remplacer e-mails, téléphones et IBAN par un repère ([téléphone supprimé]…).
    4. Mettre à jour uniquement les lignes qui ont changé.
    5. Tracer les commentaires vidés et les commentaires masqués séparément.
    """
    commentaires = lire(
        con,
        "SELECT id_client, commentaire_conseiller FROM clients "
        "WHERE commentaire_conseiller IS NOT NULL "
        "AND TRIM(commentaire_conseiller) <> ''",
    )
    nb_vides = 0
    nb_masques = 0
    mots_a_supprimer = MOTS_SENSIBLES + MOTS_EXCESSIFS

    for id_client, valeur in commentaires.itertuples(index=False, name=None):
        commentaire = str(valeur)
        commentaire_minuscule = commentaire.casefold()

        if any(
            mot.casefold() in commentaire_minuscule for mot in mots_a_supprimer
        ):
            commentaire_nettoye = ""
            nb_vides += 1
        else:
            commentaire_nettoye = RE_IBAN.sub("[IBAN_REMPLACE]", commentaire)
            commentaire_nettoye = RE_EMAIL.sub("[EMAIL_REMPLACE]", commentaire_nettoye)
            commentaire_nettoye = RE_TEL.sub("[TEL_REMPLACE]", commentaire_nettoye)
            if commentaire_nettoye != commentaire:
                nb_masques += 1

        if commentaire_nettoye != commentaire:
            con.execute(
                "UPDATE clients SET commentaire_conseiller = ? WHERE id_client = ?",
                (commentaire_nettoye, id_client),
            )

    tracer(con, "P3 commentaires vidés", nb_vides)
    tracer(con, "P3 commentaires masqués", nb_masques)


def p4_inactifs(con, ref):
    """P4 · Plus aucune donnée identifiante au-delà de DUREE_CLIENTS_ANS.

    1. Calculer la date limite avec date_limite(ref, DUREE_CLIENTS_ANS).
    2. Choisir la bonne colonne de date (relisez la page 2 du brief).
    3. Copier dans une table anonyme les seules informations utiles aux statistiques.
    4. Supprimer ces fiches de la table clients.
    5. tracer(...)
    """
    limite = date_limite(ref, DUREE_CLIENTS_ANS)
    nb = con.execute(
        "SELECT COUNT(*) FROM clients WHERE date_dernier_contact < ?",
        (limite,),
    ).fetchone()[0]

    con.execute(
        "CREATE TABLE IF NOT EXISTS clients_inactifs_anonymes ("
        "tranche_age TEXT, nb_achats INTEGER, montant_total_eur REAL, "
        "canal_acquisition TEXT)"
    )

    if nb:
        con.execute(
            "INSERT INTO clients_inactifs_anonymes "
            "(tranche_age, nb_achats, montant_total_eur, canal_acquisition) "
            "SELECT tranche_age, nb_achats, montant_total_eur, canal_acquisition "
            "FROM clients WHERE date_dernier_contact < ?",
            (limite,),
        )
        con.execute(
            "DELETE FROM clients WHERE date_dernier_contact < ?",
            (limite,),
        )

    tracer(con, "P4 clients inactifs anonymisés", nb)


def p5_journal(con, ref):
    """P5 · Journal des connexions.

    1. Supprimer les événements plus anciens que DUREE_JOURNAL_ANS.
    2. Repérer les saisies qui n'auraient jamais dû être enregistrées, et les masquer.
    3. Tracer les deux résultats séparément.
    """
    limite = date_limite(ref, DUREE_JOURNAL_ANS)

    if colonne_existe(con, "connexions", "identifiant_saisi"):
        table_journal = "connexions"
    elif colonne_existe(con, "journal_connexions", "identifiant_saisi"):
        table_journal = "journal_connexions"
    else:
        raise ValueError(
            "Table du journal introuvable : connexions ou journal_connexions"
        )

    nb_anciens = con.execute(
        f"SELECT COUNT(*) FROM {table_journal} "
        "WHERE horodatage < ?",
        (limite,),
    ).fetchone()[0]

    if nb_anciens:
        con.execute(
            f"DELETE FROM {table_journal} WHERE horodatage < ?",
            (limite,),
        )

    saisies = lire(
        con,
        f"SELECT id_evenement, identifiant_saisi "
        f"FROM {table_journal}",
    )

    saisies_a_masquer = []
    for id_evenement, identifiant in saisies.itertuples(index=False, name=None):
        valeur = "" if pd.isna(identifiant) else str(identifiant).strip()

        if not valeur or valeur == "[IDENTIFIANT_MASQUE]":
            continue

        if RE_EMAIL.fullmatch(valeur) is None:
            saisies_a_masquer.append(("[IDENTIFIANT_MASQUE]", id_evenement))

    if saisies_a_masquer:
        con.executemany(
            f"UPDATE {table_journal} SET identifiant_saisi = ? "
            "WHERE id_evenement = ?",
            saisies_a_masquer,
        )

    tracer(
        con,
        "P5 événements trop anciens supprimés",
        nb_anciens,
    )
    tracer(con, "P5 saisies masquées", len(saisies_a_masquer))


def p6_pseudonymisation(con, sel):
    """P6 · Recréer la table clients_analyse lue par l'application.

    1. Choisir les colonnes utiles à l'analyse ; aucune colonne directement identifiante.
    2. Remplacer l'e-mail par un pseudonyme HMAC-SHA256 calculé avec sel (voir page 6 du brief).
    3. ecrire_table(con, df, "clients_analyse")
    4. tracer(...)
    """
    df = lire(
        con,
        "SELECT email, tranche_age, nb_achats, montant_total_eur, "
        "canal_acquisition, consentement_newsletter FROM clients",
    )

    def pseudonyme(email):
        if pd.isna(email):
            return None

        email_normalise = str(email).strip().casefold()
        if not email_normalise:
            return None

        return hmac.new(
            str(sel).encode("utf-8"),
            email_normalise.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()[:16]

    df["email_pseudonyme"] = df["email"].map(pseudonyme)
    df = df.drop(columns=["email"])

    ecrire_table(con, df, "clients_analyse")
    tracer(con, "P6 table clients_analyse recréée", len(df))


# =====================================================================
# Exécution : déjà écrit
# =====================================================================
def main():
    print("DATE", date.today())
    parser = argparse.ArgumentParser(description="Procédures de tri RGPD")
    parser.add_argument("--base", required=True, help="chemin de la base SQLite")
    parser.add_argument("--date", required=True, help="date de référence AAAA-MM-JJ")
    args = parser.parse_args()

    # sel = os.environ.get("SEL_PSEUDO")
    sel = os.getenv("SEL_PSEUDO")

    if not sel:
        raise SystemExit("Secret SEL_PSEUDO absent de l'environnement : arrêt sans rien modifier.")
    ref = date.fromisoformat(args.date)

    con = sqlite3.connect(args.base)
    # DuckDB : remplacez la ligne ci-dessus par
    #   import duckdb ; con = duckdb.connect(args.base) ; con.begin()
    try:
        print(f"Tri RGPD au {ref} sur {args.base}")
        p1_doublons(con)
        p2_minimisation(con, ref)
        p3_commentaires(con)
        p4_inactifs(con, ref)
        p5_journal(con, ref)
        p6_pseudonymisation(con, sel)
        con.commit()
    except Exception:
        con.rollback()
        print("Erreur : aucune modification enregistrée.")
        raise
    finally:
        con.close()


if __name__ == "__main__":
    main()
