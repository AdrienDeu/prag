-- Schema PostgreSQL pour le portefeuille (D1).
-- Utilisation :
--   createdb pme_portefeuille
--   psql pme_portefeuille -f init_postgres.sql

DROP TABLE IF EXISTS historiques;
DROP TABLE IF EXISTS prix;
DROP TABLE IF EXISTS positions;

CREATE TABLE positions (
    id         SERIAL PRIMARY KEY,
    client_id  TEXT NOT NULL,
    symbole    TEXT NOT NULL,
    quantite   NUMERIC(18, 6) NOT NULL CHECK (quantite >= 0),
    prix_achat NUMERIC(18, 4) NOT NULL,
    date_achat DATE NOT NULL DEFAULT CURRENT_DATE,
    UNIQUE (client_id, symbole)
);

CREATE TABLE prix (
    symbole       TEXT PRIMARY KEY,
    cours         NUMERIC(18, 4) NOT NULL,
    devise        TEXT NOT NULL DEFAULT 'USD',
    derniere_maj  TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE historiques (
    id          SERIAL PRIMARY KEY,
    client_id   TEXT NOT NULL,
    question    TEXT NOT NULL,
    reponse     TEXT NOT NULL,
    horodatage  TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

INSERT INTO positions (client_id, symbole, quantite, prix_achat) VALUES
    ('C001', 'AAPL',  10,   150.00),
    ('C001', 'MSFT',  5,    300.00),
    ('C003', 'TSLA',  20,   200.00),
    ('C003', 'LVMH',  3,    700.00);

INSERT INTO prix (symbole, cours, devise) VALUES
    ('AAPL', 182.50, 'USD'),
    ('MSFT', 415.20, 'USD'),
    ('TSLA', 248.00, 'USD'),
    ('LVMH', 750.00, 'EUR');
