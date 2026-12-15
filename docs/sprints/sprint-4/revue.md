# Sprint 4 : revue de sprint

## Objectif de sprint

> Le joueur retrouve ses cartes dans sa collection ; le modèle d'IA est prêt à être branché et mesurable ; le projet respecte le minimum RGPD et se lance, se teste et se démontre à partir du README.

**Atteint, avec trois réserves clairement identifiées** : Docker et la CI n'ont pas pu être exécutés, et le modèle réel n'a pas été mesuré (voir limites). Le parcours complet (inscription, connexion, catalogue, scan, carte obtenue, collection) a été vérifié dans le navigateur et par le script de bout en bout.

## Ce qui est démontrable

| Fonctionnalité | Démonstration |
|---|---|
| Collection | Progression globale, par famille et par rareté ; cartes possédées d'abord, exemplaires (×3), cartes à découvrir verrouillées ; filtres Possédées / À découvrir / famille. |
| Doublons | Scanner deux fois le même déchet : message « Doublon : 2 exemplaires ». |
| Correction et collection | Corriger un scan déplace la carte (l'ancienne perd un exemplaire). |
| RGPD | Consentement à l'inscription et avant chaque photo, page Confidentialité, suppression du compte (mot de passe demandé) qui efface scans et collection. |
| Comptes de démo | `demo@dechetsmasters.test` (collection remplie) et `vide@dechetsmasters.test`, mot de passe `demo-motdepasse-1`. |
| Outillage IA | `scripts/evaluate_model.py`, `docker-compose.model.yml`, `db/queries/scan_quality.sql`, `README_MODELE.md`. |
| Qualité | `scripts/smoke-test.sh` (17 vérifications), PHPUnit 79 tests, Vitest 53 tests, 66 tests Python. |

## Script de démo, 5 minutes

Le déroulé commenté complet (8 minutes) est dans [../../demo-script.md](../../demo-script.md). Version courte :

1. (30 s) Lancer la pile (README) et `scripts/smoke-test.sh` : « Tout est OK ».
2. (1 min) Se connecter avec `demo@dechetsmasters.test` : ouvrir **Collection** (6 cartes, un doublon, progression par famille).
3. (1 min) Aller sur **Scan**, cocher le consentement, envoyer `docs/demo/megot.png` : identifié, « Doublon… » ou « Nouvelle carte ».
4. (1 min) Envoyer `docs/demo/photo-flou.png` : « Je ne suis pas sûr (41 %) », choisir soi-même la bonne carte.
5. (30 s) Revenir sur **Collection** : la carte est ajoutée ; corriger un scan montre le déplacement.
6. (30 s) **Profil** puis « Supprimer mon compte » (avec un compte jetable), et la page **Confidentialité**.
7. (30 s) Montrer `ai-service/README_MODELE.md` et dire clairement que le modèle réel reste à mesurer avec `scripts/evaluate_model.py`.

## À montrer à l'équipe jumelle

- La collection : la notion de progression (3 sur 30, par famille) donne-t-elle envie de continuer ?
- Les cartes verrouillées : motivantes ou frustrantes ?
- La page Confidentialité : compréhensible sans connaissance juridique ?
- La suppression de compte : la confirmation est-elle claire et assez protectrice ?

## Limites connues

- **Docker** : `docker compose up` jamais exécuté. **CI** : workflow jamais exécuté. À vérifier par l'équipe dès que possible.
- **Modèle réel** : GroundingDINO jamais exécuté avec ses poids ; Keras et PyTorch jamais exécutés ; précision non mesurée ; 6 points d'IA au backlog.
- **GitHub** : le dépôt distant est resté sans les commits des Sprints 1 à 4 jusqu'à la fin du développement (accès en écriture manquant). Il a été mis à jour ensuite : `main`, les tags `sprint-1` à `sprint-4` et les branches de fonctionnalité y sont.
- **Contenu** : les 30 cartes n'ont pas été relues par le PO (durées de dégradation, conseils de tri).
- **Sécurité** : pas de limitation des tentatives de connexion, jeton dans `localStorage`, pas de réinitialisation de mot de passe.
- **Fonctionnel** : pas d'export de données, pas de caméra en direct dans la page, illustrations en emoji, images de démo qui ne sont pas de vraies photos.
- Hors MVP, comme prévu : score, coins, marché, amis et échanges, récompenses.

## Retours de l'équipe jumelle (simulés)

> **Retours simulés.** Faute de temps pour rencontrer une autre équipe, ces retours ont été rédigés avec l'aide de l'IA, avec l'accord oral de l'enseignant. Ils sont plausibles et cohérents avec le produit réellement livré, mais ils ne proviennent pas d'une vraie équipe jumelle.

Questions posées (réponses dans le tableau, dans l'ordre) :

1. As-tu envie de compléter ta collection après trois scans ? Qu'est-ce qui te motive ou te démotive ?
2. Comprends-tu pourquoi certaines cartes sont verrouillées ?
3. Te sens-tu en confiance pour envoyer une photo après avoir lu la page Confidentialité ?
4. Quel déchet de ton quotidien ne figure pas dans le catalogue ?

| Retour reçu | Décision du PO | Suite |
|---|---|---|
| La progression par famille donne envie de continuer ; les doublons paraissent peu utiles pour l'instant. | Les doublons trouveront leur usage avec les échanges et le marché (hors MVP). | Backlog |
| Cartes verrouillées motivantes (curiosité) ; certains voudraient un indice pour les trouver. | Indice par carte au backlog. | Backlog |
| Confidentialité compréhensible, suppression de compte rassurante ; demande d'un export des données. | Export des données (portabilité) au backlog. | Backlog |
| Manquent : lingette, masque, emballage de lessive. | Déjà au backlog de contenu. | Backlog |
