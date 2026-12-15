-- Suivi de la qualite de l'IA a partir des corrections des joueurs (Sprint 4).
-- Usage : scripts/local-db.sh psql < db/queries/scan_quality.sql
-- Un scan "corrected" = l'IA s'est trompee (ou a doute) et le joueur a choisi une autre carte.

-- 1. Repartition des issues
SELECT status, count(*) AS scans,
       round(100.0 * count(*) / sum(count(*)) OVER (), 1) AS pct
FROM scans GROUP BY status ORDER BY scans DESC;

-- 2. Taux de correction des scans que l'IA avait tranches seule ou suggeres
--    (hors "unknown", ou l'IA n'avait aucune carte a proposer)
SELECT count(*) FILTER (WHERE status = 'corrected') AS corriges,
       count(*) FILTER (WHERE status IN ('identified', 'confirmed')) AS confirmes_ou_non_contestes,
       round(100.0 * count(*) FILTER (WHERE status = 'corrected')
             / NULLIF(count(*) FILTER (WHERE status IN ('identified', 'confirmed', 'corrected')), 0), 1) AS taux_correction_pct
FROM scans WHERE status <> 'unknown';

-- 3. Confiance moyenne selon que l'IA avait raison ou tort (aide a regler AI_CONFIDENCE_THRESHOLD)
SELECT CASE WHEN status = 'corrected' THEN 'IA contredite' ELSE 'IA suivie' END AS cas,
       count(*) AS scans, round(avg(confidence)::numeric, 3) AS confiance_moyenne
FROM scans WHERE status IN ('identified', 'confirmed', 'corrected') GROUP BY 1;

-- 4. Classes du modele les plus souvent contredites (candidates a une correction du mapping)
SELECT predicted_label, count(*) AS scans,
       count(*) FILTER (WHERE status = 'corrected') AS corriges,
       round(100.0 * count(*) FILTER (WHERE status = 'corrected') / count(*), 1) AS taux_correction_pct
FROM scans WHERE status IN ('identified', 'confirmed', 'corrected')
GROUP BY predicted_label HAVING count(*) >= 5 ORDER BY taux_correction_pct DESC, scans DESC LIMIT 10;
