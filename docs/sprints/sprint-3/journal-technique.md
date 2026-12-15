# Sprint 3 : journal technique

Objectif : un parcours de scan complet, avec correction manuelle et un service IA branchable (voir [planning.md](planning.md)).

## 1. Bilan chiffré

| Indicateur | Valeur |
|---|---|
| Capacité annoncée | 12 points |
| Points engagés | 12 |
| Points livrés | 12 (Scan 8, IA première part 4), avec les réserves ci-dessous sur le modèle réel |
| Tests PHPUnit | 64 tests, 189 assertions, tous réussis (23 ajoutés) |
| Tests Python | 54 tests, 53 réussis, 1 ignoré (PyTorch non installé) ; 37 ajoutés, les 17 tests d'Armand passent toujours |
| Tests Vitest | 37 tests, tous réussis (15 ajoutés) |
| Parcours de bout en bout (`scripts/smoke-test.sh`) | 12 vérifications sur 12 |
| Tag Git | `sprint-3` |

**Réserves honnêtes sur les 4 points d'IA.** Livré : l'interface `Classifier`, le `MockClassifier`, les chargeurs, le mapping, `/predict`, l'adaptation du détecteur d'Armand. **Non vérifié** : le détecteur GroundingDINO n'a jamais tourné avec ses vrais poids (disque presque plein sur la machine de développement, 1,8 Go libres, alors que torch et les poids dépassent ce volume) ; les chargeurs Keras et PyTorch n'ont jamais été exécutés sur de vrais fichiers de modèle ; la précision sur de vraies photos n'est pas mesurée. Seul le chargeur ONNX a été testé pour de vrai, avec un petit modèle généré dans le test. Ces risques sont dans le backlog (6 points d'IA restants) et les actions de la rétrospective.

## 2. Tâches réalisées

| # | Tâche | État | Branche |
|---|---|---|---|
| T1 | Interface `Classifier`, `MockClassifier`, fabrique par `AI_BACKEND` | Faite | `feat/ai-classifier` |
| T2 | `ModelClassifier` : ONNX, Keras, PyTorch, adaptateur GroundingDINO | Faite (voir réserves) | `feat/ai-classifier` |
| T3 | `labels_mapping.json` (34 classes vers les 30 cartes) | Faite | `feat/ai-classifier` |
| T4 | `/predict`, `/health` enrichi, `/detect` conservé | Faite | `feat/ai-classifier` |
| T5 | Tests Python, `README_MODELE.md` | Faite | `feat/ai-classifier` |
| T6 | Table `scans`, `PythonService::predict`, `POST /api/scan`, `POST /api/scans/{id}/resolve` | Faite | `feat/backend-scan` |
| T7 | Tests PHPUnit du scan avec faux service IA | Faite | `feat/backend-scan` |
| T8 | Page de scan : consentement, caméra / fichier, aperçu, résultat | Faite | `feat/frontend-scan` |
| T9 | Correction manuelle (confirmer ou choisir) | Faite | `feat/frontend-scan` |
| T10 | Tests Vitest et vérification sur la pile réelle | Faite | `feat/frontend-scan` |
| T11 | Rapports | Faite | `docs/sprint-3` |

Ajouts non prévus au planning : script `scripts/smoke-test.sh`, images de démonstration `docs/demo/`, branche `docs/sprint-3-planning`.

## 3. Décisions techniques

| Décision | Raison |
|---|---|
| On conserve le travail d'Armand : `/detect` côté Python et son contrat (`status`, `top_detection`) inchangés ; `GroundingDinoClassifier` l'enveloppe dans l'interface `Classifier` ; son relais brut reste disponible sur `POST /api/scan/detect` | Ne pas écraser le travail d'un membre, rester compatible avec ses 17 tests et sa documentation (qui a reçu une note de mise à jour). |
| `POST /api/scan` change de contrat par rapport à sa première version : connexion et consentement requis, réponse `identified` / `uncertain` / `unknown` | C'est le parcours produit du TD1 (carte retrouvée en base, correction manuelle). |
| Mapping des classes dans `ai-service/labels_mapping.json`, côté IA, et `/predict` renvoie directement le `slug` | Le fichier est au plus près du modèle (c'est lui qu'on adapte quand le modèle change) ; PHP ne fait que chercher la carte. |
| Seuil de confiance côté PHP (`AI_CONFIDENCE_THRESHOLD`, 0,6) | Même règle de repli quel que soit le classifieur. À régler à 0,55 avec GroundingDINO (seuil de confirmation d'Armand). |
| À la fin du Sprint 3, `AI_BACKEND` absent : `model` si un fichier de modèle est présent, sinon `mock` | Comportement historique de la démo à cette date; voir le README pour le défaut actuel (Qwen). |
| `AI_BACKEND=model` sans fichier : détecteur GroundingDINO de l'équipe | C'est le seul « modèle » disponible à ce jour et il ne nécessite aucun fichier local. |
| Mock déterministe, **piloté par le nom du fichier** (`megot.png`, `photo-flou.png`, `objet-inconnu.png`) | Permet de démontrer et tester les trois issues sans vraies photos. Limite assumée : ce n'est pas de l'IA. |
| Importations paresseuses (`onnxruntime`, `keras`, `torch`, `transformers`) | Le service démarre sans bibliothèques lourdes ; une dépendance manquante donne un message clair (503) et non un plantage. |
| PyTorch : seulement TorchScript par défaut, `torch.load` d'un pickle uniquement avec `allow_pickle: true` | Un pickle peut exécuter du code arbitraire à l'ouverture. |
| Le scan exige une connexion | Les scans sont rattachés à un joueur (la collection du Sprint 4 en dépend). |
| Une IA en panne ne bloque pas : le scan passe en `unknown` avec un message, le joueur choisit sa carte | Règle de repli du TD2 : le parcours fonctionne même si l'IA est absente. |
| La photo n'est jamais écrite sur disque par l'application ; le fichier temporaire PHP est supprimé juste après l'analyse ; la table `scans` n'a aucune colonne d'image (testé) | RGPD : photos non conservées. |
| Type d'image déterminé par le contenu réel du fichier (et non son nom) | Un fichier `.png` qui contient du PHP est refusé (415, testé). |
| Un scan « identifié » reste corrigeable (« Ce n'est pas la bonne carte ») | L'IA peut se tromper avec une confiance élevée. |

## 4. Problèmes techniques rencontrés

| # | Problème | Cause | Solution |
|---|---|---|---|
| 1 | Deux commits d'Armand arrivés en cours de sprint (« Config Model », puis « Documentation IA ») | Travail parallèle sans point de synchronisation | Fusion de `origin/main` à chaque fois (un conflit sur `.env.example`, un sur sa documentation, résolus sans perdre son contenu) ; son contrat IA conservé. |
| 2 | Le détecteur GroundingDINO ne peut pas être exécuté ici | 1,8 Go de disque libre ; torch, transformers et les poids dépassent ce volume | Détecteur testé avec un double ; exécution réelle laissée à l'équipe (action C5). |
| 3 | **Bug réel** : en HTTP, les réponses du scan étaient précédées de `<br /><b>Deprecated</b>: Function curl_close()…` et donc illisibles | `curl_close()` est obsolète depuis PHP 8.5 ; le serveur intégré affiche les avertissements dans la réponse. Les tests PHPUnit (en mémoire) ne pouvaient pas le voir, il a été trouvé par le test HTTP réel | Suppression des `curl_close()` (sans effet depuis PHP 8.0) et `display_errors=0` dans `public/index.php`. |
| 4 | Message de commit erroné : « 33 classes vers 28 cartes » | Chiffres écrits de mémoire | Valeurs réelles : 34 classes, 30 cartes toutes couvertes (vérifié par un test). Message de commit non réécrit (historique conservé). |
| 5 | Risque de faux positif du mock : le mot « tire » aurait été trouvé dans « entire » | Recherche par sous-chaîne | Comparaison par mots entiers, test ajouté. |
| 6 | Un test attendait un message accentué (`Dépendance`) alors que le code produit `Dependance` | Incohérence de convention dans les messages Python | Test aligné sur le code. |
| 7 | Ergonomie mobile : les boutons « Oui, c'est cette carte » se retrouvaient sous le pli, derrière une longue fiche | Fiche affichée avant les boutons | Boutons remontés au-dessus de la fiche (vu sur la vérification réelle à 375 px). |
| 8 | Avertissement `starlette.testclient` : usage de `httpx` obsolète | Nouvelle version de Starlette | Sans effet sur les résultats ; à traiter si la dépendance change. |
| 9 | Push vers GitHub toujours impossible | Pas d'accès en écriture sur la machine de travail | Reste ouvert (action C4). |

## 5. Tests exécutés

| Test | Résultat |
|---|---|
| PHPUnit (`ScanApiTest` : identifié, incertain, seuil inclusif et configurable, classe inconnue, slug absent de la base, IA en panne, consentement refusé et aucun appel IA, authentification, photo supprimée, aucune colonne d'image, type détecté par le contenu, image absente ou trop grosse, correction : confirmée, corrigée, scan d'un autre joueur refusé) | 64 tests au total, tous réussis |
| Python (`tests/test_ai_predict.py` : mapping, déterminisme du mock, fabrique, adaptateur GroundingDINO, erreurs du chargeur, **chargeur ONNX réel**, endpoint `/predict`) et les tests d'Armand | 53 réussis, 1 ignoré (PyTorch) |
| Vitest (consentement, `capture`, multipart sans `Content-Type`, fichier invalide, trop gros, erreur serveur, aperçu libéré, trois issues, correction, panne IA) | 37 sur 37 |
| `scripts/smoke-test.sh` sur la vraie pile (service Python réel, PHP, PostgreSQL) | 12 vérifications OK |
| Navigateur réel à 375 px : photo « floue » (incertain, 41 %), objet inconnu puis choix manuel de la bouteille | Conforme ; lignes `scans` vérifiées en base (`corrected`, `uncertain`) |
| Cas « identifié » dans le navigateur | Couvert par Vitest et `smoke-test.sh`, **non rejoué dans le navigateur** |
| `tsc`, `oxlint`, build | Sans erreur ni avertissement |
| `docker compose up` | Non exécuté (Docker absent) |
| GroundingDINO avec les vrais poids, Keras et PyTorch avec de vrais modèles, précision sur de vraies photos | **Non testés** |

## 6. Historique Git

Fusions de `origin/main` (deux fois : « Config Model », « Documentation IA »). Branches fusionnées avec `--no-ff` : `docs/sprint-3-planning`, `feat/ai-classifier`, `feat/backend-scan`, `feat/frontend-scan`, `docs/sprint-3`. Tag : `sprint-3`.
