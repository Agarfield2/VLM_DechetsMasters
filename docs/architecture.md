# Architecture technique

Document complémentaire : [architecture-technique.md](architecture/architecture-technique.md) (Qwen par défaut pour la classification `/predict`; GroundingDINO pour la détection `/detect`).

Ce document est mis à jour à chaque sprint. Les décisions sont aussi tracées dans le `journal-technique.md` de chaque sprint.

## 1. Vue d'ensemble

```
 Navigateur (mobile first)
 React + TypeScript (Vite)
        |  HTTP /api/*  (proxy Vite en dev)
        v
 Backend PHP 8 : API REST            ---->  PostgreSQL 16
 (comptes, cartes, collection, scan)        (utilisateurs, cartes, collection, scans)
        |
        |  HTTP multipart (image)
        v
 Service IA Python (FastAPI)
 Classifier = QwenVisionClassifier (par défaut) | MockClassifier | ModelClassifier (GroundingDINO, Keras, ONNX, PyTorch)
```

### Flux d'un scan (TD1)

1. L'utilisateur photographie un déchet (consentement avant caméra).
2. React envoie l'image au backend PHP (`POST /api/scan`).
3. PHP valide l'image et la transmet au service Python (`POST /predict`).
4. Python renvoie `{ label, confidence }`.
5. PHP traduit le label en carte (via `labels_mapping.json` puis PostgreSQL).
6. Si la confiance est inférieure au seuil (0,6) ou la classe inconnue : réponse « à corriger », le front propose la liste des cartes.
7. React affiche la carte et l'ajoute à la collection ; la photo n'est jamais conservée.

## 2. Composants

| Composant | Technologie | Dossier | Port local |
|---|---|---|---|
| Frontend | React 19, TypeScript, Vite, React Router, CSS3 | `frontend/` | 5173 |
| Backend | PHP 8.3, PDO (pgsql), JWT HS256 maison, serveur intégré `php -S` | `backend/` | 8080 |
| Base de données | PostgreSQL 16 | `db/` | 5432 (5433 avec `scripts/local-db.sh`) |
| Service IA | Python 3.12, FastAPI | `ai-service/` | 8000 |

## 3. Choix techniques et justifications

| Sujet | Choix | Pourquoi |
|---|---|---|
| Backend PHP | Pas de framework, structure routes / controllers / services / utils | Le périmètre du MVP est petit (4 groupes de routes) ; la structure d'origine posée par l'équipe est conservée ; moins de dépendances à installer pour la démo. |
| Authentification | JWT signé HS256, mots de passe avec `password_hash` (bcrypt/argon2 selon PHP) | Sans état côté serveur, simple à consommer depuis React ; implémenté en une classe testée. |
| Base de données | Schéma unique `db/schema.sql` + `db/seed.sql`, chargés à la création du volume Docker | Simple pour un MVP ; migration à prévoir si une base existe déjà (`docker compose down -v` en développement). |
| Illustrations des cartes | Emoji | Aucun droit d'image à gérer, zéro poids ; illustrations dessinées à prévoir après le MVP. |
| Polices | Polices système | Aucun appel à un service tiers (RGPD), chargement instantané. |
| IA | Interface `Classifier` choisie par `AI_BACKEND`; Qwen2.5-VL est le défaut, mock et GroundingDINO sont alternatifs | `/predict` classe les déchets avec Qwen; `/detect` garde les boîtes GroundingDINO. Le service llama.cpp de Qwen doit être lancé à part. Voir `ai-service/README_MODELE.md`. |
| Modèle IA de l'équipe | GroundingDINO (détection zero-shot, Hugging Face), commit « IA » d'Armand | Utilisé par `/detect` et sélectionnable pour `/predict`; Qwen est le classifieur par défaut du site. |
| Mobile first | Barre de navigation basse en dessous de 768 px, haute au-dessus ; cibles tactiles de 48 px minimum | Cible principale : le téléphone sur le terrain. |

## 4. Modèle de données

Voir `db/schema.sql`. État par sprint :

| Sprint | Tables ajoutées |
|---|---|
| 1 | `card_families`, `cards` |
| 2 | `users`, `rarities` |
| 3 | `scans` |
| 4 | `user_cards` |

## 5. Sécurité et RGPD (minimum du TD1)

| Exigence | Mise en oeuvre | Sprint |
|---|---|---|
| Mots de passe hachés | `password_hash` / `password_verify` | 2 |
| Pas de secret dans Git | `.env.example` seul versionné, `.env` ignoré | 1 |
| Consentement avant photo | Case à cocher obligatoire avant de lancer la caméra ou d'envoyer un fichier | 3 |
| Photos non conservées | L'image reste en mémoire / fichier temporaire PHP supprimé après analyse ; seule la prédiction est enregistrée | 3, vérifié au 4 |
| Géolocalisation | Non utilisée dans le MVP, donc aucun consentement à recueillir | |
| Suppression des données | Suppression du compte et de la collection depuis le profil | 4 |

## 6. Lancement

Voir le `README.md` à la racine : `docker compose up --build`, ou lancement manuel de chaque service.
