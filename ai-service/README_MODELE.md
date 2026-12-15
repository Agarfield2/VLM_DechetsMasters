# Brancher le modèle de reconnaissance

Le service IA (`ai-service/`, FastAPI) expose `POST /predict` et `GET /health`. Derrière, une interface `Classifier` a plusieurs implémentations, choisies par la variable d'environnement `AI_BACKEND`.

| `AI_BACKEND` | Comportement |
|---|---|
| (absent) | `qwen` : classifieur par défaut du projet; le serveur local Qwen doit être lancé. |
| `mock` | `MockClassifier` : résultat déterministe, piloté par le nom du fichier (voir plus bas). Pour les tests et la démo. |
| `model` | `ModelClassifier` si un fichier de modèle est dans `ai-service/model/` ; **sinon le détecteur GroundingDINO de l'équipe** (`models/waste_model.py`, aucun fichier local nécessaire, poids téléchargés depuis Hugging Face au premier appel). |
| `qwen` | `QwenVisionClassifier` : envoie l'image à un serveur Qwen2.5-VL local compatible OpenAI (même choix que le défaut). |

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
| `backend` | `mock`, `model`, `grounding-dino` ou `qwen2.5-vl` |

Erreurs : `400` image invalide, format non pris en charge (JPEG, PNG, WebP) ou résolution supérieure à 24 mégapixels, `413` image trop lourde (10 Mo), `422` champ `file` absent, `503` modèle indisponible (message lisible), `500` échec d'inférence (sans détail interne). L'ancien point d'entrée `POST /detect` (détection avec boîtes, GroundingDINO) est conservé tel quel.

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

### Windows (PowerShell)

Depuis la racine du dépôt, créer un environnement Python isolé. Le premier appel au modèle télécharge automatiquement ses poids depuis Hugging Face.

```powershell
python -m venv ai-service\.venv
$python = ".\ai-service\.venv\Scripts\python.exe"
& $python -m pip install --upgrade pip

# Pour un GPU NVIDIA, installer d'abord la version CUDA de PyTorch adaptée
# au pilote depuis https://pytorch.org/get-started/locally/
# Exemple testé sur RTX 3060 avec CUDA 11.8 :
& $python -m pip install torch==2.7.1 torchvision==0.22.1 --index-url https://download.pytorch.org/whl/cu118

& $python -m pip install -r ai-service\requirements-model.txt
Set-Location ai-service
$env:AI_BACKEND = "model"
$env:GROUNDING_DINO_MODEL_ID = "IDEA-Research/grounding-dino-tiny"
& .\.venv\Scripts\python.exe -m uvicorn main:app --host 127.0.0.1 --port 8000
```

Sans GPU, omettre la commande PyTorch CUDA et installer seulement `requirements-model.txt` (inférence CPU, plus lente). Vérifier que `GET http://127.0.0.1:8000/health` indique `classifier.backend` à `grounding-dino`. Le chargement est paresseux : `model_loaded` reste faux jusqu'à la première requête d'inférence.

Pour une installation Linux/macOS, depuis la racine du dépôt :

```bash
python3 -m venv ai-service/.venv
ai-service/.venv/bin/python -m pip install -r ai-service/requirements-model.txt
cd ai-service
AI_BACKEND=model .venv/bin/python -m uvicorn main:app --host 127.0.0.1 --port 8000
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

### Benchmark des boîtes sur TACO

Pour évaluer la localisation des déchets plutôt que la classification en cartes, télécharger les annotations et les aperçus 640 px du jeu [TACO officiel](https://github.com/pedropro/TACO), puis comparer les boîtes de `/detect` aux annotations COCO avec IoU 0,5 :

```powershell
$python = ".\ai-service\.venv\Scripts\python.exe"
& $python scripts\download_taco.py .local\taco --limit 100 --seed 42
& $python scripts\evaluate_taco.py .local\taco --url http://127.0.0.1:8000 --iou 0.5 --limit 100 --seed 42
```

Omettre `--limit 100` sur les deux commandes pour télécharger et évaluer les 1 500 images. Le seed fixe rend un échantillon limité reproductible. Les aperçus évitent de transférer plusieurs Go et les annotations sont redimensionnées à leur résolution.

Le rapport est **class-agnostic** : une détection compte comme correcte si sa boîte recouvre une boîte annotée, quelle que soit l'étiquette TACO. Le prompt par défaut est `trash, litter, waste`. Il donne précision, rappel, F1, latence et débit; il ne mesure pas la qualité de classification par catégorie. Chaque boîte annotée ne peut être appariée qu'à une détection, par score décroissant, avec IoU supérieur ou égal au seuil. Les images absentes et erreurs HTTP sont signalées.

#### Résultat du 15 décembre 2026

GroundingDINO tiny (`IDEA-Research/grounding-dino-tiny`) sur RTX 3060 Laptop 6 Go, PyTorch 2.7.1+cu118, Transformers 4.57.3. Échantillon aléatoire reproductible de 100 images TACO réduites à 640 px, 321 boîtes annotées, prompt `trash, litter, waste`, IoU 0,5. Le modèle a été préchargé; la latence de démarrage et le téléchargement des poids ne sont pas inclus :

| Mesure | Résultat |
|---|---:|
| Vrais positifs / faux positifs / faux négatifs | 78 / 44 / 243 |
| Précision (boîtes) | 63,9 % |
| Rappel (boîtes) | 24,3 % |
| F1 | 35,2 % |
| Latence moyenne / médiane / p95 | 0,538 / 0,531 / 0,594 s/image |
| Débit séquentiel | 1,86 image/s |
| Erreurs API | 0 / 100 |

Ce résultat est une mesure **préliminaire**, pas un mAP : l'appariement est class-agnostic et l'échantillon ne couvre qu'une partie du jeu. Le rappel faible indique que le prompt générique manque beaucoup d'objets annotés; le seuil, les catégories et les filtres de petites boîtes influencent aussi le résultat. `/detect` utilise le détecteur GroundingDINO même si `AI_BACKEND=mock` sélectionne le classifieur mock pour `/predict`.

### Qwen2.5-VL-7B : classifieur par défaut et benchmark

Qwen2.5-VL-7B-Instruct est le classifieur par défaut de `/predict`. Le service FastAPI appelle un serveur local `llama-server` qui expose une API compatible OpenAI. Il ne faut pas utiliser la variante Docker GroundingDINO si l'on souhaite garder Qwen : `docker-compose.model.yml` sélectionne explicitement GroundingDINO.

Les poids et binaires ne sont pas stockés dans Git. Pour télécharger les quantifications testées depuis le dépôt [ggml-org/Qwen2.5-VL-7B-Instruct-GGUF](https://huggingface.co/ggml-org/Qwen2.5-VL-7B-Instruct-GGUF) :

```powershell
$root = ".local\qwen"
New-Item -ItemType Directory -Force $root | Out-Null
curl.exe -L --fail -o "$root\Qwen2.5-VL-7B-Instruct-Q4_K_M.gguf" `
  "https://huggingface.co/ggml-org/Qwen2.5-VL-7B-Instruct-GGUF/resolve/main/Qwen2.5-VL-7B-Instruct-Q4_K_M.gguf"
curl.exe -L --fail -o "$root\mmproj-Qwen2.5-VL-7B-Instruct-Q8_0.gguf" `
  "https://huggingface.co/ggml-org/Qwen2.5-VL-7B-Instruct-GGUF/resolve/main/mmproj-Qwen2.5-VL-7B-Instruct-Q8_0.gguf"
New-Item -ItemType Directory -Force "$root\runtime-cuda" | Out-Null
```

Le checkpoint original pèse environ 16,6 Go; les fichiers quantifiés Q4_K_M (environ 4,68 Go) et Q8_0 visuel (environ 0,85 Go) conviennent mieux à une RTX 3060 Laptop avec 6 Go de VRAM, mais restent des dérivés quantifiés. Télécharge aussi une version Windows CUDA de `llama.cpp` depuis ses [releases officielles](https://github.com/ggml-org/llama.cpp/releases) et extrais `llama-server.exe` et ses DLL dans `.local/qwen/runtime-cuda/`. Le serveur utilise 16 couches GPU et limite les images à 1024 tokens visuels :

```powershell
$root = ".local\qwen"
& "$root\runtime-cuda\llama-server.exe" `
  -m "$root\Qwen2.5-VL-7B-Instruct-Q4_K_M.gguf" `
  --mmproj "$root\mmproj-Qwen2.5-VL-7B-Instruct-Q8_0.gguf" `
  --mmproj-offload --image-min-tokens 1024 --image-max-tokens 1024 `
  -ngl 16 -np 1 -c 2048 -a qwen2.5-vl-7b `
  --host 127.0.0.1 --port 11434
```

Dans un second terminal, lance le service IA; `qwen` est aussi le choix par défaut si `AI_BACKEND` n'est pas défini. Le site continue d'utiliser la même page et le même endpoint `/predict` :

```powershell
Set-Location ai-service
$env:AI_BACKEND = "qwen"
$env:QWEN_API_URL = "http://127.0.0.1:11434/v1"
$env:QWEN_MODEL = "qwen2.5-vl-7b"
$env:QWEN_TIMEOUT = "180"
python -m uvicorn main:app --host 127.0.0.1 --port 8000
```

Dans Compose, `AI_BACKEND=qwen` et `QWEN_API_URL=http://host.docker.internal:11434/v1` sont les valeurs par défaut. Vérifie `GET http://127.0.0.1:8000/health` : `classifier.backend` doit indiquer `qwen2.5-vl` et `ready: true`. Les images sont réduites à 1024 px et limitées à 1024 tokens visuels. Le score de confiance fourni par Qwen n'est pas calibré et peut être trop élevé; garde la confirmation manuelle.

Pour revenir à GroundingDINO, arrête puis relance le service IA avec `AI_BACKEND=model` (et le seuil de confiance usuel). Le runtime CPU se trouve dans `.local/qwen/runtime/`; pour un test CPU uniquement, utiliser ce binaire avec `--no-mmproj-offload --image-min-tokens 1024 --image-max-tokens 1024 -ngl 0`.

Pour comparer les boîtes de GroundingDINO (`/detect`) et de Qwen avec les annotations TACO accessibles :

```powershell
python scripts\benchmark_qwen_taco.py .local\taco `
  --url http://127.0.0.1:8000 --qwen-url http://127.0.0.1:11434/v1 `
  --qwen-model qwen2.5-vl-7b --limit-per-class 20 --seed 42 --iou 0.5
```

La requête de préchauffage de Qwen est rapportée séparément; le chargement des poids a lieu au démarrage de `llama-server` et n'est pas inclus dans les latences par image. Les détections Qwen sont évaluées à un seul seuil, sans score de confiance calibré.

Résultat mesuré sur 40 images TACO locales (20 positives, 20 négatives, seed 42, IoU 0,5; 84 boîtes annotées; 1 164 images du jeu n'étaient pas présentes localement) :

| Modèle | TP / FP / FN | Précision / rappel / F1 | Latence moyenne | Erreurs |
|---|---:|---:|---:|---:|
| GroundingDINO tiny | 0 / 19 / 84 | 0 / 0 / 0 | 2,02 s/image | 2 images refusées pour leur résolution |
| Qwen2.5-VL-7B-Instruct Q4_K_M | 0 / 20 / 84 | 0 / 0 / 0 | 25,70 s/image | 7 réponses invalides ou requêtes refusées |

Les boîtes sont appariées sans distinction de classe, mais le jeu de vérité terrain et le prompt ne contiennent que la catégorie `Cigarette`. Ces résultats évaluent la **localisation des boîtes** et ne mesurent pas la classification d'image utilisée par `/predict`; ils ne permettent donc pas de comparer les classifieurs du site. Les essais manuels du parcours ont conduit à choisir Qwen par défaut, mais une évaluation dédiée de la classification reste nécessaire. Les réponses et scores de confiance peuvent être erronés.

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
| Adaptateur **GroundingDINO** | Exécuté avec les vrais poids sur GPU NVIDIA (`/detect`) et testé sur 100 images TACO |
| `QwenVisionClassifier` | API testée sur le site; essais manuels préférés par l'équipe à l'ancien résultat variable; les scores de classification ne sont pas encore mesurés systématiquement |
| Chargeurs **Keras** et **PyTorch** | Code écrit, cas d'erreur testés ; **non testés avec de vrais fichiers de modèle** |
| Outils `scripts/download_taco.py` et `scripts/evaluate_taco.py` | Testés; échantillon TACO évalué avec IoU 0,5, rapport ci-dessus |
| `scripts/benchmark_qwen_taco.py` | Tests unitaires passés; comparaison locale Qwen quantifié et GroundingDINO effectuée sur 40 images TACO (voir résultats ci-dessus) |
| Image Docker avec modèle (`WITH_MODEL=1`) | Écrite, **jamais construite** (Docker absent de la machine de développement) |
| Qualité de classification par catégorie sur de vraies photos | **Non mesurée**; le benchmark TACO ci-dessus évalue uniquement le recouvrement des boîtes, sans comparer les classes |
