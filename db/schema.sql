-- DechetsMasters : schema PostgreSQL
-- Sprint 1 : familles et cartes.
-- Sprint 2 : raretes (table dediee) et utilisateurs.
-- Les tables scans (Sprint 3) et collection (Sprint 4) sont ajoutees plus tard :
-- voir l'historique Git de ce fichier. Reinitialiser une base existante :
-- scripts/local-db.sh reset  ou  docker compose down -v

CREATE TABLE IF NOT EXISTS card_families (
    id          SERIAL PRIMARY KEY,
    slug        TEXT NOT NULL UNIQUE,
    name        TEXT NOT NULL,
    color       TEXT NOT NULL,           -- couleur d'accent (hex) pour l'interface
    icon        TEXT NOT NULL            -- emoji representatif
);

-- Raretes fixees en base (Sprint 2)
CREATE TABLE IF NOT EXISTS rarities (
    code        TEXT PRIMARY KEY,
    label       TEXT NOT NULL,
    rank        SMALLINT NOT NULL UNIQUE,   -- 1 = la plus commune
    color       TEXT NOT NULL,              -- couleur hex alignee sur la charte
    share_pct   SMALLINT NOT NULL CHECK (share_pct BETWEEN 0 AND 100)  -- part indicative du catalogue
);

CREATE TABLE IF NOT EXISTS cards (
    id                  SERIAL PRIMARY KEY,
    slug                TEXT NOT NULL UNIQUE,   -- identifiant stable, cible du mapping IA
    name                TEXT NOT NULL,
    family_id           INTEGER NOT NULL REFERENCES card_families(id),
    rarity              TEXT NOT NULL REFERENCES rarities(code),
    icon                TEXT NOT NULL,          -- emoji (illustration provisoire)
    description         TEXT NOT NULL,
    degradation_label   TEXT NOT NULL,          -- ex. "environ 450 ans"
    degradation_years   NUMERIC(8,2) NOT NULL,  -- ordre de grandeur, pour trier
    pollution_level     SMALLINT NOT NULL CHECK (pollution_level BETWEEN 1 AND 5),
    pollution_text      TEXT NOT NULL,
    bin_code            TEXT NOT NULL
                        CHECK (bin_code IN ('jaune', 'verre', 'compost', 'ordures', 'decheterie', 'collecte')),
    bin_label           TEXT NOT NULL,
    recycling_tip       TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_cards_family ON cards(family_id);
CREATE INDEX IF NOT EXISTS idx_cards_rarity ON cards(rarity);

-- Utilisateurs (Sprint 2). Le mot de passe n'est jamais stocke en clair.
CREATE TABLE IF NOT EXISTS users (
    id              SERIAL PRIMARY KEY,
    email           TEXT NOT NULL,
    username        TEXT NOT NULL,
    password_hash   TEXT NOT NULL,
    consent_at      TIMESTAMPTZ NOT NULL,       -- consentement (RGPD) a l'inscription
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE UNIQUE INDEX IF NOT EXISTS idx_users_email ON users (lower(email));
CREATE UNIQUE INDEX IF NOT EXISTS idx_users_username ON users (lower(username));
