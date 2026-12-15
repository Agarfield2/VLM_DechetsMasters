## Annexe A : événements postérieurs au Sprint 4

Ces éléments ne font pas partie des quatre sprints. Ils sont signalés pour que ce rapport reste cohérent avec l'état actuel du dépôt.

| Événement | Détail |
|---|---|
| Envoi sur GitHub | Pendant les quatre sprints, le dépôt distant n'a rien reçu (accès en écriture manquant sur la machine de travail). Après la fin du Sprint 4, une fois l'accès configuré, `main`, les tags `sprint-1` à `sprint-4` et les branches de fonctionnalité ont été poussés. Le risque « perte de données » du TD2 est donc traité, tardivement. |
| Version avec icônes | Les emoji de l'interface ont été remplacés par des icônes (bibliothèque Lucide, une icône par carte dans une pastille aux couleurs de la rareté, favicon de la marque). Aucune donnée ni API modifiée, tests inchangés. Fusionnée dans `main` (branche `feat/ui-icons`). L'ancienne version avec emoji reste disponible via le tag `sprint-4`. Les captures et descriptions des chapitres précédents parlent d'emoji parce qu'elles décrivent l'état de l'époque. |
| Benchmarks de l'IA par Armand | Premiers commits (« Benchmark modèle IA », « Benchmark test qwen ») : scripts de téléchargement et d'évaluation sur le jeu de données TACO, benchmark avec un modèle Qwen, tests. Ces travaux avancent l'action D4 (mesurer le modèle sur de vraies images). |
| Qwen2.5-VL devient le classifieur par défaut | Commit d'Armand « passage de DINO à QWEN pour des résultats bien meilleurs » : le service IA utilise par défaut un modèle Qwen2.5-VL-7B quantifié, servi par un `llama-server` local séparé (`AI_BACKEND=qwen`). Le choix est justifié par des **essais manuels sur le site**, pas par une mesure systématique. GroundingDINO reste disponible (`AI_BACKEND=model` pour `/predict`, et `/detect` pour les boîtes) et le mock reste disponible pour les démonstrations déterministes (`AI_BACKEND=mock`, à choisir explicitement). La documentation d'Armand précise que son benchmark TACO mesure la localisation de boîtes et non la qualité de classification, et que les scores de confiance de Qwen ne sont pas calibrés. Le service Python compte désormais 90 tests (1 ignoré). L'intégration continue a été adaptée pour utiliser le mock lors du test de bout en bout. |
| Clôture déclarée par l'équipe (15 décembre 2026) | **Relecture des 30 cartes par le Product Owner : faite** (l'action C3 / D2 est donc soldée). **IA** : l'équipe indique que le modèle open source retenu (Qwen2.5-VL) a reconnu correctement les déchets lors de ses essais sur le site. Ce sont des constats d'essais manuels déclarés par l'équipe : l'équipe communique en revanche une **confiance moyenne de 0,95 sur les bonnes réponses et de 0,47 sur les mauvaises réponses**. La taille de l'échantillon n'est pas précisée et aucun taux de bonnes réponses n'est consigné : ces valeurs montrent que la confiance renseigne sur la fiabilité d'une réponse, pas la précision globale. |
| Conséquence pour ce rapport | Les chapitres 3 à 6 décrivent l'état **à la fin de chaque sprint**, où le mode par défaut était le `mock`, puis le détecteur GroundingDINO quand il était demandé. Ils ne sont pas réécrits : l'évolution est tracée ici. La reconnaissance par IA reste à 7 points sur 13 au sens du backlog ; la qualité de classification de Qwen n'a pas encore d'évaluation systématique. |

## Annexe B : structure du dépôt et lancement

```
dechetsmasters/
  frontend/     React + TypeScript (Vite), tests Vitest
  backend/      API REST PHP (controllers, models, middleware, utils), tests PHPUnit
  ai-service/   Service Python FastAPI : classifiers, labels_mapping.json, README_MODELE.md
  db/           schema.sql, seed.sql, demo_users.sql, queries/
  docs/         backlog, architecture, rapports de sprint, bilan, réflexion, script de démo
  scripts/      local-db.sh, dev-backend.sh, smoke-test.sh, evaluate_model.py
  tests/        tests Python
  docker-compose.yml, docker-compose.model.yml, .github/workflows/ci.yml
```

Lancement sans Docker (testé) : `scripts/local-db.sh start`, puis le service IA (`AI_BACKEND=mock uvicorn main:app --port 8000` dans `ai-service/` pour la démonstration sans modèle ; sans cette variable, le défaut actuel est Qwen, qui exige un serveur `llama-server` séparé), `scripts/dev-backend.sh` et `npm run dev` dans `frontend/`. Site sur http://localhost:5173. Comptes de test : `demo@dechetsmasters.test` et `vide@dechetsmasters.test`, mot de passe `demo-motdepasse-1`. Détails dans le `README.md`.

## Annexe C : historique Git

| Tag | Contenu |
|---|---|
| `sprint-1` | Fondations, navigation, base de cartes |
| `sprint-2` | Comptes, API et catalogue des cartes, rareté |
| `sprint-3` | Scan de bout en bout, service IA, correction manuelle |
| `sprint-4` | Collection, RGPD, outillage IA, README, bilan |
| `ui-icons-v1` | Interface avec icônes (premier état) |

Chaque fonctionnalité a sa branche (`feat/...`, `docs/...`, `chore/...`) fusionnée dans `main` avec `--no-ff` : le détail de chaque tâche est visible dans l'historique.

## Annexe D : liste du groupe

| Nom | Rôle |
|---|---|
| Maël Tournus | Product Owner |
| Vanille Le Ven | Scrum Master |
| Armand Beharel | Équipe de réalisation (service d'IA, benchmarks) |
| Elina Maugis | Équipe de réalisation |

## Annexe E : à compléter par l'équipe avant le rendu

| Élément | Où |
|---|---|
| Exécution de `docker compose up` et de l'intégration continue | Onglet « Actions » du dépôt GitHub |
| (Facultatif) Mesure chiffrée du modèle sur des photos étiquetées, pour appuyer les essais manuels | `scripts/evaluate_model.py`, `ai-service/README_MODELE.md` |
| Vidéo de démonstration commentée ou URL de déploiement | `docs/demo-script.md` |
