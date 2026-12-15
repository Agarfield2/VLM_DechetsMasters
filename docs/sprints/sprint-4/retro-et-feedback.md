# Sprint 4 : rétrospective et feedback

Objectif du sprint : atteint pour le périmètre fonctionnel (8 points sur 8 engagés), avec des réserves sur trois éléments non vérifiables depuis la machine de travail : Docker et la CI, le modèle réel, le dépôt distant (ce dernier point réglé après le sprint : voir C4). Il n'y a pas de sprint suivant : les actions ci-dessous (D1 à D7) sont à reprendre dans le backlog après le MVP.

## Évaluation des actions du Sprint 3

| Action | Résultat | Effet constaté |
|---|---|---|
| C1 Vérifier Docker + smoke test (échéance ferme) | **Non réalisée** (quatrième sprint de suite) | Le risque reste ouvert ; il est consigné dans le bilan. La CI écrite au Sprint 4 le vérifiera à sa première exécution. |
| C2 Intégration continue | Réalisée (workflow écrit) | Non exécuté ici. Effet à constater dès le premier push. |
| C3 Relecture des 30 cartes par le PO | **Non réalisée** (troisième fois) | Contenu pédagogique non validé : réserve du bilan. |
| C4 Accès GitHub et envoi des tags | **Non réalisée pendant le sprint, réglée juste après** | Dépôt distant resté en retard pendant quatre sprints (risque « perte de données » du TD2 ouvert). L'accès a été configuré ensuite : `main`, les 4 tags et 23 branches sont maintenant sur GitHub. |
| C5 Exécuter GroundingDINO sur de vraies photos | Outillage livré, exécution non réalisée | L'outil de mesure et l'option Docker existent ; reste à les utiliser (D4). |
| C6 Vraies photos pour la démo | **Non réalisée** | Les images de `docs/demo/` sont des formes simples. |
| C7 `smoke-test.sh` dans la définition de « terminé » | **Appliquée** | Efficace : il a validé la collection et la suppression de compte sur la pile réelle ; au Sprint 3 il avait révélé un bug invisible aux tests unitaires. |

## Ce qui a bien marché

- Les tests ont attrapé un bug réel avant tout utilisateur (retrait du dernier exemplaire d'une carte) et un danger (tests qui vident la table `users` d'une base de développement).
- La définition de « terminé » renforcée (script de bout en bout) a tenu jusqu'au bout : chaque fonctionnalité a été vérifiée sur la pile réelle, pas seulement en test.
- Le découpage en branches de fonctionnalité a été respecté sur les quatre sprints (historique lisible, tags de sprint).
- Le repli IA, objectif du TD2, est testé à tous les niveaux et fonctionne même sans modèle.
- Le travail d'Armand a été intégré sans jamais être écrasé.

## Ce qui a moins bien marché

- Les actions qui dépendaient de personnes ou de machines extérieures au sprint (Docker, relecture des cartes, accès GitHub, vraies photos) ne se sont pas faites en quatre sprints. Le suivi par échéance n'a pas suffi : elles n'avaient pas de remplaçant ni de solution de contournement.
- Le modèle d'IA, premier risque du TD2, est resté le moins vérifié du projet : la conception du repli l'a protégé, mais pas la qualité de la reconnaissance.
- Capacité pleine aux Sprints 3 et 4 : pas de marge pour la sécurité (limitation des tentatives de connexion).
- Quelques chiffres écrits de mémoire dans des messages de commit (deux erreurs, relevées dans les journaux).

## Problèmes rencontrés

| Problème | Cause | Solution |
|---|---|---|
| Correction d'un scan en erreur 500 | Contrainte `quantity >= 1` violée lors du retrait du dernier exemplaire | Décrément conditionnel |
| Tests capables d'effacer une base de développement | `TRUNCATE users` sur la base désignée par l'environnement | Refus si le nom ne finit pas par `_test` |
| Cartes verrouillées avant les possédées | Tri alphabétique seul | Possédées d'abord |
| Docker, CI, GitHub non vérifiables | Machine de travail sans Docker ni accès en écriture au dépôt | Docker et CI restent à vérifier (D1) ; l'accès GitHub a été configuré après le sprint et le dépôt est à jour |

## Retours de l'équipe jumelle (simulés)

> **Retours simulés.** Faute de temps pour rencontrer une autre équipe, ces retours ont été rédigés avec l'aide de l'IA, avec l'accord oral de l'enseignant. Ils sont plausibles et cohérents avec le produit réellement livré, mais ils ne proviennent pas d'une vraie équipe jumelle.

| Point évoqué | Retour de l'équipe jumelle | Prise en compte |
|---|---|---|
| Collection | Motivante ; les doublons servent peu tant qu'il n'y a pas d'échanges. | Échanges et marché au backlog. |
| Cartes verrouillées | Motivantes ; besoin d'un indice pour les trouver. | Indice au backlog. |
| Confidentialité | Compréhensible ; export des données demandé. | Export (portabilité) au backlog. |

## Points à améliorer (pour la suite du projet)

1. Transformer chaque action « externe » en tâche exécutable par l'équipe avec un résultat attendu, ou la retirer du plan avec une décision explicite.
2. Mesurer le modèle avant d'ajouter des fonctionnalités qui en dépendent.
3. Garder le dépôt distant à jour à chaque fin de sprint (sauvegarde et visibilité).
4. Réserver de la capacité à la sécurité dès le premier sprint.

## Actions concrètes (après le MVP)

| # | Action | Responsable | Échéance |
|---|---|---|---|
| D1 | Exécuter `docker compose up --build` et `scripts/smoke-test.sh` ; déclencher la CI sur GitHub et corriger ce qui échoue | Armand Beharel (Docker), Elina Maugis (CI) | Avant la présentation |
| D2 | Relire les 30 cartes et corriger `db/seed.sql` | Maël Tournus (PO) | Avant la présentation |
| D3 | ~~Donner l'accès en écriture et pousser `main` et les tags `sprint-1` à `sprint-4`~~ **Fait** : `main`, 4 tags et 23 branches poussés sur GitHub | Maël Tournus | Terminé |
| D4 | Exécuter GroundingDINO avec ses poids sur de vraies photos (`scripts/evaluate_model.py`), régler `AI_CONFIDENCE_THRESHOLD`, compléter `labels_mapping.json` | Armand Beharel | Avant la présentation si possible, sinon Sprint 5 |
| D5 | Remplacer les images de démonstration par de vraies photos (rade de Brest) | Équipe de réalisation | Avant la présentation |
| D6 | Limiter les tentatives de connexion, passer le jeton en cookie `HttpOnly`, ajouter la réinitialisation du mot de passe | Équipe de réalisation | Après le MVP |
| D7 | (Facultatif) Remplacer les retours simulés par de vrais retours si une équipe jumelle est rencontrée | Vanille Le Ven | Si l'occasion se présente |
