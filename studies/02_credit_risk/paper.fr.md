# Le risque de défaut des crédits immobiliers américains selon les millésimes : prix immobiliers, validation hors période et scénario de stress 2026

**Maxime Cambione**, Université Grenoble Alpes (MIASHS, Business & Data Analytics) · Document de travail, novembre 2026

[English](paper.md) | Français · [README de l'étude](README.fr.md) · [Note de décision](memo.fr.md) · [Fiche du modèle (EN)](model_card.md) · [Code](src/)

---

## Résumé

Cet article estime la probabilité qu'un crédit immobilier américain fasse défaut dans les deux ans suivant sa première échéance. Il s'appuie sur les données individuelles de Freddie Mac pour des crédits accordés en 2007, 2012, 2017 et 2024. Une régression logistique entraînée sur les millésimes 2007 et 2012 et testée sur 2017 classe bien les crédits (AUC 0,80). Sans les prix immobiliers, elle prédit pourtant trois fois trop de défauts sur 2017, car elle a appris le niveau du risque pendant la crise de 2007. Ajouter l'évolution des prix immobiliers de l'État sur les deux ans corrige le niveau : le rapport prédit/observé passe de 3,16 à 1,13. Deux modèles challengers de gradient boosting s'ajustent mieux aux données d'apprentissage, mais prédisent environ la moitié des défauts observés sur les millésimes suivants.

Le niveau est ensuite recalé sur les 1,71 % observés pour les crédits 2024 à fenêtre complète (intervalle de Clopper-Pearson à 95 % : 1,54 % à 1,89 %). Le modèle projette alors un taux de défaut à deux ans de 1,7 % pour le millésime 2024 dans le scénario central, 3,6 % si les prix baissent de 10 %, et 8,3 % avec la trajectoire des prix du scénario sévère 2026 de la Réserve fédérale. Le modèle n'ayant pas de variable de chômage, ce dernier chiffre est un plancher.

**Mots-clés :** défaut immobilier, scoring de crédit, régression logistique, gradient boosting, validation hors période, recalage, prix immobiliers, stress test.
**Codes JEL :** G21, G51, R31, C25, C53.

---

## 1. Introduction

Les banques doivent estimer combien de leurs crédits ne seront pas remboursés. Ces estimations fixent les provisions, le capital réglementaire et le prix des crédits. Les crédits immobiliers américains de 2024 combinent des taux élevés (6,6 % en médiane dans l'échantillon, plus qu'en 2007) et des emprunteurs qui consacrent plus de leurs revenus à la dette (taux d'endettement médian de 40 %, contre 36 % en 2017). Un comité des risques demanderait : faut-il s'inquiéter, pour quels crédits, et jusqu'où cela peut-il aller ?

Pour répondre, il faut un modèle qui fonctionne sur des millésimes qu'il n'a pas vus. On sait que les modèles de défaut échouent quand les conditions de crédit changent (Rajan, Seru et Vig 2015). L'article entraîne donc le modèle sur deux millésimes contrastés (la crise de 2007 et 2012, année calme), le teste sur 2017, puis seulement l'applique à 2024. Trois résultats ressortent :

1. **Les prix immobiliers fixent le niveau.** Sans eux, le modèle sait qui est plus risqué, mais se trompe d'un facteur trois sur le nombre de défauts.
2. **Le machine learning n'aide pas ici.** Le gradient boosting ne classe pas mieux sur les millésimes suivants et sous-estime les défauts de moitié, car il ne sait pas transporter un changement agrégé d'une période à l'autre.
3. **Le millésime 2024 est plus risqué que 2017** (1,7 % contre 1,0 %). Environ la moitié de l'écart vient des emprunteurs, l'autre moitié d'une hausse des prix plus lente. Avec une forte baisse des prix, les défauts pourraient atteindre au moins 8 %.

---

## 2. Littérature

**Pourquoi les emprunteurs font défaut.** Les modèles optionnels voient le défaut comme l'exercice d'une option de vente quand la valeur du logement passe sous le montant du crédit (Deng, Quigley et Van Order 2000). Empiriquement, des fonds propres négatifs sont nécessaires mais pas suffisants. La plupart des défauts combinent un logement « sous l'eau » et un choc de liquidité : perte d'emploi, maladie, divorce. C'est le « double déclencheur » (Foote, Gerardi et Willen 2008 ; Elul et al. 2010 ; Ganong et Noel 2023). Les prix immobiliers doivent donc entrer dans tout modèle de défaut crédible, et le chômage aussi.

**Qualité des crédits selon les millésimes.** Demyanyk et Van Hemert (2011) montrent que la qualité des crédits subprime américains s'est dégradée continûment avant 2007, mais que la hausse des prix l'a masqué. Un modèle qui ignore les prix confond les deux.

**Échec des modèles et validation.** Rajan, Seru et Vig (2015) montrent que les modèles de défaut estimés dans un régime sous-estiment systématiquement les défauts quand les pratiques de crédit changent. Kiefer et Mayock (2020) documentent le même phénomène pour les modèles immobiliers des années 2000. Les lignes directrices européennes exigent des PD estimées sur des données représentatives, avec une marge de prudence (EBA/GL/2017/16).

**Machine learning et scoring.** Lessmann et al. (2015) comparent des dizaines de classifieurs sur des données de crédit : les méthodes d'ensemble classent souvent mieux que la régression logistique. Fuster, Goldsmith-Pinkham, Ramadorai et Walther (2022) montrent que les gains du machine learning en scoring immobilier sont inégalement répartis entre groupes d'emprunteurs.

**Définitions réglementaires.** Le défaut est défini comme 90 jours d'impayés ou une improbabilité de paiement (CRR, article 178 ; EBA/GL/2016/07). Le scénario de prix suit les scénarios de stress test 2026 de la Réserve fédérale.

---

## 3. Données

### 3.1 Sources

- **Freddie Mac Single-Family Loan-Level Dataset, fichiers échantillons.** 50 000 crédits tirés au hasard pour chacun des millésimes 2007, 2012, 2017 et 2024, avec leurs caractéristiques à l'octroi et leurs paiements mensuels jusqu'en juin 2026. Les données ne peuvent pas être redistribuées ; seuls des résultats agrégés sont publiés.
- **Indice des prix immobiliers de la FHFA**, trimestriel, par État (all-transactions, fichier maître de la FHFA).

### 3.2 Définition du défaut

Pour un crédit $i$ de première échéance $f_i$, la cible est

$$
D_i = \mathbf{1}\left\lbrace \exists\, a \le 24 : \text{impayé}_{i,a} \ge 3 \ \lor\ \text{REO}_{i,a} \ \lor\ \text{ZBC}_{i,a} \in \lbrace 02, 03, 09, 15 \rbrace \right\rbrace,
$$

où $a$ est l'âge du crédit en mois et $\text{impayé} \ge 3$ signifie 90 jours de retard ou plus. REO signifie que le prêteur a repris le logement. Les codes de solde nul désignent un crédit terminé par vente à un tiers, vente à perte ou passage en perte, cession du bien repris ou vente de la créance. Un crédit remboursé par anticipation sans incident (code 01) compte comme non défaillant : la cible est le « défaut dans les 24 mois », et le remboursement anticipé met fin au risque.

**Fenêtres complètes uniquement.** Un crédit ne sert à mesurer le défaut que si sa fenêtre de 24 mois est entièrement observée : $f_i + 23 \text{ mois} \le$ juin 2026. Pour 2024, cela garde 20 942 crédits dont la première échéance tombe au plus tard en août 2024. Une première version du code comptait aussi les crédits à fenêtre incomplète. Elle surpondérait ainsi les crédits terminés tôt, un biais de censure qui faussait le taux 2024 (2,7 % alors, contre 1,7 % après correction ; voir le journal de l'IA).

**Exclusions.** En 2012, 35 % des crédits étaient des refinancements HARP pour emprunteurs « sous l'eau », sans taux d'endettement renseigné. Ils sont exclus, comme les crédits sans score, LTV, taux ou donnée de prix.

### 3.3 Statistiques descriptives

| | 2007 | 2012 | 2017 | 2024 |
|---|---|---|---|---|
| Crédits de l'échantillon | 50 000 | 50 000 | 50 000 | 50 000 |
| Avec fenêtre complète de 24 mois | 49 962 | 49 242 | 49 919 | 20 949 |
| Défauts dans les 24 mois | 3 093 | 378 | 518 | 358 |
| Taux de défaut | 6,19 % | 0,77 % | 1,04 % | 1,71 % |
| Remboursés par anticipation dans les 24 mois | 24,0 % | 10,7 % | 13,8 % | 24,4 % |
| Part HARP | 0 % | 34,8 % | 3,6 % | 0 % |
| Score FICO médian | 732 | 773 | 752 | 763 |
| LTV médian | 77 | 76 | 80 | 80 |
| Taux d'endettement médian | 37 | 31 | 36 | 40 |
| Taux d'intérêt médian | 6,38 % | 3,75 % | 4,23 % | 6,63 % |
| Variation moyenne des prix de l'État sur la fenêtre | -12,8 % | +12,5 % | +11,6 % | +5,5 % |

![Part des crédits en défaut dans les 2 ans, par millésime](results/default_rate_by_vintage.png)

---

## 4. Modèles

### 4.1 Variables

| Variable | Définition |
|---|---|
| Score de crédit | FICO en six classes (<620, 620-659, 660-699, 700-739, 740-779, 780+), référence 740-779 |
| LTV | crédit sur valeur à l'octroi en cinq classes (≤60, 60-80, 80-90, 90-95, >95), référence 60-80 |
| Taux d'endettement | en cinq classes (≤30, 30-36, 36-43, 43-50, >50) plus « manquant », référence ≤30 |
| SATO | écart à l'octroi : taux du crédit moins le taux médian des crédits du même millésime et trimestre, en points |
| Occupation, objet, primo-accédant, type de bien | qualitatives |
| Plusieurs emprunteurs, canal agence, durée ≤ 20 ans, 2 à 4 logements | indicatrices |
| Variation des prix $\text{HPA}_i$ | $100\left(\frac{\text{HPI}_{s(i),q_1}}{\text{HPI}_{s(i),q_0}} - 1\right)$, avec $q_0$ le trimestre d'octroi et $q_1$ le trimestre où le crédit atteint 24 mois |
| LTV aux prix actuels | $\text{LTV}_i / (1 + \text{HPA}_i/100)$, en trois classes (≤80, 80-100, >100) |

Le SATO capte un risque que le prêteur a fait payer mais que les autres variables ne voient pas. Les classes rendent l'effet de chaque variable flexible et lisible comme une grille de score ; le taux d'endettement manquant garde son propre groupe.

**Important.** $\text{HPA}_i$ utilise des prix réalisés **après** l'octroi. Le modèle sert donc au suivi de portefeuille, au provisionnement et au stress test, où la trajectoire des prix vient d'un scénario. Il ne sert pas à accorder des crédits.

### 4.2 Régression logistique (modèles A et B)

$$
\Pr(D_i = 1 \mid x_i) = \sigma(x_i'\beta) = \frac{1}{1 + e^{-x_i'\beta}},
$$

estimée par maximum de vraisemblance (statsmodels) sur les millésimes 2007 et 2012 (81 516 crédits, 3 156 défauts). Chaque coefficient se lit comme un rapport de cotes $e^{\beta_k}$. Le modèle A n'utilise que les caractéristiques à l'octroi ; le modèle B ajoute $\text{HPA}_i$ (continu) et les classes de LTV aux prix actuels.

### 4.3 Challengers de gradient boosting

Le challenger est le même modèle additif d'arbres que dans les autres études, $\hat p(x) = \sigma\big(F_0 + \nu \sum_m h_m(x)\big)$, ajusté sur la perte logistique. L'implémentation est `HistGradientBoostingClassifier` de scikit-learn, avec un pas de 0,05, jusqu'à 600 arbres avec arrêt anticipé (20 % de validation, 30 tours sans amélioration), 15 feuilles, au moins 100 crédits par feuille et une pénalité L2 de 1. Il utilise les variables brutes (FICO, LTV, taux d'endettement, SATO, HPA, LTV aux prix actuels) et gère nativement les catégories. Il existe en deux versions :

- **libre** : sans contrainte ;
- **monotone** : risque forcé à baisser avec le FICO et le HPA, et à monter avec le LTV, le taux d'endettement, le SATO et le LTV aux prix actuels, comme l'intuition économique et les superviseurs l'attendent.

### 4.4 Évaluation

- **Classement** : AUC, et Gini $= 2\,\text{AUC} - 1$.
- **Niveau** : taux de défaut prédit divisé par le taux observé.
- **Précision des probabilités** : score de Brier $\frac{1}{n}\sum_i (\hat p_i - D_i)^2$.
- **Calibrage par décile** : taux observé et prédit dans chaque dixième de risque prédit.

### 4.5 Recalage sur le millésime 2024

Le niveau du modèle est aligné sur le taux de défaut observé des crédits 2024 à fenêtre complète. On applique un décalage unique $c$ sur l'échelle du log-odds, qui ne change pas le classement :

$$
\tilde p_i = \sigma\big(\operatorname{logit}(\hat p_i) + c\big), \qquad \frac{1}{n}\sum_i \tilde p_i = \hat\pi_{2024}.
$$

L'incertitude sur $\hat\pi_{2024} = k/n$ est donnée par l'intervalle exact de Clopper-Pearson (Clopper et Pearson 1934) :

$$
\left[\, B\!\left(\tfrac{\alpha}{2};\, k,\, n-k+1\right),\ B\!\left(1-\tfrac{\alpha}{2};\, k+1,\, n-k\right) \right],
$$

où $B(q; a, b)$ est le quantile $q$ d'une loi Bêta$(a,b)$. Le décalage est calculé pour le taux central et pour les deux bornes, ce qui donne une fourchette pour chaque projection.

### 4.6 Scénarios pour le millésime 2024

Les 50 000 crédits de 2024 sont notés avec trois trajectoires de prix sur leurs 24 premiers mois :

- **central** : prix réalisés de l'État jusqu'au dernier trimestre disponible, puis +1,6 % par an (hausse sur un an de la FHFA, janvier 2026) ;
- **-10 %** : une baisse uniforme de 10 % sur la fenêtre ;
- **sévère de la Fed** : une baisse de 30 %, la trajectoire des prix du scénario sévère 2026 de la Réserve fédérale.

Le HPA et le LTV aux prix actuels sont recalculés pour chaque trajectoire.

---

## 5. Résultats

### 5.1 Modèles logistiques : les prix immobiliers corrigent le niveau

| Modèle | Échantillon | Crédits | Défauts | Observé | Prédit / observé | AUC | Brier |
|---|---|---|---|---|---|---|---|
| A (octroi seul) | Apprentissage 2007+2012 | 81 516 | 3 156 | 3,87 % | 1,00 | 0,862 | 0,0335 |
| A | Test 2017 | 48 095 | 482 | 1,00 % | **3,16** | 0,796 | 0,0111 |
| A | 2024 (complet) | 20 942 | 358 | 1,71 % | 1,94 | 0,815 | 0,0171 |
| B (+ prix immobiliers) | Apprentissage 2007+2012 | 81 516 | 3 156 | 3,87 % | 1,00 | 0,888 | 0,0323 |
| B | Test 2017 | 48 095 | 482 | 1,00 % | **1,13** | 0,800 | 0,0098 |
| B | 2024 (complet) | 20 942 | 358 | 1,71 % | 0,92 | 0,809 | 0,0163 |

Les deux modèles classent aussi bien les crédits 2017. Le modèle A a appris son niveau surtout en 2007, quand les prix ont baissé de 13 % en moyenne, et attend donc des défauts de crise partout. Le modèle B attribue ce niveau aux prix et s'ajuste quand les prix montent.

![Taux de défaut prédit et réel par groupe de risque, crédits 2017](results/calibration_oot_2017.png)

**Rapports de cotes choisis, modèle B** (intervalles à 95 % dans `results/logit_odds_ratios.csv`) :

| Variable | Rapport de cotes |
|---|---|
| FICO < 620 (vs 740-779) | 9,77 |
| FICO 620-659 | 5,72 |
| FICO 660-699 | 3,62 |
| FICO 780+ | 0,46 |
| LTV > 95 (vs 60-80) | 2,52 |
| LTV ≤ 60 | 0,43 |
| Taux d'endettement > 50 (vs ≤ 30) | 2,07 |
| Taux d'endettement manquant | 1,87 |
| SATO, par point | 1,89 |
| Refinancement avec sortie de cash (vs achat) | 1,50 |
| Plusieurs emprunteurs | 0,49 |
| LTV aux prix actuels > 100 (vs ≤ 80) | 1,56 |
| Variation des prix, par point | 0,957 |

Chaque point de hausse des prix sur deux ans réduit la cote de défaut d'environ 4 %. Être « sous l'eau » l'augmente encore de 56 %, en plus de l'effet des prix eux-mêmes. Un second emprunteur divise la cote par deux, ce qui est cohérent avec le double déclencheur : avec deux revenus, un choc de liquidité est moins souvent fatal.

### 5.2 Challengers de gradient boosting

| Modèle | AUC apprentissage | AUC 2017 | Prédit / observé 2017 | AUC 2024 | Prédit / observé 2024 |
|---|---|---|---|---|---|
| Logistique B (retenu) | 0,888 | 0,800 | 1,13 | 0,809 | 0,92 |
| Gradient boosting libre | 0,914 | 0,791 | 0,46 | 0,801 | 0,54 |
| Gradient boosting monotone | 0,901 | 0,797 | 0,39 | 0,797 | 0,47 |

Le boosting s'ajuste mieux aux millésimes d'apprentissage, ne classe pas mieux les nouveaux et prédit environ la moitié des défauts observés. L'importance par permutation montre qu'il s'appuie sur le FICO (perte d'AUC de 0,155) et le nombre d'emprunteurs (0,069), et à peine sur les prix (0,013). Le HPA prend peu de valeurs distinctes (une par État et trimestre). Les arbres le découpent presque comme une variable qualitative et n'extrapolent pas le changement agrégé entre 2007 et les années calmes.

Par rapport à la logistique B, le modèle monotone donne un risque relativement plus faible aux emprunteurs FICO 660-739 avec petit apport, et relativement plus élevé aux emprunteurs les plus sûrs (FICO 780+, LTV ≤ 60). En changer reviendrait à sous-tarifer les crédits les plus risqués, un effet de répartition du type décrit par Fuster et al. (2022).

### 5.3 Le millésime 2024

**Recalage.** 358 défauts sur 20 942 crédits complets, soit $\hat\pi_{2024} = 1{,}71\,\%$ (intervalle à 95 % : 1,54 % à 1,89 %). Le modèle brut donne 1,57 %, d'où $c = +0{,}088$.

**Scénarios** (les 50 000 crédits de 2024) :

| Scénario | HPA moyen sur 24 mois | Part « sous l'eau » | Taux de défaut | Fourchette | Multiple du central |
|---|---|---|---|---|---|
| Central | +5,4 % | 0,0 % | 1,66 % | 1,49 % à 1,84 % | 1,0 |
| Prix -10 % | -10 % | 23,5 % | 3,56 % | 3,22 % à 3,93 % | 2,1 |
| Sévère de la Fed : prix -30 % | -30 % | 67,2 % | 8,28 % | 7,57 % à 9,04 % | 5,0 |

![Taux de défaut projeté des crédits 2024 selon le scénario](results/proj_scenarios.png)

Le scénario de la Fed pousse aussi le chômage à 10 %, ce que le modèle ne peut pas représenter : 8,3 % est un plancher.

**Pourquoi 2024 est plus risqué que 2017.**

| Étape | Taux de défaut |
|---|---|
| Crédits 2017, observé | 1,00 % |
| Emprunteurs 2024 avec la hausse des prix de 2017 (+11,6 %) | 1,26 % |
| Emprunteurs 2024 avec les prix du scénario central (+5,4 %) | 1,66 % |

Environ 0,3 point vient des emprunteurs eux-mêmes (plus de dette, apports plus faibles, plus le recalage) et 0,4 point d'une hausse des prix plus lente.

**Où se concentre le risque.** Les 10 % de crédits les plus risqués portent 45 % des défauts attendus, les 20 % les plus risqués 64 %. Les emprunteurs FICO 620-699 sont à 4 % à 5 % dans le scénario central et à 20 % à 23 % dans le scénario sévère ; avec un apport de moins de 10 %, ils atteignent 7 % à 11 % dans le scénario central. Les primo-accédants (38 % du portefeuille) sont à 2,1 %, contre 1,4 % pour les autres.

![Probabilité de défaut projetée des crédits 2024, par score et apport](results/pd_heatmap_2024.png)

**Signal d'alerte précoce.** Parmi les 29 038 crédits 2024 pas encore observés sur deux ans, 360 sont déjà en défaut. Le modèle, qui n'a jamais vu ces résultats, les avait classés risqués (AUC 0,81).

---

## 6. Discussion et limites

**Classement contre niveau.** Comme dans l'étude sur les entreprises françaises de ce dépôt (étude 03), les caractéristiques des emprunteurs classent bien le risque d'une période à l'autre, tandis que le niveau dépend des conditions agrégées. Ici, la variable agrégée est le prix de l'immobilier ; dans l'étude 03, ce sont le climat des affaires, les taux et l'énergie. Un modèle qui oublie le facteur agrégé transporte dans le futur le niveau de sa période d'apprentissage : c'est l'échec décrit par Rajan, Seru et Vig (2015).

**Pourquoi la régression bat le boosting ici, contrairement à l'étude 03.** Le niveau doit être extrapolé d'un millésime de crise à des millésimes calmes à travers une seule variable agrégée continue. Une régression logistique extrapole linéairement sur l'échelle du log-odds ; les arbres ne peuvent pas extrapoler au-delà des valeurs sur lesquelles ils coupent. Dans l'étude 03, le plan d'apprentissage n'exige pas une telle extrapolation et les interactions entre ratios comptent davantage : le boosting y gagne.

**Limites.**

1. Seuls les crédits standards à taux fixe achetés par Freddie Mac : pas représentatif des crédits américains plus risqués ni des crédits européens.
2. Horizon de deux ans, pas la vie entière du crédit ; pas de perte en cas de défaut, donc pas de montant de pertes.
3. Les scénarios appliquent la même variation de prix à tous les États.
4. Pas de variable de chômage ou de revenu : les chiffres sous stress sont des planchers.
5. Le remboursement anticipé est traité comme un non-défaut, pas modélisé comme un risque concurrent.

**Prolongements.** Ajouter le chômage par État, déclencheur clé du défaut ; modéliser ensemble remboursement anticipé et défaut comme risques concurrents ; passer à la PD sur la durée de vie et à la LGD pour le provisionnement IFRS 9 ou CECL.

---

## 7. Conclusion

Un modèle logistique transparent, avec les prix immobiliers, classe bien le risque des crédits sur des millésimes jamais vus et trouve le bon niveau dès que les prix sont inclus. Le machine learning n'améliore pas le classement hors période et divise par deux le niveau prédit. Pour le millésime 2024, le modèle projette 1,7 % de défauts à deux ans dans le scénario central, environ 70 % de plus que pour 2017, et au moins 8,3 % avec une baisse des prix de 30 %. Le cinquième le plus risqué des crédits porte près des deux tiers des défauts attendus : c'est là que la surveillance et la tarification doivent se concentrer.

---

## Références

Les références complètes sont dans la [version anglaise](paper.md#references).

## Annexe A. Reproduction

Les commandes sont dans la [version anglaise](paper.md#appendix-a-reproduction). Les données Freddie Mac demandent une inscription gratuite sur Freddie Mac Clarity et ne peuvent pas être redistribuées.

## Annexe B. Usage de l'IA

Le code et le texte ont été rédigés avec un assistant IA (Claude), puis vérifiés en faisant tourner chaque étape sur les données réelles et par des tests hors période. Les problèmes rencontrés, dont le biais de censure de la section 3.2, sont listés dans [ai_log.md](ai_log.md).
