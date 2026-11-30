# Étude 01 : les marchés ont-ils réévalué les secteurs à l'arrivée de l'IA générative ?

[English](README.md) | Français · [Note d'une page](memo.fr.md) · [Article de recherche](paper.fr.md) · [Glossaire](../../GLOSSAIRE.md)

## En bref

J'ai mesuré comment 49 secteurs américains ont réagi en Bourse après trois événements liés à l'IA générative en 2022 et 2023. Une fois retirés les moteurs habituels des rendements boursiers, aucun groupe de secteurs n'a bougé plus que le hasard, y compris un panier de secteurs tech choisi à l'avance. Les travaux publiés qui raisonnent entreprise par entreprise trouvent, eux, un effet : le marché a pricé l'IA à l'intérieur des secteurs plutôt qu'entre eux.

## Pourquoi cette question

Un gérant d'actifs, l'équipe de couverture d'une banque ou un consultant en stratégie peut entendre : « L'IA générative est-elle une menace ou une opportunité pour les secteurs dans lesquels nous investissons ? » Si le marché avait déjà réévalué des secteurs entiers, parier sur l'IA en surpondérant ou sous-pondérant des secteurs arriverait trop tard. Sinon, l'opportunité serait peut-être encore là. L'étude teste lequel des deux cas s'est produit.

## Les trois événements

| Événement | Date (jour 0) | Pourquoi il compte |
|---|---|---|
| Sortie de ChatGPT | 30 nov. 2022 | Une surprise, sans chiffre d'affaires associé |
| Sortie de GPT-4 | 14 mars 2023 | Les capacités deviennent concrètes |
| Résultats de Nvidia | 25 mai 2023 (premier jour de Bourse après la publication du 24 mai) | La première grande prévision de revenus liée à l'IA, datée |

## Les données

La Kenneth French Data Library (Dartmouth) publie gratuitement les rendements quotidiens de 49 portefeuilles sectoriels américains, construits à partir de toutes les actions cotées sur les grandes places américaines et pondérés par la taille des entreprises, ainsi que les cinq facteurs Fama-French. Le code les télécharge directement.

## La démarche

**Ce que veut dire « anormal ».** Chaque jour, un secteur bouge en partie parce que tout le marché bouge, et en partie à cause de la taille de ses entreprises, de leur style (value ou croissance), de leur rentabilité et de leur investissement. Un modèle standard (le modèle Fama-French à cinq facteurs) capte ces moteurs communs. Je l'ai estimé sur environ un an de Bourse avant ChatGPT (de 250 à 30 jours de Bourse avant le 30 novembre 2022), puis je m'en suis servi pour prédire ce que chaque secteur aurait dû faire après chaque événement. L'écart entre ce qui s'est passé et ce qu'attendait le modèle est le rendement anormal. En l'additionnant sur 5, 20 ou 60 jours de Bourse, on obtient le rendement anormal cumulé (CAR).

**Distinguer un vrai effet du bruit.** Les rendements sectoriels bougent beaucoup, même les jours calmes. Pour mesurer la taille d'un CAR « normal », j'ai refait le même calcul sur 200 dates tirées au hasard entre juin 2020 et juin 2022. Si l'événement réel ne donne pas un CAR plus grand que la plupart de ces dates placebo, il ne prouve rien. J'ai aussi compté combien des 49 secteurs paraissent « significatifs » : au seuil de 5 %, environ 2,5 devraient l'être par pur hasard.

**Un panier tech fixé à l'avance.** Pour éviter de choisir après coup les secteurs qui ont l'air de marcher, j'ai défini un seul panier avant de regarder les résultats : semi-conducteurs et équipement électronique, logiciels, matériel informatique et services aux entreprises (qui incluent les services informatiques et internet), à poids égaux.

Le code a d'abord été vérifié sur des données simulées avec un choc connu de +8 % : sur 300 simulations, il retrouve 8,0 % en moyenne.

## Résultats

| Événement | Panier tech, CAR à 20 jours | P-value placebo | Secteurs significatifs à 5 % (2,5 attendus par hasard) |
|---|---|---|---|
| ChatGPT | -0,6 % | 0,64 | 1 |
| GPT-4 | -0,4 % | 0,73 | 0 |
| Résultats Nvidia | +0,7 % | 0,61 | 2 |

![Rendements anormaux du panier tech, avec intervalles de confiance à 95 %](results/tech_basket_ci.png)

Tous les intervalles de confiance croisent zéro. Le seul signal de court terme vient après les résultats de Nvidia : le panier tech gagne 1,4 % en cinq jours (non significatif à 5 %), et le secteur de l'équipement électronique gagne 4,6 % (statistique t de 2,6), mais Nvidia fait elle-même partie de ce secteur : une partie du mouvement est mécanique.

Après les résultats de Nvidia, plusieurs secteurs cycliques (machines, produits manufacturés, matériaux de construction) ont aussi monté. Deux lectures sont possibles : des investisseurs qui achètent les « fournisseurs » de l'IA (centres de données, électricité, équipements), ou l'accord sur le plafond de la dette américaine conclu au même moment. Les données de cette étude ne permettent pas de trancher.

La puissance du test a une limite : vu les mouvements du panier tech les jours ordinaires, l'étude ne pouvait détecter qu'un mouvement d'environ 4 % ou plus sur 20 jours.

## Ce que dit la recherche publiée

Eisfeldt, Schubert et Zhang (2023) mesurent l'exposition de chaque entreprise à l'IA générative à partir des métiers de ses salariés. Ils trouvent qu'un portefeuille achetant les entreprises les plus exposées et vendant les moins exposées a gagné environ 5 % dans les deux semaines suivant la sortie de ChatGPT. Leur exposition varie à l'intérieur des secteurs, donc regrouper les entreprises par secteur la gomme. Les deux résultats concordent : le marché a réagi, entreprise par entreprise et non secteur par secteur.

## Limites

- Actions américaines uniquement.
- Les portefeuilles sectoriels sont pondérés par la taille, donc quelques géants en dominent certains (un seul constructeur pèse sur le portefeuille automobile).
- D'autres nouvelles tombent dans les fenêtres : chiffres d'inflation et réunion de la Fed les 13 et 14 décembre 2022, accord sur le plafond de la dette fin mai et début juin 2023.
- Les sensibilités du modèle ont été estimées en 2022 et ont pu changer à la mi-2023.

## Prochaine étape

Relier la réaction de chaque secteur à un score publié d'exposition à l'IA (par exemple Felten, Raj et Seamans, ou Eloundou et al. 2023), rapporté aux 49 secteurs. Le code fait déjà ce test si on lui fournit un fichier `exposure.csv` (`industry,exposure`) ; les scores doivent venir d'une source publiée, pas être attribués à la main.

Les références et la liste des fichiers sont dans le [README en anglais](README.md#references).
