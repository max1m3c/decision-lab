# Note de décision — Crédits immobiliers octroyés en 2024 : quel risque, où, et en cas de crise ?

**À :** Comité des risques de crédit · **De :** Maxime Cambione · **Date :** novembre 2026
**Étude :** [02_credit_risk](README.md) · **Données :** Freddie Mac Single-Family Loan-Level Dataset (échantillons 2007, 2012, 2017, 2024 ; suivi jusqu'en juin 2026), indice FHFA des prix immobiliers par État · 🇬🇧 [English version](memo.md)

## Recommandation
**Renforcer le suivi et revoir la tarification du cinquième le plus risqué des crédits 2024, et prévoir des fonds propres pour un taux de défaut d'au moins 8 % en cas de crise sévère.** Dans le scénario central, les crédits 2024 font défaut environ 70 % plus souvent que ceux de 2017 (1,7 % contre 1,0 % à 24 mois). Le risque est concentré : les 20 % de prêts les plus risqués portent 64 % des défauts attendus. Il s'agit surtout d'emprunteurs avec un score FICO entre 620 et 699 et un apport inférieur à 10 %, et de primo-accédants.

## Niveau de confiance : moyen-élevé sur le classement, moyen sur les niveaux
Le modèle retenu classe bien les emprunteurs sur des années qu'il n'a jamais vues (AUC de 0,80 sur 2017 et de 0,81 sur les défauts 2024 déjà observés). Les niveaux dépendent des prix immobiliers et d'un recalage sur les données 2024. Les chiffres de crise n'intègrent pas le chômage : ce sont des planchers.

## Principaux résultats
| Scénario pour les crédits 2024 | Taux de défaut à 24 mois | Fourchette à 95 % | Prêts dont le crédit dépasse la valeur du bien |
|---|---|---|---|
| Central (prix observés, puis +1,6 %/an) | 1,7 % | 1,5-1,8 % | 0 % |
| Prix immobiliers −10 % | 3,6 % | 3,2-3,9 % | 24 % |
| Scénario sévère 2026 de la Réserve fédérale (−30 %) | **8,3 %** | 7,6-9,0 % | 67 % |

- **Pourquoi 2024 est plus risqué que 2017 :** environ 0,3 point vient du profil des emprunteurs (plus endettés, plus de crédits avec un faible apport) et 0,4 point d'une hausse plus lente des prix (+5 % sur 24 mois au lieu de +12 %).
- **Choix du modèle :** un logit intégrant les prix immobiliers fait mieux que le gradient boosting hors période. Les deux classent aussi bien (AUC ≈ 0,80), mais le gradient boosting sous-estime de moitié les taux de défaut 2017 et 2024 et attribue des risques relativement *plus faibles* aux segments les plus risqués.
- **Sans les prix immobiliers, le modèle se trompe d'un facteur 3 :** entraîné sur la crise de 2007, il prédit 3,2 % pour 2017 contre 1,0 % observé. Avec l'évolution réelle des prix, il prédit 1,1 %.

## Ce que dit la littérature
- Rajan, Seru et Vig (2015, *Journal of Financial Economics*) ; Kiefer et Mayock (2020, FDIC) : les modèles de défaut se dégradent quand l'environnement de crédit change → validation hors période et recalage.
- Elul et al. (2010, *AER P&P*) ; Ganong et Noel (2023, *QJE*) : la valeur négative du bien et les chocs de revenus déclenchent le défaut → prix immobiliers dans le modèle, chômage comme principal canal manquant.
- Fuster et al. (2022, *Journal of Finance*) : les gains du machine learning sont inégalement répartis entre emprunteurs → analyse gagnants/perdants avant tout changement de modèle.
- Règlement CRR art. 178 et lignes directrices EBA/GL/2017/16 : défaut à 90 jours de retard, calibrage sur des données récentes avec une marge de prudence.

## Ce qui me ferait changer d'avis
- Des retards de paiement 2024 nettement au-dessus ou en dessous du classement du modèle dans les prochains trimestres (suivi trimestriel : taux observé contre taux prédit par décile).
- Une hausse du chômage : le modèle sous-estimerait alors les défauts. Ajouter le chômage par État est la première amélioration.

## Limites
- Uniquement des prêts conformes Freddie Mac (dossiers complets, taux fixe) : non représentatif des crédits jumbo, subprime ou européens.
- Horizon de 24 mois, pas toute la durée du prêt ; pas de taux de perte en cas de défaut, donc pas de montant de perte attendue.
- Les scénarios de prix sont appliqués uniformément à tous les États.

## Prochaine étape
Ajouter le chômage par État au modèle et relancer le scénario de la Fed avec les deux canaux, puis mettre en place le suivi trimestriel décrit dans la [fiche du modèle](model_card.md) (en anglais).
