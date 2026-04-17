"""Initialise la base SQLite (clients, produits) a partir du jeu de donnees de reference.

Utilisation :
    python init_db.py
"""

import os
import sqlite3

DB_PATH = os.path.join(os.path.dirname(__file__), "database.db")

CLIENTS = [
    (
        "C001",
        "Marie Dupont",
        "marie.dupont@email.fr",
        "Paris",
        15420.50,
        "Premium",
        "2021-03-15",
        8750.00,
    ),
    (
        "C002",
        "Jean Martin",
        "jean.martin@email.fr",
        "Lyon",
        3200.00,
        "Standard",
        "2022-07-02",
        1200.00,
    ),
    (
        "C003",
        "Sophie Bernard",
        "sophie.bernard@email.fr",
        "Marseille",
        28900.00,
        "VIP",
        "2020-01-18",
        21500.00,
    ),
    (
        "C004",
        "Lucas Petit",
        "lucas.petit@email.fr",
        "Toulouse",
        750.00,
        "Standard",
        "2023-05-20",
        250.00,
    ),
]

PRODUITS = [
    ("P001", "Ordinateur portable Pro", 899.00, 20.0, 45),
    ("P002", "Souris ergonomique", 49.90, 20.0, 120),
    ("P003", "Bureau reglable", 350.00, 20.0, 18),
    ("P004", "Casque audio sans fil", 129.00, 20.0, 67),
    ("P005", "Ecran 27 pouces 4K", 549.00, 20.0, 30),
]


def init_db(db_path: str = DB_PATH) -> None:
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()

    cur.executescript(
        """
        DROP TABLE IF EXISTS clients;
        DROP TABLE IF EXISTS produits;

        CREATE TABLE clients (
            id               TEXT PRIMARY KEY,
            nom              TEXT NOT NULL,
            email            TEXT,
            ville            TEXT,
            solde_compte     REAL NOT NULL DEFAULT 0,
            type_compte      TEXT NOT NULL,
            date_inscription TEXT,
            achats_total     REAL NOT NULL DEFAULT 0
        );

        CREATE TABLE produits (
            id       TEXT PRIMARY KEY,
            nom      TEXT NOT NULL,
            prix_ht  REAL NOT NULL,
            taux_tva REAL NOT NULL DEFAULT 20.0,
            stock    INTEGER NOT NULL DEFAULT 0
        );
        """
    )

    cur.executemany(
        "INSERT INTO clients VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        CLIENTS,
    )
    cur.executemany(
        "INSERT INTO produits VALUES (?, ?, ?, ?, ?)",
        PRODUITS,
    )

    conn.commit()
    conn.close()
    print(f"Base SQLite initialisee : {db_path}")
    print(f"  {len(CLIENTS)} clients, {len(PRODUITS)} produits")


if __name__ == "__main__":
    init_db()
