# Sprint 1 : journal technique

Objectif : fondations techniques et première structure du site (voir [planning.md](planning.md)).

## 1. Bilan chiffré

| Indicateur | Valeur |
|---|---|
| Points engagés | 8 |
| Points livrés | 8 (Navigation 3, Base de données des cartes 5) |
| Capacité annoncée | 8 |
| Tâches du planning faites | 10 sur 10 (T5 livrée mais non exécutée, voir plus bas) |
| Tag Git | `sprint-1` |

Réserve sur la définition de « terminé » : le critère « fonctionne avec `docker compose up` » n'a pas pu être vérifié, car Docker n'est pas installé sur la machine de développement. Le fichier `docker-compose.yml` a été validé uniquement sur sa syntaxe YAML. Le chargement de la base et le frontend ont, eux, été exécutés pour de bon (voir tests). L'action A1 de la rétrospective traite ce point.

## 2. Tâches réalisées

| # | Tâche | État | Branche |
|---|---|---|---|
| T1 | Structure du dépôt, backlog, `.env.example`, `.gitignore` | Faite | `chore/init-structure` |
| T2 | Schéma PostgreSQL | Faite | `feat/db-schema-seed` |
| T3 | Seed de 30 cartes (7 familles : 12 communes, 11 peu communes, 4 rares, 3 légendaires) | Faite | `feat/db-schema-seed` |
| T4 | Script de base locale sans Docker (`scripts/local-db.sh`) | Faite | `feat/db-schema-seed` |
| T5 | `docker-compose.yml` et Dockerfiles | Faite, non exécutée | commit direct sur `main` (voir problème 6) |
| T6 | Charte graphique (variables CSS, composants de base) | Faite | `feat/frontend-foundation` |
| T7 | Layout et navigation mobile first | Faite | `feat/frontend-foundation` |
| T8 | Accueil et pages provisoires | Faite | `feat/frontend-foundation` |
| T9 | Tests de navigation et d'accueil, contrôle du seed | Faite | `feat/frontend-foundation` |
| T10 | Architecture et rapports de sprint | Faite | `docs/sprint-1` |

Non faite : rien du périmètre engagé. Les maquettes sont des pages HTML/CSS réelles, pas des visuels séparés (décision ci-dessous).

## 3. Décisions techniques

| Décision | Raison |
|---|---|
| Maquettes réalisées directement en HTML/CSS responsive | Gain de temps et pas de double travail ; la charte vit dans `variables.css`. |
| Rareté stockée dès le Sprint 1 dans `cards.rarity` (contrainte `CHECK`) | Le seed doit déjà être cohérent. Le « Système de rareté » (2 points) du Sprint 2 couvre l'affichage, les filtres et une table dédiée. |
| Intégration du commit « IA » de l'équipe : on conserve sa structure de dossiers (`ai-service/main.py`, `models/`, `services/`, `backend/controllers`, etc.) | Éviter d'écraser le travail d'un membre ; la fusion s'est faite par `git merge`, sans réécriture d'historique. |
| `requirements.txt` du service IA allégé, `torch` et `transformers` déplacés dans `requirements-model.txt` | L'image Docker et les tests n'ont pas besoin de plusieurs Go de dépendances tant que le mock est actif. |
| Emoji comme illustrations de cartes | Pas de droits d'image, aucun poids ; à remplacer après le MVP. |
| Durées de dégradation données comme ordres de grandeur | Sources de vulgarisation non citées une à une ; à valider par le PO avant diffusion publique. |

## 4. Problèmes techniques rencontrés

| # | Problème | Cause | Solution |
|---|---|---|---|
| 1 | PHP, Composer, PostgreSQL absents de la machine | Environnement vierge | Installation par Homebrew. Deux installations lancées en parallèle se sont bloquées mutuellement (« bottle destination already exists ») et PostgreSQL n'a pas été installé ; arrêt d'une des deux puis réinstallation de PostgreSQL seul. |
| 2 | PostgreSQL local refuse de démarrer : « le postmaster est devenu multithreadé » | Locale invalide dans l'environnement macOS | `export LC_ALL=en_US.UTF-8` ajouté à `scripts/local-db.sh`. |
| 3 | Le fichier `planning.md` n'a pas pu être écrit | Les dossiers vides `docs/sprints/*` ont disparu lors d'un `git stash -u` (Git ne versionne pas les dossiers vides) | Recréation des dossiers avec `mkdir -p`, puis écriture. Leçon : versionner les dossiers avec des fichiers réels. |
| 4 | Le commit « IA » d'Armand est arrivé sur GitHub en cours de sprint, avec des conflits (fichiers supprimés chez nous, modifiés chez lui) | Absence de synchronisation : nous avions supprimé les fichiers vides de l'arborescence initiale, lui les avait remplis | Fusion de `origin/main`, conservation de ses versions, fusion à la main de `.env.example`. |
| 5 | `tsc` en erreur sur les tests (`describe`, `it`, `expect` introuvables) | Types de Vitest non déclarés dans `tsconfig.app.json` | Ajout de `vitest/globals` et `@testing-library/jest-dom` dans `types`. |
| 6 | Une commande de création des fichiers Docker a été bloquée par un contrôle de sécurité de l'outil (un `rm -rf` figurait dans le texte d'un Dockerfile) ; la branche `feat/docker-compose` n'a donc pas été créée et le commit est allé directement sur `main` | Le contrôle a pris le texte du fichier pour une suppression | Fichiers réécrits sans cette ligne par un autre moyen ; écart de workflow consigné ici. |
| 7 | Test de navigation ambigu : deux liens « Catalogue » (accueil et navigation) | Test trop large | Requête restreinte à la zone de navigation (`within`). |

## 5. Tests exécutés

| Test | Résultat |
|---|---|
| `npm test` (Vitest, 5 tests : accueil, 5 liens de navigation, clic vers le catalogue avec `aria-current`, page 404, badges de rareté) | 5 réussis sur 5 |
| `npx tsc -b` (typage TypeScript strict) | Aucune erreur |
| `npm run build` | Réussi (JS 83,9 ko gzip, CSS 1,7 ko gzip) |
| `npx oxlint` | Aucun avertissement |
| Chargement `schema.sql` + `seed.sql` dans PostgreSQL 16 (via `scripts/local-db.sh start`) | Réussi : 30 cartes, 7 familles, répartition 12 / 11 / 4 / 3 |
| Contrôle visuel à 375 px (navigateur intégré) | Barre de navigation basse, héros et étapes lisibles, pas de débordement horizontal |
| `docker compose up` | **Non exécuté** (Docker absent) ; YAML validé seulement |

## 6. Historique Git

Branches de fonctionnalité fusionnées avec `--no-ff` : `chore/init-structure`, `feat/db-schema-seed`, `feat/frontend-foundation`, `docs/sprint-1`. Fusion de `origin/main` (commit « IA » de l'équipe). Tag : `sprint-1`.
