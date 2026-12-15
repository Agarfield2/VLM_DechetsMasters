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
