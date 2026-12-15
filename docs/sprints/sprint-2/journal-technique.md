# Sprint 2 : journal technique

Objectif : un joueur peut créer un compte, se connecter, parcourir le catalogue et ouvrir une carte (voir [planning.md](planning.md)).

## 1. Bilan chiffré

| Indicateur | Valeur |
|---|---|
| Capacité annoncée | 12 points |
| Points engagés | 10 |
| Points livrés | 10 (Compte et connexion 5, Affichage des cartes 3, Rareté 2) |
| Marge non utilisée | 2 points (laissée volontairement libre, voir la rétrospective) |
| Tests PHPUnit | 41 tests, 101 assertions, tous réussis |
| Tests Vitest | 22 tests, tous réussis (14 ajoutés au Sprint 2 en plus des 5 du Sprint 1, plus 3 de rareté et fiche) |
| Tag Git | `sprint-2` |

## 2. Tâches réalisées

| # | Tâche | État | Branche |
|---|---|---|---|
| T1 | Socle PHP (autoload, `Request`, `Response`, `Router`, PDO, erreurs JSON) | Faite | `feat/backend-core` |
| T2 | Schéma : `users`, `rarities`, clé étrangère `cards.rarity` | Faite | `feat/backend-core` |
| T3 | `Jwt` et `Validator` avec tests | Faite | `feat/backend-auth` |
| T4 | `register`, `login`, `me`, middleware, tests d'intégration | Faite | `feat/backend-auth` |
| T5 | API cartes (`/cards`, `/cards/{slug}`, `/meta`) avec tests | Faite | `feat/backend-cards` |
| T6 | Client API, contexte d'authentification, pages Connexion, Inscription, Profil | Faite | `feat/frontend-auth` |
| T7 | Catalogue (filtres, recherche, légende) et fiche carte | Faite | `feat/frontend-catalogue` |
| T8 | Tests React | Faite | `feat/frontend-auth`, `feat/frontend-catalogue` |
| T9 | Vérification de bout en bout à 375 px | Faite (navigateur intégré, pile réelle PHP + PostgreSQL + Vite) | |
| T10 | Rapports de sprint | Faite | `docs/sprint-2` |

Non faite : rien du périmètre engagé. Action A1 (Docker) toujours non réalisée.

## 3. Décisions techniques

| Décision | Raison |
|---|---|
| Catalogue en lecture publique (sans connexion) | Le catalogue ne contient aucune donnée personnelle ; il sert de vitrine avant inscription. La collection et le profil, eux, sont protégés. |
| JWT stocké dans `localStorage` | Le plus simple pour un MVP avec API et front séparés. Compromis : exposé en cas de faille XSS. Alternative (cookie `HttpOnly`) listée en backlog. |
| Messages de connexion identiques pour « email inconnu » et « mauvais mot de passe », avec calcul de hash dans les deux cas | Ne pas révéler quels emails ont un compte, ni par le message ni par le temps de réponse. |
| Mot de passe limité à 72 octets | `bcrypt` ignore silencieusement le reste ; on refuse plutôt que tronquer sans le dire. |
| Table `rarities` (rang, couleur, part indicative) au lieu d'une simple contrainte `CHECK` | Les raretés deviennent des données (couleurs, légende, tri) et non du code dupliqué. |
| `share_pct` (part des apparitions) purement indicative | Sert à la légende pédagogique ; aucun tirage aléatoire n'en dépend (le scan dépend de l'IA). |
| Tri par liste blanche côté SQL | Aucune valeur de l'utilisateur n'est concaténée dans la requête. |
| Recherche : jokers `%` et `_` échappés | Taper `%` cherche le caractère, pas toutes les lignes. |
| Chargement des listes « déduit » d'une clé de requête (au lieu de `setState` dans un effet) | Recommandation du linter, évite des rendus en cascade. |
| Dossier `backend/` : on garde la structure de l'équipe (`controllers`, `routes`, `services`, `utils`) | Cohérence avec le squelette d'Armand. |

## 4. Problèmes techniques rencontrés

| # | Problème | Cause | Solution |
|---|---|---|---|
| 1 | `planning.md` du Sprint 2 non écrit au premier essai | Les dossiers vides `docs/sprints/*` avaient de nouveau disparu au changement de branche (même cause que le problème 3 du Sprint 1 : la leçon n'avait pas été appliquée) | Dossiers recréés, puis `.gitkeep` ajoutés dans les dossiers des sprints 3 et 4. |
| 2 | Classe `ApiTestCase` introuvable par PHPUnit | Le fichier de base des tests n'était pas chargé (pas d'autoload des tests) | Ajout dans `tests/bootstrap.php`. |
| 3 | Test de recherche du caractère `%` en échec, **deux fois** | Mon attente était fausse : j'avais supposé la mauvaise carte (le `95 %` de la canette est dans le conseil de tri, que la recherche ne parcourt pas ; le `100 %` est dans la description du verre). Le code était correct. | Vérification dans la base (`SELECT ... ILIKE '%\%%'`), attente corrigée (`bouteille-verre`). Leçon : vérifier les données avant d'écrire l'assertion. |
| 4 | `createdAt` renvoyé au format PostgreSQL (`2026-12-15 08:50:43+01`) | Valeur brute de la base | Conversion ISO 8601 dans `User::publicView`. |
| 5 | **Bug réel** : après connexion, l'application rappelait `/auth/me`, et un échec de cet appel déconnectait aussitôt le joueur | L'effet de restauration de session se déclenchait aussi pour un jeton tout juste reçu | Jeton « frais » mémorisé, pas de re-vérification (détecté par les tests Vitest). |
| 6 | **Bug réel** : la déconnexion depuis le profil menait à la page Connexion au lieu de l'accueil | La route protégée redirige vers `/connexion` dès que l'utilisateur est nul, avant que la navigation vers l'accueil ne soit appliquée (React Router applique les navigations en transition) | État `signedOut` : une déconnexion volontaire renvoie à l'accueil, un jeton expiré renvoie à la connexion. |
| 7 | Typage TypeScript : les raretés du test étaient inférées en `string` | Littéraux non typés | Annotation `Rarity[]` dans le test. |
| 8 | Trois avertissements `oxlint` (état modifié dans un effet, contexte exporté avec un composant) | Écriture initiale à corriger | Refactorisation (clé de requête, fichier `auth-context.ts`). |
| 9 | Push vers GitHub impossible | Ni le jeton HTTPS enregistré, ni la clé SSH de la machine n'ont accès au dépôt `Agarfield2/VLM_DechetsMasters` | Travail poursuivi en local, tout est commité et tagué ; à débloquer par l'équipe (action B6). |

## 5. Tests exécutés

| Test | Résultat |
|---|---|
| PHPUnit : `JwtTest` (7), `ValidatorTest` (cas multiples), `AuthApiTest` (11), `CardApiTest` (11), soit 41 tests | OK, 101 assertions |
| Vitest : navigation (5), authentification (9), catalogue et fiche (8) | 22 sur 22 |
| `npx tsc -b`, `npx oxlint`, `npm run build` | Aucune erreur, aucun avertissement après correction, build réussi (JS 87,6 ko gzip) |
| Appels `curl` sur le serveur PHP réel (`/health`, inscription, connexion, `/me`, filtre de rareté, `OPTIONS`, JSON invalide) | Conformes |
| Parcours réel dans le navigateur à 375 px : inscription, redirection vers le catalogue, filtre « Légendaire » (3 cartes), fiche du filet de pêche, rechargement de page avec session conservée | Conforme |
| Injection SQL dans `q` et dans `sort` | Sans effet (testé) |
| `docker compose up` | Non exécuté (Docker absent) |

## 6. Historique Git

Branches fusionnées avec `--no-ff` : `feat/backend-core`, `feat/backend-auth`, `feat/backend-cards`, `feat/frontend-auth`, `feat/frontend-catalogue`, `docs/sprint-2`. Tag : `sprint-2`.
