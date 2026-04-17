"""Acces SQLite aux clients et produits d'une PME.

La base est creee par `init_db.py` (fichier `database.db` a la racine de `prag/`).
"""

import os
import sqlite3

DB_PATH = os.path.join(os.path.dirname(__file__), os.pardir, "database.db")


def _connect() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def rechercher_client(query: str) -> str:
    """Recherche un client par identifiant (ex: C001) ou par nom (recherche partielle)."""
    query = query.strip().strip("'\"")
    if not query:
        return "Requete vide."
    with _connect() as conn:
        row = conn.execute(
            "SELECT * FROM clients WHERE id = ? OR LOWER(nom) LIKE ? LIMIT 1",
            (query.upper(), f"%{query.lower()}%"),
        ).fetchone()
    if row is None:
        return f"Aucun client trouve pour : '{query}'"
    return (
        f"Client : {row['nom']} | Solde : {row['solde_compte']:.2f} € "
        f"| Type de compte : {row['type_compte']}"
    )


def rechercher_produit(query: str) -> str:
    """Recherche un produit par identifiant ou par nom. Retourne prix HT, TVA, prix TTC, stock."""
    query = query.strip().strip("'\"")
    if not query:
        return "Requete vide."
    with _connect() as conn:
        row = conn.execute(
            "SELECT * FROM produits WHERE id = ? OR LOWER(nom) LIKE ? LIMIT 1",
            (query.upper(), f"%{query.lower()}%"),
        ).fetchone()
    if row is None:
        return f"Aucun produit trouve pour : '{query}'"
    tva = row["prix_ht"] * row["taux_tva"] / 100
    prix_ttc = row["prix_ht"] + tva
    return (
        f"Produit : {row['nom']} | Prix HT : {row['prix_ht']:.2f} € "
        f"| TVA : {tva:.2f} € | Prix TTC : {prix_ttc:.2f} € "
        f"| Stock : {row['stock']}"
    )


def lister_tous_les_clients(query: str = "") -> str:
    """Retourne la liste complete de tous les clients."""
    with _connect() as conn:
        rows = conn.execute(
            "SELECT id, nom, type_compte, solde_compte FROM clients ORDER BY id"
        ).fetchall()
    if not rows:
        return "Aucun client en base."
    result = "Liste des clients :\n"
    for r in rows:
        result += (
            f"  {r['id']} : {r['nom']} | {r['type_compte']} | Solde : {r['solde_compte']:.2f} €\n"
        )
    return result


if __name__ == "__main__":
    if not os.path.exists(DB_PATH):
        print(f"Base absente ({DB_PATH}). Lancez : python init_db.py")
        raise SystemExit(1)

    print("=== Test rechercher_client ===")
    print(rechercher_client("Marie Dupont"))
    print(rechercher_client("C002"))
    print(rechercher_client("inconnu"))

    print("\n=== Test rechercher_produit ===")
    print(rechercher_produit("P001"))
    print(rechercher_produit("Souris"))
    print(rechercher_produit("inconnu"))

    print("\n=== Test lister_tous_les_clients ===")
    print(lister_tous_les_clients())
