# Brancher le modèle de reconnaissance

Le service IA (`ai-service/`, FastAPI) expose `POST /predict` et `GET /health`. Derrière, une interface `Classifier` a plusieurs implémentations, choisies par la variable d'environnement `AI_BACKEND`.

| `AI_BACKEND` | Comportement |
|---|---|
| (absent) | `model` si un fichier de modèle est dans `ai-service/model/`, sinon `mock`. La démo fonctionne donc toujours. |
| `mock` | `MockClassifier` : résultat déterministe, piloté par le nom du fichier (voir plus bas). Pour les tests et la démo. |
| `model` | `ModelClassifier` si un fichier de modèle est dans `ai-service/model/` ; **sinon le détecteur GroundingDINO de l'équipe** (`models/waste_model.py`, aucun fichier local nécessaire, poids téléchargés depuis Hugging Face au premier appel). |

## 1. Contrat de l'API

```bash
curl -s -X POST http://127.0.0.1:8000/predict -F "file=@photo.jpg;type=image/jpeg"
```

```json
{ "label": "plastic bottle", "confidence": 0.91, "slug": "bouteille-plastique", "backend": "mock" }
```

| Champ | Sens |
|---|---|
| `label` | classe du modèle |
| `confidence` | score entre 0 et 1 |
| `slug` | carte correspondante d'après `labels_mapping.json`, ou `null` si la classe est inconnue |
| `backend` | `mock`, `model` ou `grounding-dino` |

Erreurs : `400` image invalide ou format non pris en charge (JPEG, PNG, WebP), `413` image trop lourde (10 Mo), `422` champ `file` absent, `503` modèle indisponible (message lisible), `500` échec d'inférence (sans détail interne). L'ancien point d'entrée `POST /detect` (détection avec boîtes, GroundingDINO) est conservé tel quel.

Vérifier l'état : `curl -s http://127.0.0.1:8000/health`, la section `classifier` indique le backend et s'il est prêt.

## 2. Le fichier de correspondance `labels_mapping.json`

Associe chaque **classe du modèle** (en minuscules) au **slug d'une carte** de la base (`db/seed.sql`).

```json
{ "mapping": { "plastic bottle": "bouteille-plastique", "cigarette butt": "megot" },
  "ignore": ["background"] }
```

- Une classe absente du fichier, ou listée dans `ignore`, donne `slug: null` : le joueur corrige à la main.
- Majuscules, tirets et underscores sont ignorés (`Plastic-Bottle` = `plastic bottle`).
- Plusieurs classes peuvent pointer vers la même carte.
- Un test vérifie que chaque slug existe dans le seed (`tests/test_ai_predict.py`).
- Pour utiliser un autre fichier : variable `LABELS_MAPPING_PATH`.

**Si le modèle a d'autres classes que celles du fichier, c'est ici qu'il faut adapter** (une ligne par classe).

## 3. Déposer un modèle entraîné

Copier le fichier dans `ai-service/model/` (ignoré par Git : un modèle pèse plusieurs Mo). Formats pris en charge :

| Format | Extensions | Bibliothèque requise |
|---|---|---|
| ONNX | `.onnx` | `onnxruntime` |
| Keras | `.keras`, `.h5` | `keras` ou `tensorflow` |
| PyTorch (TorchScript) | `.pt`, `.pth`, `.ts` | `torch` |
| GroundingDINO | (aucun fichier) | `torch`, `transformers` |

Les bibliothèques ne sont importées **que** pour le format utilisé ; le service démarre sans elles. Installer celles dont on a besoin :

```bash
pip install -r ai-service/requirements-model.txt   # torch, torchvision, transformers, numpy
pip install onnxruntime                              # ONNX
pip install tensorflow                               # ou : pip install keras (Keras)
```

Ajouter à côté du modèle :

- `labels.txt` : une classe par ligne, **dans l'ordre des sorties du modèle** ;
- `model_config.json` (optionnel) pour régler le prétraitement.

```json
{
  "input_size": [224, 224],
  "normalization": "zero_one",
  "channels_first": false,
  "output": "auto"
}
```

| Réglage | Valeurs | À quoi ça sert |
|---|---|---|
| `input_size` | `[hauteur, largeur]` | taille d'entrée attendue par le modèle (défaut 224 × 224) |
| `normalization` | `zero_one` (pixels / 255), `minus_one_one` (/ 127,5 − 1), `imagenet` (moyenne et écart-type ImageNet), `none` (0 à 255) | doit être **la même** que pendant l'entraînement |
| `channels_first` | `true` / `false` | `true` pour (1, 3, H, W), typique de PyTorch et ONNX exporté de PyTorch ; `false` pour (1, H, W, 3), typique de Keras |
| `output` | `auto`, `softmax`, `probabilities` | `softmax` si le modèle renvoie des logits ; `auto` devine |
| `format` | `onnx`, `keras`, `torch` | force le format si l'extension est trompeuse |
| `allow_pickle` | `true` / `false` | PyTorch : voir l'avertissement ci-dessous |

Une erreur de normalisation ou d'ordre des canaux ne plante pas : le modèle répond, mais avec des scores faibles ou faux. **Si les prédictions semblent absurdes, vérifier d'abord `normalization` et `channels_first`.**

**Sécurité PyTorch** : exporter le modèle en TorchScript (`torch.jit.trace` ou `torch.jit.script`). Un fichier `.pt` classique (pickle) peut exécuter du code arbitraire à l'ouverture ; il n'est chargé que si `"allow_pickle": true`, et seulement si vous faites confiance à sa provenance.

## 4. Lancer

```bash
cd ai-service
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt            # + requirements-model.txt pour un vrai modèle
AI_BACKEND=model uvicorn main:app --host 127.0.0.1 --port 8000
```

Variables utiles : `AI_BACKEND`, `AI_MODEL_DIR` (autre dossier de modèle), `LABELS_MAPPING_PATH`, `WASTE_CATEGORIES` (classes demandées à GroundingDINO ; par défaut, toutes celles du mapping), et les seuils `GROUNDING_DINO_*` documentés dans [../docs/architecture/architecture-technique.md](../docs/architecture/architecture-technique.md).

Le seuil de confiance en dessous duquel le joueur doit corriger est réglé côté backend PHP (`AI_CONFIDENCE_THRESHOLD`, 0,6 par défaut). Pour GroundingDINO, dont les scores sont plus bas, une valeur proche de `GROUNDING_DINO_CONFIRMATION_THRESHOLD` (0,55) est plus adaptée.

## 5. Avec Docker, et mesurer le modèle sur de vraies photos

```bash
# Service IA avec le vrai modèle (image de plusieurs Go, poids téléchargés au premier scan)
docker compose -f docker-compose.yml -f docker-compose.model.yml up --build
```

Pour **mesurer** le modèle et **régler le seuil de confiance**, organiser des photos par carte attendue (un sous-dossier par slug, `inconnu/` pour les déchets sans carte) puis lancer :

```bash
python scripts/evaluate_model.py photos/ --url http://127.0.0.1:8000
```

Le rapport donne la précision globale et par carte, les principales confusions, et pour chaque seuil la couverture (part des photos tranchées sans correction) et la précision de ces photos. Il recommande le plus petit seuil qui atteint la précision visée (90 % par défaut) : c'est la valeur à mettre dans `AI_CONFIDENCE_THRESHOLD`. Attention : avec le `mock`, le résultat dépend du nom du fichier, la mesure n'a donc aucun sens ; elle ne vaut qu'avec un vrai modèle.

Une fois l'application utilisée, `db/queries/scan_quality.sql` mesure le taux de correction réel des joueurs (scans corrigés / scans tranchés par l'IA).

## 6. Le classifieur de démonstration (`mock`)

Résultat déterministe (même image, même réponse). Le **nom du fichier** permet de démontrer chaque parcours sans vraie photo :

| Nom du fichier contient | Résultat |
|---|---|
| une classe ou un slug (`megot.jpg`, `plastic-bottle.png`, `pile.jpg`) | cette classe, confiance 0,93 |
| `flou`, `blur` ou `low` | confiance 0,41 (sous le seuil : correction demandée) |
| `inconnu` ou `unknown` | classe hors mapping (correction manuelle) |
| autre chose | classe et confiance (0,70 à 0,98) dérivées du contenu de l'image |

Des images d'exemple sont dans `docs/demo/`.

## 7. Ce qui a été testé, et ce qui ne l'a pas été

| Élément | État |
|---|---|
| `MockClassifier`, `labels_mapping.json`, fabrique, `/predict`, `/health`, erreurs | Testés (`python -m unittest discover -s tests`) |
| Chargeur **ONNX** | Testé avec un vrai petit modèle ONNX généré dans le test |
| Adaptateur **GroundingDINO** | Testé avec un détecteur simulé ; **jamais exécuté avec les vrais poids** sur la machine de développement du projet (disque insuffisant pour torch et les poids) |
| Chargeurs **Keras** et **PyTorch** | Code écrit, cas d'erreur testés ; **non testés avec de vrais fichiers de modèle** |
| Outil `scripts/evaluate_model.py` | Testé (calculs, seuil recommandé, cas limites) et essayé sur le service réel en mode `mock` ; **jamais sur un vrai modèle** |
| Image Docker avec modèle (`WITH_MODEL=1`) | Écrite, **jamais construite** (Docker absent de la machine de développement) |
| Précision sur de vraies photos de déchets | **Non mesurée** : 6 des 13 points IA restent au backlog (amélioration avec de vraies photos de la rade de Brest) |
