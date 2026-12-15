# Script de démonstration (8 minutes, commenté)

Public : le professeur, ou l'équipe jumelle. Format : démo en direct sur téléphone (ou navigateur réduit à 375 px) ou vidéo commentée. Les phrases entre guillemets sont à dire ; le reste est l'action.

## Préparation (avant la démo)

1. Pour reproduire exactement les résultats ci-dessous, lancer le service IA avec `AI_BACKEND=mock`; les images de démonstration sont des illustrations et Qwen peut les classer autrement. Le lancement normal utilise Qwen par défaut (voir le README).
2. Lancer la pile et vérifier : `scripts/smoke-test.sh` doit afficher « Tout est OK ».
3. Ouvrir `http://localhost:5173` en vue mobile (375 px), **déconnecté**.
4. Garder `docs/demo/` ouvert dans le sélecteur de fichiers. Compte de démo : `demo@dechetsmasters.test` / `demo-motdepasse-1`.
5. (Facultatif) Un terminal prêt avec `curl -s localhost:8000/health`.

## Déroulé

| Durée | Action | À dire |
|---:|---|---|
| 0:30 | Page d'accueil | « Et si les déchets devenaient les prochaines cartes à collectionner ? On scanne un déchet, une IA l'identifie, on débloque sa carte et on apprend à bien le trier. Objectif : zéro déchet dans la rade de Brest. » |
| 0:45 | Catalogue : filtre « Légendaire », recherche « bouteille », ouvrir « Filet de pêche fantôme » | « 30 cartes, 7 familles, 4 raretés. Le filet de pêche fantôme est légendaire : c'est l'un des déchets marins les plus meurtriers. Chaque carte donne le temps de dégradation, la pollution, la bonne poubelle et un conseil. » |
| 0:45 | Inscription avec un nouveau pseudo : montrer l'erreur sans consentement, puis créer le compte | « Le consentement est obligatoire. Le mot de passe est haché en base. Les photos ne seront jamais conservées. » |
| 1:15 | Scan : montrer les boutons grisés, cocher le consentement, envoyer `megot.png` | « Rien ne part vers l'IA sans consentement, côté interface et côté serveur. » → carte **identifiée** à 93 %, bandeau « Nouvelle carte ajoutée ». |
| 0:45 | Rescanner `megot.png` | « Même déchet : un **doublon**, la collection compte maintenant deux exemplaires. » |
| 1:15 | Envoyer `photo-flou.png` : écran « Je ne suis pas sûr (41 %) » ; cliquer « Non, je choisis moi-même », chercher « bouteille » | « Sous 60 % de confiance, l'application ne tranche pas : c'est la règle de repli du TD2. Le joueur confirme ou corrige. Le parcours marche même quand l'IA se trompe. » |
| 0:30 | Envoyer `objet-inconnu.png` | « Classe inconnue : même repli, le joueur choisit la carte. » |
| 0:45 | (Facultatif) Arrêter le service IA puis rescanner | « Même sans IA, le parcours continue en choix manuel. » |
| 1:00 | Collection (compte `demo` ou celui qu'on vient de créer) | « Progression globale, par famille et par rareté, doublons, cartes encore à découvrir. Si on corrige un scan, la carte bouge dans la collection. » |
| 0:30 | Profil : « Supprimer mon compte » (mot de passe demandé) ; page Confidentialité | « Droit à l'effacement : compte, scans et collection disparaissent. Les photos n'ont jamais été stockées. » |

## Si quelque chose se passe mal

| Symptôme | Réponse |
|---|---|
| L'inscription répond « Impossible de joindre le serveur » | L'API PHP n'est pas lancée : `scripts/dev-backend.sh`. |
| Le scan répond « service indisponible » | Vérifier `GET /health`, puis démarrer le serveur Qwen si `classifier.backend` vaut `qwen2.5-vl`; voir le README IA. |
| Le catalogue est vide | Base non initialisée : `scripts/local-db.sh reset`. |
| Les images de démo donnent un autre résultat | La pile utilise le Qwen par défaut : pour la démo déterministe, redémarrer le service IA avec `AI_BACKEND=mock`. |

## Ce qu'il faut dire honnêtement

- Le classifieur par défaut du site est **Qwen2.5-VL**. Les essais manuels ont conduit à le préférer à l'ancien résultat variable; sa qualité n'a toutefois pas été mesurée par un benchmark de classification dédié et son score de confiance n'est pas calibré.
- Le benchmark TACO de Qwen porte sur la localisation de boîtes, pas la classification du parcours `/predict`. GroundingDINO reste utilisé pour `/detect` et est évalué séparément dans le guide IA.
- Le mode `mock`, piloté par le nom de fichier, sert uniquement à reproduire le scénario de démonstration.
- Les illustrations de cartes sont des emoji, le contenu des cartes attend la relecture du PO.
