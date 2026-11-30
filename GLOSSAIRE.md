# Glossaire

[English](GLOSSARY.md) | Français

Définitions simples des termes utilisés dans ce dépôt, par ordre alphabétique.

**Apport / LTV (loan-to-value).** Le LTV est le montant du crédit divisé par la valeur du logement. Un acheteur qui paie 10 % comptant a un LTV de 90 %. Plus le LTV est élevé, plus le coussin de l'acheteur est mince si les prix baissent.

**AUC (aire sous la courbe).** Un score entre 0,5 et 1 qui mesure la capacité d'un modèle à classer les emprunteurs du plus sûr au plus risqué. Prenez un emprunteur qui a fait défaut et un qui n'a pas fait défaut : l'AUC est la probabilité que le modèle ait donné le risque le plus élevé au premier. 0,5 correspond au hasard ; 0,8 est un bon niveau en risque de crédit.

**BODACC.** Le Bulletin officiel des annonces civiles et commerciales. Toute ouverture de procédure collective contre une entreprise y est publiée, ce qui en fait un registre gratuit et complet des défaillances.

**Calibrage.** Le fait que les probabilités prédites correspondent à ce qui se passe réellement. Si un modèle donne 2 % de risque de défaut à 1 000 emprunteurs et qu'environ 20 font défaut, il est bien calibré. Un modèle peut bien classer (bonne AUC) et rester mal calibré (tous ses chiffres trop hauts ou trop bas).

**Crédit « sous l'eau ».** Un logement est sous l'eau quand le crédit restant dépasse sa valeur actuelle.

**Défaut.** Dans ce dépôt, un crédit immobilier est en défaut quand l'emprunteur a au moins 90 jours de retard, ou quand le logement est saisi ou vendu à perte. La règle des 90 jours est celle de la réglementation bancaire européenne (règlement CRR, article 178).

**DTI (taux d'endettement).** La part du revenu mensuel consacrée aux remboursements de dettes. Un DTI de 45 % signifie que 45 % du revenu part déjà dans des crédits.

**Étude d'événement.** Une méthode qui mesure la réaction des prix à une nouvelle datée, en comparant les rendements réels à ce qu'un modèle attendait dans les jours autour de l'événement.

**Gradient boosting.** Une méthode de machine learning qui construit des centaines de petits arbres de décision, chacun corrigeant les erreurs des précédents. Souvent très précise sur les données d'apprentissage, plus difficile à expliquer qu'une régression.

**Indice des prix immobiliers (HPI).** Un indice qui suit l'évolution moyenne des prix des logements. Nous utilisons celui publié pour chaque État américain par la Federal Housing Finance Agency (FHFA).

**Logit (régression logistique).** Une régression qui prédit une probabilité entre 0 et 1, ici la probabilité de défaut. Chaque variable reçoit un coefficient qui se lit directement, ce qui explique que les banques et les régulateurs l'apprécient.

**Millésime.** L'ensemble des crédits accordés une même année. « Le millésime 2024 » désigne les crédits immobiliers accordés en 2024.

**Modèle à facteurs (Fama-French).** Un modèle standard des rendements boursiers. Il explique le rendement d'une action par quelques moteurs communs : le marché, la taille, le style value ou croissance, la rentabilité et l'investissement. Ce que ces moteurs n'expliquent pas est le rendement anormal.

**Modèle satellite.** Dans un stress test bancaire, un modèle séparé qui relie les taux de défaut aux variables macroéconomiques (croissance, taux, chômage), pour traduire un scénario macro en taux de défaut sur le portefeuille de la banque.

**P-value.** La probabilité d'observer un résultat au moins aussi grand s'il n'y avait aucun effet réel. En dessous de 0,05, on parle en général de résultat statistiquement significatif.

**PD (probabilité de défaut).** La probabilité qu'un emprunteur fasse défaut sur une période donnée, ici 24 mois.

**Procédure collective.** En France, une procédure judiciaire ouverte quand une entreprise ne peut plus payer ses dettes exigibles : sauvegarde (avant ce stade), redressement judiciaire (pour tenter de la sauver) ou liquidation judiciaire (pour la fermer).

**Recalage.** L'ajustement du niveau général d'un modèle pour que sa prédiction moyenne corresponde au taux de défaut observé sur des données récentes, sans changer la façon dont il classe les emprunteurs.

**Régression de Poisson.** Une régression pour des comptages, comme le nombre d'entreprises défaillantes dans un mois. Elle modélise le nombre attendu, ici un taux par entreprise exposée multiplié par le nombre d'entreprises, et chaque coefficient se lit comme une variation en pourcentage.

**Rendement anormal cumulé (CAR).** La somme des rendements anormaux quotidiens sur une période, par exemple les 20 jours de bourse qui suivent un événement. Un CAR de -5 % signifie que le secteur a fait 5 points de moins que prévu sur la période.

**Rendement anormal.** La part du rendement quotidien d'une action que les moteurs habituels (le marché, la taille, le style, la rentabilité, l'investissement) n'expliquent pas. Si un secteur monte de 3 % un jour où le modèle attendait 1 %, son rendement anormal est de +2 %.

**Scénario (macroéconomique).** Un ensemble cohérent d'hypothèses sur l'évolution de l'économie, par exemple le climat des affaires, les taux d'intérêt et les prix de l'énergie sur l'année à venir. Un stress test compare un scénario central à des scénarios défavorable ou sévère.

**Score FICO.** Le score de crédit le plus utilisé aux États-Unis, de 300 à 850. Au-dessus de 780, il est excellent ; en dessous de 660, il est jugé moyen à faible.

**SIREN.** L'identifiant à 9 chiffres de chaque entreprise française au répertoire national (SIRENE), utilisé ici pour relier les comptes, les annonces de procédures et les secteurs.

**Stress test.** La mesure de ce que devient un portefeuille dans un scénario sévère mais plausible. Nous utilisons le scénario 2026 de la Réserve fédérale américaine, où les prix immobiliers baissent d'environ 30 % et le chômage atteint 10 %.

**Test placebo.** Refaire la même analyse à des dates où il ne s'est rien passé de particulier. Si l'événement réel ne donne pas un résultat plus fort que ces fausses dates, l'« effet » est peut-être du bruit.

**Tests multiples.** Si l'on fait 49 tests au seuil de 5 %, environ 2 ou 3 paraîtront « significatifs » par pur hasard. Vérifier combien de résultats significatifs le hasard produirait évite de raconter une histoire sur du bruit.

**Validation hors période.** Tester un modèle sur une période qu'il n'a jamais vue, par exemple l'entraîner sur les crédits de 2007 et 2012 et le tester sur ceux de 2017. C'est plus proche de l'usage réel qu'un découpage aléatoire, parce que le monde change avec le temps.
