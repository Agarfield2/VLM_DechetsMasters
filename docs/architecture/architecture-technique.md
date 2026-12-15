# Architecture technique

> **Mise à jour post-MVP.** `POST /api/scan` exige une connexion et le champ `consent`, appelle le service IA sur `POST /predict` (`label`, `confidence`, `slug`) et renvoie `scan.status` (`identified`, `uncertain`, `unknown`) avec la carte ou une suggestion. Qwen2.5-VL est le classifieur par défaut; l'ancien contrat de détection avec boîtes reste disponible sur `POST /api/scan/detect` (PHP) et `POST /detect` (Python), tous deux avec GroundingDINO. Voir [../architecture.md](../architecture.md) et [../../ai-service/README_MODELE.md](../../ai-service/README_MODELE.md).


## Service de reconnaissance des déchets

Le classifieur par défaut de `/predict` est Qwen2.5-VL-7B-Instruct, exécuté
localement par `llama-server` avec une quantification GGUF Q4_K_M. Le backend
PHP appelle le service FastAPI, qui transmet l'image au serveur Qwen via son API
compatible OpenAI. GroundingDINO reste le détecteur open-set de `/detect` :
il reçoit une image et des expressions textuelles, puis renvoie les objets
candidats avec libellé, score et boîte. Aucun des deux modèles ne garantit
qu'un objet identifié est un déchet ni quelle est la consigne de tri.

### Flux de requête

```text
Navigateur React
  POST /api/scan (multipart/form-data, champ image)
        |
        v
Backend PHP : validation et relais HTTP
  POST /predict (multipart/form-data, champ file)
        |
        v
Service FastAPI
  validation image -> QwenVisionClassifier -> llama-server -> JSON
        |
        v
React affiche le résultat; l'utilisateur confirme ou corrige
```

Le service Python et `llama-server` sont deux processus indépendants : PHP ne
charge aucun modèle. Les poids Qwen doivent être présents localement et le
serveur doit être démarré avant les analyses. GroundingDINO utilise CUDA si
disponible et reste séparé sur `/detect` ou avec `AI_BACKEND=model`.

### Installer et démarrer en développement

Depuis la racine du dépôt, sous PowerShell :

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r ai-service\requirements.txt
```

L'installation de PyTorch/CUDA n'est requise que pour GroundingDINO. Pour
sélectionner ce backend alternatif, suivre les instructions de la section
GroundingDINO du [guide du service IA](../../ai-service/README_MODELE.md).

Lancer d'abord `llama-server` selon les étapes du
[guide Qwen](../../ai-service/README_MODELE.md).
Puis configurer l'adresse du serveur Qwen et démarrer le service Python :

```powershell
$env:AI_SERVICE_URL = "http://127.0.0.1:8000"
$env:AI_SERVICE_TIMEOUT = "60"
$env:QWEN_API_URL = "http://127.0.0.1:11434/v1"
$env:QWEN_MODEL = "qwen2.5-vl-7b"
$env:GROUNDING_DINO_MODEL_ID = "IDEA-Research/grounding-dino-tiny"
```

Puis démarrer les trois processus dans des terminaux séparés :

```powershell
# Depuis la racine du dépôt
Set-Location ai-service
python -m uvicorn main:app --host 127.0.0.1 --port 8000
```

```powershell
# Depuis la racine du dépôt
php -S 127.0.0.1:8080 -t backend/public backend/public/index.php
```

```powershell
# Depuis la racine du dépôt
Set-Location frontend
npm run dev
```

Ouvrir `/scan` dans le frontend. Vite relaie `/api` vers le backend PHP sur le
port `8080`. L'interface de documentation interactive FastAPI est disponible à
`http://127.0.0.1:8000/docs`.

Les variables de configuration sont lues par les processus au démarrage.
`.env.example` répertorie les valeurs attendues, mais le service Python ne
charge pas automatiquement un fichier `.env` : définir les variables dans
l'environnement ou un outil de lancement local.

## Contrat HTTP

### Santé du service IA

`GET http://127.0.0.1:8000/health`

Exemple :

```json
{
  "status": "ok",
  "model": "IDEA-Research/grounding-dino-tiny",
  "model_loaded": false,
  "device": "not-loaded",
  "classifier": {
    "backend": "qwen2.5-vl",
    "ready": true,
    "model": "qwen2.5-vl-7b"
  }
}
```

`model_loaded: false` signifie que le processus n'a pas encore effectué
d'inférence; le modèle n'est chargé qu'à la première détection.

### Détection directe (service Python)

`POST http://127.0.0.1:8000/detect`, format `multipart/form-data` :

| Champ | Requis | Description |
|---|---|---|
| `file` | Oui | Image JPEG, PNG ou WebP, au plus 10 Mio |
| `categories` | Non | Jusqu'à 20 catégories (80 caractères chacune), séparées par des virgules; si omis, les catégories configurées sont utilisées |

Exemple PowerShell avec `curl.exe` :

```powershell
curl.exe -X POST http://127.0.0.1:8000/detect `
  -F "file=@photo.jpg" `
  -F "categories=plastic bottle,glass bottle"
```

### Détection via le backend PHP

`POST http://127.0.0.1:8080/api/scan`, format `multipart/form-data` :

| Champ | Requis | Description |
|---|---|---|
| `image` | Oui | Image JPEG, PNG ou WebP, au plus 10 Mio |
| `categories` | Non | Catégories séparées par des virgules |

Exemple :

```powershell
curl.exe -X POST http://127.0.0.1:8080/api/scan `
  -F "image=@photo.jpg"
```

Le backend traduit le nom du champ `image` en `file` lorsqu'il relaie l'image
au service IA.

### Réponse de détection

```json
{
  "detected": true,
  "status": "confirmation_required",
  "needs_confirmation": true,
  "confirmation_threshold": 0.55,
  "categories": ["plastic bottle", "glass bottle"],
  "top_detection": {
    "label": "plastic bottle",
    "confidence": 0.76,
    "box": {"xmin": 24.0, "ymin": 16.0, "xmax": 320.0, "ymax": 460.0}
  },
  "detections": [
    {
      "label": "plastic bottle",
      "confidence": 0.76,
      "box": {"xmin": 24.0, "ymin": 16.0, "xmax": 320.0, "ymax": 460.0}
    }
  ]
}
```

Les trois valeurs possibles de `status` sont :

| `status` | Signification |
|---|---|
| `confirmation_required` | Le meilleur candidat atteint le seuil de revue humaine |
| `low_confidence` | Un candidat existe, mais son score est inférieur au seuil de revue |
| `no_detection` | Aucun candidat n'a survécu aux filtres |

`confidence` est le score renvoyé par le modèle, **pas une probabilité calibrée**
que la prédiction est correcte. `needs_confirmation` indique qu'un candidat
franchit le seuil configuré; il n'est pas une validation métier et ne déclenche
aucune récompense. L'action de confirmation de l'interface est, à ce stade,
uniquement locale à la page : elle n'est pas enregistrée en base et aucun
workflow d'attribution de carte ou de points n'est implémenté par cette API.

### Erreurs HTTP

| Statut | Cas |
|---:|---|
| `400` | Format, contenu image ou liste de catégories invalide |
| `413` | Image supérieure à 10 Mio |
| `415` | Type MIME non autorisé par le backend PHP |
| `422` | Champ multipart `file` absent de l'API IA |
| `500` | Échec d'inférence dans le service IA |
| `502` | Le backend PHP ne peut pas obtenir une réponse valide du service IA |

## Configuration et filtrage

Les variables lues par le service Python sont définies dans
`ai-service/config.py` et peuvent être remplacées par l'environnement :

| Variable | Défaut | Rôle |
|---|---:|---|
| `AI_BACKEND` | `qwen` | Classifieur de `/predict` : `qwen` (défaut), `mock` ou `model` (GroundingDINO/modèle local) |
| `QWEN_API_URL` | `http://127.0.0.1:11434/v1` | API OpenAI-compatible du serveur Qwen; dans Docker, `host.docker.internal` |
| `QWEN_MODEL` | `qwen2.5-vl-7b` | Alias exposé par `llama-server` |
| `QWEN_TIMEOUT` | `180` secondes | Délai maximal d'attente de Qwen |
| `GROUNDING_DINO_MODEL_ID` | `IDEA-Research/grounding-dino-tiny` | Identifiant Hugging Face du modèle |
| `GROUNDING_DINO_BOX_THRESHOLD` | `0.35` | Seuil de détection des boîtes |
| `GROUNDING_DINO_TEXT_THRESHOLD` | `0.25` | Seuil d'association texte-détection |
| `GROUNDING_DINO_CONFIRMATION_THRESHOLD` | `0.55` | Score minimal pour demander la revue humaine |
| `GROUNDING_DINO_MIN_BOX_AREA_RATIO` | `0.002` | Aire minimale de boîte rapportée à l'image |
| `GROUNDING_DINO_NMS_IOU_THRESHOLD` | `0.5` | Seuil de recouvrement pour supprimer les boîtes redondantes |
| `WASTE_CATEGORIES` | Liste de 8 catégories | Catégories par défaut, séparées par des virgules |
| `AI_MAX_UPLOAD_SIZE` | `10485760` | Taille maximale d'image en octets |
| `AI_MAX_IMAGE_PIXELS` | `24000000` | Nombre maximal de pixels après décodage |

Le backend PHP lit également les variables suivantes :

| Variable | Défaut | Rôle |
|---|---|---|
| `AI_SERVICE_URL` | `http://127.0.0.1:8000` | Adresse du service Python |
| `AI_SERVICE_TIMEOUT` | `60` secondes | Délai maximal d'attente de l'inférence |

Le backend est exécuté avec le serveur PHP intégré dans les exemples. Vérifier
que ses valeurs `upload_max_filesize` et `post_max_size` autorisent les images
jusqu'à 10 Mio; ces limites sont configurées dans `php.ini`.

Les catégories canoniques disposent de synonymes anglais pour le prompt
GroundingDINO. Les prédictions reconnues sont normalisées vers ces catégories.
Les noms doivent rester séparés par des points dans le prompt envoyé au modèle.
La liste par défaut couvre : bouteilles en plastique et en verre, canettes,
métal, papier, carton, déchets alimentaires et piles.

Les seuils sont des valeurs initiales de démonstration; ils n'ont pas été
calibrés sur un jeu de validation représentatif. Le filtrage enlève les boîtes
trop petites et les boîtes fortement redondantes. Il ne peut pas éliminer tous
les faux positifs.

## Tests

Depuis la racine du dépôt, après installation des dépendances Python :

```powershell
python -m unittest discover -s tests -p "test_*.py" -v
python -m compileall -q ai-service tests
```

Les tests HTTP utilisent FastAPI `TestClient` et remplacent la méthode
d'inférence par un résultat simulé. Ils couvrent les routes santé et détection,
le multipart, les validations de fichier et de catégories, les limites de
taille, la forme des résultats et les erreurs d'inférence. Ils ne téléchargent
pas de poids et ne valident pas la précision du modèle.

## Limites et prochaines étapes

- Tester le modèle avec un jeu représentatif de photos prises dans les
  conditions d'utilisation réelles; mesurer précision, rappel, faux positifs et
  latence par classe.
- La taxonomie du détecteur et la correspondance avec les cartes PostgreSQL
  restent à définir et à implémenter.
- La confirmation, l'authentification, la persistance des validations et les
  récompenses ne sont pas encore reliées à ce service.
- Le service PHP et l'inférence sur les poids réels doivent être validés dans
  un environnement où PHP, PyTorch et le matériel requis sont disponibles.
- Pour la production, restreindre le CORS, protéger les routes, limiter les
  requêtes, définir une durée de conservation des photos et superviser le
  service IA.

## Références

- [Dépôt officiel GroundingDINO](https://github.com/IDEA-Research/GroundingDINO)
- [Documentation Grounding DINO de Transformers](https://huggingface.co/docs/transformers/en/model_doc/grounding-dino)
- [Article Grounding DINO](https://arxiv.org/abs/2303.05499)
- [Modèle Grounding DINO Tiny](https://huggingface.co/IDEA-Research/grounding-dino-tiny)
