# Rapport de suivi du projet DechetsMasters

**Réalisation d'un MVP en 4 sprints Scrum** : TP de gestion de projet Scrum, M2, ISEN.

| | |
|---|---|
| Projet | DechetsMasters : application web « à la WikiMasters » de collecte de cartes de déchets par scan |
| Équipe | Maël Tournus (Product Owner), Vanille Le Ven (Scrum Master), Armand Beharel et Elina Maugis (équipe de réalisation) |
| Pitch | « Et si les déchets devenaient les prochaines cartes à collectionner ? » Contexte : zéro déchet dans la rade de Brest |
| Dépôt | https://github.com/Agarfield2/VLM_DechetsMasters (branche `main`, tags `sprint-1` à `sprint-4`) |
| Rapport établi le | 15 décembre 2026, à partir du code, des tests et de l'historique Git |

## Comment lire ce rapport

Ce document rassemble, dans l'ordre, tout ce qui a été produit pendant le projet :

1. **Contexte et méthode** : l'équipe, la vision, l'organisation Scrum appliquée.
2. **Un chapitre par sprint** (chapitres 3 à 6). Chaque chapitre commence par un **résumé de deux minutes** et la **liste des fonctionnalités livrées**, puis reprend les quatre documents du sprint : planning, journal technique, revue de sprint, rétrospective et feedback.
3. **Synthèse** : bilan du MVP, vitesse prévue contre réelle, backlog restant, risques du TD2 (chapitre 7).
4. **Réflexion finale** d'environ 1000 mots (chapitre 8).
5. **Annexes** : événements postérieurs au Sprint 4, structure du dépôt et lancement, historique Git.

**Règle d'honnêteté.** Les rapports décrivent ce qui s'est réellement passé dans le code : vrais bugs, vraies difficultés, vrais écarts entre points engagés et livrés. Ce qui n'a pas pu être vérifié est dit comme tel (Docker, intégration continue, modèle d'IA réel). Les **retours de l'équipe jumelle sont simulés** : faute de temps pour rencontrer une autre équipe, ils ont été rédigés avec l'aide de l'IA, avec l'accord oral de l'enseignant, et sont signalés comme tels dans chaque revue et chaque rétrospective.

## Contexte du projet

### Vision produit

Le joueur photographie un déchet, une IA l'identifie, et il débloque une **carte** : informations sur l'objet, temps de dégradation, pollution, comment le recycler et dans quelle poubelle le jeter. Les cartes sont rangées en familles (plastiques, métaux, verre, papier et carton, organiques, dangereux, autres) et ont une **rareté** (commune, peu commune, rare, légendaire).

### Architecture imposée

| Couche | Technologie |
|---|---|
| Frontend | React + TypeScript + HTML5/CSS3, mobile first, responsive |
| Backend | PHP, API REST (comptes, connexion, cartes, collection, scan) |
| Base de données | PostgreSQL |
| Service d'IA | Python (FastAPI), reconnaissance d'images |
| Versionnement | Git : un commit par tâche, branches par fonctionnalité, tag de fin de sprint |

Flux d'un scan : React envoie la photo au PHP, PHP la transmet au service Python, Python renvoie la classe détectée avec un score de confiance, PHP cherche la carte dans PostgreSQL, React affiche la carte et l'ajoute à la collection.

### Périmètre du MVP

Capacité prévue : 8 + 12 + 12 + 8 = **40 points** sur un backlog de **66 points** (60 %). Estimations : Création de compte et connexion 5, Page d'accueil et navigation 3, Base de données des cartes 5, Affichage des cartes 3, Recherche et scan 8, Collection personnelle 5, Système de rareté 2, Reconnaissance IA 13. **Reportés hors MVP** : score utilisateur (3), coins (3), marché des cartes (8), amis et échanges (8).

Exigences transverses : maquettes mobile first et charte graphique, RGPD minimal (consentement avant photo et géolocalisation, mots de passe hachés, photos non conservées au-delà du besoin), repli manuel si l'IA doute ou se trompe (arbitrage du TD2).

## Méthode Scrum appliquée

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
