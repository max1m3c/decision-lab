# Étude 02 : quels crédits immobiliers vont faire défaut, et combien en cas de crise ?

[English](README.md) | Français · [Note d'une page](memo.fr.md) · [Article de recherche](paper.fr.md) · [Fiche du modèle (EN)](model_card.md) · [Glossaire](../../GLOSSAIRE.md)

## En bref

À partir de 200 000 vrais crédits immobiliers américains, j'ai construit un modèle qui estime la probabilité qu'un prêt fasse défaut dans les deux ans. Testé sur des années qu'il n'a jamais vues, il classe bien les emprunteurs (AUC de 0,80). Appliqué aux prêts accordés en 2024, il projette un taux de défaut de 1,7 %, environ 70 % de plus que pour les prêts de 2017, et d'au moins 8,3 % si les prix immobiliers baissaient de 30 %.

## Pourquoi cette question

Les banques doivent estimer combien de leurs prêts ne seront pas remboursés : cela détermine leurs provisions, leurs fonds propres et les taux qu'elles pratiquent. Les crédits accordés en 2024 cumulent des taux élevés (6,6 % en médiane dans nos données, plus qu'en 2007) et des emprunteurs qui consacrent une plus grande part de leur revenu aux dettes (40 % en médiane, contre 36 % en 2017). La question d'un comité des risques serait : faut-il s'inquiéter, pour quels prêts, et jusqu'où cela peut-il aller ?

## Les données

Freddie Mac, l'un des deux grands organismes de refinancement immobilier américains, publie des données anonymisées prêt par prêt. J'ai utilisé ses fichiers d'échantillon : 50 000 prêts tirés au hasard pour chacune des années 2007, 2012, 2017 et 2024, avec le score de crédit, l'apport, le taux d'endettement et d'autres informations à l'octroi, puis chaque échéance mensuelle jusqu'en juin 2026. J'y ai ajouté l'indice des prix immobiliers de chaque État américain (FHFA).

Les fichiers prêt par prêt ne sont pas dans ce dépôt, car les conditions de Freddie Mac interdisent leur rediffusion. Seuls les résultats agrégés sont publiés. Pour reproduire l'étude, il faut s'inscrire gratuitement sur Freddie Mac Clarity et placer les fichiers dans `data/raw/freddie/sample_AAAA/`.

![Part des prêts en défaut dans les 2 ans, selon l'année d'octroi](results/default_rate_by_vintage.png)

## La démarche

**Ce qui compte comme un défaut.** Un prêt fait défaut si, dans les 24 mois suivant sa première échéance, l'emprunteur a au moins 90 jours de retard, le logement est saisi, ou le prêt se termine avec une perte. Le seuil de 90 jours est celui de la réglementation bancaire européenne. Un prêt remboursé par anticipation sans incident ne compte pas comme un défaut.

**Quelles années pour quoi.**

| Rôle | Prêts accordés en | Pourquoi |
|---|---|---|
| Apprendre | 2007 et 2012 | Une année de crise, une année calme, pour que le modèle voie les deux |
| Tester | 2017 | Jamais vus par le modèle ; leur fenêtre de deux ans se termine avant les reports d'échéances liés au Covid en 2020 |
| Appliquer | 2024 | Les prêts récents qu'on veut évaluer |

Deux choix de nettoyage comptent. En 2012, 35 % des prêts sont des refinancements accordés dans le cadre d'un programme public pour des emprunteurs dont le logement valait moins que le crédit (HARP) ; leur taux d'endettement n'est pas renseigné, je les ai donc écartés. En 2024, seuls les prêts dont la première échéance tombait au plus tard en août 2024 ont été observés deux ans complets : ce sont les seuls qui comptent pour mesurer le taux de défaut 2024. Compter les autres surpondérerait les prêts terminés tôt, l'erreur qu'avait commise la première version du code (voir [ai_log.md](ai_log.md)).

**Le modèle.** Une régression logistique à 14 variables : score de crédit, apport, taux d'endettement, écart entre le taux du prêt et le taux du marché ce trimestre-là, type d'occupation, objet du prêt, primo-accédant, nombre d'emprunteurs, type de logement, canal de distribution, durée, nombre de logements, plus deux variables de prix immobiliers : l'évolution des prix dans l'État du prêt sur les deux ans, et le rapport crédit/valeur qui en résulte aux prix actuels.

## Résultats

### 1. Ce sont les prix immobiliers qui font tenir le modèle sur de nouvelles années

| Modèle | Classement des prêts 2017 (AUC) | Taux de défaut prédit et réel, 2017 |
|---|---|---|
| A : caractéristiques de l'emprunteur et du prêt seulement | 0,80 | 3,2 % contre 1,0 %, trois fois trop haut |
| B : A plus l'évolution des prix immobiliers | 0,80 | 1,1 % contre 1,0 % |

Les deux modèles classent aussi bien les emprunteurs. Le modèle A a surtout appris sur la crise de 2007, quand les prix ont baissé de 13 % en moyenne sur deux ans : il attend des défauts de crise partout. En 2017, les prix ont monté de 12 %. Ajouter les prix immobiliers corrige le niveau : chaque point de hausse des prix réduit d'environ 4 % la cote de défaut.

![Taux de défaut prédit et réel par groupe de risque, prêts 2017](results/calibration_oot_2017.png)

À gauche, les prédictions du modèle A (en pointillés) sont très au-dessus de la réalité. À droite, celles du modèle B la suivent.

### 2. Le machine learning ne fait pas mieux ici

J'ai comparé la régression à deux modèles de gradient boosting, une méthode de machine learning très utilisée.

| Modèle | Classement 2017 (AUC) | Prédit / réel, 2017 | Prédit / réel, 2024 |
|---|---|---|---|
| Régression logistique B (retenue) | 0,80 | 1,13 | 0,92 |
| Gradient boosting | 0,79 | 0,46 | 0,54 |
| Gradient boosting avec contraintes de sens | 0,80 | 0,39 | 0,47 |

Le gradient boosting colle mieux aux années d'apprentissage, ne classe pas mieux les nouvelles années, et prédit moitié moins de défauts qu'il n'y en a eu. Il se sert peu de la variable de prix immobiliers, qui prend peu de valeurs différentes (une par État et par trimestre) : il ne peut donc pas transposer le passage de la crise de 2007 à des années plus calmes. Il réduit aussi l'écart entre emprunteurs risqués et sûrs : l'adopter conduirait à sous-tarifer les prêts les plus risqués.

### 3. Les prêts de 2024

J'ai d'abord ajusté le niveau général du modèle pour qu'il corresponde au taux de défaut déjà observé sur les prêts 2024 suivis deux ans complets (1,71 %, avec un intervalle de confiance à 95 % de 1,54 % à 1,89 %). Les lignes directrices bancaires européennes (EBA/GL/2017/16) exigent que les probabilités de défaut soient calibrées sur des données représentatives, avec une marge de prudence. J'ai ensuite appliqué trois scénarios de prix aux 50 000 prêts de 2024.

| Scénario | Taux de défaut à 2 ans | Fourchette | Prêts dont la dette dépasse la valeur du bien |
|---|---|---|---|
| Central : prix réels, puis +1,6 % par an | 1,7 % | 1,5 % à 1,8 % | 0 % |
| Prix immobiliers -10 % | 3,6 % | 3,2 % à 3,9 % | 24 % |
| Scénario sévère 2026 de la Réserve fédérale : prix -30 % | 8,3 % | 7,6 % à 9,0 % | 67 % |

![Taux de défaut 2024 projeté selon le scénario](results/proj_scenarios.png)

Le scénario sévère de la Fed fait aussi monter le chômage à 10 %. Le modèle n'a pas de variable de chômage, et la recherche montre que les pertes d'emploi et de revenus déclenchent la majorité des défauts : 8,3 % est donc un plancher.

Pourquoi les prêts de 2024 sont-ils plus risqués que ceux de 2017 (1,7 % contre 1,0 %) ? En notant les emprunteurs de 2024 avec la hausse des prix de 2017, on obtient 1,3 %. Environ 0,3 point vient des emprunteurs eux-mêmes (plus endettés, apports plus faibles, plus le recalage) et 0,4 point d'une hausse des prix plus lente (+5 % sur deux ans au lieu de +12 %).

Où se trouve le risque : les 10 % de prêts les plus risqués portent 45 % des défauts attendus, et les 20 % les plus risqués en portent 64 %. Les emprunteurs au score de crédit entre 620 et 699 qui ont apporté moins de 10 % atteignent 7 % à 11 % dans le scénario central, et plus de 20 % dans le scénario sévère. Les primo-accédants (38 % des prêts) sont à 2,2 %, contre 1,4 % pour les autres. La Floride, la Louisiane et le Texas ont les taux projetés les plus élevés.

![Risque projeté de défaut des prêts 2024, selon le score de crédit et l'apport](results/pd_heatmap_2024.png)

Une vérification sur les prêts encore en cours : parmi les 29 000 prêts 2024 pas encore suivis deux ans, 360 ont déjà fait défaut, et le modèle les avait classés parmi les risqués (AUC de 0,81).

## Limites

- Uniquement des prêts américains standard à taux fixe rachetés par Freddie Mac : non représentatif des prêts américains plus risqués ni des crédits immobiliers européens.
- Un horizon de deux ans, pas toute la durée du prêt, et pas d'estimation de la perte en cas de défaut, donc pas de montant de pertes.
- Les scénarios de prix appliquent la même variation à tous les États.
- Pas de variable de chômage : c'est la première amélioration à faire.

## La recherche derrière les choix

| Choix | Pourquoi | Source |
|---|---|---|
| Défaut = 90 jours de retard | Définition réglementaire utilisée par les banques européennes | Règlement CRR art. 178 ; EBA/GL/2016/07 |
| Ajouter les prix immobiliers | Les défauts suivent une baisse de la valeur nette du logement combinée à un manque de liquidités | Elul et al. (2010) ; Ganong et Noel (2023) |
| Tester sur des années ultérieures, puis recaler | Les modèles de défaut se dégradent quand l'environnement de crédit change | Rajan, Seru et Vig (2015) ; Kiefer et Mayock (2020) ; EBA/GL/2017/16 |
| Régression d'abord, machine learning en challenger | Comparaisons des méthodes de score de crédit ; gains du machine learning inégalement répartis entre emprunteurs | Lessmann et al. (2015) ; Fuster et al. (2022) |
| Scénario de stress | Scénario prudentiel 2026 | Réserve fédérale, 2026 Stress Test Scenarios |

Les références complètes sont dans le [README en anglais](README.md#research-behind-the-choices).

## Reproduire

Les commandes sont dans le [README en anglais](README.md#reproduce).
