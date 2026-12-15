-- DechetsMasters : donnees initiales (Sprint 1)
-- Durees de degradation et niveaux de pollution : ordres de grandeur indicatifs
-- issus de sources de vulgarisation, a valider avant toute communication publique.

INSERT INTO rarities (code, label, rank, color, share_pct) VALUES
 ('commune',     'Commune',      1, '#5f6b68', 40),
 ('peu_commune', 'Peu commune',  2, '#2f8f46', 35),
 ('rare',        'Rare',         3, '#1c6fc2', 15),
 ('legendaire',  'Légendaire',   4, '#c77800', 10)
ON CONFLICT (code) DO NOTHING;

INSERT INTO card_families (slug, name, color, icon) VALUES
 ('plastique',     'Plastiques',        '#e8590c', '🧴'),
 ('metal',         'Métaux',            '#6c757d', '🥫'),
 ('verre',         'Verre',             '#2b8a3e', '🍾'),
 ('papier_carton', 'Papier et carton',  '#a67c52', '📦'),
 ('organique',     'Déchets organiques','#5c940d', '🍌'),
 ('dangereux',     'Déchets dangereux', '#c92a2a', '🔋'),
 ('autre',         'Autres déchets',    '#7048e8', '🚬')
ON CONFLICT (slug) DO NOTHING;

INSERT INTO cards (slug, name, family_id, rarity, icon, description, degradation_label, degradation_years, pollution_level, pollution_text, bin_code, bin_label, recycling_tip)
SELECT v.slug, v.name, f.id, v.rarity, v.icon, v.description, v.degradation_label, v.degradation_years, v.pollution_level, v.pollution_text, v.bin_code, v.bin_label, v.recycling_tip
FROM (VALUES
 -- Plastiques
 ('bouteille-plastique','Bouteille en plastique','plastique','commune','🧴',
  'La bouteille en PET est l''un des déchets les plus ramassés sur le littoral.',
  'environ 450 ans',450,4,'Se fragmente en microplastiques ingérés par les poissons et les oiseaux marins.',
  'jaune','Bac jaune (emballages)','Vide-la, écrase-la et garde le bouchon vissé dessus pour qu''il soit recyclé aussi.'),
 ('sac-plastique','Sac plastique','plastique','commune','🛍️',
  'Léger, il s''envole facilement et finit souvent à la mer où il ressemble à une méduse.',
  'de 100 à 400 ans',400,4,'Confondu avec des proies par les tortues et les oiseaux, il provoque étouffements et blocages digestifs.',
  'jaune','Bac jaune (emballages)','Propre et vide, il se trie en bac jaune. Mieux vaut le remplacer par un sac réutilisable.'),
 ('bouchon-plastique','Bouchon en plastique','plastique','commune','🔘',
  'Petit mais très fréquent : un bouchon se perd en un clin d''oeil et se fragmente vite.',
  'environ 450 ans',450,3,'Avalé par les oiseaux marins, il leur donne une fausse sensation de satiété.',
  'jaune','Bac jaune (emballages)','Laisse-le vissé sur la bouteille, il sera trié avec elle.'),
 ('gobelet-plastique','Gobelet jetable','plastique','commune','🥤',
  'Utilisé quelques minutes, il reste des décennies dans la nature.',
  'environ 100 ans',100,3,'Se fragmente en particules qui s''accumulent dans les sédiments et la chaîne alimentaire.',
  'jaune','Bac jaune (emballages)','Les gobelets en plastique se trient désormais en bac jaune. Préfère une gourde.'),
 ('paille-plastique','Paille en plastique','plastique','peu_commune','🥢',
  'Interdite à la vente depuis 2021 en France, on en retrouve encore sur les plages.',
  'environ 200 ans',200,3,'Trop petite pour être triée, elle blesse la faune marine.',
  'ordures','Bac d''ordures ménagères','Trop petite pour être recyclée : jette-la dans le bac gris, jamais dans la nature.'),
 ('couvert-plastique','Couverts jetables','plastique','peu_commune','🍴',
  'Fourchettes et cuillères de pique-nique, souvent oubliées sur la plage.',
  'environ 400 ans',400,3,'Se brise en fragments tranchants et en microplastiques.',
  'ordures','Bac d''ordures ménagères','Non recyclables en pratique : privilégie des couverts réutilisables.'),
 ('polystyrene','Polystyrène expansé','plastique','peu_commune','🧊',
  'Léger et friable, il laisse derrière lui des milliers de billes blanches.',
  'plus de 500 ans',500,4,'Les billes flottent, sont confondues avec des oeufs de poisson et s''accumulent sur les côtes.',
  'jaune','Bac jaune (emballages) ou déchetterie','Les barquettes se trient en bac jaune ; les gros calages vont en déchetterie.'),
 ('filet-peche','Filet de pêche fantôme','plastique','legendaire','🕸️',
  'Filet perdu ou abandonné en mer : il continue de piéger la faune pendant des années.',
  'environ 600 ans',600,5,'Capture et noie dauphins, tortues, phoques et poissons : l''un des déchets marins les plus meurtriers.',
  'collecte','Point de collecte portuaire','Rapporte-le à la capitainerie ou à un point de collecte des engins de pêche usagés.'),

 -- Métaux
 ('canette-aluminium','Canette en aluminium','metal','commune','🥫',
  'L''aluminium se recycle presque à l''infini sans perdre ses qualités.',
  'de 100 à 200 ans',150,3,'Libère des métaux et des résidus de boisson, et blesse la faune par ses arêtes.',
  'jaune','Bac jaune (emballages)','Une canette recyclée économise environ 95 % de l''énergie nécessaire pour en produire une neuve.'),
 ('boite-conserve','Boîte de conserve','metal','commune','🥫',
  'L''acier des conserves est facile à séparer avec un aimant dans les centres de tri.',
  'environ 50 ans',50,2,'Rouille et bords coupants ; piège pour les petits animaux.',
  'jaune','Bac jaune (emballages)','Vide-la, inutile de la laver à grande eau, et jette-la sans l''écraser.'),
 ('aerosol','Bombe aérosol vide','metal','peu_commune','🧯',
  'Déodorants, laques, mousses à raser : l''emballage métallique se recycle.',
  'environ 100 ans',100,3,'Les restes de gaz et de produit peuvent polluer le sol et l''eau.',
  'jaune','Bac jaune (emballages)','Seulement s''il est totalement vide. Sinon, déchetterie.'),
 ('capsule-cafe','Capsule de café','metal','peu_commune','☕',
  'Petite capsule en aluminium ou en plastique, très présente dans les ordures.',
  'environ 200 ans',200,2,'Résidus de café et métal qui s''accumulent dans les décharges.',
  'jaune','Bac jaune (emballages)','Les capsules en aluminium se trient en bac jaune ; vide le marc dans le compost.'),

 -- Verre
 ('bouteille-verre','Bouteille en verre','verre','commune','🍾',
  'Le verre se recycle à 100 % et indéfiniment.',
  'environ 4000 ans',4000,2,'Inerte chimiquement, mais les tessons blessent les animaux et les baigneurs.',
  'verre','Conteneur à verre','Sans le bouchon, sans l''étiquette à retirer. Direction le conteneur à verre.'),
 ('bocal-verre','Pot ou bocal en verre','verre','commune','🫙',
  'Confitures, conserves, sauces : les pots en verre sont de bons candidats au réemploi.',
  'environ 4000 ans',4000,2,'Inerte, mais peut former des loupes et provoquer des départs de feu en forêt.',
  'verre','Conteneur à verre','Retire le couvercle métallique (bac jaune) et dépose le pot dans le conteneur à verre.'),
 ('verre-casse','Verre cassé','verre','peu_commune','🔪',
  'Tessons de bouteille laissés sur la plage ou le sentier côtier.',
  'environ 4000 ans',4000,3,'Blessures pour les humains et les animaux ; les tessons s''usent en galets de verre.',
  'verre','Conteneur à verre','Ramasse avec précaution (gants) et dépose-le dans le conteneur à verre, jamais dans le bac jaune.'),

 -- Papier et carton
 ('carton','Carton','papier_carton','commune','📦',
  'Emballages et cartons de livraison : une matière très recyclable.',
  'environ 2 mois',0.17,1,'Se dégrade vite, mais mouillé il est souillé et n''est plus recyclable.',
  'jaune','Bac jaune (emballages)','Aplati, sec et non gras. Le carton très gras (pizza) va au compost ou aux ordures.'),
 ('papier-journal','Papier journal','papier_carton','commune','📰',
  'Journaux et magazines : le papier se recycle environ 5 à 7 fois.',
  'de 2 à 5 mois',0.3,1,'Les encres peuvent contenir des composés indésirables, mais l''impact est faible.',
  'jaune','Bac jaune (emballages et papiers)','Pas besoin de retirer les agrafes ni les fenêtres des enveloppes.'),
 ('brique-alimentaire','Brique alimentaire','papier_carton','peu_commune','🧃',
  'Lait, jus, soupe : un carton complexe composé de carton, plastique et aluminium.',
  'environ 5 ans',5,2,'Les couches de plastique et d''aluminium ralentissent sa dégradation.',
  'jaune','Bac jaune (emballages)','Vide-la et dépose-la entière : elle est recyclée dans des filières dédiées.'),
 ('ticket-caisse','Ticket de caisse','papier_carton','peu_commune','🧾',
  'Souvent imprimé sur papier thermique, il n''est généralement pas recyclable.',
  'quelques mois',0.2,2,'Certains papiers thermiques contiennent des perturbateurs endocriniens.',
  'ordures','Bac d''ordures ménagères','Refuse-le en caisse ou demande un ticket dématérialisé.'),

 -- Organique
 ('epluchure','Épluchure de fruit ou légume','organique','commune','🥕',
  'Peaux de pommes, carottes ou pommes de terre : de la matière organique précieuse.',
  'de 2 à 4 semaines',0.08,1,'Faible, mais elle attire la faune sauvage et dénature les milieux naturels.',
  'compost','Compost ou bac biodéchets','À composter : elle devient un terreau pour le jardin.'),
 ('peau-banane','Peau de banane','organique','peu_commune','🍌',
  'Jetée dans la nature, elle met bien plus de temps qu''on ne l''imagine à disparaître.',
  'de quelques mois à 2 ans',1,1,'Peut contenir des résidus de pesticides ; ne devrait pas être jetée dans la nature.',
  'compost','Compost ou bac biodéchets','À composter plutôt que jeter sur le sentier.'),

 -- Dangereux
 ('pile','Pile usagée','dangereux','rare','🔋',
  'Les piles contiennent des métaux lourds comme le zinc, le manganèse ou le cadmium.',
  'plus de 100 ans',100,5,'Un seul exemplaire peut contaminer des centaines de litres d''eau.',
  'collecte','Point de collecte (magasins, déchetterie)','Ne la jette jamais à la poubelle : bac dédié en magasin ou en déchetterie.'),
 ('ampoule','Ampoule usagée','dangereux','rare','💡',
  'Les ampoules à économie d''énergie et les néons contiennent du mercure.',
  'environ 1000 ans',1000,4,'Le mercure libéré contamine les sols et l''eau.',
  'collecte','Point de collecte (magasins, déchetterie)','Rapporte-la en magasin ou en déchetterie. Les ampoules classiques à filament vont en ordures.'),
 ('electronique','Déchet électronique','dangereux','rare','📱',
  'Téléphone, câble, écouteurs : des métaux précieux et des substances toxiques.',
  'environ 1000 ans',1000,4,'Plomb, brome et autres substances dangereuses ; de précieux métaux sont perdus.',
  'decheterie','Déchetterie ou point DEEE','À rapporter en magasin (reprise 1 pour 1) ou en déchetterie.'),
 ('batterie-lithium','Batterie lithium','dangereux','legendaire','⚡',
  'Trottinettes, vélos électriques, vapes : une batterie abandonnée peut s''enflammer.',
  'plus de 100 ans',100,5,'Risque d''incendie et de pollution par métaux lourds, y compris en mer.',
  'collecte','Point de collecte (magasins, déchetterie)','Ne la perce pas et ne la jette jamais dans un bac : rapporte-la en magasin ou en déchetterie.'),
 ('bidon-hydrocarbures','Bidon d''huile ou de carburant','dangereux','legendaire','🛢️',
  'Bidon d''huile moteur ou de carburant, parfois abandonné près des ports.',
  'des décennies',50,5,'Quelques litres d''huile peuvent polluer des millions de litres d''eau.',
  'decheterie','Déchetterie (déchets dangereux)','Ne jamais verser dans un égout : à rapporter en déchetterie ou chez un garagiste.'),

 -- Autres
 ('megot','Mégot de cigarette','autre','commune','🚬',
  'Le déchet le plus ramassé au monde : un mégot contient des centaines de substances toxiques.',
  'de 1 à 12 ans',12,5,'Un seul mégot peut polluer jusqu''à 500 litres d''eau.',
  'ordures','Bac d''ordures ménagères ou cendrier de poche','Jette-le éteint dans une poubelle, jamais dans une grille d''égout.'),
 ('chewing-gum','Chewing-gum','autre','peu_commune','🫧',
  'Fait de gomme synthétique, il n''est pas biodégradable.',
  'environ 5 ans',5,2,'Reste collé au sol et peut être avalé par les oiseaux et les poissons.',
  'ordures','Bac d''ordures ménagères','Enveloppe-le dans un papier avant de le jeter.'),
 ('textile','Vêtement ou textile','autre','peu_commune','👕',
  'Un vêtement abandonné mélange fibres naturelles et synthétiques.',
  'de 1 à 40 ans',20,3,'Les fibres synthétiques libèrent des microfibres à chaque lavage et en se dégradant.',
  'collecte','Borne de collecte textile','Propre ou abîmé, il se dépose dans une borne de collecte textile.'),
 ('pneu','Pneu','autre','rare','🛞',
  'Pneus abandonnés sur les sentiers, les friches ou échoués sur le littoral.',
  'plus de 600 ans',600,4,'Libère des microparticules de caoutchouc et des substances toxiques.',
  'decheterie','Déchetterie ou garage','Les garagistes reprennent les pneus usagés, la déchetterie aussi.')
) AS v(slug, name, family_slug, rarity, icon, description, degradation_label, degradation_years, pollution_level, pollution_text, bin_code, bin_label, recycling_tip)
JOIN card_families f ON f.slug = v.family_slug
ON CONFLICT (slug) DO NOTHING;
