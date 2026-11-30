# Étude 03 : quelles entreprises françaises risquent la défaillance ?

[English](README.md) | Français · [Note d'une page](memo.fr.md) · [Article de recherche](paper.fr.md) · [Fiche du modèle (EN)](model_card.md) · [Glossaire](../../GLOSSAIRE.md)

## En bref

À partir de données publiques uniquement, j'ai relié 6,6 millions de comptes annuels déposés par des entreprises françaises entre 2016 et 2025 aux 410 000 procédures collectives publiées au BODACC depuis 2018, puis à sept séries macro-financières publiques. L'étude a trois niveaux :

1. **Quelles entreprises.** Un modèle par entreprise classe bien les sociétés sur des années qu'il n'a jamais vues (AUC 0,84) : les 10 % les plus risquées concentrent la moitié des défaillances qui suivent. Les entreprises qui cessent de déposer leurs comptes font défaut environ trois fois plus souvent.
2. **Combien, et pourquoi.** Un modèle par secteur et par mois relie les défaillances au climat des affaires, aux taux d'intérêt, aux prix de l'énergie et au chômage. Il explique l'essentiel de la hausse depuis 2022 et, testé sur 2024 à 2026, tombe à 2 % du total observé en 2024 et 2025 et 11 % trop haut en 2026, contre environ 25 % trop bas sans variables macro.
3. **Et si.** Dans un scénario 2027 sévère mais plausible (demande aussi faible qu'en 2009, taux en hausse, prix du gaz triplé), les défaillances seraient environ 24 % au-dessus du scénario central ; l'immobilier, l'hôtellerie-restauration et l'industrie sont les plus sensibles.

## Pourquoi cette question

Les banques qui prêtent aux PME et ETI, et les cabinets qui les conseillent, ont besoin de savoir quelles entreprises risquent de faire faillite et où le risque monte. En France, les procédures collectives (sauvegarde, redressement, liquidation) sont publiées au BODACC, et les comptes déposés par les entreprises sont en partie diffusés en open data. Cela suffit pour construire et tester un modèle de défaut sans aucune donnée privée.

## Les données

| Source | Ce qu'elle apporte | Volume utilisé |
|---|---|---|
| Ratios financiers issus des comptes annuels (ministère de l'Économie, à partir des dépôts INPI) | Endettement, liquidité, marges, délais de paiement, par entreprise et date de clôture | 6,6 millions de comptes, 1,6 million d'entreprises |
| Annonces de procédures collectives du BODACC (archives de la DILA) | Quelle entreprise est entrée en procédure, et quand | 1,45 million d'annonces, 410 000 jugements d'ouverture |
| Répertoire SIRENE (INSEE) | Secteur, date de création, forme juridique | 1,6 million d'entreprises |
| Séries macro (INSEE ; OCDE et FMI via FRED) | Climat des affaires, Euribor, prix du gaz, chômage, taux à 10 ans, VIX | Mensuelles, 2016-2026 |

Les chiffres du BODACC correspondent aux chiffres officiels : le Trésor compte environ 50 000 défaillances en 2019 et 31 000 en 2020, contre 49 494 et 31 208 jugements d'ouverture dans les fichiers utilisés ici.

Aucun fichier au niveau des entreprises ne figure dans ce dépôt. Seuls des résultats agrégés sont publiés, sans aucune liste nominative.

![Part des entreprises entrées en procédure collective après leurs comptes, selon l'année de clôture](results/default_rate_by_cohort.png)

Le graphique montre pourquoi le choix des années compte. Les comptes clos en 2019 et 2020 ont été suivis de très peu de défaillances : les aides liées au Covid (prêts garantis par l'État, reports de charges) les ont contenues, et le Trésor estime qu'environ 40 000 faillites ont été évitées entre mars 2020 et octobre 2021. Le rattrapage qui a suivi a porté le taux au-dessus de son niveau d'avant le Covid à partir des comptes 2022.

## La démarche

**Ce qui compte comme un défaut.** Une entreprise fait défaut si une procédure collective (sauvegarde, redressement ou liquidation) est ouverte entre 6 et 18 mois après la date de clôture de ses comptes. Les 6 premiers mois sont exclus parce que les comptes sont déposés et publiés plusieurs mois après la clôture : un prêteur n'aurait pas pu s'en servir avant. Les entreprises déjà en procédure dans les deux années précédentes sont écartées.

**Quelles années pour quoi.**

| Rôle | Comptes clos en | Défaillances observées | Pourquoi |
|---|---|---|---|
| Apprendre | 2017 et 2022 | mi-2018 à fin 2019 ; mi-2023 à fin 2024 | Une année avant le Covid, une après la fin des aides |
| Tester | 2023 | mi-2024 à fin 2025 | Jamais vus par le modèle |
| Vérifier | 2024 | mi-2025 à mi-2026 | Dernière année complète |
| Projeter | 2025 | à partir de mi-2026 | Le risque à venir |

Les comptes clos de 2018 à 2021 sont exclus de l'apprentissage, parce que leurs fenêtres d'observation tombent pendant le Covid ou le rattrapage qui a suivi.

**Ce qu'utilise le modèle.** Treize ratios financiers (fonds propres sur total du bilan, dettes sur fonds propres, liquidité, couverture des intérêts, marges, capacité d'autofinancement, capacité de remboursement, délais clients et fournisseurs, rotation des stocks, besoin en fonds de roulement), la taille, la croissance du chiffre d'affaires, le fait d'être en perte, l'âge de l'entreprise, le secteur et la forme juridique. Le secteur, l'âge et la forme juridique viennent de SIRENE. La tranche d'effectif et l'état actif ou cessé de SIRENE ne sont pas utilisés : ce sont des valeurs actuelles qui peuvent refléter la défaillance elle-même.

**Deux modèles.** Une régression logistique sur des ratios découpés en cinq tranches chacun (le format de score utilisé par les banques), et un modèle de gradient boosting sur les valeurs brutes.

## Résultats

| Modèle | Classement des comptes 2023 (AUC) | Classement des comptes 2024 (AUC) | Part des défaillances dans les 10 % les plus risqués, 2024 |
|---|---|---|---|
| Régression logistique (score) | 0,82 | 0,82 | 48 % |
| Gradient boosting (retenu) | 0,85 | 0,84 | 54 % |

Contrairement à l'étude 02, le machine learning fait mieux ici. Les ratios financiers interagissent (un fort endettement est plus dangereux quand la liquidité est faible), et le modèle n'a pas à transposer une variable macroéconomique d'une période à l'autre. Les deux modèles prévoient environ 25 % de défaillances de moins qu'observé en 2024, parce que le taux de défaillance a continué de monter après 2022. J'ai recalé le niveau général du modèle sur les résultats 2023 et vérifié sur 2024 : l'écart tombe de 24 % à 6 %. Pour la projection, le niveau est calé sur les résultats 2024.

Ce qui compte le plus pour le modèle (perte d'AUC quand on mélange une variable) : le ratio de liquidité, le fait d'être en perte, le secteur, les fonds propres sur le total du bilan et le rapport dettes sur fonds propres. Concrètement, parmi les entreprises d'apprentissage du cinquième le plus faible en fonds propres, 1,4 % sont entrées en procédure, contre 0,3 % dans le cinquième le plus élevé.

**Projection pour les comptes clos en 2025** (402 000 entreprises à ce jour) : un risque moyen de 0,72 % entre 6 et 18 mois, soit environ 2 900 défaillances attendues parmi ces entreprises. Les 10 % les plus risquées portent 55 % des défaillances attendues.

![Risque de défaillance projeté par secteur, comptes clos en 2025](results/projected_pd_by_sector.png)

Les entreprises de 2 à 10 ans sont les plus exposées (0,8 % à 0,9 %), celles de plus de 20 ans les moins exposées (0,6 %).

## Version 2 : noter toutes les entreprises, y compris celles qui ont cessé de déposer leurs comptes

La version 1 suivait chaque dépôt de comptes : une entreprise qui cessait de déposer avant sa défaillance devenait invisible. La version 2 note chaque entreprise à date fixe, comme une banque revoit son portefeuille : ses derniers comptes disponibles, leur ancienneté et le nombre de comptes déposés sur les quatre dernières années. Les entreprises déjà en procédure ou enregistrées comme cessées sont exclues. Les dates de notation sont le 1er juillet de chaque année de 2018 à 2025 ; le modèle apprend sur 2018 et 2023, est testé sur 2024 et vérifié sur 2025.

Cela couvre environ 14 000 défaillances par an, contre environ 5 500 dans la version 1.

![Taux de défaillance selon l'ancienneté des derniers comptes](results/v2_default_rate_by_filing_delay.png)

Une entreprise dont les derniers comptes ont plus de 18 mois a environ trois fois plus de risques d'entrer en procédure dans l'année (2,9 % contre 0,8 % à 1,0 %). L'ancienneté des derniers comptes devient la variable la plus importante du modèle.

| Modèle (gradient boosting) | AUC 2024 | AUC 2025 | Part des défaillances dans les 10 % les plus risqués, 2024 | Prédit / observé, 2025 |
|---|---|---|---|---|
| Comptes seuls | 0,82 | 0,81 | 45 % | 0,81 |
| Plus signaux de dépôt (retenu) | 0,84 | 0,83 | 50 % | 0,94 |
| Plus tendance sectorielle des défaillances | 0,84 | 0,83 | 50 % | 0,98 |

La tendance sectorielle (ouvertures de procédures dans le secteur sur les six mois précédents, d'après le BODACC) n'améliore pas le classement mais rapproche le niveau prédit de la réalité. Jacobson, Lindé et Roszbach (2013) observent la même chose sur les entreprises suédoises : les données d'entreprise classent, les facteurs macroéconomiques sont nécessaires pour le niveau général du risque.

Projection au 1er janvier 2026, recalée sur les résultats 2025 : 949 000 entreprises, risque moyen de 1,5 % sur 2026, environ 14 000 défaillances attendues ; les 10 % les plus risquées en portent 51 %. Parmi les 10 107 entreprises au chiffre d'affaires d'au moins 50 millions d'euros, 0,5 % étaient entrées en procédure fin novembre 2026 ; parmi les 200 que le modèle classait les plus risquées, 6 %, soit environ douze fois plus. La liste nominative ne figure pas dans ce dépôt.

## Version 3 : facteurs macroéconomiques et scénarios 2027

Le modèle par entreprise classe les sociétés, mais il apprend sur deux dates : il ne peut pas savoir comment le niveau général du risque suit l'économie. Les stress tests bancaires règlent ce problème avec un modèle « satellite » séparé qui relie les taux de défaut aux variables macroéconomiques ; Jacobson, Lindé et Roszbach (2013) montrent pourquoi les deux niveaux sont nécessaires. J'en ai construit un sur données mensuelles.

**Unité et données.** 13 secteurs sur 106 mois (janvier 2018 à octobre 2026) : le nombre d'entreprises entrées en procédure collective, rapporté au nombre d'entreprises exposées. Les deux ne comptent que les entreprises ayant publié des comptes clôturés 6 à 54 mois plus tôt, la même population que le modèle par entreprise ; cela garde une population comparable dans le temps, puisqu'une entreprise défaillante en 2018 avait eu moins de temps pour apparaître dans un fichier de comptes qui commence en 2016. Les séries macro sont publiques et mensuelles : climat des affaires INSEE, Euribor 3 mois, prix du gaz naturel dans l'UE, chômage en France, plus trois candidates testées et non retenues (écart de taux à 10 ans France-Allemagne, VIX, variations au lieu de niveaux). `src/macro_download.py` les télécharge depuis FRED et l'INSEE.

**Modèle.** Une régression de Poisson avec effets secteur et mois calendaire (les tribunaux ralentissent en août) et des facteurs décalés de trois à six mois, pour n'utiliser que l'information disponible à la date. De mars 2020 à décembre 2021, les mesures de soutien de l'État ont rompu le lien habituel entre l'économie et les défaillances : cette période a son propre niveau et les facteurs macro y sont neutralisés. Les écarts-types sont groupés par mois, car tous les secteurs partagent les mêmes valeurs macro un mois donné.

**Testé sur des années jamais vues.** Estimé de juillet 2018 à décembre 2023, testé de janvier 2024 à octobre 2026 :

| Modèle | Erreur sur le total, 2024 | 2025 | 2026 (janv.-oct.) |
|---|---|---|---|
| Secteur, saison et période de soutien seulement | -25 % | -24 % | -26 % |
| Même taux que sur les 12 derniers mois | -11 % | -9 % | -12 % |
| Avec facteurs macro (retenu) | -2 % | +2 % | +11 % |

![Défaillances sur 12 mois : observé, modèle et scénarios 2027](results/v3_insolvencies_and_scenarios.png)

Sans variables macro, le modèle s'attend à ce que les défaillances restent à leur niveau de fin 2022. Avec elles, il suit la hausse puis le plateau de 2024-2025. En 2026, il prévoit une nouvelle hausse qui n'a pas eu lieu : le chômage a monté et le prix du gaz a bondi en mars 2026, mais les défaillances ont reculé. Secteur par secteur, reprendre simplement les 12 derniers mois de chaque secteur est un peu plus précis (12 % à 14 % d'erreur moyenne contre 15 % à 18 %) : le modèle macro est meilleur sur le total que sur la répartition entre secteurs.

J'ai essayé six combinaisons de facteurs, toutes dans `results/v3_specifications.csv`. Trois avaient au moins un facteur de signe faux ou sans effet net (par exemple plus de stress de marché associé à moins de défaillances), et une surestimait 2025 de 32 %. La version retenue a le bon signe et un effet net pour chaque facteur, et les plus petites erreurs sur 2024 et 2025. Choisir parmi six versions sur les années de test rend le test un peu optimiste.

![Effet d'un choc défavorable sur chaque facteur](results/v3_macro_effects.png)

| Choc défavorable, autres facteurs inchangés | Effet sur les défaillances | Intervalle à 90 % |
|---|---|---|
| Climat des affaires inférieur de 10 points (un écart-type) | +15 % | +9 % à +23 % |
| Chômage en hausse d'un point sur un an | +7 % | +1 % à +12 % |
| Euribor 3 mois plus haut d'un point (moyenne sur 12 mois) | +4 % | +2 % à +5 % |
| Prix du gaz plus élevé de 50 % (moyenne sur 12 mois) | +2 % | +1 % à +3 % |

Deux secteurs réagissent plus que les autres, comme attendu : l'immobilier aux taux d'intérêt (environ +12 % par point), l'hôtellerie-restauration aux prix de l'énergie (environ +5 % pour un gaz plus cher de 50 %).

**Scénarios 2027.** Chaque série passe de sa valeur d'octobre 2026 à sa valeur de scénario entre novembre 2026 et avril 2027, puis y reste.

| Scénario | Hypothèses | Défaillances en 2027 | Intervalle à 90 % | vs central |
|---|---|---|---|---|
| Central | Chaque série reste à sa dernière valeur | 12 800 | 12 300 à 13 200 | |
| Défavorable | Climat des affaires à 88 (point bas 2012-2013), Euribor +1,5 point, prix du gaz x2, chômage +1 point | 14 000 | 13 300 à 14 700 | +10 % |
| Sévère | Climat des affaires à 78 (2009), Euribor +2,5 points, prix du gaz x3, chômage +2 points | 15 900 | 14 600 à 17 300 | +24 % |

Ces chiffres couvrent les entreprises ayant publié des comptes récents, environ une sur cinq des entreprises entrées en procédure en 2024 (14 000 sur 68 000 au BODACC). Dans le scénario central, le taux reste autour de 1,4 % par an, comme en 2024-2026, contre 1,0 % en 2018-2019. Les intervalles ne reflètent que l'incertitude sur les effets estimés, pas sur les scénarios eux-mêmes. Les taux 2027 du scénario central sont les plus élevés dans la construction (2,5 %), l'hôtellerie-restauration (2,2 %) et le transport (2,1 %) (`results/v3_scenarios_2027_by_sector.csv`). Les multiplicateurs par secteur sont aussi appliqués, en privé, à la liste de surveillance par entreprise.

## Limites

- Le modèle macro repose sur un seul cycle de taux et un seul choc énergétique, avec le COVID au milieu. Ses effets décrivent ce qui s'est passé en 2018-2026, pas des lois, et un choc d'une autre nature (une crise bancaire par exemple) pourrait se transmettre autrement.
- Le fichier des comptes ne donne pas la date de dépôt. Aux dates passées, des comptes déposés en retard apparaissent déjà : le signal d'ancienneté des comptes est donc mesuré avec une certaine erreur.
- Seule environ une entreprise sur trois entrant en procédure collective a déjà publié des comptes en open data. Beaucoup d'entreprises défaillantes sont très petites, déposent leurs comptes en confidentialité, ou cessent de les déposer avant la défaillance. Le modèle couvre les entreprises qui publient leurs comptes, et ses taux ne sont pas des taux de défaillance nationaux.
- Deux fichiers quotidiens du BODACC de 2024 sont dans un format illisible (2 jours de publication sur environ 255).
- Le secteur, la date de création et la forme juridique viennent du fichier SIRENE actuel, pas de la date de clôture.
- Pas de découpage régional : le fichier SIRENE des unités légales utilisé ici n'a pas d'adresse.
- Les comptes 2025 disponibles à ce jour viennent surtout d'entreprises qui clôturent tôt dans l'année ou déposent vite ; la projection bougera à mesure que d'autres comptes 2025 arriveront.

## La recherche et les sources derrière les choix

- Jacobson, Lindé et Roszbach (2013, *Journal of the European Economic Association*) : les données d'entreprise classent, les facteurs macroéconomiques fixent le niveau du risque.
- Duffie, Saita et Wang (2007, *Journal of Financial Economics*) et Duffie, Eckner, Horel et Saita (2009, *Journal of Finance*) : les taux de défaut dépendent des données d'entreprise et de facteurs communs comme les taux d'intérêt ; les défauts se regroupent dans le temps plus que les seules données d'entreprise ne l'expliquent.
- Carling, Jacobson, Lindé et Roszbach (2007, *Journal of Banking & Finance*) et Bonfim (2009, *Journal of Banking & Finance*) : le cycle économique et les taux d'intérêt s'ajoutent aux ratios financiers pour expliquer les défauts sur crédits bancaires.
- Banque de France (2023) sur le choc des prix de l'énergie et la hausse des taux des crédits aux PME après 2022, à l'origine des facteurs énergie et taux.
- Altman (1968) et Ohlson (1980) ont fondé l'usage des ratios financiers (endettement, liquidité, rentabilité) pour prédire la défaillance des entreprises ; les ratios utilisés ici appartiennent aux mêmes familles.
- Le projet public « Signaux faibles » calcule les ratios financiers utilisés ici à partir des dépôts INPI, pour détecter les entreprises en difficulté.
- Les analyses du Trésor et de la Banque de France sur les défaillances pendant et après le Covid justifient l'exclusion des comptes 2018-2021 de l'apprentissage.
- Le test sur des années ultérieures et le recalage suivent la même logique que l'étude 02 (Rajan, Seru et Vig 2015 ; EBA/GL/2017/16).

Les fichiers et les commandes pour reproduire l'étude sont dans le [README en anglais](README.md#files).
