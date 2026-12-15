## Résumé du sprint en deux minutes

| | |
|---|---|
| **Objectif** | Le parcours de scan fonctionne de bout en bout, avec correction manuelle, et l'application marche même sans modèle entraîné. |
| **Engagé / livré** | 12 points sur 12 : Recherche et scan (8), Reconnaissance IA première part (4 sur 13). |
| **Atteint ?** | Oui avec le classifieur de démonstration. **Réserve** : le modèle réel (GroundingDINO) n'a pas été exécuté avec ses poids (disque insuffisant sur la machine de développement). |
| **Résultat visible** | Page de scan avec consentement, caméra ou fichier, trois issues (identifié, incertain, inconnu), correction manuelle, service IA branchable. |
| **Principales difficultés** | Bug invisible aux tests en mémoire (réponses JSON polluées par un avertissement PHP), trouvé par le test sur la pile réelle ; deux commits d'Armand arrivés en cours de sprint. |
| **Décision marquante** | Interface `Classifier` à plusieurs implémentations : le parcours marche sans modèle, le détecteur d'Armand se branche sans être modifié. |

## Fonctionnalités livrées

| Fonctionnalité | Ce que l'utilisateur ou l'équipe obtient | Où dans le code |
|---|---|---|
| Page de scan | Consentement obligatoire avant caméra ou fichier, bouton « Prendre une photo » (caméra arrière du téléphone), import de fichier, aperçu, contrôle du format et du poids (10 Mo) | `frontend/src/pages/scan/Scan.tsx` |
| Trois issues | **Identifié** (confiance suffisante, carte et pourcentage), **incertain** (suggestion à confirmer ou corriger), **inconnu** (liste de correction) | `backend/controllers/ScanController.php` |
| Correction manuelle | « Ce n'est pas la bonne carte », « Non, je choisis moi-même », liste de toutes les cartes avec recherche sans accents | `frontend/src/components/CardPicker.tsx`, `POST /api/scans/{id}/resolve` |
| Repli si l'IA est en panne | Message clair, le choix manuel reste possible | `ScanController::scan`, testé |
| Respect du RGPD | Consentement côté interface et serveur, photo supprimée après analyse, aucune colonne d'image en base, type de fichier lu dans le contenu réel | `ScanController`, table `scans` |
| Service IA (FastAPI) | `POST /predict` (`label`, `confidence`, `slug`), `GET /health`, `/detect` d'Armand conservé | `ai-service/main.py` |
| Interface `Classifier` | `MockClassifier` déterministe (piloté par le nom de fichier) ; `ModelClassifier` ONNX, Keras, PyTorch (TorchScript) ; adaptateur du détecteur GroundingDINO ; choix par `AI_BACKEND` | `ai-service/classifiers/` |
| Correspondance des classes | 34 classes du modèle vers les 30 cartes, classes inconnues gérées | `ai-service/labels_mapping.json` |
| Documentation du modèle | Formats pris en charge, prétraitement, test avec `curl`, ce qui a été testé et ce qui ne l'a pas été | `ai-service/README_MODELE.md` |
| Script de bout en bout | Parcours complet sur la pile réelle | `scripts/smoke-test.sh` |
| Images de démonstration | Cinq images (formes simples, pas de vraies photos) qui pilotent le mock | `docs/demo/` |

**Preuves :** 64 tests PHPUnit, 54 tests Python (dont un vrai modèle ONNX généré dans le test), 37 tests Vitest, script de bout en bout (12 vérifications), parcours réel dans le navigateur (incertain, inconnu puis choix manuel).
