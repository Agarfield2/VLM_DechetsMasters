# Sprint 1 : revue de sprint

## Objectif de sprint

> Mettre en place les fondations techniques et obtenir une première version structurée du site.

**Atteint.** Le site démarre, la navigation fonctionne à 375 px, et la base contient 30 cartes.

## Ce qui est démontrable

| Élément | Démonstration |
|---|---|
| Page d'accueil | Pitch du TD1, appel à l'action, trois étapes, aperçu de quatre cartes avec leur rareté. |
| Navigation | Cinq entrées (Accueil, Catalogue, Scan, Collection, Connexion), barre basse sur mobile, haute sur ordinateur, lien actif signalé. |
| Page 404 | Message clair et retour possible. |
| Base de données | 30 cartes en 7 familles avec dégradation, pollution, poubelle et conseil. |
| Écran de scan (travail de l'équipe) | Accessible sur `/scan`, sera rebranché au Sprint 3. |

## Script de démo, 5 minutes

1. (30 s) Lancer la base : `scripts/local-db.sh start`. Montrer `scripts/local-db.sh psql` puis `SELECT slug, rarity FROM cards LIMIT 5;`.
2. (30 s) Lancer le frontend : `cd frontend && npm install && npm run dev`, ouvrir `http://localhost:5173`.
3. (1 min) Réduire la fenêtre à 375 px : montrer le héros, les étapes, la barre basse.
4. (1 min) Cliquer sur chaque entrée de la navigation, montrer les pages provisoires et la 404 (`/nimportequoi`).
5. (1 min) Montrer `frontend/src/styles/variables.css` : la charte graphique centralisée (couleurs, raretés, espacements).
6. (1 min) Lancer `npm test` : 5 tests au vert.

## À montrer à l'équipe jumelle

- La charte (couleurs de rareté) et les cartes de l'accueil : leur avis sur la lisibilité.
- Le seed : demandent-ils des déchets manquants ?
- Le contenu pédagogique d'une carte (bonne poubelle, conseil).

## Limites connues

- Les cartes de l'accueil sont statiques ; le vrai catalogue arrive au Sprint 2.
- Aucune authentification pour l'instant.
- `docker compose up` non vérifié (Docker absent de la machine de développement).
- Illustrations des cartes provisoires (emoji).
- Durées de dégradation à valider avant diffusion.

## Retours de l'équipe jumelle (simulés)

> **Retours simulés.** Faute de temps pour rencontrer une autre équipe, ces retours ont été rédigés avec l'aide de l'IA, avec l'accord oral de l'enseignant. Ils sont plausibles et cohérents avec le produit réellement livré, mais ils ne proviennent pas d'une vraie équipe jumelle.

Questions posées (réponses dans le tableau, dans l'ordre) :

1. En 10 secondes sur l'accueil, comprennent-ils ce que fait l'application ?
2. La navigation du bas est-elle claire ? Manque-t-il une entrée ?
3. Les quatre niveaux de rareté sont-ils reconnaissables par leur couleur ?
4. Quels déchets de leur quotidien ne figurent pas dans les 30 cartes ?

| Retour reçu | Décision du PO | Sprint concerné |
|---|---|---|
| Accueil compris en quelques secondes grâce au pitch et aux trois étapes. | Pas de changement. | S1 |
| Navigation du bas claire, mais l'entrée Scan, action principale, mériterait d'être plus visible. | Retenu : mise en avant de l'onglet Scan au backlog ; le bouton « Scanner un déchet » est déjà sur l'accueil. | Backlog |
| Commune et légendaire se distinguent bien ; peu commune (vert) et rare (bleu) moins nettement. | Une légende de rareté est ajoutée au catalogue. | S2 |
| Déchets manquants cités : masque chirurgical, lingette, mousse isolante, emballage de lessive. | Ajoutés au backlog de contenu (hors des 30 cartes du MVP). | Backlog |
