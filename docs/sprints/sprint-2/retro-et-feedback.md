# Sprint 2 : rétrospective et feedback

Objectif du sprint : atteint (10 points sur 10 engagés, capacité de 12). Les actions ci-dessous sont reprises dans le [planning du Sprint 3](../sprint-3/planning.md). Responsables proposés, à confirmer en équipe.

## Évaluation des actions du Sprint 1

| Action | Résultat | Effet constaté |
|---|---|---|
| A1 Exécuter `docker compose up` | **Non réalisée** | Aucune machine avec Docker dans ce sprint. Le risque reste ouvert (voir B1). |
| A2 Point de début de sprint sur l'IA et les branches | Réalisée (relecture du dépôt distant, aucun nouveau commit) | Aucun conflit de fusion ce sprint (contre 12 fichiers en conflit au Sprint 1). |
| A3 Tests PHP avec chaque contrôleur | Réalisée | 41 tests ; ils ont protégé la recherche et l'authentification, mais les deux seuls échecs venaient d'attentes de test erronées, pas du code. |
| A4 Créer la branche avant le premier commit | Réalisée sur les 6 branches du sprint | Historique lisible : une branche par fonctionnalité, fusions `--no-ff`. |
| A5 Relecture des 30 cartes par le PO | **Non réalisée** | Le contenu reste à valider avant toute diffusion. |

## Ce qui a bien marché

- Les tests Vitest ont trouvé **deux vrais bugs d'expérience utilisateur** (déconnexion inattendue après connexion, mauvaise redirection après déconnexion) avant qu'un utilisateur ne les voie.
- Écrire les tests PHP avec chaque contrôleur a donné un backend sûr dès sa première utilisation (injection SQL, jeton falsifié, `alg: none`, doublons d'email insensibles à la casse).
- Le parcours complet a pu être vérifié sur la vraie pile (pas seulement des mocks).
- La marge de 2 points n'a pas été nécessaire : le découpage en trois branches backend et deux branches frontend a limité les blocages.

## Ce qui a moins bien marché

- Les dossiers vides `docs/sprints/*` ont de nouveau disparu : la leçon du Sprint 1 n'avait pas été appliquée.
- Deux assertions de test ont été écrites de mémoire sur les données du seed, sans les vérifier : deux échecs inutiles.
- Docker n'est toujours pas vérifié ; GitHub n'a reçu aucun des commits du Sprint 2 (accès).
- Capacité sous-utilisée : 10 points engagés sur 12, 2 points de marge jamais consommés. L'équipe aurait pu s'engager sur la sécurisation (limitation des tentatives de connexion).

## Problèmes rencontrés

| Problème | Cause | Solution |
|---|---|---|
| Déconnexion inattendue après connexion | Re-vérification inutile du jeton frais | Jeton « frais » non re-vérifié |
| Redirection vers Connexion après déconnexion volontaire | Route protégée plus rapide que la navigation | État `signedOut` |
| Tests de recherche `%` faux | Hypothèse non vérifiée sur les données | Vérification dans PostgreSQL |
| Dossiers de docs perdus | Git ne suit pas les dossiers vides | `.gitkeep` |
| Push GitHub refusé | Pas d'accès sur la machine de travail | Action B6 |

## Retours de l'équipe jumelle (simulés)

> **Retours simulés.** Faute de temps pour rencontrer une autre équipe, ces retours ont été rédigés avec l'aide de l'IA, avec l'accord oral de l'enseignant. Ils sont plausibles et cohérents avec le produit réellement livré, mais ils ne proviennent pas d'une vraie équipe jumelle.

| Point évoqué | Retour de l'équipe jumelle | Prise en compte |
|---|---|---|
| Libellé des parts de rareté | Ambigu (« apparitions »). | Reformulation au backlog. |
| Fiche d'une carte | Source des durées de dégradation manquante. | Sources à citer, au backlog. |
| Inscription | Rapide, consentement lisible. | Lien vers la confidentialité au Sprint 4. |

## Points à améliorer au prochain sprint

1. Le Sprint 3 est le plus risqué (scan, IA, 12 points) : aligner le contrat d'API entre le PHP, le service Python et le modèle GroundingDINO d'Armand **avant** de coder.
2. Mettre en place une intégration continue : un environnement neutre qui exécute les tests et construit les images Docker résoudrait à la fois le doute sur Docker et la dépendance à une seule machine.
3. Vérifier les données avant d'écrire une assertion qui en dépend.
4. Débloquer l'accès GitHub pour que le dépôt distant reflète l'avancement (risque « perte de données » du TD2).

## Actions concrètes

| # | Action | Responsable | Échéance | Repris dans |
|---|---|---|---|---|
| B1 | Exécuter `docker compose up --build` sur une machine avec Docker (reportée de A1) et consigner le résultat | Armand Beharel | Début du Sprint 3 | Planning S3 |
| B2 | Réunion de cadrage IA de 15 minutes : format de `/predict`, mapping des classes, seuil de confiance, usage de GroundingDINO | Vanille Le Ven (animation), Armand Beharel | Début du Sprint 3 | Planning S3 |
| B3 | Relire les 30 cartes (reportée de A5) | Maël Tournus (PO) | Avant la revue du Sprint 3 | Planning S3 |
| B4 | Ajouter un workflow d'intégration continue (tests PHP, Vitest, Python, build des images) | Elina Maugis | Sprint 4 | Planning S3 (préparation), S4 |
| B5 | Débloquer l'accès au dépôt GitHub depuis la machine de travail (jeton ou clé SSH avec droit d'écriture) et pousser les tags `sprint-1` et `sprint-2` | Maël Tournus | Début du Sprint 3 | Planning S3 |
| B6 | Vérifier les données dans la base avant d'écrire une assertion | Toute l'équipe | Permanent | Planning S3 |
| B7 | Utiliser la marge de capacité pour la sécurité : limitation des tentatives de connexion si le temps le permet | Équipe de réalisation | Sprint 3 ou 4 | Backlog |
