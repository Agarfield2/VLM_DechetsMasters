## Annexe A : événements postérieurs au Sprint 4

Ces éléments ne font pas partie des quatre sprints. Ils sont signalés pour que ce rapport reste cohérent avec l'état actuel du dépôt.

| Événement | Détail |
|---|---|
| Envoi sur GitHub | Pendant les quatre sprints, le dépôt distant n'a rien reçu (accès en écriture manquant sur la machine de travail). Après la fin du Sprint 4, une fois l'accès configuré, `main`, les tags `sprint-1` à `sprint-4` et les branches de fonctionnalité ont été poussés. Le risque « perte de données » du TD2 est donc traité, tardivement. |
| Version avec icônes | Les emoji de l'interface ont été remplacés par des icônes (bibliothèque Lucide, une icône par carte dans une pastille aux couleurs de la rareté, favicon de la marque). Aucune donnée ni API modifiée, tests inchangés. Fusionnée dans `main` (branche `feat/ui-icons`). L'ancienne version avec emoji reste disponible via le tag `sprint-4`. Les captures et descriptions des chapitres précédents parlent d'emoji parce qu'elles décrivent l'état de l'époque. |
| Benchmarks de l'IA par Armand | Deux commits (« Benchmark modèle IA », « Benchmark test qwen ») ajoutent des scripts de téléchargement et d'évaluation sur le jeu de données TACO, un benchmark avec un modèle Qwen et leurs tests. Le total des tests Python passe de 66 à 80. Ces travaux avancent l'action D4 (mesurer le modèle sur de vraies images). |
| Constat sur l'IA utilisée en démonstration | Le service tourne par défaut en mode `mock` : le résultat dépend du nom du fichier envoyé, pas de l'image. Ce n'est pas de la reconnaissance. Le détecteur GroundingDINO n'a pas encore été mesuré sur de vraies photos. |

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

Lancement sans Docker (testé) : `scripts/local-db.sh start`, puis le service IA (`uvicorn main:app --port 8000` dans `ai-service/`), `scripts/dev-backend.sh` et `npm run dev` dans `frontend/`. Site sur http://localhost:5173. Comptes de test : `demo@dechetsmasters.test` et `vide@dechetsmasters.test`, mot de passe `demo-motdepasse-1`. Détails dans le `README.md`.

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
| Retours de l'équipe jumelle (4 tableaux) | Revue et rétrospective de chaque sprint |
| Relecture des 30 cartes par le Product Owner | `db/seed.sql` |
| Exécution de `docker compose up` et de l'intégration continue | Onglet « Actions » du dépôt GitHub |
| Mesure du modèle sur de vraies photos | `scripts/evaluate_model.py`, `ai-service/README_MODELE.md` |
| Vidéo de démonstration commentée ou URL de déploiement | `docs/demo-script.md` |
