-- COMPTES DE DEMONSTRATION : pour le developpement et la demo uniquement, JAMAIS en production.
-- Mot de passe des deux comptes : demo-motdepasse-1 (stocke hache, comme tout mot de passe).
--   demo@dechetsmasters.test  : collection deja remplie (6 cartes distinctes, 7 exemplaires : un doublon)
--   vide@dechetsmasters.test  : collection vide, pour montrer le premier scan
-- Charge par scripts/local-db.sh et par docker-compose.yml apres le seed. Idempotent.

INSERT INTO users (email, username, password_hash, consent_at) VALUES
 ('demo@dechetsmasters.test', 'demo', '$2y$12$sMZL2DJEXQaHdlfRsRSt5OsOtQR7dPT2O/x1CKL8HSBvWGuURknlK', now()),
 ('vide@dechetsmasters.test', 'vide', '$2y$12$sMZL2DJEXQaHdlfRsRSt5OsOtQR7dPT2O/x1CKL8HSBvWGuURknlK', now())
ON CONFLICT DO NOTHING;

DO $$
DECLARE demo_id INTEGER;
BEGIN
  SELECT id INTO demo_id FROM users WHERE email = 'demo@dechetsmasters.test';
  IF demo_id IS NOT NULL AND NOT EXISTS (SELECT 1 FROM scans WHERE user_id = demo_id) THEN
    -- Scans identifies (pas d'image, seulement la prediction), puis collection deduite pour respecter l'invariant
    INSERT INTO scans (user_id, predicted_label, confidence, status, suggested_card_id, card_id, created_at)
    SELECT demo_id, v.label, v.conf, 'identified', c.id, c.id, now() - (v.days || ' days')::interval
    FROM (VALUES
      ('plastic bottle', 0.93, 'bouteille-plastique', 6),
      ('plastic bottle', 0.88, 'bouteille-plastique', 5),
      ('cigarette butt', 0.91, 'megot', 4),
      ('aluminum can',   0.95, 'canette-aluminium', 3),
      ('glass bottle',   0.84, 'bouteille-verre', 2),
      ('battery',        0.79, 'pile', 1),
      ('cardboard',      0.90, 'carton', 0)
    ) AS v(label, conf, slug, days)
    JOIN cards c ON c.slug = v.slug;

    INSERT INTO user_cards (user_id, card_id, quantity, first_obtained_at, last_obtained_at)
    SELECT user_id, card_id, count(*), min(created_at), max(created_at)
    FROM scans WHERE user_id = demo_id AND card_id IS NOT NULL
    GROUP BY user_id, card_id;
  END IF;
END
$$;
