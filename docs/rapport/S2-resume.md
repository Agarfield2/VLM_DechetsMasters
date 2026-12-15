## Résumé du sprint en deux minutes

| | |
|---|---|
| **Objectif** | Un joueur peut créer un compte, se connecter, puis parcourir le catalogue et ouvrir une carte, avec sa rareté clairement indiquée. |
| **Engagé / livré** | 10 points sur 10 : Création de compte et connexion (5), Affichage des cartes (3), Système de rareté (2). Capacité 12 : 2 points de marge volontaires, non consommés. |
| **Atteint ?** | Oui. Parcours vérifié sur la pile réelle (PHP, PostgreSQL, React) à 375 px. |
| **Résultat visible** | Inscription avec consentement, connexion, catalogue de 30 cartes avec filtres, fiche détaillée d'une carte. |
| **Principales difficultés** | Deux bugs d'expérience trouvés par les tests (déconnexion inattendue après connexion, mauvaise redirection à la déconnexion) ; deux assertions de test écrites sur des hypothèses fausses. |
| **Décision marquante** | Messages de connexion identiques pour « email inconnu » et « mauvais mot de passe » (avec le même coût de calcul) pour ne pas révéler quels emails existent. |

## Fonctionnalités livrées

| Fonctionnalité | Ce que l'utilisateur ou l'équipe obtient | Où dans le code |
|---|---|---|
| Inscription | Email, pseudo, mot de passe de 8 à 72 octets, consentement obligatoire ; erreurs par champ ; mot de passe haché (`password_hash`) | `backend/controllers/AuthController.php`, `utils/Validator.php` |
| Connexion et session | Jeton JWT HS256 (algorithme `none` refusé), route protégée `GET /api/auth/me`, session conservée au rechargement, déconnexion | `utils/Jwt.php`, `middleware/AuthMiddleware.php`, `frontend/src/contexts/AuthContext.tsx` |
| Routes protégées | `/collection` et `/profil` renvoient vers la connexion et reviennent à la page demandée après connexion | `frontend/src/components/ProtectedRoute.tsx` |
| Socle backend PHP | Requête, réponse, routeur à paramètres, connexion PDO, erreurs JSON propres (aucune fuite d'information) | `backend/utils/`, `backend/routes/api.php` |
| API des cartes | `GET /api/cards` (filtres famille et rareté, recherche, 5 tris), `GET /api/cards/{slug}`, `GET /api/meta` ; recherche avec jokers échappés, tri en liste blanche | `backend/models/Card.php`, `controllers/CardController.php` |
| Système de rareté | Table `rarities` (rang, couleur, part indicative) ; badge et bordure colorés ; filtre et tri par rareté ; légende pédagogique | `db/schema.sql`, `frontend/src/pages/catalogue/Catalogue.tsx` |
| Catalogue | Recherche avec délai de saisie, filtre par famille, puces de rareté avec compteurs, tri, états de chargement, d'erreur (« Réessayer ») et vide | `frontend/src/pages/catalogue/Catalogue.tsx` |
| Fiche d'une carte | Rareté, famille, dégradation, jauge de pollution sur 5, poubelle colorée, conseil de tri | `frontend/src/components/CardSheet.tsx` |
| Pages Connexion, Inscription, Profil | Formulaires accessibles (labels reliés, erreurs annoncées) | `frontend/src/pages/auth/`, `pages/profile/` |

**Preuves :** 41 tests PHPUnit (101 assertions), 22 tests Vitest, appels `curl` sur le serveur réel, parcours réel dans le navigateur (inscription, filtre « Légendaire », fiche, session conservée), injection SQL testée sans effet.
