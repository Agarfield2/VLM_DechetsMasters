# Product Backlog DechetsMasters

Dernière mise à jour : fin du Sprint 4 (état final du MVP). Ce fichier est mis à jour à la fin de chaque sprint ; l'état final est repris dans [bilan-mvp.md](bilan-mvp.md).

Source : TD1 « Backlog Scrum » (10 novembre 2026) et TD2 « Risques et opportunités » (12 novembre 2026).

- Product Owner : Maël Tournus
- Scrum Master : Vanille Le Ven
- Équipe de réalisation : Armand Beharel, Elina Maugis

## 1. Backlog estimé (66 points)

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

## 2. Éléments transverses (issus de TD1, « éléments manquants identifiés après recul »)

| Élément | Traitement dans le MVP |
|---|---|
| Maquettes mobile first et charte graphique | Sprint 1 (charte en variables CSS, composants de base). Les maquettes sont réalisées directement sous forme de pages HTML/CSS responsives, vérifiées à 375 px. |
| RGPD minimal : consentement avant photo et localisation, mots de passe hachés, photos non conservées | Consentement avant l'accès caméra (Sprint 3), mots de passe hachés (Sprint 2), suppression des photos et mentions (Sprint 4). La géolocalisation n'est pas utilisée dans le MVP. |
| Règle de repli IA (TD2, risque technique n°1) | Correction manuelle si confiance inférieure à 0,6 ou classe inconnue (Sprint 3, finalisée au Sprint 4). |

## 3. Plan de capacité

| Sprint | Capacité (points) | Contenu prévu | Points engagés |
|---|---:|---|---:|
| S1 | 8 | Navigation (3) + Base de données des cartes (5) | 8 |
| S2 | 12 | Compte et connexion (5) + Affichage des cartes (3) + Rareté (2) | 10 |
| S3 | 12 | Scan (8) + IA, part 1 (4) | 12 |
| S4 | 8 | Collection (5) + IA, part 2 (3) | 8 |
| Total | 40 | | 38 |

Les 2 points de marge du Sprint 2 restent volontairement libres (risque de découverte sur l'authentification). Les 6 points d'IA restants (13 moins 7) restent au backlog : entraînement et amélioration avec de vraies photos de la rade de Brest.

## 4. Définition de « terminé » (DoD)

1. Fonctionne en local avec `docker compose up` (ou instructions claires dans le README).
2. Testé (PHP, composant React clé, endpoint Python) et résultat consigné dans le journal technique.
3. Commit clair sur une branche de fonctionnalité, fusionné dans `main`, aucun secret dans le dépôt.
4. Mobile first vérifié (viewport 375 px).

## 5. Plan et réalisé

| Sprint | Capacité | Engagés | Livrés |
|---|---:|---:|---:|
| S1 | 8 | 8 | 8 |
| S2 | 12 | 10 | 10 |
| S3 | 12 | 12 | 12 |
| S4 | 8 | 8 | 8 |
| Total | 40 | 38 | 38 |

Restent au backlog : 28 points (IA 6, score 3, coins 3, marché 8, amis et échanges 8). Détail et dettes de vérification dans [bilan-mvp.md](bilan-mvp.md).
