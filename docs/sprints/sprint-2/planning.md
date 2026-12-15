# Sprint 2 : planning

| | |
|---|---|
| Sprint | 2 sur 4 |
| Capacité annoncée | 12 points |
| Points engagés | 10 points (2 points de marge volontaires) |
| Product Owner | Maël Tournus |
| Scrum Master | Vanille Le Ven |
| Équipe de réalisation | Armand Beharel, Elina Maugis |

## Objectif de sprint

> Un joueur peut créer un compte, se connecter, puis parcourir le catalogue de cartes et ouvrir le détail d'une carte, avec sa rareté clairement indiquée.

## Éléments du backlog engagés

| Élément | Points | Critères d'acceptation |
|---|---:|---|
| Création de compte et connexion | 5 | Inscription (email, pseudo, mot de passe de 8 caractères minimum, consentement) ; mot de passe haché avec `password_hash` ; connexion qui renvoie un jeton JWT ; route `GET /api/auth/me` protégée ; erreurs claires ; déconnexion côté interface. |
| Affichage des cartes | 3 | API `GET /api/cards` (filtres famille, rareté, recherche, tri) et `GET /api/cards/{slug}` ; page catalogue et page détail avec temps de dégradation, pollution, poubelle et conseil. |
| Système de rareté | 2 | Raretés fixées en base (commune, peu commune, rare, légendaire) dans une table dédiée avec rang, couleur et part ; badge et bordure colorés ; filtre et tri par rareté ; légende dans le catalogue. |
| **Total** | **10** | Marge : 2 points non engagés. |

## Découpage en tâches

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

## Actions issues de la rétrospective du Sprint 1

| # | Action | Traitement dans ce sprint |
|---|---|---|
| A1 | Exécuter `docker compose up --build` sur une machine avec Docker | À refaire : pas de Docker sur la machine de développement actuelle. Tâche de vérification laissée ouverte. |
| A2 | Point de 10 minutes en début de sprint sur l'IA et les branches | Fait : le dépôt distant a été relu en début de sprint (aucun nouveau commit de l'équipe depuis le commit « IA »). |
| A3 | Test PHP écrit avec chaque contrôleur | Appliquée : T3, T4, T5 incluent leurs tests. |
| A4 | Créer la branche avant le premier commit | Appliquée à toutes les tâches de ce planning. |
| A5 | Relecture des 30 cartes par le PO | Ouverte : à réaliser avant la revue. |

## Définition de « terminé » (rappel)

1. Fonctionne en local (Docker ou scripts).
2. Tests écrits et résultats consignés.
3. Commit sur branche, fusion dans `main`, aucun secret.
4. Mobile first vérifié à 375 px.

## Risques du sprint

| Risque | Réponse prévue |
|---|---|
| Sécurité de l'authentification (jeton, mot de passe) | `password_hash`, comparaison en temps constant, messages d'erreur identiques pour email inconnu et mauvais mot de passe, tests dédiés. |
| Premier backend PHP du projet, découverte de difficultés | Marge de 2 points laissée libre. |
| Schéma modifié alors que des bases existent | Documenté : `scripts/local-db.sh reset` ou `docker compose down -v`. |
