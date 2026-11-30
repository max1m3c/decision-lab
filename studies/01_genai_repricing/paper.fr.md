# Les marchés ont-ils réévalué les secteurs à l'arrivée de l'IA générative ? Étude d'événement sur 49 secteurs américains autour de ChatGPT, GPT-4 et des résultats 2023 de Nvidia

**Maxime Cambione**, Université Grenoble Alpes (MIASHS, Business & Data Analytics) · Document de travail, novembre 2026

[English](paper.md) | Français · [README de l'étude](README.fr.md) · [Note de décision](memo.fr.md) · [Code](src/)

---

## Résumé

Cet article cherche à savoir si la Bourse américaine a réévalué des secteurs entiers quand l'IA générative est devenue publique. J'applique une étude d'événement classique aux 49 portefeuilles sectoriels de Fama et French autour de trois dates :

- la sortie de ChatGPT (30 novembre 2022) ;
- la sortie de GPT-4 (14 mars 2023) ;
- les premiers résultats trimestriels de Nvidia portés par une forte prévision liée à l'IA (24 mai 2023, après la clôture).

Les rendements normaux viennent du modèle à cinq facteurs de Fama et French, estimé sur une fenêtre commune avant les événements. L'inférence repose sur trois outils : les statistiques t paramétriques, une distribution empirique construite sur 200 dates placebo, et un comptage binomial des secteurs significatifs.

Aucun groupe de secteurs n'a bougé plus que le hasard ne le produirait. Un panier équipondéré de quatre secteurs technologiques, fixé à l'avance, affiche des rendements anormaux cumulés sur 20 jours de -0,6 %, -0,4 % et +0,7 % (p-values placebo de 0,64, 0,73 et 0,61). Le nombre de secteurs significatifs à 5 % (1, 0 et 2) est inférieur ou égal aux 2,5 attendus par hasard. Le test peut détecter des mouvements d'environ 4 % sur 20 jours. La recherche menée entreprise par entreprise trouve, elle, une réaction significative à ChatGPT (Eisfeldt, Schubert et Zhang 2023). Lus ensemble, ces résultats suggèrent que le marché a valorisé l'IA générative à l'intérieur des secteurs plutôt qu'entre eux.

**Mots-clés :** étude d'événement, rendements anormaux, modèle à cinq facteurs de Fama-French, test placebo, tests multiples, IA générative, portefeuilles sectoriels.
**Codes JEL :** G12, G14, O33.

---

## 1. Introduction

Les gérants d'actifs, les équipes de couverture des banques et les consultants en stratégie doivent souvent dire si l'IA générative est une menace ou une opportunité pour les secteurs qu'ils suivent. Une question préalable est de savoir ce que le marché a déjà intégré. Si des secteurs entiers ont été réévalués au moment où la technologie est devenue publique, parier sur l'IA par l'allocation sectorielle arrive trop tard. Sinon, de deux choses l'une : soit le marché voit l'IA comme une affaire propre à chaque entreprise, soit il ne s'est pas encore fait d'avis.

Les études d'événement répondent à ce type de question. Elles comparent les rendements autour d'une nouvelle datée avec ce que prévoit un modèle de rendements normaux (MacKinlay 1997). L'IA générative offre trois dates nettes : la sortie publique de ChatGPT, une surprise sans chiffre d'affaires associé ; GPT-4, qui a rendu les capacités concrètes ; et les résultats de Nvidia en mai 2023, première grande prévision de chiffre d'affaires datée liée à l'IA.

L'article fait trois choix pour éviter les fausses découvertes, un problème connu quand on teste de nombreux portefeuilles et fenêtres (Harvey, Liu et Zhu 2016). D'abord, un seul panier technologique est défini avant de regarder les résultats et testé comme une seule hypothèse. Ensuite, la significativité est jugée par rapport à une distribution empirique d'événements placebo, pas seulement par rapport aux statistiques t. Enfin, le nombre de secteurs significatifs est comparé à ce que produirait le hasard.

La section 2 présente la littérature, la section 3 les données, la section 4 la méthode et la section 5 les résultats. La section 6 les discute et la section 7 conclut.

---

## 2. Littérature

**Méthode des études d'événement.** MacKinlay (1997) et Campbell, Lo et MacKinlay (1997) décrivent le plan standard : estimer un modèle de rendements normaux sur une fenêtre avant l'événement, calculer les rendements anormaux sur une fenêtre d'événement, puis les cumuler. Brown et Warner (1985) montrent que les études d'événement sur rendements quotidiens sont bien spécifiées avec des modèles de marché simples, mais que leur puissance baisse vite quand la fenêtre s'allonge. Quand toutes les unités partagent la même date d'événement, leurs rendements anormaux sont corrélés et les tests standards rejettent trop souvent (Kolari et Pynnönen 2010). C'est le cas ici : les 49 secteurs partagent chaque date d'événement.

**Modèles à facteurs.** Fama et French (1993) ajoutent au marché des facteurs taille et valeur ; Fama et French (2015) y ajoutent la rentabilité (RMW) et l'investissement (CMA). Le modèle à cinq facteurs est une référence courante pour les rendements de secteurs et de portefeuilles.

**Tests multiples.** Harvey, Liu et Zhu (2016) montrent qu'avec des centaines de facteurs testés, le seuil habituel de 5 % produit de nombreuses fausses découvertes. La même logique s'applique à 49 secteurs × 3 événements × 3 fenêtres.

**IA générative et prix des actifs.** Eisfeldt, Schubert et Zhang (2023) construisent une exposition de chaque entreprise à l'IA générative à partir des tâches de ses salariés. Un portefeuille acheteur des entreprises les plus exposées et vendeur des moins exposées a gagné environ 5 % dans les deux semaines suivant la sortie de ChatGPT. Felten, Raj et Seamans (2021) et Eloundou, Manning, Mishkin et Rock (2024) proposent d'autres mesures d'exposition par métier. Ces mesures varient fortement à l'intérieur des secteurs.

---

## 3. Données

La Kenneth French Data Library publie les rendements quotidiens de 49 portefeuilles sectoriels américains pondérés par la capitalisation, construits à partir de toutes les actions ordinaires cotées au NYSE, à l'AMEX et au NASDAQ. Elle publie aussi les cinq facteurs quotidiens : rendement excédentaire du marché (Mkt-RF), taille (SMB), valeur (HML), rentabilité (RMW), investissement (CMA), ainsi que le taux sans risque (RF). L'échantillon couvre janvier 2019 à fin 2023.

**Événements.** Le jour 0 est le premier jour de Bourse à la date de l'événement ou après.

| Événement | Jour 0 | Nature de la nouvelle |
|---|---|---|
| Sortie de ChatGPT | 30 nov. 2022 | surprise ; capacités montrées, pas de chiffre d'affaires |
| Sortie de GPT-4 | 14 mars 2023 | capacités concrètes, API et usage en entreprise |
| Résultats de Nvidia, T1 de l'exercice 2024 | 25 mai 2023 | première grande prévision de chiffre d'affaires liée à l'IA (publiée le 24 mai après la clôture) |

**Panier technologique (fixé à l'avance).** Un portefeuille équipondéré de quatre secteurs : semi-conducteurs et équipements électroniques (Chips), logiciels (Softw), matériel informatique (Hardw) et services aux entreprises (BusSv, qui comprend les services informatiques et internet).

---

## 4. Méthode

### 4.1 Rendements normaux

Pour chaque secteur $i$, le rendement excédentaire normal suit le modèle à cinq facteurs

$$
R_{it} - R_{ft} = \alpha_i + \beta_i^{M}(R_{Mt}-R_{ft}) + \beta_i^{S}\,SMB_t + \beta_i^{H}\,HML_t + \beta_i^{R}\,RMW_t + \beta_i^{C}\,CMA_t + \varepsilon_{it},
$$

estimé par MCO sur les jours de Bourse $[-250, -30]$ avant la sortie de ChatGPT. La même fenêtre d'estimation sert pour les trois événements. Ainsi, la réaction à un événement ne pollue pas le modèle de rendements normaux du suivant, puisque GPT-4 arrive seulement 70 jours de Bourse après ChatGPT.

### 4.2 Rendements anormaux et cumulés

Le rendement anormal du jour $\tau$ est le rendement excédentaire réalisé moins celui prévu par les facteurs. La constante $\hat\alpha_i$ est exclue, pour ne pas prolonger une tendance d'avant l'événement :

$$
AR_{i\tau} = (R_{i\tau} - R_{f\tau}) - \hat\beta_i' F_\tau, \qquad CAR_i(\tau_1, \tau_2) = \sum_{\tau=\tau_1}^{\tau_2} AR_{i\tau}.
$$

Trois fenêtres sont présentées : $[0, 5]$, $[0, 20]$ et $[0, 60]$ jours de Bourse. La fenêtre principale est $[0, 20]$, environ un mois.

### 4.3 Test paramétrique

Sous l'hypothèse d'absence de rendement anormal, avec $\hat\sigma_i$ l'écart-type résiduel de la fenêtre d'estimation et $L = \tau_2 - \tau_1 + 1$ jours :

$$
t_i = \frac{CAR_i(\tau_1,\tau_2)}{\hat\sigma_i \sqrt{L}} .
$$

Cette statistique néglige l'erreur d'estimation de $\hat\beta_i$, faible avec 220 jours d'estimation. Elle suppose aussi des rendements anormaux indépendants dans le temps et de variance constante autour de l'événement. Le test placebo ci-dessous ne repose pas sur ces hypothèses.

### 4.4 Test placebo

Pour mesurer la taille d'un CAR un jour ordinaire, toute la procédure est répétée sur $B = 200$ fausses dates d'événement $d_b$, tirées au hasard parmi les jours de Bourse de juin 2020 à juin 2022, chacune avec sa propre fenêtre d'estimation $[-250, -30]$. Pour le secteur $i$, la p-value empirique bilatérale vaut

$$
p_i = \frac{1 + \sum_{b=1}^{B} \mathbf{1}\left\lbrace |CAR_i^{(b)}| \ge |CAR_i| \right\rbrace}{1 + B}.
$$

Ce test intègre automatiquement les queues épaisses, le regroupement de la volatilité et la taille habituelle des mouvements sur 20 jours de chaque secteur.

### 4.5 Comptage des secteurs significatifs

Si aucun secteur n'avait réagi, le nombre $K$ de secteurs avec $p_i < \alpha$ parmi $n = 49$ suivrait à peu près une loi binomiale :

$$
K \sim \mathrm{Binomiale}(n, \alpha), \qquad \mathbb{E}[K] = n\alpha = 2{,}45 \text{ pour } \alpha = 5\,\%.
$$

La p-value unilatérale $\Pr(K \ge k_{\text{obs}})$ teste s'il y a plus de secteurs significatifs que le hasard n'en produirait. Les secteurs étant corrélés, la vraie distribution de $K$ est plus large que la binomiale. Le test a donc plutôt tendance à trouver un effet trop vite, ce qui renforce un résultat nul.

### 4.6 Puissance

Avec l'écart-type résiduel du panier technologique, l'erreur-type d'un CAR sur 21 jours vaut $\hat\sigma\sqrt{21} \approx 1{,}43\,\%$. À un seuil bilatéral de 5 % et une puissance de 80 %, l'effet minimal détectable est

$$
\text{EMD} \approx (z_{0,975} + z_{0,80})\,\hat\sigma\sqrt{L} = (1{,}96 + 0{,}84) \times 1{,}43\,\% \approx 4{,}0\,\% .
$$

### 4.7 Validation du code

La chaîne a tourné sur 300 jeux de données simulés avec un rendement anormal connu de +8 % réparti sur 21 jours pour un portefeuille. Le CAR estimé moyen était de 8,0 %.

---

## 5. Résultats

### 5.1 Panier technologique

| Événement | CAR [0,5] | t | CAR [0,20] | t | p placebo [0,20] | CAR [0,60] | t |
|---|---|---|---|---|---|---|---|
| ChatGPT | -0,45 % | -0,59 | -0,57 % | -0,40 | 0,64 | +1,95 % | 0,80 |
| GPT-4 | +1,21 % | 1,59 | -0,40 % | -0,28 | 0,73 | +0,82 % | 0,34 |
| Résultats de Nvidia | +1,40 % | 1,83 | +0,65 % | 0,45 | 0,61 | +2,43 % | 1,00 |

Le bêta de marché du panier vaut 1,13. Tous les intervalles de confiance à 95 % contiennent zéro.

![Rendements anormaux du panier tech avec intervalles de confiance à 95 %](results/tech_basket_ci.png)

### 5.2 Les 49 secteurs

| Événement | Significatifs à 5 % | Attendus | p binomiale | Significatifs à 10 % | Attendus | p binomiale |
|---|---|---|---|---|---|---|
| ChatGPT | 1 | 2,5 | 0,92 | 2 | 4,9 | 0,96 |
| GPT-4 | 0 | 2,5 | 1,00 | 1 | 4,9 | 0,99 |
| Résultats de Nvidia | 2 | 2,5 | 0,71 | 6 | 4,9 | 0,37 |

Pour chaque événement et chaque seuil, le nombre de secteurs significatifs est proche ou en dessous de ce que le hasard seul produirait.

### 5.3 Les seuls signaux de court terme

- **Résultats de Nvidia, semi-conducteurs.** Le portefeuille Chips affiche un CAR sur 5 jours de +4,6 % ($t = 2{,}63$). Sur 20 jours, il reste à +4,7 % mais avec $t = 1{,}45$ et une p-value placebo de 0,09. Nvidia pèse lourd dans ce portefeuille pondéré par la capitalisation : une partie du mouvement est la réaction propre de l'entreprise, pas une réévaluation du secteur.
- **Résultats de Nvidia, secteurs cycliques.** Les produits métalliques (+23 % sur 20 jours, $p$ placebo de 0,03), l'automobile, les mines et les matériaux de construction ont aussi monté. Deux lectures sont possibles : des investisseurs achetant les « pelles et pioches » de l'IA (centres de données, énergie, équipements), ou l'accord sur le plafond de la dette américaine conclu les mêmes jours. Avec une seule date, on ne peut pas les séparer. Les produits métalliques forment un petit portefeuille : un gros mouvement isolé n'a rien d'étonnant parmi 49 tests.

---

## 6. Discussion

**Pourquoi un résultat nul au niveau des secteurs est informatif.** Le test a la puissance de détecter une réévaluation d'environ 4 % en un mois pour le panier technologique, une taille économiquement importante. Son absence, sur trois événements et trois fenêtres, signifie que le marché n'a pas traité l'IA générative comme un choc pour des secteurs entiers.

**Concilier avec les résultats par entreprise.** Eisfeldt, Schubert et Zhang (2023) trouvent environ 5 % en deux semaines pour un portefeuille long-court trié sur l'exposition des entreprises. Cette exposition varie à l'intérieur des secteurs : dans les logiciels ou les services aux entreprises, certaines entreprises gagnent et d'autres perdent. Les portefeuilles sectoriels pondérés par la capitalisation font la moyenne de ces mouvements opposés. Les deux résultats sont cohérents avec un marché qui a valorisé l'IA entreprise par entreprise.

**Limites.**

1. Actions américaines uniquement.
2. La pondération par la capitalisation laisse quelques géants dominer certains portefeuilles : un constructeur pèse sur l'automobile, Nvidia pèse sur les semi-conducteurs.
3. D'autres nouvelles sont tombées dans les fenêtres : chiffres d'inflation et réunion de la Fed les 13 et 14 décembre 2022, accord sur le plafond de la dette fin mai et début juin 2023.
4. Les sensibilités aux facteurs, estimées en 2022, ont pu changer à la mi-2023.
5. La corrélation entre secteurs due à la date commune rend les tests paramétriques et le comptage binomial trop permissifs. Ce biais pousse à trouver des effets, pas l'inverse.

**Prolongement.** Régresser les CAR sectoriels sur un score publié d'exposition à l'IA, rattaché aux 49 secteurs,

$$
CAR_i = a + b\,\text{Exposition}_i + u_i,
$$

avec des écarts-types robustes à l'hétéroscédasticité (HC3). Le code exécute ce test si un fichier d'exposition documenté est fourni. Les scores doivent venir d'une source publiée, pas être attribués à la main.

---

## 7. Conclusion

Autour des trois grands événements publics de l'IA générative en 2022-2023, aucun groupe de secteurs américains, y compris un panier technologique fixé à l'avance, n'a bougé plus que le bruit ordinaire du marché. Avec les résultats par entreprise, cela suggère que les investisseurs ont départagé gagnants et perdants de l'IA à l'intérieur des secteurs. Pour un gérant, l'allocation sectorielle seule aurait manqué l'histoire de l'IA : c'est dans la sélection de titres fondée sur l'exposition de chaque entreprise que la réaction du marché s'est jouée.

---

## Références

Les références complètes sont dans la [version anglaise](paper.md#references).

## Annexe A. Reproduction

Les commandes sont dans la [version anglaise](paper.md#appendix-a-reproduction) et dans le [README](README.fr.md).

## Annexe B. Usage de l'IA

Le code et le texte ont été rédigés avec un assistant IA (Claude), puis vérifiés sur données simulées à effet connu et sur les données publiées. Les vérifications et corrections sont listées dans [ai_log.md](ai_log.md).
