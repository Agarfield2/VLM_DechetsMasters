# Sprint 4 : journal technique

Objectif : collection personnelle, modèle d'IA branchable et mesurable, RGPD, README et démonstration (voir [planning.md](planning.md)).

## 1. Bilan chiffré

| Indicateur | Valeur |
|---|---|
| Capacité annoncée | 8 points |
| Points engagés | 8 |
| Points livrés | 8 (Collection 5, IA seconde part 3), avec les réserves ci-dessous sur le modèle réel |
| Tests PHPUnit | 79 tests, 261 assertions, tous réussis (15 ajoutés) |
| Tests Vitest | 53 tests, tous réussis (16 ajoutés) |
| Tests Python | 66 tests, 65 réussis, 1 ignoré (PyTorch non installé) ; 12 ajoutés |
| Parcours complet (`scripts/smoke-test.sh`) | 17 vérifications sur 17 (5 ajoutées : collection, doublon, suppression de compte) |
| Tag Git | `sprint-4` |

**Réserves honnêtes sur les 3 points d'IA.** Livré : outil de mesure (`scripts/evaluate_model.py`), option Docker avec le vrai modèle, requêtes de suivi des corrections, correction manuelle reliée à la collection. **Non vérifié** : l'image Docker avec modèle n'a jamais été construite (Docker absent) ; l'outil de mesure n'a jamais tourné sur un vrai modèle ; la précision réelle du modèle reste inconnue. Les 6 derniers points d'IA restent au backlog.

## 2. Tâches réalisées

| # | Tâche | État | Branche |
|---|---|---|---|
| T1 | Table `user_cards`, modèle `Collection`, mise à jour du scan et de la correction en transaction | Faite | `feat/collection-backend` |
| T2 | `GET /api/collection` | Faite | `feat/collection-backend` |
| T3 | Tests PHPUnit de la collection | Faite | `feat/collection-backend` |
| T4 | Page « Ma collection », bandeau nouvelle carte / doublon | Faite | `feat/collection-frontend` |
| T5 | Tests Vitest | Faite | `feat/collection-frontend` |
| T6 | Option Docker `WITH_MODEL`, `docker-compose.model.yml` | Faite, **non exécutée** | `feat/ai-model-tooling` |
| T7 | `scripts/evaluate_model.py` et tests | Faite (essayée seulement sur le mock) | `feat/ai-model-tooling` |
| T8 | Requêtes SQL de suivi des corrections | Faite, non rejouée sur des données réelles | `feat/ai-model-tooling` |
| T9 | RGPD : page de confidentialité, suppression du compte | Faite (réalisée dans les branches de la collection) | `feat/collection-backend`, `feat/collection-frontend` |
| T10 | Comptes de démonstration | Faite | `feat/rgpd` |
| T11 | Intégration continue | Faite, **non exécutée** (syntaxe validée) | `chore/ci` |
| T12 | README, script de démo, vérification finale | Faite | `docs/readme-demo` |
| T13 | Rapports, bilan, réflexion | Faite | `docs/sprint-4` |

## 3. Décisions techniques

| Décision | Raison |
|---|---|
| Table `user_cards` maintenue par l'application, plutôt qu'une collection déduite à la volée des scans | Prépare l'échange de cartes (hors MVP), où la possession ne dépendra plus des scans ; en contrepartie, un invariant à garder : `quantité = nombre de scans retenus pour la carte`, vérifié par un test. |
| Scan, ajout à la collection et correction dans une transaction (`Database::transaction`) | Aucune collection à moitié mise à jour ; testé en provoquant une panne (déclencheur SQL) : le scan est aussi annulé. |
| Un scan identifié ajoute la carte tout de suite ; la correction retire un exemplaire de l'ancienne carte et en ajoute un à la nouvelle | L'IA peut se tromper avec confiance : la collection doit suivre la décision finale du joueur. |
| `GET /api/collection` renvoie les 30 cartes avec la quantité (0 si non possédée) | Une seule requête pour afficher progression, familles et cartes à découvrir ; le catalogue étant public, rien de nouveau n'est révélé. |
| Cartes à découvrir affichées verrouillées, sans nom | Donner envie de les débloquer (objectif du produit), tout en gardant le catalogue complet à côté. |
| Cartes possédées affichées en premier | Constaté sur la vérification réelle : le tri alphabétique plaçait les cartes verrouillées avant celles du joueur. |
| Suppression de compte : mot de passe exigé, suppression en cascade (scans et collection) | Droit à l'effacement du RGPD ; le mot de passe évite une suppression par un jeton volé ou une session laissée ouverte. |
| Pas d'export des données (portabilité) | Hors périmètre du MVP ; au backlog. |
| Page de confidentialité rédigée en langage simple, avec les vraies données collectées | Cohérence avec le code (un test vérifie les engagements clés : photos supprimées, pas de géolocalisation). |
| Comptes de démonstration dans un fichier SQL séparé (`db/demo_users.sql`), chargé seulement en développement | Un compte au mot de passe connu ne doit jamais exister en production ; le fichier le dit en tête. |
| Les tests PHP refusent de tourner si la base ne finit pas par `_test` | Ils vident la table `users` : protège les bases de développement. |
| Intégration continue avec quatre tâches, dont le parcours complet sur Docker | Levier principal sur le risque « Docker jamais vérifié » : la CI le fera à la première exécution. |
| Image IA légère par défaut, modèle via `--build-arg WITH_MODEL=1` et un fichier de surcharge | Éviter plusieurs Go de dépendances pour qui veut seulement la démo. |

## 4. Problèmes techniques rencontrés

| # | Problème | Cause | Solution |
|---|---|---|---|
| 1 | **Bug réel** : corriger un scan identifié échouait (erreur 500) | `Collection::remove` retirait 1 à la quantité avant de supprimer la ligne, ce qui viole `CHECK (quantity >= 1)` quand il n'y a qu'un exemplaire | Décrémenter seulement si `quantité > 1`, sinon supprimer la ligne. Détecté par deux tests (aucun utilisateur ne l'a vu). |
| 2 | Les tests PHP peuvent effacer une base de développement | Ils vident `users` sur la base désignée par `POSTGRES_DB`, que Docker définit à `dechetsmasters` | Garde-fou : refus si le nom ne finit pas par `_test` (vérifié en lançant les tests sur la mauvaise base). |
| 3 | Deux assertions Vitest ambiguës (`1/2` présent dans plusieurs familles, `Plastiques` dans la liste et dans les tuiles) | Requêtes trop larges | Requêtes restreintes à la liste concernée. |
| 4 | Les cartes verrouillées apparaissaient avant celles possédées | Tri alphabétique seul | Tri stable avec les cartes possédées d'abord, test ajouté. |
| 5 | Refonte nécessaire des aides de test du scan | Les nouveaux tests de collection réutilisaient des fonctions privées | Extraction d'un `trait ScanHelpers`. |
| 6 | Défaut de typage du test de scan (`collection` devenue obligatoire dans le type de réponse) | Évolution du type `ScanResult` | Valeur par défaut `null` dans l'aide de test. |
| 7 | Message de commit erroné : « 11 tests » pour l'outil de mesure | Chiffre écrit de mémoire ; il y en a 12 | Chiffre exact dans ce journal. |
| 8 | Docker, la CI et GitHub non vérifiables ou inaccessibles depuis la machine de travail | Docker absent, pas d'accès à GitHub Actions, accès en écriture au dépôt manquant | Risques consignés dans le bilan ; accès GitHub configuré après le sprint et dépôt mis à jour (`main`, 4 tags, 23 branches) ; Docker et CI restent à vérifier (D1). |

## 5. Tests exécutés

| Test | Résultat |
|---|---|
| PHPUnit : collection (vide, nouvelle carte, doublon, scans incertain et inconnu, correction, doublon corrigé, résolution répétée, invariant quantité = scans, isolement des joueurs, progression par famille et rareté, annulation sur panne) ; suppression de compte (cascade sans toucher les autres joueurs, mot de passe exigé, authentification) | 79 tests, 261 assertions, tous réussis |
| Vitest : collection (progression, exemplaires, filtres, vide, erreur, ordre), bandeaux du scan, suppression de compte (confirmation, annulation, erreur, succès), confidentialité | 53 tests, tous réussis |
| Python : outil de mesure (collecte, précision, seuil recommandé, confusions, appels en échec, cas limites) | 66 tests, 65 réussis, 1 ignoré |
| `scripts/smoke-test.sh` sur la pile réelle | 17 vérifications OK |
| Navigateur réel à 375 px : connexion puis retour automatique sur la collection demandée, collection avec doublon (×3) et cartes verrouillées ; **inscription, catalogue, scan identifié (93 %), bandeau « nouvelle carte » et collection (1 sur 30)** en un seul parcours | Conforme |
| `tsc`, `oxlint`, `npm run build` | Sans erreur ni avertissement |
| `docker compose up`, build de l'image avec modèle, exécution du workflow CI | **Non exécutés** |
| Modèle réel (GroundingDINO, Keras, PyTorch), précision sur de vraies photos | **Non testés** |

## 6. Historique Git

Branches fusionnées avec `--no-ff` : `docs/sprint-4-planning`, `feat/collection-backend`, `feat/collection-frontend`, `feat/ai-model-tooling`, `feat/rgpd`, `chore/ci`, `docs/readme-demo`, `docs/sprint-4`. Tag : `sprint-4`. Aucun nouveau commit de l'équipe sur le dépôt distant pendant ce sprint.
