# Rapport de suivi du projet DechetsMasters

**Réalisation d'un MVP en 4 sprints Scrum** : TP de gestion de projet Scrum, M2, ISEN.

| | |
|---|---|
| Projet | DechetsMasters : application web « à la WikiMasters » de collecte de cartes de déchets par scan |
| Équipe | Maël Tournus (Product Owner), Vanille Le Ven (Scrum Master), Armand Beharel et Elina Maugis (équipe de réalisation) |
| Pitch | « Et si les déchets devenaient les prochaines cartes à collectionner ? » Contexte : zéro déchet dans la rade de Brest |
| Dépôt | https://github.com/Agarfield2/VLM_DechetsMasters (branche `main`, tags `sprint-1` à `sprint-4`) |
| Rapport établi le | 15 décembre 2026, à partir du code, des tests et de l'historique Git |

## Sommaire

- Chapitre 1 : Contexte du projet
- Chapitre 2 : Méthode Scrum appliquée et vue d'ensemble
- Chapitre 3 : Sprint 1, Fondations techniques et première structure du site
- Chapitre 4 : Sprint 2, Un joueur peut se connecter et voir les cartes
- Chapitre 5 : Sprint 3, Le parcours de scan fonctionne de bout en bout
- Chapitre 6 : Sprint 4, Collection personnelle, RGPD et IA mesurable
- Chapitre 7 : Synthèse et bilan du MVP
- Chapitre 8 : Réflexion finale
- Annexes

## Comment lire ce rapport

Ce document rassemble, dans l'ordre, tout ce qui a été produit pendant le projet :

1. **Contexte et méthode** : l'équipe, la vision, l'organisation Scrum appliquée.
2. **Un chapitre par sprint** (chapitres 3 à 6). Chaque chapitre commence par un **résumé de deux minutes** et la **liste des fonctionnalités livrées**, puis reprend les quatre documents du sprint : planning, journal technique, revue de sprint, rétrospective et feedback.
3. **Synthèse** : bilan du MVP, vitesse prévue contre réelle, backlog restant, risques du TD2 (chapitre 7).
4. **Réflexion finale** d'environ 1000 mots (chapitre 8).
5. **Annexes** : événements postérieurs au Sprint 4, structure du dépôt et lancement, historique Git.

**Règle d'honnêteté.** Les rapports décrivent ce qui s'est réellement passé dans le code : vrais bugs, vraies difficultés, vrais écarts entre points engagés et livrés. Ce qui n'a pas pu être vérifié est dit comme tel (Docker, intégration continue, modèle d'IA réel). Les **retours de l'équipe jumelle sont simulés** : faute de temps pour rencontrer une autre équipe, ils ont été rédigés avec l'aide de l'IA, avec l'accord oral de l'enseignant, et sont signalés comme tels dans chaque revue et chaque rétrospective.

# Chapitre 1 : Contexte du projet

## Vision produit

Le joueur photographie un déchet, une IA l'identifie, et il débloque une **carte** : informations sur l'objet, temps de dégradation, pollution, comment le recycler et dans quelle poubelle le jeter. Les cartes sont rangées en familles (plastiques, métaux, verre, papier et carton, organiques, dangereux, autres) et ont une **rareté** (commune, peu commune, rare, légendaire).

## Architecture imposée

| Couche | Technologie |
|---|---|
| Frontend | React + TypeScript + HTML5/CSS3, mobile first, responsive |
| Backend | PHP, API REST (comptes, connexion, cartes, collection, scan) |
| Base de données | PostgreSQL |
| Service d'IA | Python (FastAPI), reconnaissance d'images |
| Versionnement | Git : un commit par tâche, branches par fonctionnalité, tag de fin de sprint |

Flux d'un scan : React envoie la photo au PHP, PHP la transmet au service Python, Python renvoie la classe détectée avec un score de confiance, PHP cherche la carte dans PostgreSQL, React affiche la carte et l'ajoute à la collection.

## Périmètre du MVP

Capacité prévue : 8 + 12 + 12 + 8 = **40 points** sur un backlog de **66 points** (60 %). Estimations : Création de compte et connexion 5, Page d'accueil et navigation 3, Base de données des cartes 5, Affichage des cartes 3, Recherche et scan 8, Collection personnelle 5, Système de rareté 2, Reconnaissance IA 13. **Reportés hors MVP** : score utilisateur (3), coins (3), marché des cartes (8), amis et échanges (8).

Exigences transverses : maquettes mobile first et charte graphique, RGPD minimal (consentement avant photo et géolocalisation, mots de passe hachés, photos non conservées au-delà du besoin), repli manuel si l'IA doute ou se trompe (arbitrage du TD2).

# Chapitre 2 : Méthode Scrum appliquée et vue d'ensemble

## Organisation Scrum

| Élément | Mise en oeuvre |
|---|---|
| Rôles | Product Owner : périmètre et priorités. Scrum Master : cadre, cérémonies, chiffres honnêtes. Équipe de réalisation : livraison par petites tranches testables. |
| Planning de sprint | Un `planning.md` en début de sprint : objectif, éléments engagés avec points, tâches, capacité, actions de la rétrospective précédente. |
| Réalisation | Commits fréquents sur des branches de fonctionnalité fusionnées avec `--no-ff` ; tag Git `sprint-N` en fin de sprint. |
| Revue de sprint | `revue.md` : objectif atteint ou non, ce qui est démontrable, script de démonstration de 5 minutes, éléments à montrer à l'équipe jumelle, limites connues. |
| Rétrospective | `retro-et-feedback.md` : évaluation des actions précédentes, ce qui a bien et moins bien marché, problèmes (cause et solution), retours de l'équipe jumelle, points à améliorer, actions avec responsable. |
| Amélioration continue | Les actions du sprint N sont reprises dans le planning du sprint N+1 et leur effet est évalué dans la rétrospective suivante. |
| Définition de « terminé » | 1) Fonctionne en local (Docker ou scripts). 2) Testé et résultat consigné. 3) Commit sur branche, fusion dans `main`, aucun secret. 4) Mobile first vérifié à 375 px. Renforcée au Sprint 4 : le script de bout en bout `scripts/smoke-test.sh` doit passer sur la pile réelle. |

**Précision sur la durée.** Les « sprints de 2 heures » du plan ont été tenus par le périmètre engagé, pas par l'horloge : la durée réelle n'a pas été chronométrée.

## Vue d'ensemble chiffrée

| Sprint | Objectif | Capacité | Engagés | Livrés |
|---|---|---:|---:|---:|
| 1 | Fondations techniques et première structure du site | 8 | 8 | 8 |
| 2 | Un joueur peut se connecter et voir les cartes | 12 | 10 | 10 |
| 3 | Le parcours de scan fonctionne de bout en bout | 12 | 12 | 12 |
| 4 | Collection personnelle, RGPD, IA mesurable | 8 | 8 | 8 |
| **Total** | | **40** | **38** | **38** |

| Indicateur à la fin du Sprint 4 | Valeur |
|---|---|
| Tests PHPUnit | 79 tests, 261 assertions, tous réussis |
| Tests Vitest (interface) | 53 tests, tous réussis |
| Tests Python (service IA) | 66 tests au Sprint 4, 65 réussis, 1 ignoré (PyTorch non installé) |
| Parcours de bout en bout (`scripts/smoke-test.sh`) | 17 vérifications sur 17 |
| Branches de fonctionnalité fusionnées | plus de vingt, une par fonctionnalité, tags `sprint-1` à `sprint-4` |


# Chapitre 3 : Sprint 1, Fondations techniques et première structure du site


## Résumé du sprint en deux minutes

| | |
|---|---|
| **Objectif** | Mettre en place les fondations techniques et obtenir une première version structurée du site. |
| **Engagé / livré** | 8 points sur 8 : Page d'accueil et navigation (3), Base de données des cartes (5). |
| **Atteint ?** | Oui, avec une réserve : `docker compose up` n'a pas pu être vérifié (Docker absent de la machine de développement). |
| **Résultat visible** | Un site qui démarre, une page d'accueil soignée, une navigation utilisable à 375 px, 30 cartes en base. |
| **Principales difficultés** | Environnement vierge (PHP, PostgreSQL à installer), conflits de fusion avec le commit « IA » d'Armand arrivé en cours de sprint. |
| **Décision marquante** | Conserver le travail d'Armand (fusion, pas d'écrasement) et alléger les dépendances IA pour ne pas imposer plusieurs Go de bibliothèques. |

## Fonctionnalités livrées

| Fonctionnalité | Ce que l'utilisateur ou l'équipe obtient | Où dans le code |
|---|---|---|
| Page d'accueil | Pitch du TD1, appel à l'action « Scanner un déchet », trois étapes « Comment ça marche », aperçu de quatre cartes avec leur rareté | `frontend/src/pages/Home.tsx` |
| Navigation mobile first | Barre de navigation en bas sur mobile, en haut sur ordinateur, lien actif signalé, cinq entrées, page 404 | `frontend/src/components/Navbar.tsx`, `Layout.tsx`, `App.tsx` |
| Charte graphique | Couleurs de marque et de rareté, typographie système (aucun service externe), espacements, composants (bouton, vignette de carte, badge) | `frontend/src/styles/variables.css`, `global.css` |
| Base de données des cartes | Tables `card_families` et `cards` ; **30 cartes** en **7 familles** (12 communes, 11 peu communes, 4 rares, 3 légendaires) avec description, temps de dégradation, pollution, bonne poubelle, conseil de tri | `db/schema.sql`, `db/seed.sql` |
| Base locale sans Docker | Un script lance un PostgreSQL local avec schéma et données | `scripts/local-db.sh` |
| Environnement conteneurisé | `docker-compose.yml` (base, API, service IA, interface) et Dockerfiles (écrits, non exécutés) | `docker-compose.yml`, `*/Dockerfile` |
| Structure du dépôt | Squelette d'origine nettoyé (76 fichiers vides retirés), backlog, `.env.example`, règles `.gitignore` (secrets, modèles, uploads) | `docs/backlog.md`, `.env.example`, `.gitignore` |
| Architecture | Flux de scan, choix techniques, plan RGPD, modèle de données par sprint | `docs/architecture.md` |
| Intégration du service IA d'Armand | Détecteur GroundingDINO conservé ; dépendances lourdes séparées dans `requirements-model.txt` | `ai-service/` |

**Preuves :** 5 tests Vitest (accueil, navigation, 404, raretés), types, build et lint sans erreur, chargement du schéma et du seed dans PostgreSQL 16, contrôle visuel à 375 px.


## Planning du sprint

| | |
|---|---|
| Sprint | 1 sur 4 |
| Capacité annoncée | 8 points |
| Points engagés | 8 points |
| Product Owner | Maël Tournus |
| Scrum Master | Vanille Le Ven |
| Équipe de réalisation | Armand Beharel, Elina Maugis |

### Objectif de sprint

> Mettre en place les fondations techniques de DechetsMasters et obtenir une première version structurée du site : un joueur ouvre l'application sur mobile, voit une page d'accueil soignée, navigue entre les sections, et la base PostgreSQL contient déjà les cartes de déchets.

### Éléments du backlog engagés

| Élément | Points | Critères d'acceptation |
|---|---:|---|
| Page d'accueil et navigation | 3 | Page d'accueil avec pitch, appel à l'action et aperçu de cartes ; navigation utilisable à 375 px (barre du bas sur mobile, barre du haut sur écran large) ; routes Catalogue, Scan, Collection, Connexion ; page 404. |
| Base de données des cartes | 5 | Schéma PostgreSQL (familles, cartes) ; seed de 20 à 30 cartes réalistes avec nom, famille, rareté, temps de dégradation, pollution, bonne poubelle ; chargement reproductible par une commande. |
| **Total** | **8** | |

Transverses traités dans ce sprint (sans points propres) : charte graphique, `docker-compose.yml`, structure du dépôt et du projet React TypeScript.

### Découpage en tâches

| # | Tâche | Branche |
|---|---|---|
| T1 | Structure du dépôt, backlog, `.env.example`, `.gitignore` | `chore/init-structure` |
| T2 | Schéma PostgreSQL (`card_families`, `cards`) | `feat/db-schema-seed` |
| T3 | Seed de 20 à 30 cartes cohérentes avec les futures classes IA | `feat/db-schema-seed` |
| T4 | Script de base locale sans Docker | `feat/db-schema-seed` |
| T5 | `docker-compose.yml` et Dockerfiles | `feat/docker-compose` |
| T6 | Charte graphique : variables CSS, typographie, composants de base | `feat/frontend-foundation` |
| T7 | Layout et navigation mobile first (react-router) | `feat/frontend-foundation` |
| T8 | Page d'accueil et pages provisoires (Catalogue, Scan, Collection, Connexion, 404) | `feat/frontend-foundation` |
| T9 | Tests : navigation et accueil ; contrôle des données seed | `feat/frontend-foundation` |
| T10 | Documentation : architecture, rapports de sprint | `docs/sprint-1` |

### Définition de « terminé » (rappel)

1. Lancement local documenté (`docker compose up` ou script).
2. Tests écrits et résultat consigné.
3. Commit clair, branche fusionnée dans `main`, aucun secret.
4. Mobile first vérifié à 375 px.

### Risques du sprint

| Risque | Réponse prévue |
|---|---|
| Environnements de développement différents | `docker-compose.yml` et un script local alternatif ; versions notées dans l'architecture. |
| Contenu des cartes inexact (durées de dégradation) | Valeurs données comme ordres de grandeur, à valider par le PO avant diffusion. |
| Classes du futur modèle IA inconnues | Slugs de cartes stables et fichier de mapping prévu au Sprint 3. |

### Actions issues de la rétrospective précédente

Aucune : c'est le premier sprint.

### Critère de réussite

Les 8 points sont livrés et `main` contient une application qui démarre, avec une base alimentée de 20 à 30 cartes.


## Journal technique

Objectif : fondations techniques et première structure du site (voir planning.md).

### 1. Bilan chiffré

| Indicateur | Valeur |
|---|---|
| Points engagés | 8 |
| Points livrés | 8 (Navigation 3, Base de données des cartes 5) |
| Capacité annoncée | 8 |
| Tâches du planning faites | 10 sur 10 (T5 livrée mais non exécutée, voir plus bas) |
| Tag Git | `sprint-1` |

Réserve sur la définition de « terminé » : le critère « fonctionne avec `docker compose up` » n'a pas pu être vérifié, car Docker n'est pas installé sur la machine de développement. Le fichier `docker-compose.yml` a été validé uniquement sur sa syntaxe YAML. Le chargement de la base et le frontend ont, eux, été exécutés pour de bon (voir tests). L'action A1 de la rétrospective traite ce point.

### 2. Tâches réalisées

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

### 3. Décisions techniques

| Décision | Raison |
|---|---|
| Maquettes réalisées directement en HTML/CSS responsive | Gain de temps et pas de double travail ; la charte vit dans `variables.css`. |
| Rareté stockée dès le Sprint 1 dans `cards.rarity` (contrainte `CHECK`) | Le seed doit déjà être cohérent. Le « Système de rareté » (2 points) du Sprint 2 couvre l'affichage, les filtres et une table dédiée. |
| Intégration du commit « IA » de l'équipe : on conserve sa structure de dossiers (`ai-service/main.py`, `models/`, `services/`, `backend/controllers`, etc.) | Éviter d'écraser le travail d'un membre ; la fusion s'est faite par `git merge`, sans réécriture d'historique. |
| `requirements.txt` du service IA allégé, `torch` et `transformers` déplacés dans `requirements-model.txt` | L'image Docker et les tests n'ont pas besoin de plusieurs Go de dépendances tant que le mock est actif. |
| Emoji comme illustrations de cartes | Pas de droits d'image, aucun poids ; à remplacer après le MVP. |
| Durées de dégradation données comme ordres de grandeur | Sources de vulgarisation non citées une à une ; à valider par le PO avant diffusion publique. |

### 4. Problèmes techniques rencontrés

| # | Problème | Cause | Solution |
|---|---|---|---|
| 1 | PHP, Composer, PostgreSQL absents de la machine | Environnement vierge | Installation par Homebrew. Deux installations lancées en parallèle se sont bloquées mutuellement (« bottle destination already exists ») et PostgreSQL n'a pas été installé ; arrêt d'une des deux puis réinstallation de PostgreSQL seul. |
| 2 | PostgreSQL local refuse de démarrer : « le postmaster est devenu multithreadé » | Locale invalide dans l'environnement macOS | `export LC_ALL=en_US.UTF-8` ajouté à `scripts/local-db.sh`. |
| 3 | Le fichier `planning.md` n'a pas pu être écrit | Les dossiers vides `docs/sprints/*` ont disparu lors d'un `git stash -u` (Git ne versionne pas les dossiers vides) | Recréation des dossiers avec `mkdir -p`, puis écriture. Leçon : versionner les dossiers avec des fichiers réels. |
| 4 | Le commit « IA » d'Armand est arrivé sur GitHub en cours de sprint, avec des conflits (fichiers supprimés chez nous, modifiés chez lui) | Absence de synchronisation : nous avions supprimé les fichiers vides de l'arborescence initiale, lui les avait remplis | Fusion de `origin/main`, conservation de ses versions, fusion à la main de `.env.example`. |
| 5 | `tsc` en erreur sur les tests (`describe`, `it`, `expect` introuvables) | Types de Vitest non déclarés dans `tsconfig.app.json` | Ajout de `vitest/globals` et `@testing-library/jest-dom` dans `types`. |
| 6 | Une commande de création des fichiers Docker a été bloquée par un contrôle de sécurité de l'outil (un `rm -rf` figurait dans le texte d'un Dockerfile) ; la branche `feat/docker-compose` n'a donc pas été créée et le commit est allé directement sur `main` | Le contrôle a pris le texte du fichier pour une suppression | Fichiers réécrits sans cette ligne par un autre moyen ; écart de workflow consigné ici. |
| 7 | Test de navigation ambigu : deux liens « Catalogue » (accueil et navigation) | Test trop large | Requête restreinte à la zone de navigation (`within`). |

### 5. Tests exécutés

| Test | Résultat |
|---|---|
| `npm test` (Vitest, 5 tests : accueil, 5 liens de navigation, clic vers le catalogue avec `aria-current`, page 404, badges de rareté) | 5 réussis sur 5 |
| `npx tsc -b` (typage TypeScript strict) | Aucune erreur |
| `npm run build` | Réussi (JS 83,9 ko gzip, CSS 1,7 ko gzip) |
| `npx oxlint` | Aucun avertissement |
| Chargement `schema.sql` + `seed.sql` dans PostgreSQL 16 (via `scripts/local-db.sh start`) | Réussi : 30 cartes, 7 familles, répartition 12 / 11 / 4 / 3 |
| Contrôle visuel à 375 px (navigateur intégré) | Barre de navigation basse, héros et étapes lisibles, pas de débordement horizontal |
| `docker compose up` | **Non exécuté** (Docker absent) ; YAML validé seulement |

### 6. Historique Git

Branches de fonctionnalité fusionnées avec `--no-ff` : `chore/init-structure`, `feat/db-schema-seed`, `feat/frontend-foundation`, `docs/sprint-1`. Fusion de `origin/main` (commit « IA » de l'équipe). Tag : `sprint-1`.


## Revue de sprint

### Objectif de sprint

> Mettre en place les fondations techniques et obtenir une première version structurée du site.

**Atteint.** Le site démarre, la navigation fonctionne à 375 px, et la base contient 30 cartes.

### Ce qui est démontrable

| Élément | Démonstration |
|---|---|
| Page d'accueil | Pitch du TD1, appel à l'action, trois étapes, aperçu de quatre cartes avec leur rareté. |
| Navigation | Cinq entrées (Accueil, Catalogue, Scan, Collection, Connexion), barre basse sur mobile, haute sur ordinateur, lien actif signalé. |
| Page 404 | Message clair et retour possible. |
| Base de données | 30 cartes en 7 familles avec dégradation, pollution, poubelle et conseil. |
| Écran de scan (travail de l'équipe) | Accessible sur `/scan`, sera rebranché au Sprint 3. |

### Script de démo, 5 minutes

1. (30 s) Lancer la base : `scripts/local-db.sh start`. Montrer `scripts/local-db.sh psql` puis `SELECT slug, rarity FROM cards LIMIT 5;`.
2. (30 s) Lancer le frontend : `cd frontend && npm install && npm run dev`, ouvrir `http://localhost:5173`.
3. (1 min) Réduire la fenêtre à 375 px : montrer le héros, les étapes, la barre basse.
4. (1 min) Cliquer sur chaque entrée de la navigation, montrer les pages provisoires et la 404 (`/nimportequoi`).
5. (1 min) Montrer `frontend/src/styles/variables.css` : la charte graphique centralisée (couleurs, raretés, espacements).
6. (1 min) Lancer `npm test` : 5 tests au vert.

### À montrer à l'équipe jumelle

- La charte (couleurs de rareté) et les cartes de l'accueil : leur avis sur la lisibilité.
- Le seed : demandent-ils des déchets manquants ?
- Le contenu pédagogique d'une carte (bonne poubelle, conseil).

### Limites connues

- Les cartes de l'accueil sont statiques ; le vrai catalogue arrive au Sprint 2.
- Aucune authentification pour l'instant.
- `docker compose up` non vérifié (Docker absent de la machine de développement).
- Illustrations des cartes provisoires (emoji).
- Durées de dégradation à valider avant diffusion.

### Retours de l'équipe jumelle (simulés)

> **Retours simulés.** Faute de temps pour rencontrer une autre équipe, ces retours ont été rédigés avec l'aide de l'IA, avec l'accord oral de l'enseignant. Ils sont plausibles et cohérents avec le produit réellement livré, mais ils ne proviennent pas d'une vraie équipe jumelle.

Questions posées (réponses dans le tableau, dans l'ordre) :

1. En 10 secondes sur l'accueil, comprennent-ils ce que fait l'application ?
2. La navigation du bas est-elle claire ? Manque-t-il une entrée ?
3. Les quatre niveaux de rareté sont-ils reconnaissables par leur couleur ?
4. Quels déchets de leur quotidien ne figurent pas dans les 30 cartes ?

| Retour reçu | Décision du PO | Sprint concerné |
|---|---|---|
| Accueil compris en quelques secondes grâce au pitch et aux trois étapes. | Pas de changement. | S1 |
| Navigation du bas claire, mais l'entrée Scan, action principale, mériterait d'être plus visible. | Retenu : mise en avant de l'onglet Scan au backlog ; le bouton « Scanner un déchet » est déjà sur l'accueil. | Backlog |
| Commune et légendaire se distinguent bien ; peu commune (vert) et rare (bleu) moins nettement. | Une légende de rareté est ajoutée au catalogue. | S2 |
| Déchets manquants cités : masque chirurgical, lingette, mousse isolante, emballage de lessive. | Ajoutés au backlog de contenu (hors des 30 cartes du MVP). | Backlog |


## Rétrospective et feedback

Objectif du sprint : atteint (8 points sur 8). Les actions de ce document alimentent le planning du Sprint 2. Les responsables sont proposés par le Scrum Master et à confirmer en équipe.

### Ce qui a bien marché

- Le seed de 30 cartes s'est chargé du premier coup et la répartition de rareté est équilibrée (12 / 11 / 4 / 3).
- La charte en variables CSS a permis de construire l'accueil et la navigation rapidement, sans répétition.
- Les tests de navigation ont tout de suite attrapé deux défauts (types et test ambigu).
- L'intégration du travail d'Armand (service GroundingDINO) s'est faite sans réécriture d'historique : son code est conservé.

### Ce qui a moins bien marché

- Le travail IA d'Armand a été poussé en cours de sprint sans prévenir : conflits de fusion à résoudre.
- Docker n'a pas pu être testé : le critère de « terminé » n°1 n'est que partiellement vérifié.
- La mise en place de l'environnement (PHP, PostgreSQL) a pris plus de temps que prévu.
- Une branche de fonctionnalité a été oubliée (commit direct sur `main` pour l'infra).

### Problèmes rencontrés

| Problème | Cause | Solution |
|---|---|---|
| Installations Homebrew en parallèle bloquées | Deux commandes lancées simultanément | Une seule installation à la fois, relance de PostgreSQL |
| PostgreSQL ne démarre pas sous macOS | Locale invalide | `LC_ALL=en_US.UTF-8` dans le script |
| Dossiers de docs perdus | Git ne suit pas les dossiers vides, `stash -u` les a supprimés | Recréation, fichiers versionnés dès la création |
| Conflits avec le commit IA | Pas de point de synchronisation | Fusion en gardant ses fichiers |
| Types Vitest absents | Configuration TypeScript incomplète | `types` ajoutés |

### Retours de l'équipe jumelle (simulés)

> **Retours simulés.** Faute de temps pour rencontrer une autre équipe, ces retours ont été rédigés avec l'aide de l'IA, avec l'accord oral de l'enseignant. Ils sont plausibles et cohérents avec le produit réellement livré, mais ils ne proviennent pas d'une vraie équipe jumelle.

| Point évoqué | Retour de l'équipe jumelle | Prise en compte |
|---|---|---|
| Compréhension de l'accueil | Claire dès l'arrivée sur le site. | Aucun changement. |
| Visibilité du Scan | À renforcer dans la navigation. | Mise en avant au backlog. |
| Couleurs de rareté | Peu commune et rare trop proches. | Légende ajoutée au Sprint 2. |

### Points à améliorer au prochain sprint

1. Vérifier l'environnement Docker avant d'écrire du code qui en dépend.
2. Synchroniser le travail IA avec le reste dès le début de sprint.
3. Écrire les tests PHP en même temps que le code (le backend démarre au Sprint 2).
4. Toujours créer la branche avant le premier commit.
5. Valider le contenu des cartes avec le PO.

### Actions concrètes

| # | Action | Responsable | Échéance | Repris dans |
|---|---|---|---|---|
| A1 | Exécuter `docker compose up --build` sur une machine avec Docker et noter le résultat dans le journal du Sprint 2 | Armand Beharel | Début du Sprint 2 | Planning S2 |
| A2 | Point de 10 minutes en début de sprint : où en est l'IA, quelles branches sont ouvertes | Vanille Le Ven | Début de chaque sprint | Planning S2 |
| A3 | Test PHP écrit avant ou avec chaque contrôleur (PHPUnit) | Elina Maugis | Sprint 2 | Planning S2 |
| A4 | Créer la branche avant le premier commit, vérifier avec `git branch --show-current` | Toute l'équipe | Sprint 2 | Planning S2 |
| A5 | Relire les 30 cartes (durées, poubelles) et signaler les erreurs | Maël Tournus (PO) | Avant la revue du Sprint 2 | Planning S2 |

### Évaluation des actions précédentes

Sans objet : premier sprint.


# Chapitre 4 : Sprint 2, Un joueur peut se connecter et voir les cartes


## Résumé du sprint en deux minutes

| | |
|---|---|
| **Objectif** | Un joueur peut créer un compte, se connecter, puis parcourir le catalogue et ouvrir une carte, avec sa rareté clairement indiquée. |
| **Engagé / livré** | 10 points sur 10 : Création de compte et connexion (5), Affichage des cartes (3), Système de rareté (2). Capacité 12 : 2 points de marge volontaires, non consommés. |
| **Atteint ?** | Oui. Parcours vérifié sur la pile réelle (PHP, PostgreSQL, React) à 375 px. |
| **Résultat visible** | Inscription avec consentement, connexion, catalogue de 30 cartes avec filtres, fiche détaillée d'une carte. |
| **Principales difficultés** | Deux bugs d'expérience trouvés par les tests (déconnexion inattendue après connexion, mauvaise redirection à la déconnexion) ; deux assertions de test écrites sur des hypothèses fausses. |
| **Décision marquante** | Messages de connexion identiques pour « email inconnu » et « mauvais mot de passe » (avec le même coût de calcul) pour ne pas révéler quels emails existent. |

## Fonctionnalités livrées

| Fonctionnalité | Ce que l'utilisateur ou l'équipe obtient | Où dans le code |
|---|---|---|
| Inscription | Email, pseudo, mot de passe de 8 à 72 octets, consentement obligatoire ; erreurs par champ ; mot de passe haché (`password_hash`) | `backend/controllers/AuthController.php`, `utils/Validator.php` |
| Connexion et session | Jeton JWT HS256 (algorithme `none` refusé), route protégée `GET /api/auth/me`, session conservée au rechargement, déconnexion | `utils/Jwt.php`, `middleware/AuthMiddleware.php`, `frontend/src/contexts/AuthContext.tsx` |
| Routes protégées | `/collection` et `/profil` renvoient vers la connexion et reviennent à la page demandée après connexion | `frontend/src/components/ProtectedRoute.tsx` |
| Socle backend PHP | Requête, réponse, routeur à paramètres, connexion PDO, erreurs JSON propres (aucune fuite d'information) | `backend/utils/`, `backend/routes/api.php` |
| API des cartes | `GET /api/cards` (filtres famille et rareté, recherche, 5 tris), `GET /api/cards/{slug}`, `GET /api/meta` ; recherche avec jokers échappés, tri en liste blanche | `backend/models/Card.php`, `controllers/CardController.php` |
| Système de rareté | Table `rarities` (rang, couleur, part indicative) ; badge et bordure colorés ; filtre et tri par rareté ; légende pédagogique | `db/schema.sql`, `frontend/src/pages/catalogue/Catalogue.tsx` |
| Catalogue | Recherche avec délai de saisie, filtre par famille, puces de rareté avec compteurs, tri, états de chargement, d'erreur (« Réessayer ») et vide | `frontend/src/pages/catalogue/Catalogue.tsx` |
| Fiche d'une carte | Rareté, famille, dégradation, jauge de pollution sur 5, poubelle colorée, conseil de tri | `frontend/src/components/CardSheet.tsx` |
| Pages Connexion, Inscription, Profil | Formulaires accessibles (labels reliés, erreurs annoncées) | `frontend/src/pages/auth/`, `pages/profile/` |

**Preuves :** 41 tests PHPUnit (101 assertions), 22 tests Vitest, appels `curl` sur le serveur réel, parcours réel dans le navigateur (inscription, filtre « Légendaire », fiche, session conservée), injection SQL testée sans effet.


## Planning du sprint

| | |
|---|---|
| Sprint | 2 sur 4 |
| Capacité annoncée | 12 points |
| Points engagés | 10 points (2 points de marge volontaires) |
| Product Owner | Maël Tournus |
| Scrum Master | Vanille Le Ven |
| Équipe de réalisation | Armand Beharel, Elina Maugis |

### Objectif de sprint

> Un joueur peut créer un compte, se connecter, puis parcourir le catalogue de cartes et ouvrir le détail d'une carte, avec sa rareté clairement indiquée.

### Éléments du backlog engagés

| Élément | Points | Critères d'acceptation |
|---|---:|---|
| Création de compte et connexion | 5 | Inscription (email, pseudo, mot de passe de 8 caractères minimum, consentement) ; mot de passe haché avec `password_hash` ; connexion qui renvoie un jeton JWT ; route `GET /api/auth/me` protégée ; erreurs claires ; déconnexion côté interface. |
| Affichage des cartes | 3 | API `GET /api/cards` (filtres famille, rareté, recherche, tri) et `GET /api/cards/{slug}` ; page catalogue et page détail avec temps de dégradation, pollution, poubelle et conseil. |
| Système de rareté | 2 | Raretés fixées en base (commune, peu commune, rare, légendaire) dans une table dédiée avec rang, couleur et part ; badge et bordure colorés ; filtre et tri par rareté ; légende dans le catalogue. |
| **Total** | **10** | Marge : 2 points non engagés. |

### Découpage en tâches

| # | Tâche | Branche |
|---|---|---|
| T1 | Socle backend PHP : autoload, `Request`, `Response`, `Router`, connexion PDO, gestion d'erreurs | `feat/backend-core` |
| T2 | Schéma : tables `users` et `rarities`, clé étrangère `cards.rarity` | `feat/backend-core` |
| T3 | Classes `Jwt` et `Validator`, tests unitaires PHPUnit | `feat/backend-auth` |
| T4 | Endpoints `register`, `login`, `me`, middleware d'authentification, tests d'intégration | `feat/backend-auth` |
| T5 | Endpoints cartes et méta (familles, raretés), tests d'intégration | `feat/backend-cards` |
| T6 | Client API, contexte d'authentification, pages Connexion et Inscription | `feat/frontend-auth` |
| T7 | Page Catalogue (filtres, recherche, légende de rareté) et page Détail | `feat/frontend-catalogue` |
| T8 | Tests React : formulaire de connexion, filtres du catalogue | `feat/frontend-catalogue` |
| T9 | Vérification de bout en bout (inscription, connexion, catalogue) à 375 px | `feat/frontend-catalogue` |
| T10 | Rapports de sprint | `docs/sprint-2` |

### Actions issues de la rétrospective du Sprint 1

| # | Action | Traitement dans ce sprint |
|---|---|---|
| A1 | Exécuter `docker compose up --build` sur une machine avec Docker | À refaire : pas de Docker sur la machine de développement actuelle. Tâche de vérification laissée ouverte. |
| A2 | Point de 10 minutes en début de sprint sur l'IA et les branches | Fait : le dépôt distant a été relu en début de sprint (aucun nouveau commit de l'équipe depuis le commit « IA »). |
| A3 | Test PHP écrit avec chaque contrôleur | Appliquée : T3, T4, T5 incluent leurs tests. |
| A4 | Créer la branche avant le premier commit | Appliquée à toutes les tâches de ce planning. |
| A5 | Relecture des 30 cartes par le PO | Ouverte : à réaliser avant la revue. |

### Définition de « terminé » (rappel)

1. Fonctionne en local (Docker ou scripts).
2. Tests écrits et résultats consignés.
3. Commit sur branche, fusion dans `main`, aucun secret.
4. Mobile first vérifié à 375 px.

### Risques du sprint

| Risque | Réponse prévue |
|---|---|
| Sécurité de l'authentification (jeton, mot de passe) | `password_hash`, comparaison en temps constant, messages d'erreur identiques pour email inconnu et mauvais mot de passe, tests dédiés. |
| Premier backend PHP du projet, découverte de difficultés | Marge de 2 points laissée libre. |
| Schéma modifié alors que des bases existent | Documenté : `scripts/local-db.sh reset` ou `docker compose down -v`. |


## Journal technique

Objectif : un joueur peut créer un compte, se connecter, parcourir le catalogue et ouvrir une carte (voir planning.md).

### 1. Bilan chiffré

| Indicateur | Valeur |
|---|---|
| Capacité annoncée | 12 points |
| Points engagés | 10 |
| Points livrés | 10 (Compte et connexion 5, Affichage des cartes 3, Rareté 2) |
| Marge non utilisée | 2 points (laissée volontairement libre, voir la rétrospective) |
| Tests PHPUnit | 41 tests, 101 assertions, tous réussis |
| Tests Vitest | 22 tests, tous réussis (17 ajoutés au Sprint 2 en plus des 5 du Sprint 1) |
| Tag Git | `sprint-2` |

### 2. Tâches réalisées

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

### 3. Décisions techniques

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

### 4. Problèmes techniques rencontrés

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

### 5. Tests exécutés

| Test | Résultat |
|---|---|
| PHPUnit : `JwtTest` (7), `ValidatorTest` (11), `AuthApiTest` (12), `CardApiTest` (11), soit 41 tests | OK, 101 assertions |
| Vitest : navigation (5), authentification (9), catalogue et fiche (8) | 22 sur 22 |
| `npx tsc -b`, `npx oxlint`, `npm run build` | Aucune erreur, aucun avertissement après correction, build réussi (JS 87,6 ko gzip) |
| Appels `curl` sur le serveur PHP réel (`/health`, inscription, connexion, `/me`, filtre de rareté, `OPTIONS`, JSON invalide) | Conformes |
| Parcours réel dans le navigateur à 375 px : inscription, redirection vers le catalogue, filtre « Légendaire » (3 cartes), fiche du filet de pêche, rechargement de page avec session conservée | Conforme |
| Injection SQL dans `q` et dans `sort` | Sans effet (testé) |
| `docker compose up` | Non exécuté (Docker absent) |

### 6. Historique Git

Branches fusionnées avec `--no-ff` : `feat/backend-core`, `feat/backend-auth`, `feat/backend-cards`, `feat/frontend-auth`, `feat/frontend-catalogue`, `docs/sprint-2`. Tag : `sprint-2`.


## Revue de sprint

### Objectif de sprint

> Un joueur peut créer un compte, se connecter, puis parcourir le catalogue et ouvrir une carte, avec sa rareté clairement indiquée.

**Atteint.** Les 10 points engagés sont livrés ; le parcours a été exécuté de bout en bout sur la pile réelle (PHP, PostgreSQL, React).

### Ce qui est démontrable

| Fonctionnalité | Démonstration |
|---|---|
| Inscription | Formulaire avec erreurs par champ, consentement obligatoire, mot de passe haché en base. |
| Connexion et session | Connexion, pseudo dans la navigation, session conservée au rechargement, déconnexion vers l'accueil. |
| Routes protégées | `/collection` et `/profil` renvoient vers la connexion si on n'est pas connecté. |
| Catalogue | 30 cartes, filtre par famille, puces de rareté avec compteurs, recherche, 5 tris, légende de rareté. |
| Fiche carte | Rareté, famille, dégradation, jauge de pollution, bonne poubelle colorée, conseil de tri. |
| API | `GET /api/cards`, `/api/cards/{slug}`, `/api/meta`, `/api/auth/*` testés avec `curl` et PHPUnit. |

### Script de démo, 5 minutes

1. (30 s) `scripts/local-db.sh start`, puis `scripts/dev-backend.sh` dans un second terminal, puis `cd frontend && npm run dev` dans un troisième.
2. (1 min) Ouvrir `http://localhost:5173/inscription` à 375 px. Valider le formulaire vide puis sans consentement : montrer les erreurs. Créer un compte.
3. (30 s) Montrer la redirection vers le catalogue et le pseudo dans la barre du bas.
4. (1 min) Cliquer la puce « Légendaire (3) », puis taper « bouteille » dans la recherche, puis changer le tri.
5. (1 min) Ouvrir la fiche « Filet de pêche fantôme » : rareté, pollution 5 sur 5, poubelle rouge, conseil.
6. (30 s) Recharger la page : la session est conservée. Cliquer sur le pseudo puis « Se déconnecter » : retour à l'accueil.
7. (30 s) Montrer `curl -s http://127.0.0.1:8080/api/cards/megot` et lancer les tests : `cd backend && ./vendor/bin/phpunit` (41 tests) et `cd frontend && npm test` (22 tests).

### À montrer à l'équipe jumelle

- Le formulaire d'inscription : le texte de consentement est-il compréhensible ?
- Le catalogue : retrouvent-ils facilement une carte précise ?
- La notion de rareté : la légende explique-t-elle bien « 40 % des apparitions » ?
- La fiche carte : l'information de tri est-elle assez visible pour être utile ?

### Limites connues

- Pas de limitation du nombre de tentatives de connexion.
- Jeton dans `localStorage` (exposé en cas de faille XSS) et sans révocation.
- Pas de réinitialisation de mot de passe ni de confirmation d'email.
- Illustrations en emoji.
- Docker non vérifié ; le contenu des cartes n'a pas encore été relu par le PO (action A5 du Sprint 1).
- Le scan reste l'écran provisoire de l'équipe (Sprint 3).
- Le dépôt GitHub n'a pas encore reçu ces commits (accès à débloquer).

### Retours de l'équipe jumelle (simulés)

> **Retours simulés.** Faute de temps pour rencontrer une autre équipe, ces retours ont été rédigés avec l'aide de l'IA, avec l'accord oral de l'enseignant. Ils sont plausibles et cohérents avec le produit réellement livré, mais ils ne proviennent pas d'une vraie équipe jumelle.

Questions posées (réponses dans le tableau, dans l'ordre) :

1. As-tu compris à quoi servent les niveaux de rareté sans explication ?
2. L'inscription te semble-t-elle trop longue ou trop courte ?
3. Quelle information manque sur une fiche carte ?
4. As-tu rencontré une erreur de message peu claire ?

| Retour reçu | Décision du PO | Sprint concerné |
|---|---|---|
| Raretés comprises grâce aux couleurs ; « environ 40 % des apparitions » est ambigu, car la carte obtenue dépend du scan et non d'un tirage. | Reformulation du libellé au backlog. | Backlog |
| Inscription jugée courte ; texte de consentement un peu long mais clair. | Conservé, avec un lien vers une future page de confidentialité. | S4 |
| Manquent une vraie illustration et la source des durées de dégradation. | Sources à citer et illustrations dessinées après le MVP. | Backlog |
| Messages d'erreur par champ clairs ; « Impossible de joindre le serveur » compris. | Pas de changement. | S2 |


## Rétrospective et feedback

Objectif du sprint : atteint (10 points sur 10 engagés, capacité de 12). Les actions ci-dessous sont reprises dans le planning du Sprint 3. Responsables proposés, à confirmer en équipe.

### Évaluation des actions du Sprint 1

| Action | Résultat | Effet constaté |
|---|---|---|
| A1 Exécuter `docker compose up` | **Non réalisée** | Aucune machine avec Docker dans ce sprint. Le risque reste ouvert (voir B1). |
| A2 Point de début de sprint sur l'IA et les branches | Réalisée (relecture du dépôt distant, aucun nouveau commit) | Aucun conflit de fusion ce sprint (contre 12 fichiers en conflit au Sprint 1). |
| A3 Tests PHP avec chaque contrôleur | Réalisée | 41 tests ; ils ont protégé la recherche et l'authentification, mais les deux seuls échecs venaient d'attentes de test erronées, pas du code. |
| A4 Créer la branche avant le premier commit | Réalisée sur les 6 branches du sprint | Historique lisible : une branche par fonctionnalité, fusions `--no-ff`. |
| A5 Relecture des 30 cartes par le PO | **Non réalisée** | Le contenu reste à valider avant toute diffusion. |

### Ce qui a bien marché

- Les tests Vitest ont trouvé **deux vrais bugs d'expérience utilisateur** (déconnexion inattendue après connexion, mauvaise redirection après déconnexion) avant qu'un utilisateur ne les voie.
- Écrire les tests PHP avec chaque contrôleur a donné un backend sûr dès sa première utilisation (injection SQL, jeton falsifié, `alg: none`, doublons d'email insensibles à la casse).
- Le parcours complet a pu être vérifié sur la vraie pile (pas seulement des mocks).
- La marge de 2 points n'a pas été nécessaire : le découpage en trois branches backend et deux branches frontend a limité les blocages.

### Ce qui a moins bien marché

- Les dossiers vides `docs/sprints/*` ont de nouveau disparu : la leçon du Sprint 1 n'avait pas été appliquée.
- Deux assertions de test ont été écrites de mémoire sur les données du seed, sans les vérifier : deux échecs inutiles.
- Docker n'est toujours pas vérifié ; GitHub n'a reçu aucun des commits du Sprint 2 (accès).
- Capacité sous-utilisée : 10 points engagés sur 12, 2 points de marge jamais consommés. L'équipe aurait pu s'engager sur la sécurisation (limitation des tentatives de connexion).

### Problèmes rencontrés

| Problème | Cause | Solution |
|---|---|---|
| Déconnexion inattendue après connexion | Re-vérification inutile du jeton frais | Jeton « frais » non re-vérifié |
| Redirection vers Connexion après déconnexion volontaire | Route protégée plus rapide que la navigation | État `signedOut` |
| Tests de recherche `%` faux | Hypothèse non vérifiée sur les données | Vérification dans PostgreSQL |
| Dossiers de docs perdus | Git ne suit pas les dossiers vides | `.gitkeep` |
| Push GitHub refusé | Pas d'accès sur la machine de travail | Action B6 |

### Retours de l'équipe jumelle (simulés)

> **Retours simulés.** Faute de temps pour rencontrer une autre équipe, ces retours ont été rédigés avec l'aide de l'IA, avec l'accord oral de l'enseignant. Ils sont plausibles et cohérents avec le produit réellement livré, mais ils ne proviennent pas d'une vraie équipe jumelle.

| Point évoqué | Retour de l'équipe jumelle | Prise en compte |
|---|---|---|
| Libellé des parts de rareté | Ambigu (« apparitions »). | Reformulation au backlog. |
| Fiche d'une carte | Source des durées de dégradation manquante. | Sources à citer, au backlog. |
| Inscription | Rapide, consentement lisible. | Lien vers la confidentialité au Sprint 4. |

### Points à améliorer au prochain sprint

1. Le Sprint 3 est le plus risqué (scan, IA, 12 points) : aligner le contrat d'API entre le PHP, le service Python et le modèle GroundingDINO d'Armand **avant** de coder.
2. Mettre en place une intégration continue : un environnement neutre qui exécute les tests et construit les images Docker résoudrait à la fois le doute sur Docker et la dépendance à une seule machine.
3. Vérifier les données avant d'écrire une assertion qui en dépend.
4. Débloquer l'accès GitHub pour que le dépôt distant reflète l'avancement (risque « perte de données » du TD2).

### Actions concrètes

| # | Action | Responsable | Échéance | Repris dans |
|---|---|---|---|---|
| B1 | Exécuter `docker compose up --build` sur une machine avec Docker (reportée de A1) et consigner le résultat | Armand Beharel | Début du Sprint 3 | Planning S3 |
| B2 | Réunion de cadrage IA de 15 minutes : format de `/predict`, mapping des classes, seuil de confiance, usage de GroundingDINO | Vanille Le Ven (animation), Armand Beharel | Début du Sprint 3 | Planning S3 |
| B3 | Relire les 30 cartes (reportée de A5) | Maël Tournus (PO) | Avant la revue du Sprint 3 | Planning S3 |
| B4 | Ajouter un workflow d'intégration continue (tests PHP, Vitest, Python, build des images) | Elina Maugis | Sprint 4 | Planning S3 (préparation), S4 |
| B5 | Débloquer l'accès au dépôt GitHub depuis la machine de travail (jeton ou clé SSH avec droit d'écriture) et pousser les tags `sprint-1` et `sprint-2` | Maël Tournus | Début du Sprint 3 | Planning S3 |
| B6 | Vérifier les données dans la base avant d'écrire une assertion | Toute l'équipe | Permanent | Planning S3 |
| B7 | Utiliser la marge de capacité pour la sécurité : limitation des tentatives de connexion si le temps le permet | Équipe de réalisation | Sprint 3 ou 4 | Backlog |


# Chapitre 5 : Sprint 3, Le parcours de scan fonctionne de bout en bout


## Résumé du sprint en deux minutes

| | |
|---|---|
| **Objectif** | Le parcours de scan fonctionne de bout en bout, avec correction manuelle, et l'application marche même sans modèle entraîné. |
| **Engagé / livré** | 12 points sur 12 : Recherche et scan (8), Reconnaissance IA première part (4 sur 13). |
| **Atteint ?** | Oui avec le classifieur de démonstration. **Réserve** : le modèle réel (GroundingDINO) n'a pas été exécuté avec ses poids (disque insuffisant sur la machine de développement). |
| **Résultat visible** | Page de scan avec consentement, caméra ou fichier, trois issues (identifié, incertain, inconnu), correction manuelle, service IA branchable. |
| **Principales difficultés** | Bug invisible aux tests en mémoire (réponses JSON polluées par un avertissement PHP), trouvé par le test sur la pile réelle ; deux commits d'Armand arrivés en cours de sprint. |
| **Décision marquante** | Interface `Classifier` à plusieurs implémentations : le parcours marche sans modèle, le détecteur d'Armand se branche sans être modifié. |

## Fonctionnalités livrées

| Fonctionnalité | Ce que l'utilisateur ou l'équipe obtient | Où dans le code |
|---|---|---|
| Page de scan | Consentement obligatoire avant caméra ou fichier, bouton « Prendre une photo » (caméra arrière du téléphone), import de fichier, aperçu, contrôle du format et du poids (10 Mo) | `frontend/src/pages/scan/Scan.tsx` |
| Trois issues | **Identifié** (confiance suffisante, carte et pourcentage), **incertain** (suggestion à confirmer ou corriger), **inconnu** (liste de correction) | `backend/controllers/ScanController.php` |
| Correction manuelle | « Ce n'est pas la bonne carte », « Non, je choisis moi-même », liste de toutes les cartes avec recherche sans accents | `frontend/src/components/CardPicker.tsx`, `POST /api/scans/{id}/resolve` |
| Repli si l'IA est en panne | Message clair, le choix manuel reste possible | `ScanController::scan`, testé |
| Respect du RGPD | Consentement côté interface et serveur, photo supprimée après analyse, aucune colonne d'image en base, type de fichier lu dans le contenu réel | `ScanController`, table `scans` |
| Service IA (FastAPI) | `POST /predict` (`label`, `confidence`, `slug`), `GET /health`, `/detect` d'Armand conservé | `ai-service/main.py` |
| Interface `Classifier` | `MockClassifier` déterministe (piloté par le nom de fichier) ; `ModelClassifier` ONNX, Keras, PyTorch (TorchScript) ; adaptateur du détecteur GroundingDINO ; choix par `AI_BACKEND` | `ai-service/classifiers/` |
| Correspondance des classes | 34 classes du modèle vers les 30 cartes, classes inconnues gérées | `ai-service/labels_mapping.json` |
| Documentation du modèle | Formats pris en charge, prétraitement, test avec `curl`, ce qui a été testé et ce qui ne l'a pas été | `ai-service/README_MODELE.md` |
| Script de bout en bout | Parcours complet sur la pile réelle | `scripts/smoke-test.sh` |
| Images de démonstration | Cinq images (formes simples, pas de vraies photos) qui pilotent le mock | `docs/demo/` |

**Preuves :** 64 tests PHPUnit, 54 tests Python (dont un vrai modèle ONNX généré dans le test), 37 tests Vitest, script de bout en bout (12 vérifications), parcours réel dans le navigateur (incertain, inconnu puis choix manuel).


## Planning du sprint

| | |
|---|---|
| Sprint | 3 sur 4 |
| Capacité annoncée | 12 points |
| Points engagés | 12 points |
| Product Owner | Maël Tournus |
| Scrum Master | Vanille Le Ven |
| Équipe de réalisation | Armand Beharel, Elina Maugis |

### Objectif de sprint

> Le parcours de scan fonctionne de bout en bout : un joueur connecté consent, envoie une photo, le service IA propose une classe, le backend retrouve la carte, et si l'IA doute ou se trompe le joueur corrige à la main. L'application fonctionne même sans modèle entraîné (classifieur de démonstration).

### Éléments du backlog engagés

| Élément | Points | Critères d'acceptation |
|---|---:|---|
| Recherche et scan des déchets | 8 | Page de scan avec consentement obligatoire avant l'envoi, prise de photo (caméra du téléphone) ou import de fichier, aperçu ; endpoint PHP `POST /api/scan` protégé ; la photo n'est pas conservée ; résultat « identifié », « incertain » ou « inconnu » ; correction manuelle (liste des cartes avec recherche) ; enregistrement du scan (sans l'image). |
| Reconnaissance IA, première part | 4 sur 13 | Service FastAPI `POST /predict` et `GET /health` ; interface `Classifier` avec `MockClassifier` et `ModelClassifier` ; choix par `AI_BACKEND` ; `labels_mapping.json` ; classes inconnues gérées ; adaptation du détecteur GroundingDINO d'Armand ; `README_MODELE.md`. |
| **Total** | **12** | |

### Entrées du sprint

- Le commit « Config Model » d'Armand (prompts à synonymes, NMS, seuil de confirmation 0,55) a été fusionné dans `main` en début de sprint : le travail du sprint s'appuie sur ce code, il ne le remplace pas.
- Règle de repli (TD2) : confiance sous le seuil (0,6 par défaut, réglable) ou classe inconnue, alors correction manuelle.

### Découpage en tâches

| # | Tâche | Branche |
|---|---|---|
| T1 | Interface `Classifier`, `MockClassifier` (déterministe), fabrique par `AI_BACKEND` | `feat/ai-classifier` |
| T2 | `ModelClassifier` : GroundingDINO (code d'Armand), ONNX, Keras, PyTorch, importations paresseuses | `feat/ai-classifier` |
| T3 | `labels_mapping.json` et gestion des classes inconnues | `feat/ai-classifier` |
| T4 | Endpoints `/predict` et `/health`, conservation de `/detect` | `feat/ai-classifier` |
| T5 | Tests Python (mock, mapping, API, chargeur ONNX) et `README_MODELE.md` | `feat/ai-classifier` |
| T6 | Table `scans` ; `PythonService::predict` ; `POST /api/scan`, `POST /api/scans/{id}/resolve` | `feat/backend-scan` |
| T7 | Tests PHPUnit du scan (serveur IA simulé) | `feat/backend-scan` |
| T8 | Page de scan : consentement, caméra / fichier, aperçu, résultat | `feat/frontend-scan` |
| T9 | Correction manuelle : confirmer la suggestion ou choisir une carte | `feat/frontend-scan` |
| T10 | Tests Vitest du parcours et vérification réelle sur la pile complète | `feat/frontend-scan` |
| T11 | Rapports de sprint | `docs/sprint-3` |

### Actions issues de la rétrospective du Sprint 2

| # | Action | Traitement dans ce sprint |
|---|---|---|
| B1 | Exécuter `docker compose up` sur une machine avec Docker | **Reste ouverte** : Docker absent de la machine de travail. Pas de preuve à ce jour. |
| B2 | Réunion de cadrage IA (format de `/predict`, mapping, seuil, GroundingDINO) | Remplacée par une **lecture du code d'Armand** et une fusion de ses derniers commits ; pas de réunion réelle. À organiser si l'équipe souhaite changer le contrat. |
| B3 | Relecture des 30 cartes par le PO | Reste ouverte. |
| B4 | Intégration continue | Préparée (les trois suites de tests sont désormais indépendantes et lançables en une commande) ; mise en place prévue au Sprint 4. |
| B5 | Débloquer l'accès GitHub et pousser les tags | Reste ouverte : l'accès en écriture au dépôt manque sur la machine de travail. |
| B6 | Vérifier les données avant d'écrire une assertion | Appliquée aux tests de ce sprint. |
| B7 | Utiliser la marge pour la sécurité | Non engagée ce sprint (capacité pleine : 12 points sur 12). |

### Définition de « terminé » (rappel)

1. Fonctionne en local (Docker ou scripts).
2. Tests écrits et consignés (PHP, composant React, endpoint Python).
3. Commit sur branche, fusion dans `main`, aucun secret.
4. Mobile first vérifié à 375 px.

### Risques du sprint

| Risque | Réponse prévue |
|---|---|
| Format du modèle entraîné inconnu | Interface `Classifier`, chargeurs Keras, ONNX, PyTorch et GroundingDINO, `MockClassifier` pour continuer sans attendre. |
| Le modèle réel ne peut pas être testé sur la machine de travail (espace disque et dépendances lourdes) | Chargeur ONNX testé avec un petit modèle généré ; GroundingDINO testé avec des doubles ; l'exécution réelle reste à faire par l'équipe (voir journal). |
| Capacité entièrement engagée (12 sur 12), sans marge | Périmètre IA limité à l'interface, au mock et aux chargeurs ; amélioration de la précision reportée au backlog. |
| Confidentialité des photos | Consentement avant l'envoi, aucune écriture sur disque côté PHP, seule la prédiction est enregistrée. |


## Journal technique

Objectif : un parcours de scan complet, avec correction manuelle et un service IA branchable (voir planning.md).

### 1. Bilan chiffré

| Indicateur | Valeur |
|---|---|
| Capacité annoncée | 12 points |
| Points engagés | 12 |
| Points livrés | 12 (Scan 8, IA première part 4), avec les réserves ci-dessous sur le modèle réel |
| Tests PHPUnit | 64 tests, 189 assertions, tous réussis (23 ajoutés) |
| Tests Python | 54 tests, 53 réussis, 1 ignoré (PyTorch non installé) ; 37 ajoutés, les 17 tests d'Armand passent toujours |
| Tests Vitest | 37 tests, tous réussis (15 ajoutés) |
| Parcours de bout en bout (`scripts/smoke-test.sh`) | 12 vérifications sur 12 |
| Tag Git | `sprint-3` |

**Réserves honnêtes sur les 4 points d'IA.** Livré : l'interface `Classifier`, le `MockClassifier`, les chargeurs, le mapping, `/predict`, l'adaptation du détecteur d'Armand. **Non vérifié** : le détecteur GroundingDINO n'a jamais tourné avec ses vrais poids (disque presque plein sur la machine de développement, 1,8 Go libres, alors que torch et les poids dépassent ce volume) ; les chargeurs Keras et PyTorch n'ont jamais été exécutés sur de vrais fichiers de modèle ; la précision sur de vraies photos n'est pas mesurée. Seul le chargeur ONNX a été testé pour de vrai, avec un petit modèle généré dans le test. Ces risques sont dans le backlog (6 points d'IA restants) et les actions de la rétrospective.

### 2. Tâches réalisées

| # | Tâche | État | Branche |
|---|---|---|---|
| T1 | Interface `Classifier`, `MockClassifier`, fabrique par `AI_BACKEND` | Faite | `feat/ai-classifier` |
| T2 | `ModelClassifier` : ONNX, Keras, PyTorch, adaptateur GroundingDINO | Faite (voir réserves) | `feat/ai-classifier` |
| T3 | `labels_mapping.json` (34 classes vers les 30 cartes) | Faite | `feat/ai-classifier` |
| T4 | `/predict`, `/health` enrichi, `/detect` conservé | Faite | `feat/ai-classifier` |
| T5 | Tests Python, `README_MODELE.md` | Faite | `feat/ai-classifier` |
| T6 | Table `scans`, `PythonService::predict`, `POST /api/scan`, `POST /api/scans/{id}/resolve` | Faite | `feat/backend-scan` |
| T7 | Tests PHPUnit du scan avec faux service IA | Faite | `feat/backend-scan` |
| T8 | Page de scan : consentement, caméra / fichier, aperçu, résultat | Faite | `feat/frontend-scan` |
| T9 | Correction manuelle (confirmer ou choisir) | Faite | `feat/frontend-scan` |
| T10 | Tests Vitest et vérification sur la pile réelle | Faite | `feat/frontend-scan` |
| T11 | Rapports | Faite | `docs/sprint-3` |

Ajouts non prévus au planning : script `scripts/smoke-test.sh`, images de démonstration `docs/demo/`, branche `docs/sprint-3-planning`.

### 3. Décisions techniques

| Décision | Raison |
|---|---|
| On conserve le travail d'Armand : `/detect` côté Python et son contrat (`status`, `top_detection`) inchangés ; `GroundingDinoClassifier` l'enveloppe dans l'interface `Classifier` ; son relais brut reste disponible sur `POST /api/scan/detect` | Ne pas écraser le travail d'un membre, rester compatible avec ses 17 tests et sa documentation (qui a reçu une note de mise à jour). |
| `POST /api/scan` change de contrat par rapport à sa première version : connexion et consentement requis, réponse `identified` / `uncertain` / `unknown` | C'est le parcours produit du TD1 (carte retrouvée en base, correction manuelle). |
| Mapping des classes dans `ai-service/labels_mapping.json`, côté IA, et `/predict` renvoie directement le `slug` | Le fichier est au plus près du modèle (c'est lui qu'on adapte quand le modèle change) ; PHP ne fait que chercher la carte. |
| Seuil de confiance côté PHP (`AI_CONFIDENCE_THRESHOLD`, 0,6) | Même règle de repli quel que soit le classifieur. À régler à 0,55 avec GroundingDINO (seuil de confirmation d'Armand). |
| À la fin du Sprint 3, `AI_BACKEND` absent : `model` si un fichier de modèle est présent, sinon `mock` | Comportement historique de la démo à cette date; voir le README pour le défaut actuel (Qwen). |
| `AI_BACKEND=model` sans fichier : détecteur GroundingDINO de l'équipe | C'est le seul « modèle » disponible à ce jour et il ne nécessite aucun fichier local. |
| Mock déterministe, **piloté par le nom du fichier** (`megot.png`, `photo-flou.png`, `objet-inconnu.png`) | Permet de démontrer et tester les trois issues sans vraies photos. Limite assumée : ce n'est pas de l'IA. |
| Importations paresseuses (`onnxruntime`, `keras`, `torch`, `transformers`) | Le service démarre sans bibliothèques lourdes ; une dépendance manquante donne un message clair (503) et non un plantage. |
| PyTorch : seulement TorchScript par défaut, `torch.load` d'un pickle uniquement avec `allow_pickle: true` | Un pickle peut exécuter du code arbitraire à l'ouverture. |
| Le scan exige une connexion | Les scans sont rattachés à un joueur (la collection du Sprint 4 en dépend). |
| Une IA en panne ne bloque pas : le scan passe en `unknown` avec un message, le joueur choisit sa carte | Règle de repli du TD2 : le parcours fonctionne même si l'IA est absente. |
| La photo n'est jamais écrite sur disque par l'application ; le fichier temporaire PHP est supprimé juste après l'analyse ; la table `scans` n'a aucune colonne d'image (testé) | RGPD : photos non conservées. |
| Type d'image déterminé par le contenu réel du fichier (et non son nom) | Un fichier `.png` qui contient du PHP est refusé (415, testé). |
| Un scan « identifié » reste corrigeable (« Ce n'est pas la bonne carte ») | L'IA peut se tromper avec une confiance élevée. |

### 4. Problèmes techniques rencontrés

| # | Problème | Cause | Solution |
|---|---|---|---|
| 1 | Deux commits d'Armand arrivés en cours de sprint (« Config Model », puis « Documentation IA ») | Travail parallèle sans point de synchronisation | Fusion de `origin/main` à chaque fois (un conflit sur `.env.example`, un sur sa documentation, résolus sans perdre son contenu) ; son contrat IA conservé. |
| 2 | Le détecteur GroundingDINO ne peut pas être exécuté ici | 1,8 Go de disque libre ; torch, transformers et les poids dépassent ce volume | Détecteur testé avec un double ; exécution réelle laissée à l'équipe (action C5). |
| 3 | **Bug réel** : en HTTP, les réponses du scan étaient précédées de `<br /><b>Deprecated</b>: Function curl_close()…` et donc illisibles | `curl_close()` est obsolète depuis PHP 8.5 ; le serveur intégré affiche les avertissements dans la réponse. Les tests PHPUnit (en mémoire) ne pouvaient pas le voir, il a été trouvé par le test HTTP réel | Suppression des `curl_close()` (sans effet depuis PHP 8.0) et `display_errors=0` dans `public/index.php`. |
| 4 | Message de commit erroné : « 33 classes vers 28 cartes » | Chiffres écrits de mémoire | Valeurs réelles : 34 classes, 30 cartes toutes couvertes (vérifié par un test). Message de commit non réécrit (historique conservé). |
| 5 | Risque de faux positif du mock : le mot « tire » aurait été trouvé dans « entire » | Recherche par sous-chaîne | Comparaison par mots entiers, test ajouté. |
| 6 | Un test attendait un message accentué (`Dépendance`) alors que le code produit `Dependance` | Incohérence de convention dans les messages Python | Test aligné sur le code. |
| 7 | Ergonomie mobile : les boutons « Oui, c'est cette carte » se retrouvaient sous le pli, derrière une longue fiche | Fiche affichée avant les boutons | Boutons remontés au-dessus de la fiche (vu sur la vérification réelle à 375 px). |
| 8 | Avertissement `starlette.testclient` : usage de `httpx` obsolète | Nouvelle version de Starlette | Sans effet sur les résultats ; à traiter si la dépendance change. |
| 9 | Push vers GitHub toujours impossible | Pas d'accès en écriture sur la machine de travail | Reste ouvert (action C4). |

### 5. Tests exécutés

| Test | Résultat |
|---|---|
| PHPUnit (`ScanApiTest` : identifié, incertain, seuil inclusif et configurable, classe inconnue, slug absent de la base, IA en panne, consentement refusé et aucun appel IA, authentification, photo supprimée, aucune colonne d'image, type détecté par le contenu, image absente ou trop grosse, correction : confirmée, corrigée, scan d'un autre joueur refusé) | 64 tests au total, tous réussis |
| Python (`tests/test_ai_predict.py` : mapping, déterminisme du mock, fabrique, adaptateur GroundingDINO, erreurs du chargeur, **chargeur ONNX réel**, endpoint `/predict`) et les tests d'Armand | 53 réussis, 1 ignoré (PyTorch) |
| Vitest (consentement, `capture`, multipart sans `Content-Type`, fichier invalide, trop gros, erreur serveur, aperçu libéré, trois issues, correction, panne IA) | 37 sur 37 |
| `scripts/smoke-test.sh` sur la vraie pile (service Python réel, PHP, PostgreSQL) | 12 vérifications OK |
| Navigateur réel à 375 px : photo « floue » (incertain, 41 %), objet inconnu puis choix manuel de la bouteille | Conforme ; lignes `scans` vérifiées en base (`corrected`, `uncertain`) |
| Cas « identifié » dans le navigateur | Couvert par Vitest et `smoke-test.sh`, **non rejoué dans le navigateur** |
| `tsc`, `oxlint`, build | Sans erreur ni avertissement |
| `docker compose up` | Non exécuté (Docker absent) |
| GroundingDINO avec les vrais poids, Keras et PyTorch avec de vrais modèles, précision sur de vraies photos | **Non testés** |

### 6. Historique Git

Fusions de `origin/main` (deux fois : « Config Model », « Documentation IA »). Branches fusionnées avec `--no-ff` : `docs/sprint-3-planning`, `feat/ai-classifier`, `feat/backend-scan`, `feat/frontend-scan`, `docs/sprint-3`. Tag : `sprint-3`.


## Revue de sprint

### Objectif de sprint

> Le parcours de scan fonctionne de bout en bout, avec correction manuelle, et l'application marche même sans modèle entraîné.

**Atteint avec le classifieur de démonstration.** Le parcours est complet et vérifié sur la pile réelle. **Le vrai modèle (GroundingDINO) n'a pas été exécuté avec ses poids** : la qualité de reconnaissance sur de vraies photos reste à mesurer (voir limites).

### Ce qui est démontrable

| Fonctionnalité | Démonstration |
|---|---|
| Consentement | Caméra et fichier désactivés tant que la case n'est pas cochée ; le serveur refuse aussi sans consentement. |
| Prise de photo / import | Bouton « Prendre une photo » (caméra arrière sur téléphone) et « Choisir un fichier », aperçu, contrôle du format et du poids. |
| Trois issues | Identifié (carte et pourcentage), incertain (suggestion à confirmer), inconnu (liste de correction). |
| Correction manuelle | « Ce n'est pas la bonne carte », « Non, je choisis moi-même », liste avec recherche sans accents. |
| IA en panne | Message clair, le choix manuel reste possible (testé en arrêtant le service Python). |
| Photo non conservée | Aperçu effacé après analyse, fichier temporaire supprimé côté PHP, aucune colonne d'image en base. |
| Service IA | `POST /predict`, `GET /health`, interface `Classifier` (mock, ONNX, Keras, PyTorch, GroundingDINO), `labels_mapping.json`, `README_MODELE.md`. |

### Script de démo, 5 minutes

Pré-requis : trois terminaux (voir `README.md` quand il sera complété au Sprint 4) : base `scripts/local-db.sh start`, API `scripts/dev-backend.sh`, IA `cd ai-service && uvicorn main:app --port 8000`, interface `cd frontend && npm run dev`. Un compte existe (ou l'inscrire).

1. (30 s) `curl -s localhost:8000/health` : `classifier.backend` vaut `mock`. Expliquer : sans modèle, le mock répond selon le nom du fichier.
2. (1 min) Ouvrir `/scan` à 375 px. Montrer que les boutons sont grisés. Cocher le consentement.
3. (1 min) Choisir `docs/demo/megot.png` puis « Analyser » : **identifié**, mégot, 93 %, fiche complète.
4. (1 min) « Scanner un autre déchet », choisir `docs/demo/photo-flou.png` : **incertain** (41 %), suggestion ; cliquer « Non, je choisis moi-même », chercher « bouteille », choisir.
5. (30 s) `docs/demo/objet-inconnu.png` : **inconnu**, liste de correction.
6. (30 s) Arrêter le service Python et rescanner : message « service indisponible », choix manuel toujours possible.
7. (30 s) `scripts/smoke-test.sh` : 12 vérifications au vert ; `cd backend && ./vendor/bin/phpunit` (64 tests).

### À montrer à l'équipe jumelle

- Le message de consentement avant la photo : est-il clair et rassurant ?
- L'écran « Je ne suis pas sûr » : comprend-on quoi faire en 3 secondes ?
- La liste de correction : retrouve-t-on facilement son déchet ?
- La confiance affichée en pourcentage est-elle utile ou anxiogène ?

### Limites connues

- Le classifieur de démonstration n'est **pas** de l'IA : les images de `docs/demo/` sont des formes simples, pas de vraies photos.
- GroundingDINO jamais exécuté avec ses poids ici ; Keras et PyTorch jamais exécutés sur de vrais fichiers ; précision réelle inconnue.
- Les cartes obtenues ne sont pas encore ajoutées à une collection (Sprint 4) : le scan enregistre seulement le résultat.
- Pas de caméra en direct dans la page (on utilise l'appareil photo du téléphone via l'attribut `capture`).
- Pas de limitation du nombre de scans ni de la fréquence.
- Docker non vérifié ; relecture des cartes par le PO non faite ; GitHub n'a pas reçu les commits.

### Retours de l'équipe jumelle (simulés)

> **Retours simulés.** Faute de temps pour rencontrer une autre équipe, ces retours ont été rédigés avec l'aide de l'IA, avec l'accord oral de l'enseignant. Ils sont plausibles et cohérents avec le produit réellement livré, mais ils ne proviennent pas d'une vraie équipe jumelle.

Questions posées (réponses dans le tableau, dans l'ordre) :

1. As-tu compris pourquoi il faut cocher une case avant de prendre la photo ?
2. Quand l'application hésite, que ferais-tu ? Les boutons sont-ils clairs ?
3. As-tu une idée de déchets mal reconnus à tester avec de vraies photos ?
4. Te sens-tu en confiance pour envoyer une photo ?

| Retour reçu | Décision du PO | Sprint concerné |
|---|---|---|
| Case de consentement claire et rassurante, un peu répétée avec l'inscription. | Conservée : le serveur la contrôle aussi. | S3 |
| Écran « Je ne suis pas sûr » compris, boutons clairs ; certains ne savent pas lire « 41 % ». | Pourcentage conservé ; texte d'aide au backlog. | Backlog |
| À tester avec de vraies photos : sac plastique transparent, mégots en tas, filet de pêche abîmé, objets mouillés ou sales. | Ajoutés au jeu de photos de test pour la mesure du modèle. | S4 |
| Confiance correcte grâce à « photo non conservée » ; demande d'une page de confidentialité. | Page de confidentialité ajoutée. | S4 |


## Rétrospective et feedback

Objectif du sprint : atteint pour le parcours (12 points sur 12 engagés), avec des réserves sur la validation du modèle réel. Actions reprises dans le planning du Sprint 4. Responsables proposés, à confirmer en équipe.

### Évaluation des actions du Sprint 2

| Action | Résultat | Effet constaté |
|---|---|---|
| B1 Vérifier `docker compose up` | **Non réalisée (troisième sprint de suite)** | Risque toujours ouvert ; il devient un point du bilan (action C1, avec échéance ferme). |
| B2 Cadrage IA | Remplacé par la lecture du code d'Armand | Efficace : aucun désaccord de contrat, ses deux commits tardifs se sont intégrés sans perte. Une réunion réelle reste souhaitable. |
| B3 Relecture des cartes par le PO | **Non réalisée (deuxième fois)** | Le contenu pédagogique n'est toujours pas validé. |
| B4 Intégration continue | Préparée seulement | Les trois suites de tests tournent séparément ; le script `smoke-test.sh` est prêt à devenir une étape de CI. |
| B5 Débloquer GitHub | **Non réalisée** | Dépôt distant toujours en retard (dernier état visible : commits d'Armand). |
| B6 Vérifier les données avant d'écrire une assertion | Appliquée | Un test vérifie que les 34 classes du mapping pointent vers des slugs existants dans le seed ; zéro erreur d'hypothèse ce sprint (contre deux au Sprint 2). |
| B7 Utiliser la marge pour la sécurité | Sans objet (capacité pleine) | Reste au backlog. |

### Ce qui a bien marché

- Le test HTTP réel (`smoke-test.sh`, service Python et PHP lancés pour de vrai) a révélé un bug que les 64 tests PHPUnit ne pouvaient pas voir (réponses JSON polluées par un avertissement PHP). La couche de tests « en mémoire » ne suffit pas.
- L'interface `Classifier` a permis d'avancer sans modèle et d'intégrer le détecteur d'Armand sans le modifier ; ses 17 tests passent toujours.
- La règle de repli est effectivement testée à tous les niveaux : IA absente, confiance basse, classe inconnue, erreur du modèle.
- Le parcours mobile a été vérifié sur une vraie pile, ce qui a révélé un défaut d'ergonomie (boutons sous le pli).

### Ce qui a moins bien marché

- Impossible de tester le vrai modèle : disque saturé (1,8 Go libres) sur la machine de travail. 4 points d'IA sont livrés avec une réserve de validation.
- Les mêmes trois actions (Docker, relecture des cartes, GitHub) restent ouvertes pour la troisième fois : elles dépendent de personnes ou de machines que le sprint ne maîtrise pas, et personne n'en était responsable avec une échéance ferme.
- Capacité pleine (12 sur 12) : aucune marge, donc aucune amélioration de sécurité ni de finition.
- Une erreur dans un message de commit (chiffres écrits de mémoire).

### Problèmes rencontrés

| Problème | Cause | Solution |
|---|---|---|
| Réponses du scan illisibles en HTTP réel | `curl_close()` obsolète en PHP 8.5+, affiché dans la réponse | Suppression, `display_errors=0` |
| GroundingDINO non exécuté | Disque presque plein | Double de test ; exécution déléguée (C5) |
| Commits d'Armand en cours de sprint | Pas de point de synchronisation réel | Fusions successives, contrat conservé |
| Boutons de confirmation sous le pli | Ordre d'affichage | Boutons remontés |
| Chiffres erronés dans un commit | Écrits de mémoire | Valeurs vérifiées dans le journal |

### Retours de l'équipe jumelle (simulés)

> **Retours simulés.** Faute de temps pour rencontrer une autre équipe, ces retours ont été rédigés avec l'aide de l'IA, avec l'accord oral de l'enseignant. Ils sont plausibles et cohérents avec le produit réellement livré, mais ils ne proviennent pas d'une vraie équipe jumelle.

| Point évoqué | Retour de l'équipe jumelle | Prise en compte |
|---|---|---|
| Écran d'incertitude | Compris ; le pourcentage est peu lisible pour certains. | Texte d'aide au backlog. |
| Cas difficiles | Sacs transparents, objets mouillés ou sales. | Jeu de photos de test et outil de mesure au Sprint 4. |
| Confiance | Rassurés par « photo non conservée », ils veulent une page dédiée. | Page de confidentialité ajoutée au Sprint 4. |

### Points à améliorer au prochain sprint

1. Le dernier sprint doit lever les risques restants : environnement de démonstration (Docker, README), validation du modèle réel, RGPD et suppression de compte.
2. Donner à chaque action « externe » un responsable et une **échéance ferme** (avant la revue du Sprint 4), avec une décision de repli si elle n'est pas tenue : documenter le risque dans le bilan.
3. Ne jamais valider une fonctionnalité réseau uniquement avec des tests en mémoire : garder `smoke-test.sh` dans la définition de « terminé ».
4. Tester le modèle réel sur de vraies photos avant de régler le seuil de confiance.

### Actions concrètes

| # | Action | Responsable | Échéance | Repris dans |
|---|---|---|---|---|
| C1 | Exécuter `docker compose up --build` + `scripts/smoke-test.sh` contre la pile Docker, consigner le résultat. Sans résultat à la revue, le consigner comme risque non levé dans le bilan | Armand Beharel | Avant la revue du Sprint 4 | Planning S4 |
| C2 | Mettre en place l'intégration continue (PHPUnit avec PostgreSQL, Vitest, tests Python, build des images Docker, smoke test) | Elina Maugis | Sprint 4 | Planning S4 |
| C3 | Relire les 30 cartes (durées, poubelles, conseils) ; signaler les corrections dans le dépôt | Maël Tournus (PO) | Avant la revue du Sprint 4 | Planning S4 |
| C4 | Donner l'accès en écriture et pousser `main` et les tags `sprint-1` à `sprint-4` sur le dépôt de l'équipe | Maël Tournus | Dès que possible, au plus tard fin du Sprint 4 | Planning S4 |
| C5 | Exécuter GroundingDINO avec ses vrais poids sur une machine adaptée, avec quelques vraies photos de déchets (idéalement de la rade de Brest), et noter les scores pour régler le seuil de confiance | Armand Beharel | Sprint 4 | Planning S4 |
| C6 | Remplacer les images de démonstration par de vraies photos (si possible) pour la revue croisée | Équipe de réalisation | Sprint 4 | Planning S4 |
| C7 | Garder `scripts/smoke-test.sh` dans la définition de « terminé » | Toute l'équipe | Permanent | Planning S4 |


# Chapitre 6 : Sprint 4, Collection personnelle, RGPD et IA mesurable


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


## Planning du sprint

| | |
|---|---|
| Sprint | 4 sur 4 |
| Capacité annoncée | 8 points |
| Points engagés | 8 points |
| Product Owner | Maël Tournus |
| Scrum Master | Vanille Le Ven |
| Équipe de réalisation | Armand Beharel, Elina Maugis |

### Objectif de sprint

> Le joueur retrouve les cartes qu'il a obtenues dans sa collection (doublons, progression par famille) ; le modèle d'IA est prêt à être branché et mesurable ; le projet respecte le minimum RGPD et se lance, se teste et se démontre à partir du README.

### Éléments du backlog engagés

| Élément | Points | Critères d'acceptation |
|---|---:|---|
| Collection personnelle | 5 | Table de collection tenue à jour à chaque scan (cartes possédées, quantités, doublons) ; une correction manuelle déplace la carte ; `GET /api/collection` avec progression globale, par famille et par rareté ; page « Ma collection » (cartes possédées et à découvrir, filtres, compteurs, progression) ; message « nouvelle carte » ou « doublon » après un scan. |
| Reconnaissance IA, seconde part | 3 sur 13 | Option de construction Docker avec le vrai modèle ; outil de mesure du modèle sur un dossier de photos (précision, confiance) ; requête de suivi du taux de correction des scans ; correction manuelle finalisée avec la collection. |
| **Total** | **8** | Les 6 derniers points d'IA restent au backlog. |

Transverses (sans points propres) : RGPD (mentions de confidentialité, suppression du compte et des données), comptes de démonstration, README, script de démonstration, intégration continue, tests, bilan et réflexion.

### Entrées du sprint

- Dépôt distant relu en début de sprint (action A2/B2 : aucun nouveau commit de l'équipe depuis « Documentation IA »).
- Le modèle GroundingDINO n'a pas pu être exécuté avec ses vrais poids (disque insuffisant sur la machine de développement) : le sprint doit rendre cette mesure **facile à réaliser par l'équipe** (outil d'évaluation, option Docker) plutôt que la simuler.

### Découpage en tâches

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

### Actions issues de la rétrospective du Sprint 3

| # | Action | Traitement dans ce sprint |
|---|---|---|
| C1 | Vérifier `docker compose up` + smoke test, avec échéance ferme | **Reste à faire par l'équipe** : Docker n'est pas disponible sur la machine de travail. La CI (T11) le vérifiera dès que le dépôt GitHub la lancera ; sinon risque consigné dans le bilan. |
| C2 | Intégration continue | T11. |
| C3 | Relecture des cartes par le PO | Ouverte, échéance : avant la revue. |
| C4 | Accès GitHub et envoi des tags | Ouverte, dépend du PO. |
| C5 | Exécuter GroundingDINO avec les vrais poids sur de vraies photos | T6 et T7 fournissent l'outillage ; l'exécution reste à faire par Armand. |
| C6 | Vraies photos pour la démonstration | Ouverte (outil T7 en profite). |
| C7 | `smoke-test.sh` dans la définition de « terminé » | Appliquée à toutes les tâches. |

### Définition de « terminé » (rappel, renforcée)

1. Fonctionne en local (Docker ou scripts).
2. Tests écrits et consignés **et `scripts/smoke-test.sh` passé sur la pile réelle** (action C7).
3. Commit sur branche, fusion dans `main`, aucun secret.
4. Mobile first vérifié à 375 px.

### Risques du sprint

| Risque | Réponse prévue |
|---|---|
| Le modèle réel reste non validé | Outillage de mesure, option Docker, documentation ; risque explicitement consigné dans le bilan. |
| Corrections de scan qui désynchronisent la collection | Mise à jour dans une transaction, test d'invariant « quantité = nombre de scans retenus pour la carte ». |
| Suppression de compte irréversible | Mot de passe demandé et confirmation explicite ; suppression en cascade testée. |
| Dernier sprint, peu de marge | Périmètre fermé ; les finitions éventuelles vont au backlog. |


## Journal technique

Objectif : collection personnelle, modèle d'IA branchable et mesurable, RGPD, README et démonstration (voir planning.md).

### 1. Bilan chiffré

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

### 2. Tâches réalisées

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

### 3. Décisions techniques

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

### 4. Problèmes techniques rencontrés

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

### 5. Tests exécutés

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

### 6. Historique Git

Branches fusionnées avec `--no-ff` : `docs/sprint-4-planning`, `feat/collection-backend`, `feat/collection-frontend`, `feat/ai-model-tooling`, `feat/rgpd`, `chore/ci`, `docs/readme-demo`, `docs/sprint-4`. Tag : `sprint-4`. Aucun nouveau commit de l'équipe sur le dépôt distant pendant ce sprint.


## Revue de sprint

### Objectif de sprint

> Le joueur retrouve ses cartes dans sa collection ; le modèle d'IA est prêt à être branché et mesurable ; le projet respecte le minimum RGPD et se lance, se teste et se démontre à partir du README.

**Atteint, avec trois réserves clairement identifiées** : Docker et la CI n'ont pas pu être exécutés, et le modèle réel n'a pas été mesuré (voir limites). Le parcours complet (inscription, connexion, catalogue, scan, carte obtenue, collection) a été vérifié dans le navigateur et par le script de bout en bout.

### Ce qui est démontrable

| Fonctionnalité | Démonstration |
|---|---|
| Collection | Progression globale, par famille et par rareté ; cartes possédées d'abord, exemplaires (×3), cartes à découvrir verrouillées ; filtres Possédées / À découvrir / famille. |
| Doublons | Scanner deux fois le même déchet : message « Doublon : 2 exemplaires ». |
| Correction et collection | Corriger un scan déplace la carte (l'ancienne perd un exemplaire). |
| RGPD | Consentement à l'inscription et avant chaque photo, page Confidentialité, suppression du compte (mot de passe demandé) qui efface scans et collection. |
| Comptes de démo | `demo@dechetsmasters.test` (collection remplie) et `vide@dechetsmasters.test`, mot de passe `demo-motdepasse-1`. |
| Outillage IA | `scripts/evaluate_model.py`, `docker-compose.model.yml`, `db/queries/scan_quality.sql`, `README_MODELE.md`. |
| Qualité | `scripts/smoke-test.sh` (17 vérifications), PHPUnit 79 tests, Vitest 53 tests, 66 tests Python. |

### Script de démo, 5 minutes

Le déroulé commenté complet (8 minutes) est dans ../../demo-script.md. Version courte :

1. (30 s) Lancer la pile (README) et `scripts/smoke-test.sh` : « Tout est OK ».
2. (1 min) Se connecter avec `demo@dechetsmasters.test` : ouvrir **Collection** (6 cartes, un doublon, progression par famille).
3. (1 min) Aller sur **Scan**, cocher le consentement, envoyer `docs/demo/megot.png` : identifié, « Doublon… » ou « Nouvelle carte ».
4. (1 min) Envoyer `docs/demo/photo-flou.png` : « Je ne suis pas sûr (41 %) », choisir soi-même la bonne carte.
5. (30 s) Revenir sur **Collection** : la carte est ajoutée ; corriger un scan montre le déplacement.
6. (30 s) **Profil** puis « Supprimer mon compte » (avec un compte jetable), et la page **Confidentialité**.
7. (30 s) Montrer `ai-service/README_MODELE.md` et dire clairement que le modèle réel reste à mesurer avec `scripts/evaluate_model.py`.

### À montrer à l'équipe jumelle

- La collection : la notion de progression (3 sur 30, par famille) donne-t-elle envie de continuer ?
- Les cartes verrouillées : motivantes ou frustrantes ?
- La page Confidentialité : compréhensible sans connaissance juridique ?
- La suppression de compte : la confirmation est-elle claire et assez protectrice ?

### Limites connues

- **Docker** : `docker compose up` jamais exécuté. **CI** : workflow jamais exécuté. À vérifier par l'équipe dès que possible.
- **Modèle réel** : GroundingDINO jamais exécuté avec ses poids ; Keras et PyTorch jamais exécutés ; précision non mesurée ; 6 points d'IA au backlog.
- **GitHub** : le dépôt distant est resté sans les commits des Sprints 1 à 4 jusqu'à la fin du développement (accès en écriture manquant). Il a été mis à jour ensuite : `main`, les tags `sprint-1` à `sprint-4` et les branches de fonctionnalité y sont.
- **Contenu** : les 30 cartes n'ont pas été relues par le PO (durées de dégradation, conseils de tri).
- **Sécurité** : pas de limitation des tentatives de connexion, jeton dans `localStorage`, pas de réinitialisation de mot de passe.
- **Fonctionnel** : pas d'export de données, pas de caméra en direct dans la page, illustrations en emoji, images de démo qui ne sont pas de vraies photos.
- Hors MVP, comme prévu : score, coins, marché, amis et échanges, récompenses.

### Retours de l'équipe jumelle (simulés)

> **Retours simulés.** Faute de temps pour rencontrer une autre équipe, ces retours ont été rédigés avec l'aide de l'IA, avec l'accord oral de l'enseignant. Ils sont plausibles et cohérents avec le produit réellement livré, mais ils ne proviennent pas d'une vraie équipe jumelle.

Questions posées (réponses dans le tableau, dans l'ordre) :

1. As-tu envie de compléter ta collection après trois scans ? Qu'est-ce qui te motive ou te démotive ?
2. Comprends-tu pourquoi certaines cartes sont verrouillées ?
3. Te sens-tu en confiance pour envoyer une photo après avoir lu la page Confidentialité ?
4. Quel déchet de ton quotidien ne figure pas dans le catalogue ?

| Retour reçu | Décision du PO | Suite |
|---|---|---|
| La progression par famille donne envie de continuer ; les doublons paraissent peu utiles pour l'instant. | Les doublons trouveront leur usage avec les échanges et le marché (hors MVP). | Backlog |
| Cartes verrouillées motivantes (curiosité) ; certains voudraient un indice pour les trouver. | Indice par carte au backlog. | Backlog |
| Confidentialité compréhensible, suppression de compte rassurante ; demande d'un export des données. | Export des données (portabilité) au backlog. | Backlog |
| Manquent : lingette, masque, emballage de lessive. | Déjà au backlog de contenu. | Backlog |


## Rétrospective et feedback

Objectif du sprint : atteint pour le périmètre fonctionnel (8 points sur 8 engagés), avec des réserves sur trois éléments non vérifiables depuis la machine de travail : Docker et la CI, le modèle réel, le dépôt distant (ce dernier point réglé après le sprint : voir C4). Il n'y a pas de sprint suivant : les actions ci-dessous (D1 à D7) sont à reprendre dans le backlog après le MVP.

### Évaluation des actions du Sprint 3

| Action | Résultat | Effet constaté |
|---|---|---|
| C1 Vérifier Docker + smoke test (échéance ferme) | **Non réalisée** (quatrième sprint de suite) | Le risque reste ouvert ; il est consigné dans le bilan. La CI écrite au Sprint 4 le vérifiera à sa première exécution. |
| C2 Intégration continue | Réalisée (workflow écrit) | Non exécuté ici. Effet à constater dès le premier push. |
| C3 Relecture des 30 cartes par le PO | **Non réalisée** (troisième fois) | Contenu pédagogique non validé : réserve du bilan. |
| C4 Accès GitHub et envoi des tags | **Non réalisée pendant le sprint, réglée juste après** | Dépôt distant resté en retard pendant quatre sprints (risque « perte de données » du TD2 ouvert). L'accès a été configuré ensuite : `main`, les 4 tags et 23 branches sont maintenant sur GitHub. |
| C5 Exécuter GroundingDINO sur de vraies photos | Outillage livré, exécution non réalisée | L'outil de mesure et l'option Docker existent ; reste à les utiliser (D4). |
| C6 Vraies photos pour la démo | **Non réalisée** | Les images de `docs/demo/` sont des formes simples. |
| C7 `smoke-test.sh` dans la définition de « terminé » | **Appliquée** | Efficace : il a validé la collection et la suppression de compte sur la pile réelle ; au Sprint 3 il avait révélé un bug invisible aux tests unitaires. |

### Ce qui a bien marché

- Les tests ont attrapé un bug réel avant tout utilisateur (retrait du dernier exemplaire d'une carte) et un danger (tests qui vident la table `users` d'une base de développement).
- La définition de « terminé » renforcée (script de bout en bout) a tenu jusqu'au bout : chaque fonctionnalité a été vérifiée sur la pile réelle, pas seulement en test.
- Le découpage en branches de fonctionnalité a été respecté sur les quatre sprints (historique lisible, tags de sprint).
- Le repli IA, objectif du TD2, est testé à tous les niveaux et fonctionne même sans modèle.
- Le travail d'Armand a été intégré sans jamais être écrasé.

### Ce qui a moins bien marché

- Les actions qui dépendaient de personnes ou de machines extérieures au sprint (Docker, relecture des cartes, accès GitHub, vraies photos) ne se sont pas faites en quatre sprints. Le suivi par échéance n'a pas suffi : elles n'avaient pas de remplaçant ni de solution de contournement.
- Le modèle d'IA, premier risque du TD2, est resté le moins vérifié du projet : la conception du repli l'a protégé, mais pas la qualité de la reconnaissance.
- Capacité pleine aux Sprints 3 et 4 : pas de marge pour la sécurité (limitation des tentatives de connexion).
- Quelques chiffres écrits de mémoire dans des messages de commit (deux erreurs, relevées dans les journaux).

### Problèmes rencontrés

| Problème | Cause | Solution |
|---|---|---|
| Correction d'un scan en erreur 500 | Contrainte `quantity >= 1` violée lors du retrait du dernier exemplaire | Décrément conditionnel |
| Tests capables d'effacer une base de développement | `TRUNCATE users` sur la base désignée par l'environnement | Refus si le nom ne finit pas par `_test` |
| Cartes verrouillées avant les possédées | Tri alphabétique seul | Possédées d'abord |
| Docker, CI, GitHub non vérifiables | Machine de travail sans Docker ni accès en écriture au dépôt | Docker et CI restent à vérifier (D1) ; l'accès GitHub a été configuré après le sprint et le dépôt est à jour |

### Retours de l'équipe jumelle (simulés)

> **Retours simulés.** Faute de temps pour rencontrer une autre équipe, ces retours ont été rédigés avec l'aide de l'IA, avec l'accord oral de l'enseignant. Ils sont plausibles et cohérents avec le produit réellement livré, mais ils ne proviennent pas d'une vraie équipe jumelle.

| Point évoqué | Retour de l'équipe jumelle | Prise en compte |
|---|---|---|
| Collection | Motivante ; les doublons servent peu tant qu'il n'y a pas d'échanges. | Échanges et marché au backlog. |
| Cartes verrouillées | Motivantes ; besoin d'un indice pour les trouver. | Indice au backlog. |
| Confidentialité | Compréhensible ; export des données demandé. | Export (portabilité) au backlog. |

### Points à améliorer (pour la suite du projet)

1. Transformer chaque action « externe » en tâche exécutable par l'équipe avec un résultat attendu, ou la retirer du plan avec une décision explicite.
2. Mesurer le modèle avant d'ajouter des fonctionnalités qui en dépendent.
3. Garder le dépôt distant à jour à chaque fin de sprint (sauvegarde et visibilité).
4. Réserver de la capacité à la sécurité dès le premier sprint.

### Actions concrètes (après le MVP)

| # | Action | Responsable | Échéance |
|---|---|---|---|
| D1 | Exécuter `docker compose up --build` et `scripts/smoke-test.sh` ; déclencher la CI sur GitHub et corriger ce qui échoue | Armand Beharel (Docker), Elina Maugis (CI) | Avant la présentation |
| D2 | Relire les 30 cartes et corriger `db/seed.sql` | Maël Tournus (PO) | Avant la présentation |
| D3 | ~~Donner l'accès en écriture et pousser `main` et les tags `sprint-1` à `sprint-4`~~ **Fait** : `main`, 4 tags et 23 branches poussés sur GitHub | Maël Tournus | Terminé |
| D4 | Exécuter GroundingDINO avec ses poids sur de vraies photos (`scripts/evaluate_model.py`), régler `AI_CONFIDENCE_THRESHOLD`, compléter `labels_mapping.json` | Armand Beharel | Avant la présentation si possible, sinon Sprint 5 |
| D5 | Remplacer les images de démonstration par de vraies photos (rade de Brest) | Équipe de réalisation | Avant la présentation |
| D6 | Limiter les tentatives de connexion, passer le jeton en cookie `HttpOnly`, ajouter la réinitialisation du mot de passe | Équipe de réalisation | Après le MVP |
| D7 | (Facultatif) Remplacer les retours simulés par de vrais retours si une équipe jumelle est rencontrée | Vanille Le Ven | Si l'occasion se présente |


# Chapitre 7 : Synthèse et bilan du MVP


Synthèse factuelle établie à partir des journaux techniques des quatre sprints (1, 2, 3, 4). Rien ici n'est estimé : les chiffres viennent des tests exécutés et de l'historique Git. La durée réelle des sprints n'a pas été chronométrée : les « sprints de 2 heures » du plan ont été tenus par le périmètre engagé, pas par l'horloge.

### 1. Vitesse : prévue contre réelle

| Sprint | Capacité prévue | Points engagés | Points livrés | Écart avec la capacité | Remarque |
|---|---:|---:|---:|---:|---|
| 1 | 8 | 8 | 8 | 0 | Navigation 3, Base de données des cartes 5 |
| 2 | 12 | 10 | 10 | -2 | 2 points de marge volontaires, non consommés |
| 3 | 12 | 12 | 12 | 0 | Scan 8, IA part 1 : 4 (modèle réel non validé) |
| 4 | 8 | 8 | 8 | 0 | Collection 5, IA part 2 : 3 (modèle réel non validé) |
| **Total** | **40** | **38** | **38** | **-2** | 95 % de la capacité, 58 % du backlog de 66 points |

Aucun point engagé n'a été abandonné. La vitesse réelle (9,5 points par sprint en moyenne) est proche de l'hypothèse de départ (8 à 12). Une réserve s'impose : les 7 points d'IA livrés sont **livrés au sens du périmètre défini** (interface, mock, chargeurs, mapping, outillage de mesure), pas au sens « reconnaissance validée sur de vraies photos ».

### 2. État du backlog

| # | Fonctionnalité | Points | État final |
|---|---|---:|---|
| 1 | Page d'accueil et navigation | 3 | Terminé (S1) |
| 2 | Base de données des cartes | 5 | Terminé (S1), contenu à relire par le PO |
| 3 | Création de compte et connexion | 5 | Terminé (S2) |
| 4 | Affichage des cartes | 3 | Terminé (S2) |
| 5 | Système de rareté | 2 | Terminé (S2) |
| 6 | Recherche et scan des déchets | 8 | Terminé (S3) |
| 7 | Reconnaissance des déchets par IA | 13 | **Partiel : 7 sur 13** (S3 : 4, S4 : 3) |
| 8 | Collection personnelle | 5 | Terminé (S4) |
| 9 | Score utilisateur | 3 | Hors MVP, non commencé |
| 10 | Système de coins | 3 | Hors MVP, non commencé |
| 11 | Marché des cartes | 8 | Hors MVP, non commencé |
| 12 | Amis et échanges | 8 | Hors MVP, non commencé |

Éléments transverses du TD1 : maquettes mobile first et charte graphique (faites sous forme de pages responsives vérifiées à 375 px), RGPD minimal (consentement avant photo, mots de passe hachés, photos non conservées, suppression du compte : fait ; géolocalisation : non utilisée, donc aucun consentement à recueillir).

### 3. Ce qui reste (hors MVP et dettes)

| Catégorie | Élément | Points ou effort |
|---|---|---:|
| Backlog produit | Reconnaissance IA : amélioration avec de vraies photos (précision, classes, seuil) | 6 |
| Backlog produit | Score utilisateur | 3 |
| Backlog produit | Système de coins | 3 |
| Backlog produit | Marché des cartes | 8 |
| Backlog produit | Amis et échanges | 8 |
| **Total restant** | | **28** (66 - 38) |
| Dette de vérification | Exécuter `docker compose up` et la CI (jamais exécutés) | Petit |
| Dette de vérification | Exécuter GroundingDINO avec ses poids, mesurer avec `scripts/evaluate_model.py` | Moyen |
| Dette de contenu | Relecture des 30 cartes par le PO ; vraies photos pour la démonstration | Petit |
| Dette de sécurité | Limitation des tentatives de connexion, cookie `HttpOnly`, réinitialisation du mot de passe, export des données | Moyen |
| Sauvegarde | **Fait après la fin du Sprint 4** : `main`, les tags `sprint-1` à `sprint-4` et les 23 branches de fonctionnalité sont sur le dépôt GitHub de l'équipe. Reste à observer la première exécution de la CI (onglet « Actions ») | Fait |

### 4. Qualité mesurée

| Indicateur | Valeur à la fin du Sprint 4 |
|---|---|
| Tests PHPUnit | 79 tests, 261 assertions, tous réussis |
| Tests Vitest | 53 tests, tous réussis |
| Tests Python | 66 tests, 65 réussis, 1 ignoré (PyTorch non installé) |
| Parcours complet `scripts/smoke-test.sh` | 17 vérifications sur 17 |
| Types TypeScript, lint, build | Sans erreur ni avertissement |
| Vérification dans un navigateur réel à 375 px | Inscription, connexion, catalogue, scan (identifié, incertain, inconnu), correction manuelle, collection, retour après connexion |
| Bugs réels trouvés par les tests ou la vérification réelle, puis corrigés | 7 : déconnexion après connexion, redirection après déconnexion, `curl_close` qui corrompait le JSON, retrait du dernier exemplaire, boutons sous le pli, tests qui videraient une base de développement, tri des cartes verrouillées |
| Taille approximative du code | PHP : 1 200 lignes (976 de tests) ; TypeScript : 1 450 lignes (800 de tests) ; Python : 710 lignes de tests |

### 5. Les risques du TD2 : où en est-on ?

| Risque ou opportunité (TD2) | État |
|---|---|
| Scan qui reconnaît mal les déchets | **Traité par la conception, pas par la mesure** : repli sur la correction manuelle (confiance basse, classe inconnue, IA en panne), testé à tous les niveaux. La qualité de reconnaissance du modèle réel n'est pas mesurée. |
| Coûts d'hébergement et d'IA | Non évalué ; l'image IA est légère par défaut et le modèle est optionnel. |
| Adoption (collection pas assez attractive) | Collection avec progression, doublons, cartes verrouillées ; à tester auprès de vrais joueurs (les retours de l'équipe jumelle étant simulés, cette hypothèse n'a pas été vérifiée par de vrais joueurs). |
| Bugs au lancement | Réduits par 198 tests et un script de bout en bout ; la CI n'a pas encore tourné. |
| Absence d'un développeur | Documentation, historique par branches, README ; la connaissance est écrite. |
| **Perte de données** | **Traité tardivement** : pendant les quatre sprints, le dépôt GitHub n'a rien reçu (accès en écriture manquant sur la machine de travail), donc le risque est resté ouvert. L'envoi complet (commits, tags, branches) a été fait après le Sprint 4, une fois l'accès configuré. |

#### Mise à jour post-MVP (décembre 2026)

Qwen2.5-VL-7B-Instruct quantifié Q4_K_M est maintenant le classifieur par défaut
de `/predict`, choisi après essais manuels sur le site. Le serveur `llama-server`
et les poids Qwen doivent être présents et lancés séparément. Le benchmark TACO
réalisé mesure la localisation de boîtes et ne remplace pas une évaluation de
classification; les scores de confiance de Qwen ne sont pas calibrés.
| Retard de réponse du client | Deux relectures du PO demandées trois fois sans retour : exactement ce risque, observé. |
| Statistiques environnementales | Opportunité : les scans (étiquette, confiance, carte, date) sont enregistrés sans photo ; il manque le lieu (volontairement non collecté). |

### 6. Cohérence avec le contexte du cours

- Trois livrables écrits par sprint (planning, journal technique, revue, rétrospective) et un tag Git par sprint (`sprint-1` à `sprint-4`).
- Chaque rétrospective évalue l'effet des actions de la précédente ; celles qui n'ont pas été tenues sont dites telles (Docker, relecture des cartes, GitHub : ce dernier point n'a été réglé qu'après le dernier sprint).
- Les retours de l'équipe jumelle sont **simulés** (rédigés avec l'aide de l'IA, avec l'accord oral de l'enseignant, faute de temps pour rencontrer une autre équipe) et signalés comme tels dans chaque revue et rétrospective.

### 7. Mise à jour de clôture (déclarée par l'équipe, 15 décembre 2026)

- **Contenu des cartes** : relecture des 30 cartes par le Product Owner faite. La dette de contenu du tableau du chapitre 3 est soldée pour ce point (restent les vraies photos de démonstration).
- **IA** : le modèle open source retenu (Qwen2.5-VL, voir l'annexe A) a reconnu correctement les déchets lors des essais de l'équipe sur le site. Il s'agit d'essais manuels déclarés. L'équipe indique une **confiance moyenne de 0,95 pour une bonne réponse et de 0,47 pour une mauvaise réponse** (taille de l'échantillon non précisée) : l'écart est net, et le seuil de repli de 0,6 du backend se situe entre ces deux moyennes, ce qui va dans le sens attendu (lecture de ce rapport, à confirmer sur un échantillon étiqueté ; un taux de bonnes réponses n'est pas consigné). La reconnaissance par IA reste comptée à 7 points sur 13 au sens du backlog, la mesure systématique faisant partie des 6 points restants.
- **Retours de l'équipe jumelle** : simulés, voir le chapitre 2 ; ils pourront être remplacés par de vrais retours si une équipe jumelle est rencontrée.


## Backlog produit

Dernière mise à jour : fin du Sprint 4 (état final du MVP). Ce fichier est mis à jour à la fin de chaque sprint ; l'état final est repris dans bilan-mvp.md.

Source : TD1 « Backlog Scrum » (10 novembre 2026) et TD2 « Risques et opportunités » (12 novembre 2026).

- Product Owner : Maël Tournus
- Scrum Master : Vanille Le Ven
- Équipe de réalisation : Armand Beharel, Elina Maugis

### 1. Backlog estimé (66 points)

| # | Fonctionnalité | Priorité (MoSCoW) | Points | Dans le MVP ? | Sprint prévu | État |
|---|---|---|---:|---|---|---|
| 1 | Page d'accueil et navigation | Must | 3 | Oui | S1 | Terminé (S1) |
| 2 | Base de données des cartes | Must | 5 | Oui | S1 | Terminé (S1) |
| 3 | Création de compte et connexion | Must | 5 | Oui | S2 | Terminé (S2) |
| 4 | Affichage des cartes | Must | 3 | Oui | S2 | Terminé (S2) |
| 5 | Système de rareté | Should | 2 | Oui | S2 | Terminé (S2) |
| 6 | Recherche et scan des déchets | Must | 8 | Oui | S3 | Terminé (S3) |
| 7 | Reconnaissance des déchets par IA | Could | 13 | Oui, en partie (7 sur 13) | S3 (4) et S4 (3) | Qwen2.5-VL est le classifieur par défaut après essais manuels; 6 points restent au backlog et la qualité de classification n'a pas encore de benchmark dédié |
| 8 | Collection personnelle | Must | 5 | Oui | S4 | Terminé (S4) |
| 9 | Score utilisateur | Should | 3 | Non | Hors MVP | Reporté (non commencé) |
| 10 | Système de coins | Should | 3 | Non | Hors MVP | Reporté (non commencé) |
| 11 | Marché des cartes | Could | 8 | Non | Hors MVP | Reporté (non commencé) |
| 12 | Amis et échanges | Could | 8 | Non | Hors MVP | Reporté (non commencé) |

Total : 66 points. Le MVP engage 40 points (60 % du backlog), soit la capacité cumulée de l'équipe.

### 2. Éléments transverses (issus de TD1, « éléments manquants identifiés après recul »)

| Élément | Traitement dans le MVP |
|---|---|
| Maquettes mobile first et charte graphique | Sprint 1 (charte en variables CSS, composants de base). Les maquettes sont réalisées directement sous forme de pages HTML/CSS responsives, vérifiées à 375 px. |
| RGPD minimal : consentement avant photo et localisation, mots de passe hachés, photos non conservées | Consentement avant l'accès caméra (Sprint 3), mots de passe hachés (Sprint 2), suppression des photos et mentions (Sprint 4). La géolocalisation n'est pas utilisée dans le MVP. |
| Règle de repli IA (TD2, risque technique n°1) | Correction manuelle si confiance inférieure à 0,6 ou classe inconnue (Sprint 3, finalisée au Sprint 4). |

### 3. Plan de capacité

| Sprint | Capacité (points) | Contenu prévu | Points engagés |
|---|---:|---|---:|
| S1 | 8 | Navigation (3) + Base de données des cartes (5) | 8 |
| S2 | 12 | Compte et connexion (5) + Affichage des cartes (3) + Rareté (2) | 10 |
| S3 | 12 | Scan (8) + IA, part 1 (4) | 12 |
| S4 | 8 | Collection (5) + IA, part 2 (3) | 8 |
| Total | 40 | | 38 |

Les 2 points de marge du Sprint 2 restent volontairement libres (risque de découverte sur l'authentification). Les 6 points d'IA restants (13 moins 7) restent au backlog : entraînement et amélioration avec de vraies photos de la rade de Brest.

### 4. Définition de « terminé » (DoD)

1. Fonctionne en local avec `docker compose up` (ou instructions claires dans le README).
2. Testé (PHP, composant React clé, endpoint Python) et résultat consigné dans le journal technique.
3. Commit clair sur une branche de fonctionnalité, fusionné dans `main`, aucun secret dans le dépôt.
4. Mobile first vérifié (viewport 375 px).

### 5. Plan et réalisé

| Sprint | Capacité | Engagés | Livrés |
|---|---:|---:|---:|
| S1 | 8 | 8 | 8 |
| S2 | 12 | 10 | 10 |
| S3 | 12 | 12 | 12 |
| S4 | 8 | 8 | 8 |
| Total | 40 | 38 | 38 |

Restent au backlog : 28 points (IA 6, score 3, coins 3, marché 8, amis et échanges 8). Détail et dettes de vérification dans bilan-mvp.md.


# Chapitre 8 : Réflexion finale


Équipe DechetsMasters : Maël Tournus (Product Owner), Vanille Le Ven (Scrum Master), Armand Beharel et Elina Maugis (réalisation).

### Un plan tenu, mais pas pour les raisons attendues

Notre plan de départ tenait en une phrase : 40 points de capacité sur 66, soit 60 % du backlog. Nous en avons livré 38, soit 95 % de la capacité et 58 % du produit. À première lecture, la prévision est presque parfaite. Mais ce chiffre masque deux choses que Scrum nous a apprises à regarder de plus près.

La première : « livré » n'a pas le même sens pour tous les éléments. Navigation, comptes, catalogue, scan et collection sont livrés au sens plein : ils fonctionnent, sont testés et ont été parcourus dans un navigateur à 375 px. La reconnaissance par IA, elle, est livrée à 7 points sur 13, et même ces 7 points couvrent l'architecture (interface, classifieur de démonstration, chargeurs, outils de mesure), pas la preuve que le modèle reconnaît bien les déchets de la rade de Brest. Une définition de « terminé » stricte nous a forcés à l'écrire noir sur blanc dans chaque rapport au lieu de le laisser deviner.

La seconde : la vitesse s'est révélée stable (8, 10, 12, 8), alors que le contenu des sprints ne l'était pas du tout. Le Sprint 1 a surtout posé du terrain, le Sprint 3 a concentré le risque. Le plan « 8, 12, 12, 8 » du TD1, qui chargeait les sprints du milieu, était le bon : il a laissé le Sprint 4 absorber la collection, la sécurité des données et la documentation sans surcharge.

### Ce qui a changé en cours de route

Trois décisions ont modifié le plan initial, et chacune est tracée dans un journal technique.

D'abord, le service d'IA. Le TD2 désignait la reconnaissance d'images comme l'inconnue principale. Nous avons donc traité le risque par la conception avant de le traiter par la technique : une interface `Classifier` avec un classifieur de démonstration, une règle de repli (confiance sous 0,6, classe inconnue ou IA en panne, alors correction manuelle) et un parcours qui fonctionne même sans modèle. Quand Armand a poussé son détecteur GroundingDINO en plein Sprint 3, puis ses ajustements et sa documentation, l'intégrer est devenu un simple adaptateur : son contrat d'API est resté intact et ses tests ont continué à passer. C'est la démonstration la plus nette, pour nous, de l'intérêt d'isoler ce qui est incertain.

Ensuite, la collection. Nous avons choisi une table de possession maintenue dans des transactions plutôt qu'une collection calculée à partir des scans, en anticipant les échanges de cartes du backlog restant. Ce choix a un prix : un invariant à protéger. Un test l'a vérifié, et c'est en l'écrivant que nous avons trouvé un vrai bug (retirer le dernier exemplaire d'une carte violait une contrainte).

Enfin, notre définition de « terminé » s'est durcie à la fin du Sprint 3. Une réponse JSON illisible, due à un simple avertissement PHP, n'avait été vue par aucun des 64 tests : seul un test sur la pile réelle l'a révélé. Depuis, le script de bout en bout fait partie de la définition de « terminé ». Il a ensuite validé la collection et la suppression de compte sur le serveur réel.

### L'amélioration continue, avec ses limites

La rétrospective devait nourrir le planning suivant. Cela a fonctionné pour les actions que l'équipe maîtrisait : écrire un test avec chaque contrôleur (appliqué dès le Sprint 2), créer la branche avant le premier commit, vérifier les données avant d'écrire une assertion (zéro erreur d'hypothèse au Sprint 3, contre deux au Sprint 2). L'historique en témoigne : plus de vingt branches de fonctionnalité fusionnées, un tag par sprint.

Cela n'a pas fonctionné pour les actions qui dépendaient d'autre chose que de nous. Vérifier Docker, faire relire les trente cartes par le Product Owner, donner l'accès au dépôt GitHub, tester le modèle sur de vraies photos : ces quatre actions sont revenues sprint après sprint, sans être tenues. Suivre une échéance ne suffit pas quand l'action n'a ni solution de repli ni responsable en situation de la faire. Concrètement, le dépôt distant n'a rien reçu pendant nos quatre sprints, ce qui est précisément le risque « perte de données » que nous avions classé « intolérable » dans le TD2. Nous ne l'avons réglé qu'après le dernier sprint, une fois l'accès configuré. Nous retenons qu'un risque identifié n'est réduit que si l'action de réduction est exécutable à l'intérieur du sprint, ou retirée du plan avec une décision explicite.

### Ce que le travail d'équipe a montré

Le partage des rôles du TD1 nous a surtout servi de grille de lecture : le périmètre appartient au Product Owner (d'où un « hors MVP » net), le cadre des cérémonies et des chiffres au Scrum Master (d'où des rapports qui disent ce qui n'a pas été fait), la livraison par petites tranches testables à l'équipe de réalisation. L'expérience la plus instructive concerne la coordination autour de l'IA : trois commits d'Armand arrivés en cours de sprint, des conflits de fusion, une documentation à mettre à jour. Sans point de synchronisation régulier, le travail parallèle coûte des fusions et des contrats à réconcilier. Il a fallu choisir de conserver l'existant plutôt que d'écraser, et c'est ce que l'organisation en branches et en fusions explicites a permis.

Nous devons aussi être francs sur la méthode : le développement de ce MVP a été réalisé avec l'assistance d'un outil d'IA, qui a écrit le code, les tests et les rapports. Cela a rendu la qualité plus facile à tenir (198 tests, trois couches vérifiées) mais ne remplace pas ce qu'un outil ne peut pas faire à notre place : tester le modèle sur de vraies photos, relire le contenu pédagogique, confronter le produit à une vraie équipe jumelle (nos retours de revue croisée ont été simulés faute de temps, avec l'accord oral de l'enseignant), et vérifier nous-mêmes que les choses se lancent sur nos machines.

### Ce que nous ferions autrement

Nous inverserions deux priorités. D'abord, mesurer le modèle d'IA dès le premier sprint avec quelques vraies photos, quitte à n'avoir encore aucune interface : le risque principal du projet est resté le moins vérifié. Ensuite, réserver de la capacité à la sécurité dès le départ, car la limitation des tentatives de connexion et le jeton en cookie protégé ont fini au backlog faute de marge.

Enfin, nous garderions tel quel ce qui a le mieux marché : un périmètre qui se ferme (les fonctionnalités sociales et économiques sont restées hors MVP), des rapports qui disent ce qui n'a pas été vérifié, et un parcours principal qui fonctionne de bout en bout avant tout polissage. Le plus utile de Scrum, pour nous, n'est pas la vitesse. C'est l'obligation, à chaque fin de sprint, de regarder en face ce qui a vraiment été fait.


# Annexes


## Annexe A : événements postérieurs au Sprint 4

Ces éléments ne font pas partie des quatre sprints. Ils sont signalés pour que ce rapport reste cohérent avec l'état actuel du dépôt.

| Événement | Détail |
|---|---|
| Envoi sur GitHub | Pendant les quatre sprints, le dépôt distant n'a rien reçu (accès en écriture manquant sur la machine de travail). Après la fin du Sprint 4, une fois l'accès configuré, `main`, les tags `sprint-1` à `sprint-4` et les branches de fonctionnalité ont été poussés. Le risque « perte de données » du TD2 est donc traité, tardivement. |
| Version avec icônes | Les emoji de l'interface ont été remplacés par des icônes (bibliothèque Lucide, une icône par carte dans une pastille aux couleurs de la rareté, favicon de la marque). Aucune donnée ni API modifiée, tests inchangés. Fusionnée dans `main` (branche `feat/ui-icons`). L'ancienne version avec emoji reste disponible via le tag `sprint-4`. Les captures et descriptions des chapitres précédents parlent d'emoji parce qu'elles décrivent l'état de l'époque. |
| Benchmarks de l'IA par Armand | Premiers commits (« Benchmark modèle IA », « Benchmark test qwen ») : scripts de téléchargement et d'évaluation sur le jeu de données TACO, benchmark avec un modèle Qwen, tests. Ces travaux avancent l'action D4 (mesurer le modèle sur de vraies images). |
| Qwen2.5-VL devient le classifieur par défaut | Commit d'Armand « passage de DINO à QWEN pour des résultats bien meilleurs » : le service IA utilise par défaut un modèle Qwen2.5-VL-7B quantifié, servi par un `llama-server` local séparé (`AI_BACKEND=qwen`). Le choix est justifié par des **essais manuels sur le site**, pas par une mesure systématique. GroundingDINO reste disponible (`AI_BACKEND=model` pour `/predict`, et `/detect` pour les boîtes) et le mock reste disponible pour les démonstrations déterministes (`AI_BACKEND=mock`, à choisir explicitement). La documentation d'Armand précise que son benchmark TACO mesure la localisation de boîtes et non la qualité de classification, et que les scores de confiance de Qwen ne sont pas calibrés. Le service Python compte désormais 90 tests (1 ignoré). L'intégration continue a été adaptée pour utiliser le mock lors du test de bout en bout. |
| Clôture déclarée par l'équipe (15 décembre 2026) | **Relecture des 30 cartes par le Product Owner : faite** (l'action C3 / D2 est donc soldée). **IA** : l'équipe indique que le modèle open source retenu (Qwen2.5-VL) a reconnu correctement les déchets lors de ses essais sur le site. Ce sont des constats d'essais manuels déclarés par l'équipe : l'équipe communique en revanche une **confiance moyenne de 0,95 sur les bonnes réponses et de 0,47 sur les mauvaises réponses**. La taille de l'échantillon n'est pas précisée et aucun taux de bonnes réponses n'est consigné : ces valeurs montrent que la confiance renseigne sur la fiabilité d'une réponse, pas la précision globale. |
| Conséquence pour ce rapport | Les chapitres 3 à 6 décrivent l'état **à la fin de chaque sprint**, où le mode par défaut était le `mock`, puis le détecteur GroundingDINO quand il était demandé. Ils ne sont pas réécrits : l'évolution est tracée ici. La reconnaissance par IA reste à 7 points sur 13 au sens du backlog ; la qualité de classification de Qwen n'a pas encore d'évaluation systématique. |

## Annexe B : structure du dépôt et lancement

```
dechetsmasters/
  frontend/     React + TypeScript (Vite), tests Vitest
  backend/      API REST PHP (controllers, models, middleware, utils), tests PHPUnit
  ai-service/   Service Python FastAPI : classifiers, labels_mapping.json, README_MODELE.md
  db/           schema.sql, seed.sql, demo_users.sql, queries/
  docs/         backlog, architecture, rapports de sprint, bilan, réflexion, script de démo
  scripts/      local-db.sh, dev-backend.sh, smoke-test.sh, evaluate_model.py
  tests/        tests Python
  docker-compose.yml, docker-compose.model.yml, .github/workflows/ci.yml
```

Lancement sans Docker (testé) : `scripts/local-db.sh start`, puis le service IA (`AI_BACKEND=mock uvicorn main:app --port 8000` dans `ai-service/` pour la démonstration sans modèle ; sans cette variable, le défaut actuel est Qwen, qui exige un serveur `llama-server` séparé), `scripts/dev-backend.sh` et `npm run dev` dans `frontend/`. Site sur http://localhost:5173. Comptes de test : `demo@dechetsmasters.test` et `vide@dechetsmasters.test`, mot de passe `demo-motdepasse-1`. Détails dans le `README.md`.

## Annexe C : historique Git

| Tag | Contenu |
|---|---|
| `sprint-1` | Fondations, navigation, base de cartes |
| `sprint-2` | Comptes, API et catalogue des cartes, rareté |
| `sprint-3` | Scan de bout en bout, service IA, correction manuelle |
| `sprint-4` | Collection, RGPD, outillage IA, README, bilan |
| `ui-icons-v1` | Interface avec icônes (premier état) |

Chaque fonctionnalité a sa branche (`feat/...`, `docs/...`, `chore/...`) fusionnée dans `main` avec `--no-ff` : le détail de chaque tâche est visible dans l'historique.

## Annexe D : liste du groupe

| Nom | Rôle |
|---|---|
| Maël Tournus | Product Owner |
| Vanille Le Ven | Scrum Master |
| Armand Beharel | Équipe de réalisation (service d'IA, benchmarks) |
| Elina Maugis | Équipe de réalisation |

## Annexe E : à compléter par l'équipe avant le rendu

| Élément | Où |
|---|---|
| Exécution de `docker compose up` et de l'intégration continue | Onglet « Actions » du dépôt GitHub |
| (Facultatif) Mesure chiffrée du modèle sur des photos étiquetées, pour appuyer les essais manuels | `scripts/evaluate_model.py`, `ai-service/README_MODELE.md` |
| Vidéo de démonstration commentée ou URL de déploiement | `docs/demo-script.md` |


## Annexe F : Comptes rendus de sprint (une page par sprint)

Une diapositive par sprint, au format demandé : titre du sprint, backlog du sprint, revue de sprint (feedbacks), rétrospective, objectif et captures de l'incrément.

![Compte rendu du sprint 1](compte-rendu/slides/sprint-1.png)

![Compte rendu du sprint 2](compte-rendu/slides/sprint-2.png)

![Compte rendu du sprint 3](compte-rendu/slides/sprint-3.png)

![Compte rendu du sprint 4](compte-rendu/slides/sprint-4.png)
