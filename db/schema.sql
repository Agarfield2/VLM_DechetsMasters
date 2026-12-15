-- DechetsMasters : schema PostgreSQL
-- Sprint 1 : familles et cartes. Les tables utilisateurs, scans et collection
-- sont ajoutees dans les sprints suivants (voir l'historique Git de ce fichier).

CREATE TABLE IF NOT EXISTS card_families (
    id          SERIAL PRIMARY KEY,
    slug        TEXT NOT NULL UNIQUE,
    name        TEXT NOT NULL,
    color       TEXT NOT NULL,           -- couleur d'accent (hex) pour l'interface
    icon        TEXT NOT NULL            -- emoji representatif
);

CREATE TABLE IF NOT EXISTS cards (
    id                  SERIAL PRIMARY KEY,
    slug                TEXT NOT NULL UNIQUE,   -- identifiant stable, cible du mapping IA
    name                TEXT NOT NULL,
    family_id           INTEGER NOT NULL REFERENCES card_families(id),
    rarity              TEXT NOT NULL
                        CHECK (rarity IN ('commune', 'peu_commune', 'rare', 'legendaire')),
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
