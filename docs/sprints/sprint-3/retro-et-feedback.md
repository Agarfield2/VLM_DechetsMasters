# Sprint 3 : rétrospective et feedback

Objectif du sprint : atteint pour le parcours (12 points sur 12 engagés), avec des réserves sur la validation du modèle réel. Actions reprises dans le [planning du Sprint 4](../sprint-4/planning.md). Responsables proposés, à confirmer en équipe.

## Évaluation des actions du Sprint 2

| Action | Résultat | Effet constaté |
|---|---|---|
| B1 Vérifier `docker compose up` | **Non réalisée (troisième sprint de suite)** | Risque toujours ouvert ; il devient un point du bilan (action C1, avec échéance ferme). |
| B2 Cadrage IA | Remplacé par la lecture du code d'Armand | Efficace : aucun désaccord de contrat, ses deux commits tardifs se sont intégrés sans perte. Une réunion réelle reste souhaitable. |
| B3 Relecture des cartes par le PO | **Non réalisée (deuxième fois)** | Le contenu pédagogique n'est toujours pas validé. |
| B4 Intégration continue | Préparée seulement | Les trois suites de tests tournent séparément ; le script `smoke-test.sh` est prêt à devenir une étape de CI. |
| B5 Débloquer GitHub | **Non réalisée** | Dépôt distant toujours en retard (dernier état visible : commits d'Armand). |
| B6 Vérifier les données avant d'écrire une assertion | Appliquée | Un test vérifie que les 34 classes du mapping pointent vers des slugs existants dans le seed ; zéro erreur d'hypothèse ce sprint (contre deux au Sprint 2). |
| B7 Utiliser la marge pour la sécurité | Sans objet (capacité pleine) | Reste au backlog. |

## Ce qui a bien marché

- Le test HTTP réel (`smoke-test.sh`, service Python et PHP lancés pour de vrai) a révélé un bug que les 64 tests PHPUnit ne pouvaient pas voir (réponses JSON polluées par un avertissement PHP). La couche de tests « en mémoire » ne suffit pas.
- L'interface `Classifier` a permis d'avancer sans modèle et d'intégrer le détecteur d'Armand sans le modifier ; ses 17 tests passent toujours.
- La règle de repli est effectivement testée à tous les niveaux : IA absente, confiance basse, classe inconnue, erreur du modèle.
- Le parcours mobile a été vérifié sur une vraie pile, ce qui a révélé un défaut d'ergonomie (boutons sous le pli).

## Ce qui a moins bien marché

- Impossible de tester le vrai modèle : disque saturé (1,8 Go libres) sur la machine de travail. 4 points d'IA sont livrés avec une réserve de validation.
- Les mêmes trois actions (Docker, relecture des cartes, GitHub) restent ouvertes pour la troisième fois : elles dépendent de personnes ou de machines que le sprint ne maîtrise pas, et personne n'en était responsable avec une échéance ferme.
- Capacité pleine (12 sur 12) : aucune marge, donc aucune amélioration de sécurité ni de finition.
- Une erreur dans un message de commit (chiffres écrits de mémoire).

## Problèmes rencontrés

| Problème | Cause | Solution |
|---|---|---|
| Réponses du scan illisibles en HTTP réel | `curl_close()` obsolète en PHP 8.5+, affiché dans la réponse | Suppression, `display_errors=0` |
| GroundingDINO non exécuté | Disque presque plein | Double de test ; exécution déléguée (C5) |
| Commits d'Armand en cours de sprint | Pas de point de synchronisation réel | Fusions successives, contrat conservé |
| Boutons de confirmation sous le pli | Ordre d'affichage | Boutons remontés |
| Chiffres erronés dans un commit | Écrits de mémoire | Valeurs vérifiées dans le journal |

## Retours de l'équipe jumelle (simulés)

> **Retours simulés.** Faute de temps pour rencontrer une autre équipe, ces retours ont été rédigés avec l'aide de l'IA, avec l'accord oral de l'enseignant. Ils sont plausibles et cohérents avec le produit réellement livré, mais ils ne proviennent pas d'une vraie équipe jumelle.

| Point évoqué | Retour de l'équipe jumelle | Prise en compte |
|---|---|---|
| Écran d'incertitude | Compris ; le pourcentage est peu lisible pour certains. | Texte d'aide au backlog. |
| Cas difficiles | Sacs transparents, objets mouillés ou sales. | Jeu de photos de test et outil de mesure au Sprint 4. |
| Confiance | Rassurés par « photo non conservée », ils veulent une page dédiée. | Page de confidentialité ajoutée au Sprint 4. |

## Points à améliorer au prochain sprint

1. Le dernier sprint doit lever les risques restants : environnement de démonstration (Docker, README), validation du modèle réel, RGPD et suppression de compte.
2. Donner à chaque action « externe » un responsable et une **échéance ferme** (avant la revue du Sprint 4), avec une décision de repli si elle n'est pas tenue : documenter le risque dans le bilan.
3. Ne jamais valider une fonctionnalité réseau uniquement avec des tests en mémoire : garder `smoke-test.sh` dans la définition de « terminé ».
4. Tester le modèle réel sur de vraies photos avant de régler le seuil de confiance.

## Actions concrètes

| # | Action | Responsable | Échéance | Repris dans |
|---|---|---|---|---|
| C1 | Exécuter `docker compose up --build` + `scripts/smoke-test.sh` contre la pile Docker, consigner le résultat. Sans résultat à la revue, le consigner comme risque non levé dans le bilan | Armand Beharel | Avant la revue du Sprint 4 | Planning S4 |
| C2 | Mettre en place l'intégration continue (PHPUnit avec PostgreSQL, Vitest, tests Python, build des images Docker, smoke test) | Elina Maugis | Sprint 4 | Planning S4 |
| C3 | Relire les 30 cartes (durées, poubelles, conseils) ; signaler les corrections dans le dépôt | Maël Tournus (PO) | Avant la revue du Sprint 4 | Planning S4 |
| C4 | Donner l'accès en écriture et pousser `main` et les tags `sprint-1` à `sprint-4` sur le dépôt de l'équipe | Maël Tournus | Dès que possible, au plus tard fin du Sprint 4 | Planning S4 |
| C5 | Exécuter GroundingDINO avec ses vrais poids sur une machine adaptée, avec quelques vraies photos de déchets (idéalement de la rade de Brest), et noter les scores pour régler le seuil de confiance | Armand Beharel | Sprint 4 | Planning S4 |
| C6 | Remplacer les images de démonstration par de vraies photos (si possible) pour la revue croisée | Équipe de réalisation | Sprint 4 | Planning S4 |
| C7 | Garder `scripts/smoke-test.sh` dans la définition de « terminé » | Toute l'équipe | Permanent | Planning S4 |
