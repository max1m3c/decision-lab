# Note de décision : quelles entreprises françaises risquent le plus la défaillance ?

À : comité de crédit PME · De : Maxime Cambione · Novembre 2026
[English](memo.md) | Français · [Étude complète](README.fr.md) · [Glossaire](../../GLOSSAIRE.md)

## Recommandation

Placer sous surveillance le dixième des entreprises clientes le plus risqué selon le modèle : il concentre plus de la moitié des défaillances à venir. Porter une attention particulière à l'hôtellerie-restauration, à la construction, à l'industrie et au transport, ainsi qu'aux entreprises de 2 à 10 ans. Prévoir un taux de défaillance encore en hausse : il était de 0,82 % parmi les entreprises ayant publié leurs comptes 2024, au-dessus de son niveau d'avant le Covid (0,68 %).

## Contexte

Les procédures collectives sont publiées au BODACC, et les comptes des entreprises sont en partie disponibles en open data. J'ai relié 6,6 millions de comptes (2016-2025) à 410 000 jugements d'ouverture (2018-2026). Une entreprise est en défaut si une procédure est ouverte entre 6 et 18 mois après la clôture de ses comptes, le délai pendant lequel un prêteur les aurait en main. Le modèle a appris sur les comptes 2017 et 2022, en évitant les années Covid où les aides ont contenu les défaillances, et a été testé sur les comptes 2023 et 2024.

## Ce que disent les chiffres

| | Comptes 2024 (observé) | Comptes 2025 (projection) |
|---|---|---|
| Entreprises | 659 542 | 401 783 à ce jour |
| Taux de défaillance entre 6 et 18 mois | 0,82 % | 0,72 % |
| Part des défaillances dans les 10 % les plus risqués | 54 % | 55 % (attendu) |

Secteurs au risque projeté le plus élevé pour les comptes 2025 : hôtellerie-restauration 1,2 %, enseignement 1,2 %, construction 1,1 %, industrie 1,1 %, transport 1,1 %. Les plus faibles : énergie 0,1 %, immobilier 0,3 %, finance 0,4 %.

Les signaux d'alerte qui comptent le plus : une liquidité faible, une perte nette, des fonds propres minces (1,4 % des entreprises du cinquième le plus faible en fonds propres sur total du bilan sont entrées en procédure, contre 0,3 % dans le cinquième le plus élevé) et un endettement élevé par rapport aux fonds propres.

## Niveau de confiance

Assez sûr sur le classement : sur les comptes 2023 et 2024, que le modèle n'a jamais vus, il place une entreprise qui a fait défaut au-dessus d'une qui n'a pas fait défaut dans 84 % à 85 % des cas (AUC). Moins sûr sur les niveaux : entraîné sur 2017 et 2022, le modèle a prévu un quart de défaillances de moins qu'il n'y en a eu en 2024, parce que le taux a continué de monter. Après recalage sur les résultats 2023, l'écart sur 2024 est de 6 %.

## Ce que j'ai vérifié en chemin

- Les chiffres du BODACC correspondent aux chiffres officiels (environ 50 000 défaillances en 2019 et 31 000 en 2020 selon le Trésor).
- Une régression de type score classe un peu moins bien (AUC de 0,82) que le gradient boosting (0,84 à 0,85) ; ici, contrairement à l'étude sur les crédits immobiliers, le modèle de machine learning tient sur les années ultérieures, je l'ai donc retenu.
- Les champs SIRENE mis à jour après une défaillance (tranche d'effectif, état cessé) sont exclus pour ne pas utiliser d'information du futur.

## Ce qui me ferait changer d'avis

- Des défaillances, dans les prochains trimestres, qui tombent en dehors des groupes à risque du modèle.
- Un nouveau dispositif d'aide ou un choc macroéconomique, qui déplacerait les niveaux d'une façon que les comptes 2017 et 2022 ne peuvent pas capter.

## Limites

Seule environ une entreprise sur trois entrant en procédure a déjà publié des comptes en open data : le modèle s'applique aux entreprises qui publient leurs comptes, pas à toutes les entreprises françaises. Deux fichiers du BODACC 2024 n'ont pas pu être lus. Le secteur et la forme juridique sont des valeurs actuelles. La projection 2025 repose sur les entreprises qui déposent tôt et bougera.

## Prochaine étape

Ajouter comme variable le temps écoulé depuis les derniers comptes déposés : une entreprise qui cesse de déposer ses comptes est un signal d'alerte connu, et cela aiderait à couvrir les deux tiers d'entreprises défaillantes que les données actuelles ne voient pas.
