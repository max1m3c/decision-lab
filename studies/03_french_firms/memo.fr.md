# Note de décision : quelles entreprises françaises risquent le plus la défaillance, et jusqu'où 2027 pourrait-il se dégrader ?

À : comité crédit PME · De : Maxime Cambione · novembre 2026
[English](memo.md) | Français · [Étude complète](README.fr.md) · [Fiche du modèle (EN)](model_card.md) · [Glossaire](../../GLOSSAIRE.md)

## Recommandation

1. Placer sous surveillance le dixième le plus risqué des entreprises clientes selon le modèle : il concentre la moitié des défaillances à venir. Y ajouter tout client dont les derniers comptes ont plus de 18 mois, quel que soit son score.
2. Prévoir pour 2027 à peu près autant de défaillances qu'en 2026, pas un retour au niveau d'avant le COVID : le taux est environ 40 % au-dessus de 2018-2019 et le scénario central du modèle le maintient à ce niveau.
3. Constituer des provisions ou du capital pour un cas défavorable environ 12 % au-dessus du scénario central, et vérifier que la banque pourrait absorber un cas sévère environ 27 % au-dessus. L'immobilier, l'hôtellerie-restauration et l'industrie sont les plus exposés à un tel choc.

## Contexte

Les procédures collectives sont publiées au BODACC et les comptes des entreprises sont en partie en open data. J'ai relié 6,6 millions de comptes (2016-2025) à 410 000 jugements d'ouverture (2018-2026), puis les nombres de défaillances à sept séries macro-financières publiques. Le travail a deux niveaux, comme dans les stress tests bancaires : un modèle par entreprise qui classe les sociétés, et un modèle par secteur qui relie le niveau général des défaillances à l'économie.

## Ce que disent les chiffres

| | Valeur | Source |
|---|---|---|
| Taux de défaillance à 12 mois, entreprises ayant publié des comptes récents, 2018-2019 | 1,0 % | observé |
| Idem, 2024 et 2025 | 1,4 % | observé |
| Part des défaillances 2024 dans les 10 % d'entreprises les plus risquées | 50 % | modèle entreprise, année de test |
| Taux de défaillance quand les derniers comptes ont plus de 18 mois | 2,9 %, contre 0,8 % à 1,0 % | observé, 2024 |
| Défaillances en 2027, scénario central (taux d'environ 1,4 %) | 12 500 (12 200 à 12 900) | modèle secteur |
| Scénario défavorable (climat des affaires 88, Euribor +1,5 point, gaz x2, chômage +1 point) | 14 000, +12 % | modèle secteur |
| Scénario sévère (climat des affaires 78 comme en 2009, Euribor +2,5 points, gaz x3, chômage +2 points) | 15 900, +27 % | modèle secteur |

Ces chiffres couvrent les entreprises ayant publié des comptes récents, environ une sur cinq des entreprises entrées en procédure (14 000 sur 68 000 en 2024).

Ce qui fait bouger le niveau général, toutes choses égales par ailleurs : un climat des affaires plus bas de 10 points ajoute environ 15 % de défaillances, un point de chômage en plus environ 7 %, un point d'Euribor 3 mois en plus environ 4 % (12 % dans l'immobilier), et des prix du gaz plus élevés de 50 % environ 2 % (5 % dans l'hôtellerie-restauration).

## Mon degré de confiance

Assez sûr du classement des entreprises : sur 2024 et 2025, années jamais vues par le modèle, il place une entreprise défaillante au-dessus d'une entreprise saine 83 % à 84 % du temps (AUC). Raisonnablement sûr du sens des effets macro, conformes à la littérature et stables d'une spécification à l'autre. Moins sûr de leur ampleur : ils reposent sur un seul cycle de taux et un seul choc énergétique, avec le COVID entre les deux. Testé sur 2024 à 2026, le modèle secteur est à 2 % du total en 2024 et 2025 et 11 % trop haut en 2026, contre 9 % à 12 % trop bas en reprenant simplement les 12 derniers mois et environ 25 % trop bas sans variables macro. Il est meilleur sur le total que sur la répartition entre secteurs.

## Ce que j'ai vérifié en chemin

- Les comptages BODACC correspondent aux chiffres officiels (environ 50 000 défaillances en 2019 et 31 000 en 2020 selon le Trésor).
- Six combinaisons de facteurs macro ont été comparées sur les années de test et sont toutes publiées ; trois avaient un facteur de signe faux ou sans effet net et ont été écartées.
- Les comptages par secteur utilisent la même population chaque mois (entreprises ayant des comptes clôturés 6 à 54 mois plus tôt). Une première version qui prenait toutes les entreprises jamais vues dans le fichier des comptes exagérait la hausse depuis 2018, car les défaillances récentes avaient eu plus de temps pour y apparaître.
- Aucune variable n'utilise d'information postérieure à la date de notation : les champs SIRENE mis à jour après une défaillance sont exclus, et les facteurs macro sont décalés de trois à six mois.
- Pendant la période de soutien de l'État (mars 2020 à décembre 2021), le lien macro est neutralisé, pour que le COVID ne fausse pas les effets.

## Ce qui me ferait changer d'avis

- Des défaillances dans les prochains trimestres qui tomberaient hors des groupes à risque du modèle.
- Un choc d'une autre nature, comme une crise bancaire, ou un nouveau dispositif de soutien : le modèle secteur n'en a jamais vu.
- Des défaillances nettement sous le scénario central, comme en 2026 : cela voudrait dire que le rattrapage post-COVID est terminé et que les effets macro estimés sur 2022-2025 surestiment le risque actuel.

## Limites

Le modèle par entreprise couvre les entreprises qui publient leurs comptes, pas toutes les entreprises françaises, et le fichier des comptes ne donne pas la date de dépôt. Le secteur et la forme juridique sont des valeurs actuelles. Les scénarios sont illustratifs : ce ne sont pas les scénarios officiels de la BCE ou de la Banque de France, et leurs intervalles ne couvrent que l'incertitude sur les effets estimés.

## Prochaine étape

Appliquer les mêmes scénarios au portefeuille de la banque : multiplier le score de chaque client par le multiplicateur de son secteur issu du modèle secteur, et comparer le résultat aux provisions actuelles.
