# Sprint 4 : planning

| | |
|---|---|
| Sprint | 4 sur 4 |
| Capacité annoncée | 8 points |
| Points engagés | 8 points |
| Product Owner | Maël Tournus |
| Scrum Master | Vanille Le Ven |
| Équipe de réalisation | Armand Beharel, Elina Maugis |

## Objectif de sprint

> Le joueur retrouve les cartes qu'il a obtenues dans sa collection (doublons, progression par famille) ; le modèle d'IA est prêt à être branché et mesurable ; le projet respecte le minimum RGPD et se lance, se teste et se démontre à partir du README.

## Éléments du backlog engagés

| Élément | Points | Critères d'acceptation |
|---|---:|---|
| Collection personnelle | 5 | Table de collection tenue à jour à chaque scan (cartes possédées, quantités, doublons) ; une correction manuelle déplace la carte ; `GET /api/collection` avec progression globale, par famille et par rareté ; page « Ma collection » (cartes possédées et à découvrir, filtres, compteurs, progression) ; message « nouvelle carte » ou « doublon » après un scan. |
| Reconnaissance IA, seconde part | 3 sur 13 | Option de construction Docker avec le vrai modèle ; outil de mesure du modèle sur un dossier de photos (précision, confiance) ; requête de suivi du taux de correction des scans ; correction manuelle finalisée avec la collection. |
| **Total** | **8** | Les 6 derniers points d'IA restent au backlog. |

Transverses (sans points propres) : RGPD (mentions de confidentialité, suppression du compte et des données), comptes de démonstration, README, script de démonstration, intégration continue, tests, bilan et réflexion.

## Entrées du sprint

- Dépôt distant relu en début de sprint (action A2/B2 : aucun nouveau commit de l'équipe depuis « Documentation IA »).
- Le modèle GroundingDINO n'a pas pu être exécuté avec ses vrais poids (disque insuffisant sur la machine de développement) : le sprint doit rendre cette mesure **facile à réaliser par l'équipe** (outil d'évaluation, option Docker) plutôt que la simuler.

## Découpage en tâches

| # | Tâche | Branche |
|---|---|---|
| T1 | Table `user_cards`, modèle `Collection`, mise à jour du scan et de la correction (transaction) | `feat/collection-backend` |
| T2 | `GET /api/collection` (cartes, quantités, progression par famille et rareté) | `feat/collection-backend` |
| T3 | Tests PHPUnit de la collection (doublons, correction, isolement entre joueurs) | `feat/collection-backend` |
| T4 | Page « Ma collection », message « nouvelle carte / doublon » après scan | `feat/collection-frontend` |
| T5 | Tests Vitest de la collection | `feat/collection-frontend` |
| T6 | Option Docker `WITH_MODEL`, `docker-compose.model.yml` | `feat/ai-model-tooling` |
| T7 | `scripts/evaluate_model.py` : mesure sur un dossier de photos + tests | `feat/ai-model-tooling` |
| T8 | Requête SQL du taux de correction des scans | `feat/ai-model-tooling` |
| T9 | RGPD : page de confidentialité, suppression du compte, mention à l'inscription | `feat/rgpd` |
| T10 | Comptes de démonstration (`db/demo_users.sql`) | `feat/rgpd` |
| T11 | Intégration continue (GitHub Actions) | `chore/ci` |
| T12 | README, script de démo, vérification finale du parcours complet | `docs/readme-demo` |
| T13 | Rapports de sprint, bilan, réflexion | `docs/sprint-4` |

## Actions issues de la rétrospective du Sprint 3

| # | Action | Traitement dans ce sprint |
|---|---|---|
| C1 | Vérifier `docker compose up` + smoke test, avec échéance ferme | **Reste à faire par l'équipe** : Docker n'est pas disponible sur la machine de travail. La CI (T11) le vérifiera dès que le dépôt GitHub la lancera ; sinon risque consigné dans le bilan. |
| C2 | Intégration continue | T11. |
| C3 | Relecture des cartes par le PO | Ouverte, échéance : avant la revue. |
| C4 | Accès GitHub et envoi des tags | Ouverte, dépend du PO. |
| C5 | Exécuter GroundingDINO avec les vrais poids sur de vraies photos | T6 et T7 fournissent l'outillage ; l'exécution reste à faire par Armand. |
| C6 | Vraies photos pour la démonstration | Ouverte (outil T7 en profite). |
| C7 | `smoke-test.sh` dans la définition de « terminé » | Appliquée à toutes les tâches. |

## Définition de « terminé » (rappel, renforcée)

1. Fonctionne en local (Docker ou scripts).
2. Tests écrits et consignés **et `scripts/smoke-test.sh` passé sur la pile réelle** (action C7).
3. Commit sur branche, fusion dans `main`, aucun secret.
4. Mobile first vérifié à 375 px.

## Risques du sprint

| Risque | Réponse prévue |
|---|---|
| Le modèle réel reste non validé | Outillage de mesure, option Docker, documentation ; risque explicitement consigné dans le bilan. |
| Corrections de scan qui désynchronisent la collection | Mise à jour dans une transaction, test d'invariant « quantité = nombre de scans retenus pour la carte ». |
| Suppression de compte irréversible | Mot de passe demandé et confirmation explicite ; suppression en cascade testée. |
| Dernier sprint, peu de marge | Périmètre fermé ; les finitions éventuelles vont au backlog. |
