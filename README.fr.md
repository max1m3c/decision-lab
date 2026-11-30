# Decision Lab

[English](README.md) | Français

Je suis Maxime Cambione, étudiant en master MIASHS Business & Data Analytics (économie appliquée et économétrie) à l'Université Grenoble Alpes, en alternance à la CPAM de l'Isère. Ce dépôt rassemble de courtes études construites comme une banque ou un cabinet de conseil les utiliserait. Chacune part d'une question floue qu'un dirigeant pourrait poser, y répond avec des données publiques et des outils économétriques standard, et se termine par une note de décision d'une page qui dit aussi ce que l'analyse ne permet pas de conclure.

Un terme technique vous échappe ? Ils sont tous expliqués dans le [glossaire](GLOSSAIRE.md).

## Les études en une minute

| Étude | Question | Réponse | À lire |
|---|---|---|---|
| 02 | Crédits immobiliers américains accordés en 2024 : combien vont faire défaut, et combien en cas de récession sévère ? | 1,7 % en deux ans dans le scénario central, au moins 8,3 % si les prix immobiliers baissent de 30 % | [Note](studies/02_credit_risk/memo.fr.md) |
| 01 | La Bourse a-t-elle réévalué des secteurs entiers à la sortie de ChatGPT ? | Non. Les prix des secteurs n'ont pas bougé plus que le hasard ; l'effet s'est joué entreprise par entreprise | [Note](studies/01_genai_repricing/memo.fr.md) |
| 03 | Quelles entreprises françaises risquent le plus la défaillance, et jusqu'où 2027 pourrait-il se dégrader ? | Les 10 % les plus risquées concentrent la moitié des défaillances ; un scénario 2027 sévère en ajoute 25 %, surtout dans l'immobilier, l'hôtellerie-restauration, l'industrie | [Note](studies/03_french_firms/memo.fr.md) |

## Étude 03 : le risque de défaillance des entreprises françaises

**Contexte.** Les défaillances d'entreprises ont fortement baissé pendant le Covid, puis sont remontées au-dessus de leur niveau d'avant. Une banque qui prête aux PME veut savoir quels clients risquent le plus de faire défaut.

**Ce que j'ai fait.** J'ai relié 6,6 millions de comptes d'entreprises (open data du ministère de l'Économie) à 410 000 jugements d'ouverture publiés au BODACC et à des séries macro publiques (climat des affaires INSEE, Euribor, prix du gaz, chômage). Comme dans les stress tests bancaires, le travail a deux niveaux : un score par entreprise qui classe les sociétés, et un modèle par secteur qui relie le niveau général des défaillances à l'économie et traduit des scénarios 2027 en multiplicateurs par secteur.

![Défaillances sur 12 mois : observé, modèle et scénarios 2027](studies/03_french_firms/results/v3_insolvencies_and_scenarios.png)

**Ce que j'ai trouvé.** Le score classe bien les entreprises sur des années jamais vues (AUC de 0,84 sur 2024) : les 10 % les plus risquées concentrent la moitié des défaillances qui suivent. Les entreprises dont les derniers comptes ont plus de 18 mois font défaut environ trois fois plus souvent (2,9 % contre 0,8 %). Le modèle par secteur explique l'essentiel de la hausse depuis 2022 : estimé jusqu'en 2023, il tombe à 2 % des totaux observés en 2024 et 2025, là où un modèle sans variables macro est 25 % trop bas. Un climat des affaires plus bas de 10 points augmente les défaillances d'environ 15 %. Dans un scénario 2027 sévère (demande aussi faible qu'en 2009, taux et prix de l'énergie en hausse), les défaillances seraient 25 % au-dessus du scénario central, surtout dans l'immobilier, l'hôtellerie-restauration et l'industrie.

[Note de décision](studies/03_french_firms/memo.fr.md) · [Étude complète](studies/03_french_firms/README.fr.md) · [Article de recherche, avec les équations](studies/03_french_firms/paper.fr.md) · [Fiche du modèle (EN)](studies/03_french_firms/model_card.md)

## Étude 02 : le risque de défaut des crédits immobiliers

**Contexte.** Dans nos données, les crédits accordés en 2024 ont un taux d'intérêt médian de 6,6 %, plus élevé qu'en 2007, et leurs emprunteurs consacrent une part plus grande de leur revenu aux dettes (40 % en médiane, contre 36 % en 2017). Le comité des risques d'une banque veut savoir s'il faut s'inquiéter, et pour quels prêts.

**Ce que j'ai fait.** J'ai utilisé 200 000 vrais crédits immobiliers américains publiés par Freddie Mac (50 000 par an pour 2007, 2012, 2017 et 2024), suivis mois par mois jusqu'en juin 2026. J'ai entraîné un modèle sur les prêts de 2007 et 2012, je l'ai vérifié sur les prêts de 2017 qu'il n'avait jamais vus, puis je l'ai appliqué aux prêts de 2024.

![Part des prêts en défaut dans les 2 ans, selon l'année d'octroi](studies/02_credit_risk/results/default_rate_by_vintage.png)

Les prêts accordés juste avant la crise de 2008 ont fait défaut six fois plus souvent que ceux de 2012 ou 2017. Les prêts de 2024 sont déjà au-dessus de 2017. La barre 2024 porte sur les prêts accordés de janvier à août 2024, les seuls observés sur deux années complètes.

**Ce que trouve le modèle.** Le risque dépend surtout de deux choses : le score de crédit de l'emprunteur et le montant de son apport. Un emprunteur au score moyen qui a apporté moins de 5 % a environ 90 fois plus de risque de faire défaut qu'un emprunteur au score excellent qui a apporté 40 % ou plus.

![Risque projeté de défaut dans les 2 ans pour les prêts 2024, selon le score de crédit et l'apport](studies/02_credit_risk/results/pd_heatmap_2024.png)

**En cas de crise.** Si les prix immobiliers baissaient de 30 %, comme dans le scénario de stress 2026 de la Réserve fédérale américaine, deux tiers des emprunteurs de 2024 devraient plus que la valeur de leur logement, et le taux de défaut monterait à au moins 8,3 %. « Au moins », parce que le modèle ne capte pas les pertes d'emploi qui accompagnent une récession.

**Ce que j'ai appris d'autre.** Une méthode de machine learning très utilisée (le gradient boosting) n'a pas fait mieux qu'une simple régression logistique sur les années qu'elle n'avait pas vues, et elle a sous-estimé les défauts de moitié. J'ai gardé la régression.

[Note de décision](studies/02_credit_risk/memo.fr.md) · [Étude complète](studies/02_credit_risk/README.fr.md) · [Article de recherche, avec les équations](studies/02_credit_risk/paper.fr.md) · [Fiche du modèle (EN)](studies/02_credit_risk/model_card.md)

## Étude 01 : les marchés ont-ils pricé l'IA générative par secteur ?

**Contexte.** À la sortie de ChatGPT en novembre 2022, beaucoup d'investisseurs se sont demandé quels secteurs allaient gagner ou perdre. Si le marché avait réévalué des secteurs entiers, un gérant d'actifs pourrait jouer le thème en surpondérant ou sous-pondérant des secteurs.

**Ce que j'ai fait.** J'ai mesuré comment 49 secteurs américains ont réagi à trois événements (la sortie de ChatGPT, celle de GPT-4, les résultats de Nvidia en mai 2023), par rapport à ce qu'attendait un modèle standard des rendements boursiers. J'ai ensuite comparé ces mouvements au même calcul fait sur 200 dates tirées au hasard, où il ne s'était rien passé de particulier.

![Rendements anormaux d'un panier tech autour de trois événements, avec intervalles de confiance à 95 %](studies/01_genai_repricing/results/tech_basket_ci.png)

**Ce que j'ai trouvé.** Un panier de secteurs tech (semi-conducteurs, logiciels, matériel, services informatiques) ne montre aucun mouvement anormal : tous les intervalles de confiance du graphique croisent zéro. Sur 49 secteurs, le nombre de mouvements « significatifs » correspond à ce que produirait le hasard. Une étude publiée qui mesure l'exposition à l'IA entreprise par entreprise trouve, elle, un effet fort : le marché a pricé l'IA à l'intérieur des secteurs plutôt qu'entre eux.

[Note de décision](studies/01_genai_repricing/memo.fr.md) · [Étude complète](studies/01_genai_repricing/README.fr.md) · [Article de recherche, avec les équations](studies/01_genai_repricing/paper.fr.md)

## Ma méthode

Chaque étude suit les mêmes huit étapes, décrites dans [FRAMEWORK.fr.md](FRAMEWORK.fr.md) : reformuler la décision derrière la question, choisir les indicateurs, déterminer si la question est descriptive, prédictive ou causale, vérifier ce qui rend la comparaison valable, auditer les données, estimer, éprouver le résultat, et le rédiger avec ses limites.

J'utilise des outils d'IA (Claude) pour écrire le code et la documentation plus vite. Chaque étude a un fichier `ai_log.md` qui liste ce que l'IA a produit, comment je l'ai vérifié et les erreurs trouvées. Dans l'étude 02, une première version surestimait le taux de défaut 2024 (2,7 % au lieu de 1,7 %) à cause de la façon dont les prêts encore en cours étaient comptés.

## Contenu du dépôt

```
decision-lab/
├── README.md, README.fr.md      cette page, en anglais et en français
├── GLOSSARY.md, GLOSSAIRE.md    définitions simples
├── FRAMEWORK.md, .fr.md         la méthode en 8 étapes
├── templates/                   modèles de note et de fiche du modèle
└── studies/
    ├── 01_genai_repricing/      note, README, code (src/), résultats (results/)
    ├── 02_credit_risk/          note, fiche du modèle, README, code, résultats
    └── 03_french_firms/         note, README, code, résultats
```

Commencez par une note (une page), puis le README de l'étude pour la méthode, puis le code.

## Compétences présentées

| Domaine | Où le voir |
|---|---|
| Économétrie et inférence causale | Étude d'événement, modèles à facteurs, tests placebo, contrôle des tests multiples (étude 01) |
| Modélisation du risque de crédit | Modèles de défaut des crédits immobiliers et des entreprises, validation sur des années ultérieures, recalage, modèles challengers, stress tests, modèle satellite macro avec scénarios (études 02 et 03) |
| Ingénierie de données ouvertes | 6,6 millions de comptes d'entreprises reliés à 1,45 million d'annonces officielles extraites d'archives brutes (étude 03) |
| Transformer une question floue en décision | Les notes : recommandation d'abord, niveau de confiance, ce qui me ferait changer d'avis |
| Gouvernance des modèles | Fiches des modèles, journaux de l'IA, recherche de spécification publiée, limites écrites dans chaque étude |
| Code reproductible | Chaînes Python lancées avec `uv`, testées sur des données simulées dont on connaît la réponse |

Outils : Python (pandas, statsmodels, scikit-learn), R, SQL, Excel/VBA, Power BI, Git.

Les commandes pour tout reproduire sont dans le [README en anglais](README.md#reproduce). Le code et la fiche du modèle sont en anglais ; les notes, les README des études, la méthode et le glossaire existent dans les deux langues.
