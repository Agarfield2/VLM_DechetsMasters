-- DechetsMasters : schema PostgreSQL
-- Sprint 1 : familles et cartes.
-- Sprint 2 : raretes (table dediee) et utilisateurs.
-- Sprint 3 : scans (la photo n'est jamais stockee, seulement la prediction).
-- Sprint 4 : collection du joueur (user_cards). Reinitialiser une base existante :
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

-- Scans (Sprint 3). AUCUNE image n'est stockee : seulement ce que l'IA a predit et la carte retenue.
--   identified : confiance suffisante, carte attribuee
--   uncertain  : confiance sous le seuil, carte suggeree a confirmer ou corriger
--   unknown    : classe inconnue ou IA indisponible, le joueur choisit la carte
--   confirmed  : le joueur a confirme la suggestion
--   corrected  : le joueur a choisi une autre carte
CREATE TABLE IF NOT EXISTS scans (
    id                  SERIAL PRIMARY KEY,
    user_id             INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    predicted_label     TEXT NOT NULL,
    confidence          NUMERIC(5,4) NOT NULL CHECK (confidence BETWEEN 0 AND 1),
    suggested_card_id   INTEGER REFERENCES cards(id),
    card_id             INTEGER REFERENCES cards(id),
    status              TEXT NOT NULL
                        CHECK (status IN ('identified', 'uncertain', 'unknown', 'confirmed', 'corrected')),
    created_at          TIMESTAMPTZ NOT NULL DEFAULT now(),
    resolved_at         TIMESTAMPTZ
);
CREATE INDEX IF NOT EXISTS idx_scans_user ON scans(user_id, created_at DESC);

-- Collection (Sprint 4) : une ligne par carte possedee. quantity > 1 = doublons.
-- Invariant maintenu par l'application, dans une transaction : quantity = nombre de scans
-- du joueur dont la carte retenue (scans.card_id) est cette carte.
CREATE TABLE IF NOT EXISTS user_cards (
    user_id             INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    card_id             INTEGER NOT NULL REFERENCES cards(id),
    quantity            INTEGER NOT NULL CHECK (quantity >= 1),
    first_obtained_at   TIMESTAMPTZ NOT NULL DEFAULT now(),
    last_obtained_at    TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (user_id, card_id)
);
