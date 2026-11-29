# Note de décision — Les marchés ont-ils réévalué les secteurs face à l'IA générative ?

**À :** Responsable de l'allocation sectorielle (gestion d'actifs) · **De :** Maxime Cambione · **Date :** novembre 2026
**Étude :** [01_genai_repricing](README.md) · **Données :** Kenneth French Data Library (49 portefeuilles sectoriels américains, 5 facteurs Fama-French, quotidien) · 🇬🇧 [English version](memo.md)

## Recommandation
**Ne pas surpondérer des secteurs « exposés à l'IA » pour capter le thème de l'IA générative.** Autour des trois grands événements IA de 2022-2023, les portefeuilles sectoriels américains, y compris un panier tech défini à l'avance, ne montrent pas de réévaluation anormale au-delà de ce que produit le hasard. Là où l'effet existe, il se situe au niveau de quelques entreprises : il faut le capter par la sélection de titres, pas par l'allocation sectorielle.

## Niveau de confiance : moyen
Le résultat nul au niveau des secteurs résiste à un test placebo et à un contrôle des tests multiples. Il n'exclut pas des effets inférieurs à environ 4 % sur un mois, ni des effets importants au niveau des entreprises, dilués dans les portefeuilles sectoriels.

## Principaux résultats
| Événement (jour 0) | Rendement anormal cumulé à 20 jours du panier tech* | P-value placebo | Secteurs significatifs à 5 % (attendus par hasard : 2,5 sur 49) |
|---|---|---|---|
| Sortie de ChatGPT (30 nov. 2022) | −0,6 % | 0,64 | 1 |
| Sortie de GPT-4 (14 mars 2023) | −0,4 % | 0,73 | 0 |
| Résultats Nvidia T1 2024 fiscal (25 mai 2023) | +0,7 % | 0,61 | 2 |

*Équipondéré : semi-conducteurs et équipement électronique, logiciels, matériel informatique, services aux entreprises ; fixé avant de regarder les résultats.

- **Seul signal de court terme, après les résultats de Nvidia :** le panier tech gagne +1,4 % en 5 jours (t = 1,8, non significatif à 5 %). Le secteur de l'équipement électronique, qui inclut les semi-conducteurs, gagne +4,6 % (t = 2,6), mais Nvidia fait partie de ce portefeuille : une partie du mouvement est mécanique.
- **Pas plus de « gagnants » que le hasard :** les tests binomiaux sur le nombre de secteurs significatifs donnent p = 0,92, 1,00 et 0,71 pour les trois événements.
- **Les rendements anormaux sont mesurés par rapport à un modèle Fama-French à 5 facteurs** estimé sur une même fenêtre avant ChatGPT : les effets du marché, de la taille, du style value, de la rentabilité et de l'investissement sont retirés.

## Ce que dit la littérature
- **Eisfeldt, Schubert et Zhang (2023), « Generative AI and Firm Values », NBER WP 31222.** Avec une mesure de l'exposition à l'IA générative entreprise par entreprise, fondée sur les métiers de leurs salariés, ils trouvent qu'un portefeuille long-court « Artificial-Minus-Human » a gagné environ 5 % dans les deux semaines suivant la sortie de ChatGPT, les prix s'ajustant sur plusieurs semaines. Leur mesure varie *à l'intérieur* des secteurs : regrouper les entreprises en portefeuilles sectoriels peut l'annuler. Cela concorde avec notre résultat nul au niveau sectoriel et soutient la recommandation de travailler au niveau des entreprises.
- **Harvey, Liu et Zhu (2016), « ...and the Cross-Section of Expected Returns », Review of Financial Studies.** Tester de nombreux portefeuilles à la fois multiplie les fausses découvertes ; d'où notre contrôle des tests multiples.

## Ce qui me ferait changer d'avis
- Un lien positif et significatif entre les rendements anormaux des secteurs et un score publié d'exposition à l'IA (étape 2 de l'étude).
- Des preuves, au niveau des entreprises, que les entreprises exposées à l'IA ont fait mieux que leur propre secteur autour de ces événements (Eisfeldt et al. 2023 en trouvent pour ChatGPT ; les reproduire est le prolongement naturel).

## Limites
- Actions cotées aux États-Unis uniquement ; les portefeuilles pondérés par la capitalisation sont dominés par quelques géants (un seul constructeur pèse sur le portefeuille automobile).
- Actualité macroéconomique dans les fenêtres : inflation américaine et réunion de la Fed (13-14 déc. 2022) ; accord sur le plafond de la dette américaine (fin mai - début juin 2023), qui peut expliquer la hausse des secteurs cycliques après l'événement Nvidia.
- Les bêtas estimés en 2022 ont pu dériver à la mi-2023.
- Effet minimal détectable pour le panier tech ≈ 4 % sur 20 jours (puissance de 80 %, test bilatéral à 5 %), compte tenu de sa volatilité résiduelle.

## Prochaine étape
Construire le score d'exposition à l'IA par secteur à partir d'une source publiée et lancer le test en coupe (étape 2), pour attribuer la hausse des secteurs cycliques après les résultats de Nvidia soit à l'infrastructure de l'IA, soit à l'actualité macroéconomique.
