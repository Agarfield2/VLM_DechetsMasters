# Sprint 1 : planning

| | |
|---|---|
| Sprint | 1 sur 4 |
| Capacité annoncée | 8 points |
| Points engagés | 8 points |
| Product Owner | Maël Tournus |
| Scrum Master | Vanille Le Ven |
| Équipe de réalisation | Armand Beharel, Elina Maugis |

## Objectif de sprint

> Mettre en place les fondations techniques de DechetsMasters et obtenir une première version structurée du site : un joueur ouvre l'application sur mobile, voit une page d'accueil soignée, navigue entre les sections, et la base PostgreSQL contient déjà les cartes de déchets.

## Éléments du backlog engagés

| Élément | Points | Critères d'acceptation |
|---|---:|---|
| Page d'accueil et navigation | 3 | Page d'accueil avec pitch, appel à l'action et aperçu de cartes ; navigation utilisable à 375 px (barre du bas sur mobile, barre du haut sur écran large) ; routes Catalogue, Scan, Collection, Connexion ; page 404. |
| Base de données des cartes | 5 | Schéma PostgreSQL (familles, cartes) ; seed de 20 à 30 cartes réalistes avec nom, famille, rareté, temps de dégradation, pollution, bonne poubelle ; chargement reproductible par une commande. |
| **Total** | **8** | |

Transverses traités dans ce sprint (sans points propres) : charte graphique, `docker-compose.yml`, structure du dépôt et du projet React TypeScript.

## Découpage en tâches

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

## Définition de « terminé » (rappel)

1. Lancement local documenté (`docker compose up` ou script).
2. Tests écrits et résultat consigné.
3. Commit clair, branche fusionnée dans `main`, aucun secret.
4. Mobile first vérifié à 375 px.

## Risques du sprint

| Risque | Réponse prévue |
|---|---|
| Environnements de développement différents | `docker-compose.yml` et un script local alternatif ; versions notées dans l'architecture. |
| Contenu des cartes inexact (durées de dégradation) | Valeurs données comme ordres de grandeur, à valider par le PO avant diffusion. |
| Classes du futur modèle IA inconnues | Slugs de cartes stables et fichier de mapping prévu au Sprint 3. |

## Actions issues de la rétrospective précédente

Aucune : c'est le premier sprint.

## Critère de réussite

Les 8 points sont livrés et `main` contient une application qui démarre, avec une base alimentée de 20 à 30 cartes.
