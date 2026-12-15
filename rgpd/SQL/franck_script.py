

import os
import csv
import sqlite3
from IPython.display import display
import pandas as pd



def create_tables(connexion, cursor):
    '''
        Crée les tables à partir du fichier SQL.
        Args:
         - connexion: connexion à la base de données SQLite
         - cursor: curseur de la base de données SQLite
    '''

    print("Création des tables...")

    with open(SQL_FILE, "r", encoding="utf-8") as file:
        sql_script = file.read()

    connexion.executescript(sql_script)

    tables = cursor.execute("""
        SELECT name
        FROM sqlite_master
        WHERE type = 'table'
        AND name NOT LIKE 'sqlite_%'
        ORDER BY name
    """).fetchall()

    # Enregistrer les modifications
    connexion.commit()

    print("Tables créées :")
    for (table_name,) in tables:
        print(f"- {table_name}")

        columns = cursor.execute(f"PRAGMA table_info('{table_name}')").fetchall()

        for column in columns:
            print(f"  - {column[1]}")



def fill_in_table_from_csv(connexion, cursor, CSV_FILE, table_name):
    '''
        Remplit la table '{table_name}' à partir du fichier CSV.
        Args:
         - connexion: connexion à la base de données SQLite
         - cursor: curseur de la base de données SQLite
         - CSV_FILE: chemin vers le fichier CSV
         - table_name: nom de la table à remplir
    '''

    with open(CSV_FILE, "r", encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f, delimiter=";")
        columns = next(reader)

        print(f"Nombre de colonnes : {len(columns)}")

        cursor.execute(
            f"CREATE TABLE IF NOT EXISTS {table_name}"
            f"({', '.join(f'\"{col}\" TEXT' for col in columns)})"
        )

        # Insertion des données
        placeholders = ", ".join(["?"] * len(columns))
        cursor.executemany(
            f"INSERT INTO {table_name} VALUES ({placeholders})",
            reader
        )

        df = pd.read_sql_query(f"SELECT * FROM {table_name}", connexion)
        display(df.sample(5))

        # Enregistrer les modifications
        connexion.commit()


DB_FILE = "franck_DB.db"
DB_PATH = os.path.join(os.getcwd(), "rgpd/SQL/", DB_FILE)
SQL_FILE = os.path.join(os.path.dirname(__file__), "franck_DB.sql")
CSV_FILE_UTILISATEURS = os.path.join(os.getcwd(), "rgpd/donnees/utilisateurs.csv")
CSV_FILE_CLIENTS = os.path.join(os.getcwd(), "rgpd/donnees/crm_clients.csv")
CSV_FILE_CONNEXIONS = os.path.join(os.getcwd(), "rgpd/donnees/journal_connexions.csv")



if __name__ == "__main__":

    try:
        if os.path.exists(DB_PATH):
            os.remove(DB_PATH)

        connexion = sqlite3.connect(DB_PATH)
        cursor = connexion.cursor()

        # Créer les tables çà partir du fichier SQL
        create_tables(connexion, cursor)

        # Remplir les tables à partir des fichiers CSV
        fill_in_table_from_csv(connexion, cursor, CSV_FILE_UTILISATEURS, "utilisateurs")
        fill_in_table_from_csv(connexion, cursor, CSV_FILE_CLIENTS, "clients")
        fill_in_table_from_csv(connexion, cursor, CSV_FILE_CONNEXIONS, "connexions")

    finally:
        cursor.close()
        connexion.close()
        print("Connexion SQLite fermée.")
