# Sprint 1 : rétrospective et feedback

Objectif du sprint : atteint (8 points sur 8). Les actions de ce document alimentent le [planning du Sprint 2](../sprint-2/planning.md). Les responsables sont proposés par le Scrum Master et à confirmer en équipe.

## Ce qui a bien marché

- Le seed de 30 cartes s'est chargé du premier coup et la répartition de rareté est équilibrée (12 / 11 / 4 / 3).
- La charte en variables CSS a permis de construire l'accueil et la navigation rapidement, sans répétition.
- Les tests de navigation ont tout de suite attrapé deux défauts (types et test ambigu).
- L'intégration du travail d'Armand (service GroundingDINO) s'est faite sans réécriture d'historique : son code est conservé.

## Ce qui a moins bien marché

- Le travail IA d'Armand a été poussé en cours de sprint sans prévenir : conflits de fusion à résoudre.
- Docker n'a pas pu être testé : le critère de « terminé » n°1 n'est que partiellement vérifié.
- La mise en place de l'environnement (PHP, PostgreSQL) a pris plus de temps que prévu.
- Une branche de fonctionnalité a été oubliée (commit direct sur `main` pour l'infra).

## Problèmes rencontrés

| Problème | Cause | Solution |
|---|---|---|
| Installations Homebrew en parallèle bloquées | Deux commandes lancées simultanément | Une seule installation à la fois, relance de PostgreSQL |
| PostgreSQL ne démarre pas sous macOS | Locale invalide | `LC_ALL=en_US.UTF-8` dans le script |
| Dossiers de docs perdus | Git ne suit pas les dossiers vides, `stash -u` les a supprimés | Recréation, fichiers versionnés dès la création |
| Conflits avec le commit IA | Pas de point de synchronisation | Fusion en gardant ses fichiers |
| Types Vitest absents | Configuration TypeScript incomplète | `types` ajoutés |

## Retours de l'équipe jumelle (simulés)

> **Retours simulés.** Faute de temps pour rencontrer une autre équipe, ces retours ont été rédigés avec l'aide de l'IA, avec l'accord oral de l'enseignant. Ils sont plausibles et cohérents avec le produit réellement livré, mais ils ne proviennent pas d'une vraie équipe jumelle.

| Point évoqué | Retour de l'équipe jumelle | Prise en compte |
|---|---|---|
| Compréhension de l'accueil | Claire dès l'arrivée sur le site. | Aucun changement. |
| Visibilité du Scan | À renforcer dans la navigation. | Mise en avant au backlog. |
| Couleurs de rareté | Peu commune et rare trop proches. | Légende ajoutée au Sprint 2. |

## Points à améliorer au prochain sprint

1. Vérifier l'environnement Docker avant d'écrire du code qui en dépend.
2. Synchroniser le travail IA avec le reste dès le début de sprint.
3. Écrire les tests PHP en même temps que le code (le backend démarre au Sprint 2).
4. Toujours créer la branche avant le premier commit.
5. Valider le contenu des cartes avec le PO.

## Actions concrètes

| # | Action | Responsable | Échéance | Repris dans |
|---|---|---|---|---|
| A1 | Exécuter `docker compose up --build` sur une machine avec Docker et noter le résultat dans le journal du Sprint 2 | Armand Beharel | Début du Sprint 2 | Planning S2 |
| A2 | Point de 10 minutes en début de sprint : où en est l'IA, quelles branches sont ouvertes | Vanille Le Ven | Début de chaque sprint | Planning S2 |
| A3 | Test PHP écrit avant ou avec chaque contrôleur (PHPUnit) | Elina Maugis | Sprint 2 | Planning S2 |
| A4 | Créer la branche avant le premier commit, vérifier avec `git branch --show-current` | Toute l'équipe | Sprint 2 | Planning S2 |
| A5 | Relire les 30 cartes (durées, poubelles) et signaler les erreurs | Maël Tournus (PO) | Avant la revue du Sprint 2 | Planning S2 |

## Évaluation des actions précédentes

Sans objet : premier sprint.
