# Le risque de défaillance des entreprises en France, 2018-2027 : score par entreprise, facteurs macro-financiers et scénarios de stress à partir de données ouvertes

**Maxime Cambione**, Université Grenoble Alpes (MIASHS, Business & Data Analytics) · Document de travail, novembre 2026

[English](paper.md) | Français · [README de l'étude](README.fr.md) · [Note de décision](memo.fr.md) · [Fiche du modèle (EN)](model_card.md) · [Code](src/)

---

## Résumé

Cet article construit un modèle à deux niveaux du risque de défaillance des entreprises françaises, à partir de données ouvertes uniquement. C'est la façon dont les banques combinent, dans leurs stress tests, des scores par entreprise et des modèles macroéconomiques « satellites ».

Le premier niveau est une probabilité de défaut par entreprise. Je relie 6,6 millions de comptes annuels (2016-2025) à 410 000 ouvertures de procédures collectives publiées au BODACC (2018-2026), puis je note environ un million d'entreprises à dates fixes. Un modèle de gradient boosting entraîné sur 2018 et 2023 atteint une AUC hors période de 0,84 (2024) et 0,83 (2025). Le décile le plus risqué capte la moitié des défaillances qui suivent. La variable la plus informative est l'ancienneté des derniers comptes publiés : les entreprises dont les comptes ont plus de 18 mois font défaut environ trois fois plus souvent que celles qui déposent régulièrement (2,9 % contre 0,8 % à 1,0 %).

Le second niveau est une régression de Poisson des défaillances mensuelles de 13 secteurs sur des séries macro-financières publiques décalées. Estimée jusqu'en décembre 2023, elle retrouve les totaux 2024 et 2025 à 2 % près. Les erreurs sont d'environ -25 % sans variables macro et de -10 % pour une simple persistance. En revanche, elle surestime 2026 de 11 %. Une baisse de 10 points du climat des affaires INSEE augmente les défaillances d'environ 15 %, un point d'Euribor 3 mois d'environ 4 % (12 % dans l'immobilier). Dans un scénario 2027 sévère calé sur 2009, les défaillances seraient 25 % au-dessus du scénario central.

**Mots-clés :** défaut des entreprises, procédures collectives, scoring de crédit, gradient boosting, régression de Poisson, stress test, liens macro-financiers, France.
**Codes JEL :** G33, G21, C25, C53, E44.

---

## 1. Introduction

Les défaillances d'entreprises en France ont baissé de plus d'un tiers pendant la crise du COVID-19, puis atteint des niveaux records en 2024 et 2025. Une banque qui prête aux PME se pose alors deux questions. Quels clients risquent le plus de faire défaut ? Et combien de défaillances prévoir si l'économie se dégrade ? La première question porte sur le **classement** des entreprises, la seconde sur le **niveau** du risque et sa sensibilité au cycle. La recherche en risque de crédit montre que ces deux questions demandent des outils différents. Les données comptables classent bien les entreprises, mais des facteurs agrégés sont nécessaires pour expliquer pourquoi les taux de défaut montent et baissent ensemble (Duffie, Saita et Wang 2007 ; Jacobson, Lindé et Roszbach 2013).

Cet article répond aux deux questions pour la France, avec des données publiques uniquement. Il apporte trois contributions :

1. **Une chaîne de données ouvertes reproductible.** Les comptes publiés par le ministère de l'Économie sont reliés à toutes les ouvertures de procédures publiées au BODACC, extraites des archives brutes, et au répertoire SIRENE. Les comptages annuels correspondent aux statistiques officielles.
2. **Un score par entreprise évalué sur des années ultérieures.** Noter toutes les entreprises à date fixe, plutôt que suivre chaque dépôt de comptes, rend visibles celles qui cessent de déposer. C'est le meilleur prédicteur de défaillance.
3. **Un modèle satellite macro avec une recherche de spécification transparente.** Les défaillances mensuelles par secteur sont reliées au climat des affaires, aux taux, aux prix de l'énergie et au chômage. Toutes les spécifications essayées sont publiées avec leurs erreurs hors échantillon. Le modèle traduit ensuite des scénarios 2027 en multiplicateurs par secteur appliqués aux scores.

La section 2 présente la littérature et la section 3 le cadre et les données. La section 4 décrit le modèle par entreprise et la section 5 le modèle macro par secteur. La section 6 présente les scénarios de stress, la section 7 la robustesse et les limites, et la section 8 conclut.

---

## 2. Littérature

**Prévision de la défaillance par les ratios.** Altman (1968) introduit l'analyse discriminante sur ratios financiers (le Z-score). Ohlson (1980) la remplace par une régression logistique qui donne des probabilités de faillite. Les deux utilisent les mêmes familles de ratios qu'ici : endettement, liquidité, rentabilité, activité. Shumway (2001) montre que les modèles à une seule période sont biaisés. Il propose un modèle de durée en temps discret, estimé comme un logit sur des observations entreprise-année. Le panel à dates fixes de la section 4 suit cette logique.

**Facteurs communs et regroupement des défauts.** Duffie, Saita et Wang (2007) modélisent l'intensité de défaut des entreprises américaines en fonction de variables propres à chaque entreprise (distance au défaut, rendement boursier) et de variables macro (taux du Trésor, rendement du S&P 500). Das, Duffie, Kapadia et Saita (2007) montrent que les défauts se regroupent dans le temps plus que ces variables ne l'expliquent. Duffie, Eckner, Horel et Saita (2009) attribuent ce regroupement à un facteur commun non observé, la « frailty ». Pour le modèle par secteur, cela veut dire que les secteurs partagent des chocs communs, et les écarts-types doivent en tenir compte.

**Données d'entreprise et données macro pour les crédits bancaires.** Carling, Jacobson, Lindé et Roszbach (2007) puis Jacobson, Lindé et Roszbach (2013) estiment des modèles de défaut sur des crédits bancaires suédois. Les ratios classent les entreprises, mais l'écart de production, les taux et l'inflation sont nécessaires pour reproduire les variations des taux de défaut dans le temps. Bonfim (2009) trouve la même chose sur les entreprises portugaises. Les stress tests bancaires mettent cela en œuvre avec deux niveaux : des scores par entreprise ou par portefeuille, et des modèles « satellites » qui traduisent un scénario macro en taux de défaut.

**Conditions financières.** Gilchrist et Zakrajšek (2012) montrent que la partie des écarts de crédit des entreprises qui n'est pas expliquée par les défauts attendus, l'excess bond premium, prédit l'activité. Les indicateurs de marché (écarts de taux, volatilité) sont donc des candidats naturels, testés en section 5.

**Le contexte français après le COVID.** Le Trésor estime à environ 40 000 le nombre de défaillances évitées entre mars 2020 et octobre 2021 grâce aux PGE, aux reports de charges et au fonds de solidarité. La Banque de France documente le choc des prix de l'énergie de 2021-2022 et la hausse des taux des nouveaux crédits aux PME après 2022. Les deux effets sont testés comme facteurs.

**Pratique de validation.** La validation hors période et le recalage suivent la logique de Rajan, Seru et Vig (2015), qui montrent que les modèles de défaut échouent quand le mécanisme qui génère les données change, et les lignes directrices de l'Autorité bancaire européenne sur l'estimation des PD (EBA/GL/2017/16).

---

## 3. Cadre institutionnel et données

### 3.1 Les procédures collectives en France

Le droit français prévoit trois procédures collectives, ouvertes par un tribunal de commerce ou judiciaire :

- la **sauvegarde**, pour une entreprise en difficulté qui peut encore payer ses dettes exigibles ;
- le **redressement judiciaire**, pour une entreprise en cessation des paiements qui peut encore être sauvée ;
- la **liquidation judiciaire**, quand le redressement est manifestement impossible.

Chaque jugement d'ouverture est publié au BODACC (Bulletin officiel des annonces civiles et commerciales). Dans le cadre prudentiel européen, l'ouverture d'une telle procédure est un événement de « probabilité de non-paiement », donc un défaut (CRR, article 178). La cible de cet article est donc un sous-ensemble du défaut réglementaire.

### 3.2 Sources

| Source | Contenu | Couverture | Taille utilisée |
|---|---|---|---|
| Ratios des comptes annuels (ministère de l'Économie, à partir des dépôts INPI, open data) | 13 ratios financiers, chiffre d'affaires, EBE, résultat net, type de comptes, confidentialité | Clôtures 2016-2025 | 6,6 millions de comptes, 1,6 million d'entreprises |
| BODACC, série C (archive DILA) | Annonces de procédures : SIREN, date du jugement, nature, tribunal | 2018 à novembre 2026 | 1,45 million d'annonces, 410 000 jugements d'ouverture |
| Répertoire SIRENE des unités légales (INSEE) | Secteur (NAF), date de création, forme juridique, état | Fichier actuel | 1,6 million d'entreprises avec comptes |
| Climat des affaires INSEE (idbank 001565530) | Indicateur synthétique, moyenne 100, écart-type 10 | Mensuel, 2016-2026 | |
| Séries OCDE et FMI via FRED | Euribor 3 mois, taux de chômage (France), prix du gaz naturel UE, taux à 10 ans (France, Allemagne), VIX | Mensuel, 2016-2026 | |

Le BODACC a été lu à partir des archives XML annuelles et quotidiennes de la DILA. Les archives imbriquées ont été décompressées récursivement. Deux fichiers quotidiens de 2024 (sur environ 255) étaient au format 7z et manquent.

**Validation des comptages.** Les jugements d'ouverture avec un SIREN valide sont 49 494 en 2019 et 31 208 en 2020, pour environ 50 000 et 31 000 défaillances selon le Trésor.

**Couverture.** Beaucoup d'entreprises défaillantes sont très petites, déposent sous confidentialité ou cessent de déposer avant la défaillance. Environ une entreprise sur trois entrant en procédure a déjà publié des comptes en open data, et environ une sur cinq a des comptes clôturés moins de 54 mois avant. Tous les taux de cet article concernent les entreprises qui publient leurs comptes, pas les taux de défaillance nationaux.

### 3.3 Notations

| Symbole | Signification |
|---|---|
| $i$, $s$, $t$ | entreprise, secteur (section NAF), mois |
| $T$ | date de notation |
| $y_{iT} \in \lbrace 0,1 \rbrace$ | 1 si une procédure collective s'ouvre pour l'entreprise $i$ dans $(T, T+12\text{ mois}]$ |
| $x_{iT}$ | variables de l'entreprise connues en $T$ |
| $Y_{st}$ | nombre d'entreprises du secteur $s$ entrées en procédure au mois $t$ |
| $N_{st}$ | nombre d'entreprises exposées du secteur $s$ au début du mois $t$ |
| $z_t$ | vecteur des facteurs macro connus au début du mois $t$ |
| $\sigma(u) = 1/(1+e^{-u})$ | fonction logistique |

---

## 4. Modèle par entreprise

### 4.1 Plan : notation à dates fixes

La première version de l'étude suivait chaque dépôt de comptes : une entreprise faisait défaut si une procédure s'ouvrait 6 à 18 mois après la clôture. Ce plan ne voit pas les entreprises qui cessent de déposer avant la défaillance. La version finale note **toutes les entreprises à dates fixes**, comme une banque revoit son portefeuille. Les dates sont $T \in \lbrace$1er juillet 2018, ..., 1er juillet 2025$\rbrace$, plus le 1er janvier 2026 pour la projection.

À chaque date $T$, une entreprise $i$ entre dans la population si trois conditions sont réunies :

1. elle a au moins un jeu de comptes clôturé dans $(T-54, T-6]$ mois. Les comptes sont publiés plusieurs mois après la clôture, donc ceux des 6 derniers mois ne sont pas encore utilisables ;
2. elle n'est pas enregistrée comme cessée dans SIRENE avant $T$ ;
3. aucune procédure ne s'est ouverte pour elle dans $(T-24, T]$ mois, pour ne pas compter comme nouveaux défauts des entreprises déjà en procédure.

Les derniers comptes éligibles fournissent les ratios. La cible est

$$
y_{iT} = \mathbf{1}\left\lbrace \exists\ \text{jugement d'ouverture pour } i \text{ dans } (T,\ T+12] \right\rbrace .
$$

Chaque date compte entre 852 000 (2018) et 984 000 (2024) entreprises. Les taux de défaut observés à 12 mois sont de 1,06 % (2018), 0,67 % (2020, soutien COVID), 1,43 % (2023) et 1,44 % (2024).

### 4.2 Variables

| Groupe | Variables |
|---|---|
| Ratios financiers (13) | dettes sur fonds propres, ratio de liquidité, vétusté des actifs, fonds propres sur total du bilan, BFR en jours de chiffre d'affaires, couverture des intérêts, CAF sur chiffre d'affaires, capacité de remboursement, marge d'EBE, résultat courant avant impôts sur chiffre d'affaires, rotation des stocks, délais clients, délais fournisseurs |
| Taille et dynamique | log du chiffre d'affaires, croissance depuis les comptes précédents (s'ils sont distants de 10 à 14 mois), absence de chiffre d'affaires |
| Signaux de difficulté | perte nette, EBE négatif |
| Type de dépôt | comptes simplifiés, comptes en partie confidentiels, comptes précédents disponibles |
| **Comportement de dépôt** | mois écoulés depuis la clôture des derniers comptes, derniers comptes de plus de 21 mois, nombre de comptes déposés sur quatre ans |
| Caractéristiques | âge, secteur (section NAF), forme juridique |

Deux champs SIRENE sont **volontairement exclus** : la tranche d'effectif et l'état actif ou cessé. Ce sont des valeurs actuelles, mises à jour après les événements étudiés, qui feraient entrer de l'information du futur.

### 4.3 Estimateurs

**Grille de score logistique (référence).** Chaque ratio continu $x_k$ est découpé en cinq groupes aux quintiles de l'échantillon d'apprentissage, plus un groupe « manquant ». Le modèle est

$$
\Pr(y_{iT}=1 \mid x_{iT}) = \sigma\left( \beta_0 + \sum_{k} \sum_{g} \beta_{kg}\, \mathbf{1}\lbrace x_{ik} \in g \rbrace + \gamma' w_{iT} \right),
$$

où $w_{iT}$ contient les indicatrices et les variables qualitatives. Il est estimé par maximum de vraisemblance pénalisé (pénalité L2, $C=1$). C'est le format des grilles de score bancaires : chaque groupe correspond à un nombre de points lisible.

**Gradient boosting (retenu).** Le score est un modèle additif de $M$ arbres de régression $h_m$ sur l'échelle du log-odds (Friedman 2001) :

$$
F_M(x) = F_0 + \nu \sum_{m=1}^{M} h_m(x), \qquad \hat p(x) = \sigma\big(F_M(x)\big),
$$

où chaque arbre $h_m$ est ajusté au gradient de la perte logistique

$$
L = -\sum_i \Big[ y_i \log \hat p(x_i) + (1-y_i) \log\big(1-\hat p(x_i)\big) \Big]
$$

évaluée en $F_{m-1}$. L'implémentation est `HistGradientBoostingClassifier` de scikit-learn, qui regroupe les variables continues en histogrammes et gère nativement les valeurs manquantes et les catégories. Les réglages sont un pas d'apprentissage $\nu = 0{,}05$, au plus 500 arbres avec arrêt anticipé sur 15 % de validation, 31 feuilles par arbre, au moins 200 entreprises par feuille et une pénalité L2 de 1. Le boosting capte des interactions que la grille ignore, par exemple un endettement élevé plus dangereux quand la liquidité est faible.

### 4.4 Évaluation hors période

| Rôle | Dates de notation | Défauts observés | Raison |
|---|---|---|---|
| Apprentissage | 1er juillet 2018, 1er juillet 2023 | juillet 2018 - juin 2019 ; juillet 2023 - juin 2024 | une date avant le COVID, une après les mesures de soutien |
| Test | 1er juillet 2024 | juillet 2024 - juin 2025 | jamais utilisée pour l'estimation |
| Vérification | 1er juillet 2025 | juillet 2025 - juin 2026 | dernière année complète |
| Projection | 1er janvier 2026 | 2026 | |

Les dates 2019 à 2022 ne servent pas à l'apprentissage : leurs fenêtres de défaut tombent dans la période de soutien ou dans le rattrapage qui a suivi.

**Classement.** L'AUC est la probabilité qu'une entreprise défaillante tirée au hasard ait un score plus élevé qu'une entreprise saine tirée au hasard. Avec $n_1$ défaillantes, $n_0$ saines et $R_1$ la somme des rangs des scores des défaillantes (Hanley et McNeil 1982) :

$$
\text{AUC} = \frac{1}{n_1 n_0} \sum_{i:\,y_i=1} \sum_{j:\,y_j=0} \Big[ \mathbf{1}\lbrace \hat p_i > \hat p_j \rbrace + \tfrac{1}{2} \mathbf{1}\lbrace \hat p_i = \hat p_j \rbrace \Big] = \frac{R_1 - n_1(n_1+1)/2}{n_1 n_0}.
$$

Le **taux de capture** est la part des défaillantes parmi les 10 % d'entreprises aux scores les plus élevés.

**Niveau.** Le ratio de calibrage vaut $\sum_i \hat p_i / \sum_i y_i$ ; 1 signifie que le modèle prévoit le bon nombre de défauts.

### 4.5 Recalage

Le classement d'un score peut rester stable alors que le niveau général des défauts suit l'économie. Selon la pratique courante et EBA/GL/2017/16, le niveau est ajusté par un décalage unique $c$ sur l'échelle du log-odds, qui ne change pas le classement :

$$
\tilde p_i = \sigma\big(\operatorname{logit}(\hat p_i) + c\big), \qquad \text{avec } c \text{ tel que } \frac{1}{n}\sum_i \tilde p_i = \bar y_{\text{réf}},
$$

où $\bar y_{\text{réf}}$ est le taux de défaut observé sur la dernière année complète. $c$ est obtenu par dichotomie. Le décalage est ajusté sur 2024 et vérifié sur 2025 ; pour la projection, il est ajusté sur 2025 ($c = 0{,}071$).

### 4.6 Résultats

**Première version (par dépôt de comptes).** Sur les comptes clos en 2023 et 2024, la grille atteint une AUC de 0,82, le gradient boosting 0,85 et 0,84. Le décile le plus risqué capte 54 % des défauts en 2024.

**Version finale (dates fixes).**

| Modèle (gradient boosting) | AUC 2024 | AUC 2025 | Capté par les 10 % les plus risqués, 2024 | Prédit / observé 2025, avant recalage |
|---|---|---|---|---|
| Comptes seuls | 0,819 | 0,810 | 45,3 % | 0,81 |
| + comportement de dépôt (retenu) | **0,842** | **0,829** | **49,8 %** | 0,94 |
| + taux de défaillance du secteur sur les 6 mois précédents | 0,841 | 0,828 | 49,6 % | 0,98 |

Après recalage sur 2024, le rapport prédit/observé en 2025 passe de 0,94 à 1,04.

**Comportement de dépôt.** Taux de défaut dans les 12 mois suivant le 1er juillet 2024, selon l'ancienneté des derniers comptes :

| Mois depuis les derniers comptes | Entreprises | Taux de défaut |
|---|---|---|
| 6-12 | 583 068 | 0,84 % |
| 12-18 | 112 618 | 0,97 % |
| 18-24 | 106 405 | 2,90 % |
| 24-36 | 96 389 | 2,86 % |
| 36 et plus | 85 733 | 2,74 % |

Le saut après 18 mois correspond à un dépôt annuel manquant. Les sociétés sont légalement tenues de déposer leurs comptes chaque année : ne pas le faire est un signe visible de difficulté.

**Importance des variables.** L'importance par permutation mesure la perte d'AUC quand une variable est mélangée au hasard dans l'échantillon de test (Breiman 2001). En tête viennent l'ancienneté des derniers comptes (0,063), le ratio de liquidité (0,047), le secteur (0,019), les dettes sur fonds propres (0,016), les fonds propres sur total du bilan (0,016), le BFR en jours (0,014), l'âge (0,014) et la perte nette (0,012).

**Projection.** Au 1er janvier 2026, 948 562 entreprises sont notées. La probabilité moyenne recalée est de 1,48 %, soit environ 14 000 défaillances attendues sur 2026, dont 51 % dans le décile le plus risqué. Parmi les 10 107 entreprises au chiffre d'affaires d'au moins 50 millions d'euros, 0,5 % étaient entrées en procédure fin novembre 2026. Parmi les 200 que le modèle classait les plus risquées, c'est 6 %, environ douze fois plus. La liste nominative ne figure pas dans le dépôt public.

**Pourquoi le boosting l'emporte ici.** Dans l'étude sur les crédits immobiliers de ce dépôt (étude 02), la régression logistique tenait mieux sur les années ultérieures. Ici, c'est l'inverse. C'est cohérent avec de fortes interactions entre ratios et avec un plan d'apprentissage qui n'oblige pas à extrapoler une variable macro.

---

## 5. Modèle macro par secteur

### 5.1 Pourquoi un second modèle

Le modèle par entreprise apprend sur deux dates. Il ne peut pas apprendre comment le niveau général du risque réagit aux taux ou à la demande, puisque ces variables ne prennent que deux valeurs dans ses données. Ajouter au modèle par entreprise le taux de défaillance récent du secteur améliore le niveau (ratio de calibrage de 0,94 à 0,98) mais pas le classement. C'est exactement ce que décrivent Jacobson, Lindé et Roszbach (2013). Estimer des effets macro demande un modèle avec beaucoup de périodes.

### 5.2 Population et comptages

L'unité est un secteur $s$ (12 sections NAF plus un groupe « autres », soit 13) et un mois $t$, de janvier 2018 à octobre 2026. L'estimation commence en juillet 2018 : dans les premiers mois, on ne peut pas distinguer les jugements de suite d'une procédure des nouvelles défaillances.

- $N_{st}$ : entreprises du secteur $s$ ayant des comptes clôturés dans $(t-54, t-6]$ mois et non enregistrées comme cessées avant $t$. C'est **la même définition de population que le score par entreprise**, appliquée chaque mois.
- $Y_{st}$ : entreprises de cette population dont la procédure s'ouvre au mois $t$. Un jugement compte comme nouvelle défaillance si aucune autre ouverture n'a été publiée pour le même SIREN dans les 365 jours précédents.

Cette définition fixe compte. Une première version prenait toutes les entreprises jamais vues dans le fichier des comptes. Comme le fichier commence en 2016, une entreprise défaillante en 2018 avait eu moins de temps pour y apparaître qu'une entreprise défaillante en 2024. Cette version exagérait donc la hausse depuis 2018 : le taux annuel passait de 0,7 % à 1,4 % au lieu de 1,0 % à 1,4 %.

Taux de défaillance annuels dans cette population : 0,95 % (2018), 1,05 % (2019), 0,73 % (2020), 0,63 % (2021), 0,96 % (2022), 1,28 % (2023), 1,42 % (2024), 1,38 % (2025), 1,38 % (2026, janvier à octobre, annualisé).

### 5.3 Modèle

$Y_{st}$ est modélisé comme un comptage de Poisson dont la moyenne est proportionnelle à la population exposée :

$$
\mathbb{E}\left[Y_{st} \mid N_{st}, z_t\right] = N_{st} \exp\Big( \alpha_s + \gamma_{m(t)} + \delta S_t + (1-S_t)\big( \beta' z_t + \textstyle\sum_{k} \theta_k\, z_{k t}\, \mathbf{1}\lbrace s \in G_k \rbrace \big) \Big),
$$

où :

- $\ln N_{st}$ est un terme d'exposition (coefficient fixé à 1), de sorte que $\exp(\cdot)$ est un taux mensuel de défaillance ;
- $\alpha_s$ sont des effets secteur (niveau moyen de risque par secteur) ;
- $\gamma_{m(t)}$ sont des effets mois calendaire. Les tribunaux ralentissent en août, où les ouvertures baissent d'environ deux tiers ;
- $S_t = 1$ de mars 2020 à décembre 2021, la période de soutien de l'État (PGE, reports, fonds de solidarité). Le lien habituel entre l'économie et les défaillances y était suspendu : la période a son propre niveau $\delta$ et les facteurs macro y sont neutralisés ;
- $z_t$ est le vecteur des facteurs macro ;
- $\theta_k$ sont des sensibilités supplémentaires pour les secteurs que la théorie désigne comme plus exposés : les prix de l'énergie pour l'industrie et l'hôtellerie-restauration (fortes consommatrices d'énergie), les taux pour la construction et l'immobilier (financés par la dette).

Avec cette forme log-linéaire, une variation $\Delta$ du facteur $k$ multiplie les défaillances attendues par $\exp(\beta_k \Delta)$ : $100(e^{\beta_k \Delta} - 1)$ est un effet en pourcentage.

### 5.4 Facteurs

Tous les facteurs n'utilisent que l'information disponible au début du mois $t$, avec des délais de publication de trois à six mois. $\mathrm{MM}_k$ désigne une moyenne mobile sur les $k$ derniers mois.

| Facteur | Définition | Source | Justification |
|---|---|---|---|
| Écart de climat des affaires | $(100 - \mathrm{MM}_6(\text{climat})_{t-3}) / 10$ | INSEE | demande adressée aux entreprises ; 1 unité = un écart-type de l'indicateur |
| Niveau des taux | $\mathrm{MM}_{12}(\text{Euribor 3 mois})_{t-6}$, en points | OCDE via FRED | coût de la dette nouvelle et à taux variable ; les entreprises se refinancent progressivement (Duffie, Saita et Wang 2007) |
| Niveau des prix de l'énergie | $\ln \mathrm{MM}_{12}(\text{prix du gaz UE})_{t-6}$ | FMI via FRED | choc de coût de 2021-2022 (Banque de France 2023) |
| Variation du chômage | $u_{t-3} - u_{t-15}$, en points | OCDE via FRED | demande des ménages, cycle (Bonfim 2009) |

Candidats testés et non retenus : la variation de l'Euribor sur 12 mois, la variation du prix du gaz sur 12 mois, l'écart de taux à 10 ans France-Allemagne (risque pays, pertinent après la crise politique de 2024) et le VIX (stress de marché, mesure approchée du canal des conditions financières de Gilchrist et Zakrajšek 2012).

### 5.5 Estimation et inférence

Les coefficients sont estimés par quasi-maximum de vraisemblance de Poisson. L'estimateur est convergent dès que la moyenne est bien spécifiée, même si les comptages ne suivent pas une loi de Poisson, par exemple en cas de surdispersion (Gourieroux, Monfort et Trognon 1984). La statistique de Pearson rapportée aux degrés de liberté vaut 1,79 : la variance vaut environ 1,8 fois la moyenne, ce dont tient compte la variance robuste ci-dessous.

Tous les secteurs partagent la même valeur de $z_t$ un mois donné, et des chocs communs les touchent ensemble (la frailty de Duffie et al. 2009). Les erreurs sont donc corrélées au sein d'un mois. La variance est estimée par la formule sandwich robuste groupée par mois (Cameron et Miller 2015) :

$$
\widehat{V}(\hat\beta) = \Big(\sum_{st} \hat\mu_{st} X_{st} X_{st}'\Big)^{-1} \Big( \sum_{t} \hat u_t \hat u_t' \Big) \Big(\sum_{st} \hat\mu_{st} X_{st} X_{st}'\Big)^{-1}, \qquad \hat u_t = \sum_{s} X_{st}\,(Y_{st} - \hat\mu_{st}),
$$

avec $\hat\mu_{st}$ la moyenne ajustée et $X_{st}$ les régresseurs.

**Identification.** Les coefficients macro sont identifiés par les variations dans le temps : 100 mois qui comprennent un cycle de taux (Euribor de -0,5 % à 4 % puis 2 %), un choc énergétique et la période COVID. Ils décrivent comment les défaillances ont évolué avec ces facteurs en 2018-2026 ; ce ne sont pas des effets causaux au sens strict. En particulier, le rattrapage des défaillances reportées pendant le COVID a coïncidé avec la hausse des taux de 2022-2023, et une partie peut en être attribuée aux taux.

### 5.6 Résultats

**Coefficients** (échantillon complet, juillet 2018 - octobre 2026, 13 secteurs × 100 mois) :

| Facteur | Coefficient | Écart-type groupé | p-value | Effet du choc | Intervalle à 90 % |
|---|---|---|---|---|---|
| Écart de climat des affaires (10 points) | 0,144 | 0,038 | <0,001 | +15,5 % | +8,5 % à +23,0 % |
| Niveau de l'Euribor (1 point) | 0,036 | 0,009 | <0,001 | +3,6 % | +2,0 % à +5,2 % |
| Log du prix du gaz (+50 %) | 0,053 | 0,015 | <0,001 | +2,2 % | +1,2 % à +3,2 % |
| Variation du chômage (1 point) | 0,064 | 0,031 | 0,037 | +6,6 % | +1,4 % à +12,1 % |
| Supplément gaz × industrie | 0,027 | 0,014 | 0,060 | | |
| Supplément gaz × hôtellerie-restauration | 0,074 | 0,015 | <0,001 | | |
| Supplément taux × construction | -0,013 | 0,006 | 0,032 | | |
| Supplément taux × immobilier | 0,081 | 0,016 | <0,001 | | |
| Période de soutien (niveau) | -0,493 | 0,052 | <0,001 | -38,9 % | |

Tous les facteurs ont le signe attendu. En combinant effets principaux et suppléments, un point d'Euribor augmente les défaillances d'environ 12 % dans l'immobilier ($e^{0{,}036+0{,}081}-1$) et d'environ 2 % dans la construction. Un gaz 50 % plus cher les augmente d'environ 5 % dans l'hôtellerie-restauration ($e^{(0{,}053+0{,}074)\ln 1{,}5}-1$). Pendant la période de soutien, les défaillances étaient 39 % sous ce que le secteur et la saison seuls laissaient attendre.

![Effet d'un choc défavorable sur chaque facteur](results/v3_macro_effects.png)

**Test hors période.** Le modèle est estimé sur juillet 2018 - décembre 2023, puis utilisé pour prédire janvier 2024 - octobre 2026 avec les facteurs observés :

| Modèle | 2024 | 2025 | 2026 (janv.-oct.) | Erreur absolue moyenne par secteur |
|---|---|---|---|---|
| Secteur, saison et période de soutien seulement | -24,8 % | -23,5 % | -25,7 % | 25 % à 28 % |
| Persistance : taux de chaque secteur sur les 12 derniers mois | -10,7 % | -9,2 % | -11,9 % | 12 % à 14 % |
| **Avec facteurs macro** | **-1,9 %** | **+1,9 %** | **+10,7 %** | 15 % à 18 % |

Les erreurs sont le total prédit divisé par le total observé, moins un. Le modèle macro suit la hausse et le plateau de 2024-2025 bien mieux que les alternatives. En 2026, il prévoit une nouvelle hausse qui n'a pas eu lieu : le chômage a monté et le prix du gaz a bondi en mars 2026, mais les défaillances ont reculé. Secteur par secteur, la persistance est un peu plus précise. Le modèle macro explique mieux le total que la répartition entre secteurs.

![Défaillances sur 12 mois : observé, modèle et scénarios](results/v3_insolvencies_and_scenarios.png)

**Recherche de spécification.** Six combinaisons de facteurs ont été comparées sur les années de test :

| Spécification | 2024 | 2025 | 2026 | Signe faux ou p > 0,10 (échantillon complet) |
|---|---|---|---|---|
| A. variation des taux, écart souverain, variation du gaz, VIX, climat | -8,2 % | -16,2 % | -21,0 % | variation du gaz, VIX |
| B. niveau des taux, écart souverain, variation du gaz, VIX, climat | +21,6 % | +32,2 % | +9,0 % | climat, écart souverain, variation du gaz, VIX |
| C. climat, niveau des taux | +10,9 % | +22,6 % | +11,1 % | aucun |
| D. climat, niveau des taux, écart souverain | +11,0 % | +24,1 % | +12,5 % | écart souverain |
| E. climat, niveau des taux, niveau du gaz | +5,7 % | +14,6 % | +4,8 % | aucun |
| **F. climat, niveau des taux, niveau du gaz, chômage (retenue)** | **-1,9 %** | **+1,9 %** | **+10,7 %** | **aucun** |

F est retenue parce que chaque facteur a le signe attendu et un effet net, et parce qu'elle a les plus petites erreurs sur 2024 et 2025. Choisir parmi six spécifications sur les années de test rend les erreurs de test un peu optimistes. E, plus simple, fait mieux sur 2026. Le tableau complet est publié pour que le lecteur puisse juger.

---

## 6. Scénarios de stress pour 2027

### 6.1 Construction des scénarios

Chaque scénario fixe une valeur cible $v^{\ast}$ pour le climat des affaires, l'Euribor, le prix du gaz et le chômage. Chaque série passe linéairement de sa valeur d'octobre 2026 $v_0$ à $v^{\ast}$ entre novembre 2026 et avril 2027, puis y reste jusqu'en décembre 2027 :

$$
v_t = v_0 + w_t\,(v^{\ast} - v_0), \qquad w_t = \min\left(1,\ \frac{t - \text{nov. 2026}}{\text{avr. 2027} - \text{nov. 2026}}\right).
$$

| Scénario | Climat des affaires | Euribor 3 mois | Prix du gaz | Chômage | Référence |
|---|---|---|---|---|---|
| Central | dernière valeur | dernière valeur | dernière valeur | dernière valeur | |
| Défavorable | 88 | +1,5 point | × 2 | +1 point | point bas 2012-2013, taux et énergie vers 2023 |
| Sévère | 78 | +2,5 points | × 3 | +2 points | demande de 2009, pic de taux de 2023 et au-delà, énergie fin 2022 |

Les facteurs sont ensuite reconstruits avec leurs décalages et leurs moyennes. La population exposée est maintenue à son niveau d'octobre 2026.

### 6.2 Incertitude sur les paramètres

Pour refléter l'incertitude sur les effets estimés, 300 vecteurs de coefficients sont tirés dans $\mathcal N(\hat\beta, \widehat V)$, où $\widehat V$ est la variance groupée. Chaque tirage donne une prévision pour 2027, et les 5e et 95e centiles forment un intervalle à 90 %. Ces intervalles ne couvrent ni l'incertitude sur les scénarios eux-mêmes ni celle sur la forme du modèle.

### 6.3 Résultats

| Scénario | Défaillances en 2027 | Intervalle à 90 % | vs central |
|---|---|---|---|
| Central | 12 894 | 12 429 à 13 374 | |
| Défavorable | 14 134 | 13 513 à 14 890 | +9,6 % |
| Sévère | 16 054 | 14 805 à 17 526 | +24,5 % |

Dans le scénario central, le taux annuel reste autour de 1,4 %, comme en 2024-2026, contre 1,0 % en 2018-2019. Les taux du scénario central sont les plus élevés dans la construction (2,5 %), l'hôtellerie-restauration (2,2 %) et le transport (2,1 %). Dans le scénario sévère, les multiplicateurs vont de 1,24 (construction) à 1,25 (industrie), 1,27 (hôtellerie-restauration) et 1,28 (immobilier).

### 6.4 Des scénarios par secteur aux probabilités par entreprise

Soit $m_s$ le rapport entre les défaillances du scénario et celles du scénario central dans le secteur $s$. La probabilité stressée de l'entreprise $i$ du secteur $s$ applique $m_s$ à sa cote :

$$
\frac{p_i^{\text{stress}}}{1 - p_i^{\text{stress}}} = m_s \cdot \frac{p_i}{1-p_i} \quad\Longleftrightarrow\quad p_i^{\text{stress}} = \sigma\big(\operatorname{logit}(p_i) + \ln m_s\big).
$$

Pour de petites probabilités, $p_i^{\text{stress}} \approx m_s\, p_i$. L'opération conserve le classement des entreprises et déplace le niveau par secteur, comme le recalage de la section 4.5. Dans l'étude, elle est appliquée en privé à une liste de surveillance de grandes entreprises.

---

## 7. Robustesse, vérifications et limites

**Vérifications effectuées.**

- Comptages annuels du BODACC comparés aux statistiques officielles (section 3.2).
- Pas d'information du futur : les champs SIRENE mis à jour après les défaillances sont exclus, les variables d'entreprise utilisent des comptes clôturés au moins 6 mois avant la date de notation, et les facteurs macro sont décalés de 3 à 6 mois.
- Validation sur des années jamais utilisées pour l'estimation, pour les deux niveaux, et comparaison avec des références simples.
- Définition de population fixe d'un mois à l'autre (section 5.2), après avoir détecté le biais de la première version.
- Recherche de spécification publiée en entier (section 5.6).

**Limites.**

1. **Couverture.** Seules les entreprises qui publient leurs comptes sont couvertes : environ une défaillante sur cinq pour la population à comptes récents. Les très petites entreprises et celles qui déposent sous confidentialité sont sous-représentées.
2. **Dates de dépôt.** Le fichier ouvert des comptes ne donne pas la date de dépôt. Aux dates passées, des comptes déposés en retard apparaissent déjà, donc le signal d'ancienneté est mesuré avec erreur. Il est probablement sous-estimé aux dates passées et un peu surestimé à la date de projection.
3. **Valeurs actuelles du répertoire.** Le secteur et la forme juridique viennent du fichier SIRENE actuel, pas de la date de notation.
4. **Un seul cycle.** Les effets macro reposent sur un cycle de taux, un choc énergétique et la rupture du COVID. Un choc d'une autre nature (crise bancaire ou souveraine) pourrait se transmettre autrement.
5. **Dynamique de rattrapage omise.** Aucune variable ne capte le remboursement des PGE ni le stock de défaillances reportées. Cela explique probablement la surestimation de 2026, et une partie de la hausse de 2022-2024 peut être attribuée à tort aux taux et à l'énergie.
6. **Effets macro identiques quelle que soit la taille.** Les petites entreprises sont probablement plus sensibles aux taux et à la demande que les grandes.
7. **Les intervalles des scénarios** ne reflètent que l'incertitude sur les paramètres.

**Prolongements possibles.** Interactions avec la taille ; variable sur les échéanciers de remboursement des PGE ; découpage régional à partir des établissements SIRENE ; indicateurs de l'enquête sur la distribution du crédit bancaire (critères d'octroi) ; prévision combinée, avec le modèle macro pour le total et la persistance pour la répartition entre secteurs.

---

## 8. Conclusion

Les données ouvertes suffisent pour construire un modèle crédible à deux niveaux du risque de défaillance des entreprises en France. Au niveau de l'entreprise, les ratios financiers et surtout le comportement de dépôt classent bien les sociétés sur des années jamais vues : le dixième le plus risqué concentre la moitié des défaillances qui suivent. Au niveau agrégé, le climat des affaires, les taux, les prix de l'énergie et le chômage expliquent l'essentiel du doublement des défaillances depuis 2021, avec des sensibilités par secteur conformes à l'intuition économique. Dans un scénario 2027 sévère mais plausible, les défaillances seraient environ un quart au-dessus du scénario central.

Pour un prêteur, les conséquences pratiques sont triples. Il faut surveiller les clients qui cessent de déposer leurs comptes, quel que soit leur score. Il faut prévoir un niveau de défaillances qui reste nettement au-dessus de celui d'avant le COVID. Et il faut dimensionner provisions et capital face à un stress par secteur, l'immobilier, l'hôtellerie-restauration et l'industrie étant les plus exposés.

---

## Références

Les références complètes sont listées dans la [version anglaise](paper.md#references).

## Annexe A. Reproduction

Tout le code est dans [`src/`](src/). Les données par entreprise ne sont pas redistribuées. Les commandes sont dans la [version anglaise](paper.md#appendix-a-reproduction).

## Annexe B. Usage de l'IA

Le code et le texte ont été rédigés avec un assistant IA (Claude), puis vérifiés en faisant tourner chaque étape sur les données réelles, en comparant avec les statistiques officielles et par des tests hors période. Les problèmes rencontrés et leurs corrections sont listés dans [ai_log.md](ai_log.md), notamment le biais de population décrit en section 5.2.
