## Résumé du sprint en deux minutes

| | |
|---|---|
| **Objectif** | Le joueur retrouve ses cartes dans sa collection ; le modèle d'IA est prêt à être branché et mesurable ; le projet respecte le minimum RGPD et se lance, se teste et se démontre à partir du README. |
| **Engagé / livré** | 8 points sur 8 : Collection personnelle (5), Reconnaissance IA seconde part (3 sur 13). |
| **Atteint ?** | Oui pour le périmètre fonctionnel, avec trois réserves : Docker et l'intégration continue n'ont jamais été exécutés, et le modèle réel n'a pas été mesuré sur de vraies photos. |
| **Résultat visible** | Collection avec progression par famille et rareté, doublons, cartes à découvrir, suppression de compte, page de confidentialité. |
| **Principales difficultés** | Un bug réel (retirer le dernier exemplaire d'une carte violait une contrainte), un risque (les tests PHP pouvaient vider une base de développement). |
| **Décision marquante** | Table de possession maintenue dans des transactions avec un invariant testé : quantité = nombre de scans retenus pour la carte. |

## Fonctionnalités livrées

| Fonctionnalité | Ce que l'utilisateur ou l'équipe obtient | Où dans le code |
|---|---|---|
| Collection personnelle | Table `user_cards` ; une carte identifiée est ajoutée, un doublon incrémente la quantité ; une correction manuelle déplace la carte (l'ancienne perd un exemplaire) ; tout dans une transaction | `backend/models/Collection.php`, `ScanController.php` |
| Page « Ma collection » | Progression globale (barre), par famille et par rareté ; cartes possédées d'abord avec leur nombre d'exemplaires, cartes à découvrir verrouillées ; filtres Possédées, À découvrir, famille | `frontend/src/pages/collection/Collection.tsx` |
| Bandeau après un scan | « Nouvelle carte ajoutée à ta collection » ou « Doublon : N exemplaires » | `frontend/src/components/CollectionNotice.tsx` |
| Suppression de compte (RGPD) | Mot de passe exigé, confirmation explicite ; efface compte, scans et collection | `AuthController::deleteAccount`, `pages/profile/Profile.tsx` |
| Page de confidentialité | Données enregistrées, photos non conservées, pas de géolocalisation, droits, durée de conservation ; liée depuis l'inscription, le scan et le pied de page | `frontend/src/pages/Privacy.tsx` |
| Comptes de démonstration | `demo@dechetsmasters.test` (collection remplie), `vide@dechetsmasters.test` ; développement uniquement | `db/demo_users.sql` |
| Outil de mesure du modèle | Précision globale et par carte, confusions, couverture et précision selon le seuil, seuil recommandé | `scripts/evaluate_model.py` |
| Option Docker avec le vrai modèle | Image légère par défaut, `WITH_MODEL=1` et surcharge `docker-compose.model.yml` (non construites) | `ai-service/Dockerfile`, `docker-compose.model.yml` |
| Suivi de la qualité de l'IA | Requêtes SQL sur le taux de correction des scans | `db/queries/scan_quality.sql` |
| Intégration continue | Quatre tâches : PHPUnit avec PostgreSQL, Vitest, tests Python, parcours complet sur Docker (non exécutée) | `.github/workflows/ci.yml` |
| Garde-fou des tests PHP | Refus de tourner sur une base dont le nom ne finit pas par `_test` | `backend/tests/ApiTestCase.php` |
| README, démonstration, bilan, réflexion | Installation, lancement, comptes de test, branchement du modèle, tests ; script de démo commenté ; bilan chiffré ; réflexion d'environ 1000 mots | `README.md`, `docs/` |

**Preuves :** 79 tests PHPUnit (261 assertions), 53 tests Vitest, 66 tests Python, script de bout en bout (17 vérifications), parcours complet vérifié dans le navigateur à 375 px (inscription, catalogue, scan identifié, collection).
