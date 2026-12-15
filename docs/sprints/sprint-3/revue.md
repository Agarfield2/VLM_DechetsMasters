# Sprint 3 : revue de sprint

## Objectif de sprint

> Le parcours de scan fonctionne de bout en bout, avec correction manuelle, et l'application marche même sans modèle entraîné.

**Atteint avec le classifieur de démonstration.** Le parcours est complet et vérifié sur la pile réelle. **Le vrai modèle (GroundingDINO) n'a pas été exécuté avec ses poids** : la qualité de reconnaissance sur de vraies photos reste à mesurer (voir limites).

## Ce qui est démontrable

| Fonctionnalité | Démonstration |
|---|---|
| Consentement | Caméra et fichier désactivés tant que la case n'est pas cochée ; le serveur refuse aussi sans consentement. |
| Prise de photo / import | Bouton « Prendre une photo » (caméra arrière sur téléphone) et « Choisir un fichier », aperçu, contrôle du format et du poids. |
| Trois issues | Identifié (carte et pourcentage), incertain (suggestion à confirmer), inconnu (liste de correction). |
| Correction manuelle | « Ce n'est pas la bonne carte », « Non, je choisis moi-même », liste avec recherche sans accents. |
| IA en panne | Message clair, le choix manuel reste possible (testé en arrêtant le service Python). |
| Photo non conservée | Aperçu effacé après analyse, fichier temporaire supprimé côté PHP, aucune colonne d'image en base. |
| Service IA | `POST /predict`, `GET /health`, interface `Classifier` (mock, ONNX, Keras, PyTorch, GroundingDINO), `labels_mapping.json`, `README_MODELE.md`. |

## Script de démo, 5 minutes

Pré-requis : trois terminaux (voir `README.md` quand il sera complété au Sprint 4) : base `scripts/local-db.sh start`, API `scripts/dev-backend.sh`, IA `cd ai-service && uvicorn main:app --port 8000`, interface `cd frontend && npm run dev`. Un compte existe (ou l'inscrire).

1. (30 s) `curl -s localhost:8000/health` : `classifier.backend` vaut `mock`. Expliquer : sans modèle, le mock répond selon le nom du fichier.
2. (1 min) Ouvrir `/scan` à 375 px. Montrer que les boutons sont grisés. Cocher le consentement.
3. (1 min) Choisir `docs/demo/megot.png` puis « Analyser » : **identifié**, mégot, 93 %, fiche complète.
4. (1 min) « Scanner un autre déchet », choisir `docs/demo/photo-flou.png` : **incertain** (41 %), suggestion ; cliquer « Non, je choisis moi-même », chercher « bouteille », choisir.
5. (30 s) `docs/demo/objet-inconnu.png` : **inconnu**, liste de correction.
6. (30 s) Arrêter le service Python et rescanner : message « service indisponible », choix manuel toujours possible.
7. (30 s) `scripts/smoke-test.sh` : 12 vérifications au vert ; `cd backend && ./vendor/bin/phpunit` (64 tests).

## À montrer à l'équipe jumelle

- Le message de consentement avant la photo : est-il clair et rassurant ?
- L'écran « Je ne suis pas sûr » : comprend-on quoi faire en 3 secondes ?
- La liste de correction : retrouve-t-on facilement son déchet ?
- La confiance affichée en pourcentage est-elle utile ou anxiogène ?

## Limites connues

- Le classifieur de démonstration n'est **pas** de l'IA : les images de `docs/demo/` sont des formes simples, pas de vraies photos.
- GroundingDINO jamais exécuté avec ses poids ici ; Keras et PyTorch jamais exécutés sur de vrais fichiers ; précision réelle inconnue.
- Les cartes obtenues ne sont pas encore ajoutées à une collection (Sprint 4) : le scan enregistre seulement le résultat.
- Pas de caméra en direct dans la page (on utilise l'appareil photo du téléphone via l'attribut `capture`).
- Pas de limitation du nombre de scans ni de la fréquence.
- Docker non vérifié ; relecture des cartes par le PO non faite ; GitHub n'a pas reçu les commits.

## Retours de l'équipe jumelle (simulés)

> **Retours simulés.** Faute de temps pour rencontrer une autre équipe, ces retours ont été rédigés avec l'aide de l'IA, avec l'accord oral de l'enseignant. Ils sont plausibles et cohérents avec le produit réellement livré, mais ils ne proviennent pas d'une vraie équipe jumelle.

Questions posées (réponses dans le tableau, dans l'ordre) :

1. As-tu compris pourquoi il faut cocher une case avant de prendre la photo ?
2. Quand l'application hésite, que ferais-tu ? Les boutons sont-ils clairs ?
3. As-tu une idée de déchets mal reconnus à tester avec de vraies photos ?
4. Te sens-tu en confiance pour envoyer une photo ?

| Retour reçu | Décision du PO | Sprint concerné |
|---|---|---|
| Case de consentement claire et rassurante, un peu répétée avec l'inscription. | Conservée : le serveur la contrôle aussi. | S3 |
| Écran « Je ne suis pas sûr » compris, boutons clairs ; certains ne savent pas lire « 41 % ». | Pourcentage conservé ; texte d'aide au backlog. | Backlog |
| À tester avec de vraies photos : sac plastique transparent, mégots en tas, filet de pêche abîmé, objets mouillés ou sales. | Ajoutés au jeu de photos de test pour la mesure du modèle. | S4 |
| Confiance correcte grâce à « photo non conservée » ; demande d'une page de confidentialité. | Page de confidentialité ajoutée. | S4 |
