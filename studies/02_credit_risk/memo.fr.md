# Note de décision : crédits immobiliers américains accordés en 2024, quel risque et où ?

À : comité des risques de crédit · De : Maxime Cambione · Novembre 2026
[English](memo.md) | Français · [Étude complète](README.fr.md) · [Fiche du modèle (EN)](model_card.md) · [Glossaire](../../GLOSSAIRE.md)

## Recommandation

Surveiller de plus près, et revoir la tarification, du cinquième le plus risqué des crédits 2024, et prévoir des fonds propres pour un taux de défaut d'au moins 8 % en cas de crise sévère. Ces prêts devraient faire défaut environ 70 % plus souvent que ceux de 2017 (1,7 % contre 1,0 % en deux ans), et le risque est concentré : les 20 % de prêts les plus risqués portent 64 % des défauts attendus.

## Contexte

Les crédits de 2024 ont été souscrits à des taux élevés (6,6 % en médiane dans les données) par des emprunteurs qui consacrent déjà une grande part de leur revenu aux dettes (40 % en médiane). J'ai utilisé 200 000 vrais crédits immobiliers américains publiés par Freddie Mac, accordés en 2007, 2012, 2017 et 2024, suivis mois par mois jusqu'en juin 2026. Un prêt est en défaut si, dans les deux ans, l'emprunteur a au moins 90 jours de retard, le logement est saisi, ou le prêt se termine avec une perte. Le modèle a appris sur les prêts de 2007 et 2012, a été testé sur ceux de 2017 qu'il n'avait jamais vus, puis appliqué à ceux de 2024.

## Ce que disent les chiffres

| Scénario pour les prêts 2024 | Taux de défaut attendu à 2 ans | Fourchette | Emprunteurs qui doivent plus que la valeur de leur logement |
|---|---|---|---|
| Central : prix réels, puis +1,6 % par an | 1,7 % | 1,5 % à 1,8 % | 0 % |
| Baisse des prix de 10 % | 3,6 % | 3,2 % à 3,9 % | 24 % |
| Scénario sévère 2026 de la Réserve fédérale : baisse des prix de 30 % | 8,3 % | 7,6 % à 9,0 % | 67 % |

Les plus exposés : les emprunteurs au score de crédit entre 620 et 699 qui ont apporté moins de 10 % (7 % à 11 % dans le scénario central, plus de 20 % dans le scénario sévère) et les primo-accédants (2,2 % contre 1,4 % pour les autres). La Floride, la Louisiane et le Texas ont les taux les plus élevés.

Pourquoi 2024 est plus risqué que 2017 : environ 0,3 point vient des emprunteurs (plus endettés, apports plus faibles) et 0,4 point d'une hausse des prix plus lente (+5 % sur deux ans au lieu de +12 %).

## Niveau de confiance

Assez sûr sur qui est risqué : sur les prêts de 2017, le modèle place les emprunteurs qui ont fait défaut au-dessus des autres dans 80 % des cas (AUC de 0,80), et dans 81 % des cas pour les défauts 2024 déjà observés. Moins sûr sur les niveaux exacts, qui dépendent des prix immobiliers et d'un ajustement sur les données récentes. Le chiffre du scénario sévère laisse de côté les pertes d'emploi : c'est un plancher.

## Ce que j'ai vérifié en chemin

- Sans les prix immobiliers, le modèle est trois fois trop pessimiste : il prédit 3,2 % pour 2017 contre 1,0 % observé, parce qu'il a surtout appris sur la crise de 2008. Avec les prix, il prédit 1,1 %.
- Un challenger de machine learning (gradient boosting) ne classe pas mieux les emprunteurs sur les nouvelles années, prédit moitié moins de défauts qu'il n'y en a eu, et donne aux emprunteurs les plus risqués des notes relativement plus basses. J'ai gardé la régression, plus simple.

## La recherche et les règles derrière les choix

Rajan, Seru et Vig (2015) et Kiefer et Mayock (2020) montrent que les modèles de défaut se dégradent quand les conditions de crédit changent : d'où le test sur des années ultérieures et l'ajustement sur les données récentes. Elul et al. (2010) et Ganong et Noel (2023) montrent que la baisse de la valeur nette du logement et les chocs de revenus déclenchent les défauts : d'où les prix immobiliers dans le modèle, et le chômage comme principale pièce manquante. Fuster et al. (2022) montrent que les gains du machine learning sont inégalement répartis entre emprunteurs : d'où la vérification de qui gagne et qui perd. La définition à 90 jours et le calibrage sur des données récentes suivent les règles bancaires européennes (règlement CRR article 178, lignes directrices de l'EBA).

## Ce qui me ferait changer d'avis

- Des défauts 2024, dans les prochains trimestres, nettement au-dessus ou en dessous de ce que le modèle prévoit pour chaque groupe de risque.
- Une hausse du chômage, que le modèle ne capte pas.

## Limites

Uniquement des prêts standard à taux fixe rachetés par Freddie Mac : non représentatif des prêts américains plus risqués ni des crédits immobiliers européens. Un horizon de deux ans, et pas d'estimation de la perte par défaut, donc pas de montant en dollars. Les scénarios de prix appliquent la même variation à tous les États.

## Prochaine étape

Ajouter le chômage par État au modèle et relancer le scénario de la Fed avec les prix et l'emploi, puis mettre en place le contrôle trimestriel décrit dans la [fiche du modèle](model_card.md).
