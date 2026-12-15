# Réflexion finale : ce que DechetsMasters nous a appris de Scrum

Équipe DechetsMasters : Maël Tournus (Product Owner), Vanille Le Ven (Scrum Master), Armand Beharel et Elina Maugis (réalisation).

## Un plan tenu, mais pas pour les raisons attendues

Notre plan de départ tenait en une phrase : 40 points de capacité sur 66, soit 60 % du backlog. Nous en avons livré 38, soit 95 % de la capacité et 58 % du produit. À première lecture, la prévision est presque parfaite. Mais ce chiffre masque deux choses que Scrum nous a apprises à regarder de plus près.

La première : « livré » n'a pas le même sens pour tous les éléments. Navigation, comptes, catalogue, scan et collection sont livrés au sens plein : ils fonctionnent, sont testés et ont été parcourus dans un navigateur à 375 px. La reconnaissance par IA, elle, est livrée à 7 points sur 13, et même ces 7 points couvrent l'architecture (interface, classifieur de démonstration, chargeurs, outils de mesure), pas la preuve que le modèle reconnaît bien les déchets de la rade de Brest. Une définition de « terminé » stricte nous a forcés à l'écrire noir sur blanc dans chaque rapport au lieu de le laisser deviner.

La seconde : la vitesse s'est révélée stable (8, 10, 12, 8), alors que le contenu des sprints ne l'était pas du tout. Le Sprint 1 a surtout posé du terrain, le Sprint 3 a concentré le risque. Le plan « 8, 12, 12, 8 » du TD1, qui chargeait les sprints du milieu, était le bon : il a laissé le Sprint 4 absorber la collection, la sécurité des données et la documentation sans surcharge.

## Ce qui a changé en cours de route

Trois décisions ont modifié le plan initial, et chacune est tracée dans un journal technique.

D'abord, le service d'IA. Le TD2 désignait la reconnaissance d'images comme l'inconnue principale. Nous avons donc traité le risque par la conception avant de le traiter par la technique : une interface `Classifier` avec un classifieur de démonstration, une règle de repli (confiance sous 0,6, classe inconnue ou IA en panne, alors correction manuelle) et un parcours qui fonctionne même sans modèle. Quand Armand a poussé son détecteur GroundingDINO en plein Sprint 3, puis ses ajustements et sa documentation, l'intégrer est devenu un simple adaptateur : son contrat d'API est resté intact et ses tests ont continué à passer. C'est la démonstration la plus nette, pour nous, de l'intérêt d'isoler ce qui est incertain.

Ensuite, la collection. Nous avons choisi une table de possession maintenue dans des transactions plutôt qu'une collection calculée à partir des scans, en anticipant les échanges de cartes du backlog restant. Ce choix a un prix : un invariant à protéger. Un test l'a vérifié, et c'est en l'écrivant que nous avons trouvé un vrai bug (retirer le dernier exemplaire d'une carte violait une contrainte).

Enfin, notre définition de « terminé » s'est durcie à la fin du Sprint 3. Une réponse JSON illisible, due à un simple avertissement PHP, n'avait été vue par aucun des 64 tests : seul un test sur la pile réelle l'a révélé. Depuis, le script de bout en bout fait partie de la définition de « terminé ». Il a ensuite validé la collection et la suppression de compte sur le serveur réel.

## L'amélioration continue, avec ses limites

La rétrospective devait nourrir le planning suivant. Cela a fonctionné pour les actions que l'équipe maîtrisait : écrire un test avec chaque contrôleur (appliqué dès le Sprint 2), créer la branche avant le premier commit, vérifier les données avant d'écrire une assertion (zéro erreur d'hypothèse au Sprint 3, contre deux au Sprint 2). L'historique en témoigne : plus de vingt branches de fonctionnalité fusionnées, un tag par sprint.

Cela n'a pas fonctionné pour les actions qui dépendaient d'autre chose que de nous. Vérifier Docker, faire relire les trente cartes par le Product Owner, donner l'accès au dépôt GitHub, tester le modèle sur de vraies photos : ces quatre actions sont revenues sprint après sprint, sans être tenues. Suivre une échéance ne suffit pas quand l'action n'a ni solution de repli ni responsable en situation de la faire. Concrètement, le dépôt distant n'a rien reçu pendant nos quatre sprints, ce qui est précisément le risque « perte de données » que nous avions classé « intolérable » dans le TD2. Nous ne l'avons réglé qu'après le dernier sprint, une fois l'accès configuré. Nous retenons qu'un risque identifié n'est réduit que si l'action de réduction est exécutable à l'intérieur du sprint, ou retirée du plan avec une décision explicite.

## Ce que le travail d'équipe a montré

Le partage des rôles du TD1 nous a surtout servi de grille de lecture : le périmètre appartient au Product Owner (d'où un « hors MVP » net), le cadre des cérémonies et des chiffres au Scrum Master (d'où des rapports qui disent ce qui n'a pas été fait), la livraison par petites tranches testables à l'équipe de réalisation. L'expérience la plus instructive concerne la coordination autour de l'IA : trois commits d'Armand arrivés en cours de sprint, des conflits de fusion, une documentation à mettre à jour. Sans point de synchronisation régulier, le travail parallèle coûte des fusions et des contrats à réconcilier. Il a fallu choisir de conserver l'existant plutôt que d'écraser, et c'est ce que l'organisation en branches et en fusions explicites a permis.

Nous devons aussi être francs sur la méthode : le développement de ce MVP a été réalisé avec l'assistance d'un outil d'IA, qui a écrit le code, les tests et les rapports. Cela a rendu la qualité plus facile à tenir (198 tests, trois couches vérifiées) mais ne remplace pas ce qu'un outil ne peut pas faire à notre place : tester le modèle sur de vraies photos, relire le contenu pédagogique, confronter le produit à une vraie équipe jumelle (nos retours de revue croisée ont été simulés faute de temps, avec l'accord oral de l'enseignant), et vérifier nous-mêmes que les choses se lancent sur nos machines.

## Ce que nous ferions autrement

Nous inverserions deux priorités. D'abord, mesurer le modèle d'IA dès le premier sprint avec quelques vraies photos, quitte à n'avoir encore aucune interface : le risque principal du projet est resté le moins vérifié. Ensuite, réserver de la capacité à la sécurité dès le départ, car la limitation des tentatives de connexion et le jeton en cookie protégé ont fini au backlog faute de marge.

Enfin, nous garderions tel quel ce qui a le mieux marché : un périmètre qui se ferme (les fonctionnalités sociales et économiques sont restées hors MVP), des rapports qui disent ce qui n'a pas été vérifié, et un parcours principal qui fonctionne de bout en bout avant tout polissage. Le plus utile de Scrum, pour nous, n'est pas la vitesse. C'est l'obligation, à chaque fin de sprint, de regarder en face ce qui a vraiment été fait.
