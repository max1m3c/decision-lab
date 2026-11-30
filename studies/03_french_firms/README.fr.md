# Étude 03 : quelles entreprises françaises risquent la défaillance ?

[English](README.md) | Français · [Note d'une page](memo.fr.md) · [Glossaire](../../GLOSSAIRE.md)

## En bref

Uniquement avec des données publiques, j'ai relié 6,6 millions de comptes annuels déposés par des entreprises françaises entre 2016 et 2025 aux 410 000 procédures collectives publiées au BODACC depuis 2018. Un modèle entraîné sur les comptes 2017 et 2022, puis testé sur les comptes 2023 et 2024, classe bien les entreprises : les 10 % les plus risquées concentrent 54 % des défaillances qui ont suivi. Pour les comptes clos en 2025, il projette un taux de défaillance de 0,72 % entre 6 et 18 mois après la clôture, le plus élevé dans l'hôtellerie-restauration, la construction, l'industrie et le transport.

## Pourquoi cette question

Les banques qui prêtent aux PME et ETI, et les cabinets qui les conseillent, ont besoin de savoir quelles entreprises risquent de faire faillite et où le risque monte. En France, les procédures collectives (sauvegarde, redressement, liquidation) sont publiées au BODACC, et les comptes déposés par les entreprises sont en partie diffusés en open data. Cela suffit pour construire et tester un modèle de défaut sans aucune donnée privée.

## Les données

| Source | Ce qu'elle apporte | Volume utilisé |
|---|---|---|
| Ratios financiers issus des comptes annuels (ministère de l'Économie, à partir des dépôts INPI) | Endettement, liquidité, marges, délais de paiement, par entreprise et date de clôture | 6,6 millions de comptes, 1,6 million d'entreprises |
| Annonces de procédures collectives du BODACC (archives de la DILA) | Quelle entreprise est entrée en procédure, et quand | 1,45 million d'annonces, 410 000 jugements d'ouverture |
| Répertoire SIRENE (INSEE) | Secteur, date de création, forme juridique | 1,6 million d'entreprises |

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

## Limites

- Le fichier des comptes ne donne pas la date de dépôt. Aux dates passées, des comptes déposés en retard apparaissent déjà : le signal d'ancienneté des comptes est donc mesuré avec une certaine erreur.
- Seule environ une entreprise sur trois entrant en procédure collective a déjà publié des comptes en open data. Beaucoup d'entreprises défaillantes sont très petites, déposent leurs comptes en confidentialité, ou cessent de les déposer avant la défaillance. Le modèle couvre les entreprises qui publient leurs comptes, et ses taux ne sont pas des taux de défaillance nationaux.
- Deux fichiers quotidiens du BODACC de 2024 sont dans un format illisible (2 jours de publication sur environ 255).
- Le secteur, la date de création et la forme juridique viennent du fichier SIRENE actuel, pas de la date de clôture.
- Pas de découpage régional : le fichier SIRENE des unités légales utilisé ici n'a pas d'adresse.
- Les comptes 2025 disponibles à ce jour viennent surtout d'entreprises qui clôturent tôt dans l'année ou déposent vite ; la projection bougera à mesure que d'autres comptes 2025 arriveront.

## La recherche et les sources derrière les choix

- Jacobson, Lindé et Roszbach (2013, *Journal of the European Economic Association*) : les données d'entreprise classent, les facteurs macroéconomiques fixent le niveau du risque.
- Altman (1968) et Ohlson (1980) ont fondé l'usage des ratios financiers (endettement, liquidité, rentabilité) pour prédire la défaillance des entreprises ; les ratios utilisés ici appartiennent aux mêmes familles.
- Le projet public « Signaux faibles » calcule les ratios financiers utilisés ici à partir des dépôts INPI, pour détecter les entreprises en difficulté.
- Les analyses du Trésor et de la Banque de France sur les défaillances pendant et après le Covid justifient l'exclusion des comptes 2018-2021 de l'apprentissage.
- Le test sur des années ultérieures et le recalage suivent la même logique que l'étude 02 (Rajan, Seru et Vig 2015 ; EBA/GL/2017/16).

Les fichiers et les commandes pour reproduire l'étude sont dans le [README en anglais](README.md#files).
