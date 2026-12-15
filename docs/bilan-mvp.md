# Bilan du MVP DechetsMasters

Synthèse factuelle établie à partir des journaux techniques des quatre sprints ([1](sprints/sprint-1/journal-technique.md), [2](sprints/sprint-2/journal-technique.md), [3](sprints/sprint-3/journal-technique.md), [4](sprints/sprint-4/journal-technique.md)). Rien ici n'est estimé : les chiffres viennent des tests exécutés et de l'historique Git. La durée réelle des sprints n'a pas été chronométrée : les « sprints de 2 heures » du plan ont été tenus par le périmètre engagé, pas par l'horloge.

## 1. Vitesse : prévue contre réelle

| Sprint | Capacité prévue | Points engagés | Points livrés | Écart avec la capacité | Remarque |
|---|---:|---:|---:|---:|---|
| 1 | 8 | 8 | 8 | 0 | Navigation 3, Base de données des cartes 5 |
| 2 | 12 | 10 | 10 | -2 | 2 points de marge volontaires, non consommés |
| 3 | 12 | 12 | 12 | 0 | Scan 8, IA part 1 : 4 (modèle réel non validé) |
| 4 | 8 | 8 | 8 | 0 | Collection 5, IA part 2 : 3 (modèle réel non validé) |
| **Total** | **40** | **38** | **38** | **-2** | 95 % de la capacité, 58 % du backlog de 66 points |

Aucun point engagé n'a été abandonné. La vitesse réelle (9,5 points par sprint en moyenne) est proche de l'hypothèse de départ (8 à 12). Une réserve s'impose : les 7 points d'IA livrés sont **livrés au sens du périmètre défini** (interface, mock, chargeurs, mapping, outillage de mesure), pas au sens « reconnaissance validée sur de vraies photos ».

## 2. État du backlog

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

## 3. Ce qui reste (hors MVP et dettes)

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

## 4. Qualité mesurée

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

## 5. Les risques du TD2 : où en est-on ?

| Risque ou opportunité (TD2) | État |
|---|---|
| Scan qui reconnaît mal les déchets | **Traité par la conception, pas par la mesure** : repli sur la correction manuelle (confiance basse, classe inconnue, IA en panne), testé à tous les niveaux. La qualité de reconnaissance du modèle réel n'est pas mesurée. |
| Coûts d'hébergement et d'IA | Non évalué ; l'image IA est légère par défaut et le modèle est optionnel. |
| Adoption (collection pas assez attractive) | Collection avec progression, doublons, cartes verrouillées ; à tester auprès de vrais joueurs (les retours de l'équipe jumelle étant simulés, cette hypothèse n'a pas été vérifiée par de vrais joueurs). |
| Bugs au lancement | Réduits par 198 tests et un script de bout en bout ; la CI n'a pas encore tourné. |
| Absence d'un développeur | Documentation, historique par branches, README ; la connaissance est écrite. |
| **Perte de données** | **Traité tardivement** : pendant les quatre sprints, le dépôt GitHub n'a rien reçu (accès en écriture manquant sur la machine de travail), donc le risque est resté ouvert. L'envoi complet (commits, tags, branches) a été fait après le Sprint 4, une fois l'accès configuré. |

### Mise à jour post-MVP (décembre 2026)

Qwen2.5-VL-7B-Instruct quantifié Q4_K_M est maintenant le classifieur par défaut
de `/predict`, choisi après essais manuels sur le site. Le serveur `llama-server`
et les poids Qwen doivent être présents et lancés séparément. Le benchmark TACO
réalisé mesure la localisation de boîtes et ne remplace pas une évaluation de
classification; les scores de confiance de Qwen ne sont pas calibrés.
| Retard de réponse du client | Deux relectures du PO demandées trois fois sans retour : exactement ce risque, observé. |
| Statistiques environnementales | Opportunité : les scans (étiquette, confiance, carte, date) sont enregistrés sans photo ; il manque le lieu (volontairement non collecté). |

## 6. Cohérence avec le contexte du cours

- Trois livrables écrits par sprint (planning, journal technique, revue, rétrospective) et un tag Git par sprint (`sprint-1` à `sprint-4`).
- Chaque rétrospective évalue l'effet des actions de la précédente ; celles qui n'ont pas été tenues sont dites telles (Docker, relecture des cartes, GitHub : ce dernier point n'a été réglé qu'après le dernier sprint).
- Les retours de l'équipe jumelle sont **simulés** (rédigés avec l'aide de l'IA, avec l'accord oral de l'enseignant, faute de temps pour rencontrer une autre équipe) et signalés comme tels dans chaque revue et rétrospective.

## 7. Mise à jour de clôture (déclarée par l'équipe, 15 décembre 2026)

- **Contenu des cartes** : relecture des 30 cartes par le Product Owner faite. La dette de contenu du tableau du chapitre 3 est soldée pour ce point (restent les vraies photos de démonstration).
- **IA** : le modèle open source retenu (Qwen2.5-VL, voir l'annexe A) a reconnu correctement les déchets lors des essais de l'équipe sur le site. Il s'agit d'essais manuels déclarés. L'équipe indique une **confiance moyenne de 0,95 pour une bonne réponse et de 0,47 pour une mauvaise réponse** (taille de l'échantillon non précisée) : l'écart est net, et le seuil de repli de 0,6 du backend se situe entre ces deux moyennes, ce qui va dans le sens attendu (lecture de ce rapport, à confirmer sur un échantillon étiqueté ; un taux de bonnes réponses n'est pas consigné). La reconnaissance par IA reste comptée à 7 points sur 13 au sens du backlog, la mesure systématique faisant partie des 6 points restants.
- **Retours de l'équipe jumelle** : simulés, voir le chapitre 2 ; ils pourront être remplacés par de vrais retours si une équipe jumelle est rencontrée.

