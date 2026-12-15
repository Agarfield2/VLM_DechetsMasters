# Sprint 3 : planning

| | |
|---|---|
| Sprint | 3 sur 4 |
| Capacité annoncée | 12 points |
| Points engagés | 12 points |
| Product Owner | Maël Tournus |
| Scrum Master | Vanille Le Ven |
| Équipe de réalisation | Armand Beharel, Elina Maugis |

## Objectif de sprint

> Le parcours de scan fonctionne de bout en bout : un joueur connecté consent, envoie une photo, le service IA propose une classe, le backend retrouve la carte, et si l'IA doute ou se trompe le joueur corrige à la main. L'application fonctionne même sans modèle entraîné (classifieur de démonstration).

## Éléments du backlog engagés

| Élément | Points | Critères d'acceptation |
|---|---:|---|
| Recherche et scan des déchets | 8 | Page de scan avec consentement obligatoire avant l'envoi, prise de photo (caméra du téléphone) ou import de fichier, aperçu ; endpoint PHP `POST /api/scan` protégé ; la photo n'est pas conservée ; résultat « identifié », « incertain » ou « inconnu » ; correction manuelle (liste des cartes avec recherche) ; enregistrement du scan (sans l'image). |
| Reconnaissance IA, première part | 4 sur 13 | Service FastAPI `POST /predict` et `GET /health` ; interface `Classifier` avec `MockClassifier` et `ModelClassifier` ; choix par `AI_BACKEND` ; `labels_mapping.json` ; classes inconnues gérées ; adaptation du détecteur GroundingDINO d'Armand ; `README_MODELE.md`. |
| **Total** | **12** | |

## Entrées du sprint

- Le commit « Config Model » d'Armand (prompts à synonymes, NMS, seuil de confirmation 0,55) a été fusionné dans `main` en début de sprint : le travail du sprint s'appuie sur ce code, il ne le remplace pas.
- Règle de repli (TD2) : confiance sous le seuil (0,6 par défaut, réglable) ou classe inconnue, alors correction manuelle.

## Découpage en tâches

| # | Tâche | Branche |
|---|---|---|
| T1 | Interface `Classifier`, `MockClassifier` (déterministe), fabrique par `AI_BACKEND` | `feat/ai-classifier` |
| T2 | `ModelClassifier` : GroundingDINO (code d'Armand), ONNX, Keras, PyTorch, importations paresseuses | `feat/ai-classifier` |
| T3 | `labels_mapping.json` et gestion des classes inconnues | `feat/ai-classifier` |
| T4 | Endpoints `/predict` et `/health`, conservation de `/detect` | `feat/ai-classifier` |
| T5 | Tests Python (mock, mapping, API, chargeur ONNX) et `README_MODELE.md` | `feat/ai-classifier` |
| T6 | Table `scans` ; `PythonService::predict` ; `POST /api/scan`, `POST /api/scans/{id}/resolve` | `feat/backend-scan` |
| T7 | Tests PHPUnit du scan (serveur IA simulé) | `feat/backend-scan` |
| T8 | Page de scan : consentement, caméra / fichier, aperçu, résultat | `feat/frontend-scan` |
| T9 | Correction manuelle : confirmer la suggestion ou choisir une carte | `feat/frontend-scan` |
| T10 | Tests Vitest du parcours et vérification réelle sur la pile complète | `feat/frontend-scan` |
| T11 | Rapports de sprint | `docs/sprint-3` |

## Actions issues de la rétrospective du Sprint 2

| # | Action | Traitement dans ce sprint |
|---|---|---|
| B1 | Exécuter `docker compose up` sur une machine avec Docker | **Reste ouverte** : Docker absent de la machine de travail. Pas de preuve à ce jour. |
| B2 | Réunion de cadrage IA (format de `/predict`, mapping, seuil, GroundingDINO) | Remplacée par une **lecture du code d'Armand** et une fusion de ses derniers commits ; pas de réunion réelle. À organiser si l'équipe souhaite changer le contrat. |
| B3 | Relecture des 30 cartes par le PO | Reste ouverte. |
| B4 | Intégration continue | Préparée (les trois suites de tests sont désormais indépendantes et lançables en une commande) ; mise en place prévue au Sprint 4. |
| B5 | Débloquer l'accès GitHub et pousser les tags | Reste ouverte : l'accès en écriture au dépôt manque sur la machine de travail. |
| B6 | Vérifier les données avant d'écrire une assertion | Appliquée aux tests de ce sprint. |
| B7 | Utiliser la marge pour la sécurité | Non engagée ce sprint (capacité pleine : 12 points sur 12). |

## Définition de « terminé » (rappel)

1. Fonctionne en local (Docker ou scripts).
2. Tests écrits et consignés (PHP, composant React, endpoint Python).
3. Commit sur branche, fusion dans `main`, aucun secret.
4. Mobile first vérifié à 375 px.

## Risques du sprint

| Risque | Réponse prévue |
|---|---|
| Format du modèle entraîné inconnu | Interface `Classifier`, chargeurs Keras, ONNX, PyTorch et GroundingDINO, `MockClassifier` pour continuer sans attendre. |
| Le modèle réel ne peut pas être testé sur la machine de travail (espace disque et dépendances lourdes) | Chargeur ONNX testé avec un petit modèle généré ; GroundingDINO testé avec des doubles ; l'exécution réelle reste à faire par l'équipe (voir journal). |
| Capacité entièrement engagée (12 sur 12), sans marge | Périmètre IA limité à l'interface, au mock et aux chargeurs ; amélioration de la précision reportée au backlog. |
| Confidentialité des photos | Consentement avant l'envoi, aucune écriture sur disque côté PHP, seule la prédiction est enregistrée. |
