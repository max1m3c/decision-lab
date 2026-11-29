# Note de décision : les marchés ont-ils réévalué les secteurs face à l'IA générative ?

À : responsable de l'allocation sectorielle, gestion d'actifs · De : Maxime Cambione · Novembre 2026
[English](memo.md) | Français · [Étude complète](README.fr.md) · [Glossaire](../../GLOSSAIRE.md)

## Recommandation

Ne pas chercher à capter le thème de l'IA générative en surpondérant ou sous-pondérant des secteurs entiers. Autour des trois grands événements IA de 2022 et 2023, les secteurs américains n'ont pas bougé plus que le hasard. Là où le marché a réagi, il l'a fait entreprise par entreprise : le thème relève de la sélection de titres.

## Contexte

Après la sortie de ChatGPT en novembre 2022, beaucoup de comités d'investissement se sont demandé quels secteurs l'IA allait aider ou pénaliser. J'ai testé si les cours de 49 secteurs américains ont réagi à trois événements : la sortie de ChatGPT (30 novembre 2022), celle de GPT-4 (14 mars 2023) et les résultats de Nvidia (25 mai 2023), première grande prévision de revenus liée à l'IA.

Pour chaque secteur, j'ai comparé son rendement réel au rendement attendu par un modèle standard qui tient compte du marché et de quelques moteurs communs (taille, style value ou croissance, rentabilité, investissement). L'écart est le rendement anormal ; additionné sur 20 jours de Bourse, il montre si le secteur a fait mieux ou moins bien que prévu après l'événement.

## Ce que disent les chiffres

| Événement | Panier tech, écart au rendement attendu sur 20 jours | Probabilité d'un écart aussi grand à une date au hasard | Secteurs sur 49 avec un mouvement significatif (2,5 attendus par hasard) |
|---|---|---|---|
| ChatGPT | -0,6 % | 64 % | 1 |
| GPT-4 | -0,4 % | 73 % | 0 |
| Résultats Nvidia | +0,7 % | 61 % | 2 |

Le panier tech (semi-conducteurs, logiciels, matériel, services informatiques) a été choisi avant de regarder les résultats. Ses mouvements sont de la taille de ceux des jours ordinaires : un écart au moins aussi grand apparaît à 61 % à 73 % des dates tirées au hasard. Sur les 49 secteurs, le nombre de mouvements « significatifs » correspond à ce que produit le hasard.

Le seul signal de court terme : après les résultats de Nvidia, le panier tech gagne 1,4 % en cinq jours (non significatif), et le secteur de l'équipement électronique gagne 4,6 %, en partie parce que Nvidia fait partie de ce secteur.

## Niveau de confiance : moyen

Le résultat nul résiste au test des dates au hasard et au contrôle du hasard. Il ne peut pas exclure un effet inférieur à environ 4 % sur un mois, et il ne voit pas les effets qui se compensent à l'intérieur d'un secteur.

## Ce qu'apporte la recherche publiée

Eisfeldt, Schubert et Zhang (2023, NBER) mesurent l'exposition à l'IA entreprise par entreprise, à partir des métiers de leurs salariés. Un portefeuille acheteur des entreprises les plus exposées et vendeur des moins exposées a gagné environ 5 % dans les deux semaines suivant la sortie de ChatGPT. Leur exposition varie à l'intérieur des secteurs, ce qui explique que les moyennes sectorielles ne montrent rien. Harvey, Liu et Zhu (2016) montrent pourquoi tester de nombreux portefeuilles à la fois exige un contrôle du hasard, comme ici.

## Ce qui me ferait changer d'avis

- Un lien net entre la réaction de chaque secteur et un score publié d'exposition à l'IA (prochaine étape de l'étude).
- Des preuves au niveau des entreprises, reproduites sur ces trois événements, que les entreprises exposées ont battu leur propre secteur.

## Limites

Actions américaines uniquement. Les portefeuilles sectoriels sont pondérés par la taille, donc quelques géants pèsent lourd. D'autres nouvelles tombent dans les fenêtres (inflation américaine et réunion de la Fed mi-décembre 2022, accord sur le plafond de la dette américaine fin mai 2023), et les sensibilités du modèle ont été estimées en 2022.

## Prochaine étape

Rapporter un score publié d'exposition à l'IA aux 49 secteurs et tester si les secteurs les plus exposés ont davantage réagi.
