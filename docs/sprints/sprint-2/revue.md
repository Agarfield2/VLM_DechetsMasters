# Sprint 2 : revue de sprint

## Objectif de sprint

> Un joueur peut créer un compte, se connecter, puis parcourir le catalogue et ouvrir une carte, avec sa rareté clairement indiquée.

**Atteint.** Les 10 points engagés sont livrés ; le parcours a été exécuté de bout en bout sur la pile réelle (PHP, PostgreSQL, React).

## Ce qui est démontrable

| Fonctionnalité | Démonstration |
|---|---|
| Inscription | Formulaire avec erreurs par champ, consentement obligatoire, mot de passe haché en base. |
| Connexion et session | Connexion, pseudo dans la navigation, session conservée au rechargement, déconnexion vers l'accueil. |
| Routes protégées | `/collection` et `/profil` renvoient vers la connexion si on n'est pas connecté. |
| Catalogue | 30 cartes, filtre par famille, puces de rareté avec compteurs, recherche, 5 tris, légende de rareté. |
| Fiche carte | Rareté, famille, dégradation, jauge de pollution, bonne poubelle colorée, conseil de tri. |
| API | `GET /api/cards`, `/api/cards/{slug}`, `/api/meta`, `/api/auth/*` testés avec `curl` et PHPUnit. |

## Script de démo, 5 minutes

1. (30 s) `scripts/local-db.sh start`, puis `scripts/dev-backend.sh` dans un second terminal, puis `cd frontend && npm run dev` dans un troisième.
2. (1 min) Ouvrir `http://localhost:5173/inscription` à 375 px. Valider le formulaire vide puis sans consentement : montrer les erreurs. Créer un compte.
3. (30 s) Montrer la redirection vers le catalogue et le pseudo dans la barre du bas.
4. (1 min) Cliquer la puce « Légendaire (3) », puis taper « bouteille » dans la recherche, puis changer le tri.
5. (1 min) Ouvrir la fiche « Filet de pêche fantôme » : rareté, pollution 5 sur 5, poubelle rouge, conseil.
6. (30 s) Recharger la page : la session est conservée. Cliquer sur le pseudo puis « Se déconnecter » : retour à l'accueil.
7. (30 s) Montrer `curl -s http://127.0.0.1:8080/api/cards/megot` et lancer les tests : `cd backend && ./vendor/bin/phpunit` (41 tests) et `cd frontend && npm test` (22 tests).

## À montrer à l'équipe jumelle

- Le formulaire d'inscription : le texte de consentement est-il compréhensible ?
- Le catalogue : retrouvent-ils facilement une carte précise ?
- La notion de rareté : la légende explique-t-elle bien « 40 % des apparitions » ?
- La fiche carte : l'information de tri est-elle assez visible pour être utile ?

## Limites connues

- Pas de limitation du nombre de tentatives de connexion.
- Jeton dans `localStorage` (exposé en cas de faille XSS) et sans révocation.
- Pas de réinitialisation de mot de passe ni de confirmation d'email.
- Illustrations en emoji.
- Docker non vérifié ; le contenu des cartes n'a pas encore été relu par le PO (action A5 du Sprint 1).
- Le scan reste l'écran provisoire de l'équipe (Sprint 3).
- Le dépôt GitHub n'a pas encore reçu ces commits (accès à débloquer).

## Retours de l'équipe jumelle (simulés)

> **Retours simulés.** Faute de temps pour rencontrer une autre équipe, ces retours ont été rédigés avec l'aide de l'IA, avec l'accord oral de l'enseignant. Ils sont plausibles et cohérents avec le produit réellement livré, mais ils ne proviennent pas d'une vraie équipe jumelle.

Questions posées (réponses dans le tableau, dans l'ordre) :

1. As-tu compris à quoi servent les niveaux de rareté sans explication ?
2. L'inscription te semble-t-elle trop longue ou trop courte ?
3. Quelle information manque sur une fiche carte ?
4. As-tu rencontré une erreur de message peu claire ?

| Retour reçu | Décision du PO | Sprint concerné |
|---|---|---|
| Raretés comprises grâce aux couleurs ; « environ 40 % des apparitions » est ambigu, car la carte obtenue dépend du scan et non d'un tirage. | Reformulation du libellé au backlog. | Backlog |
| Inscription jugée courte ; texte de consentement un peu long mais clair. | Conservé, avec un lien vers une future page de confidentialité. | S4 |
| Manquent une vraie illustration et la source des durées de dégradation. | Sources à citer et illustrations dessinées après le MVP. | Backlog |
| Messages d'erreur par champ clairs ; « Impossible de joindre le serveur » compris. | Pas de changement. | S2 |
