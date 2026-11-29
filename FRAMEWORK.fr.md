# D'une question floue à une décision : ma méthode en 8 étapes

[English](FRAMEWORK.md) | Français

Les dirigeants posent rarement des questions bien formulées. « L'IA est-elle une menace pour nos clients ? » ou « Pourquoi nos marges baissent-elles ? » sont des points de départ. Voici les étapes que je suis avant qu'un chiffre n'arrive dans une note. Les termes en italique sont définis dans le [glossaire](GLOSSAIRE.md).

## 1. Reformuler la décision
Qui décide, entre quelles options, et pour quand ? Je l'écris en une phrase : « Nous devons choisir entre A et B ; l'analyse doit dire laquelle crée le plus de valeur, et avec quelle certitude. » Si aucune décision ne dépend de la réponse, c'est du suivi, et un tableau de bord peut suffire.

Exemple (étude 02) : « Les crédits 2024 posent-ils problème ? » devient « Quels prêts 2024 faut-il surveiller de plus près, et combien de fonds propres faut-il prévoir en cas de crise sévère ? »

## 2. Choisir les indicateurs
Décomposer le résultat en leviers mesurables (marge = volume × prix − coût), puis choisir un indicateur principal et deux ou trois secondaires, chacun avec une unité, une fréquence et un périmètre précis.

## 3. Qualifier la question
| La question est… | Exemple | Outil type |
|---|---|---|
| Descriptive | « Que s'est-il passé ? » | Tableau de bord, décomposition par segment |
| Prédictive | « Qui va faire défaut ? » | Modèle de score, testé sur des données qu'il n'a pas vues |
| Causale | « La mesure, l'événement ou la campagne en est-il la cause ? » | Différences de différences, *étude d'événement*, variables instrumentales, régression sur discontinuité |
| Prescriptive | « Que devons-nous faire ? » | Une estimation causale, un modèle de coûts et des scénarios |

L'erreur la plus fréquente et la plus coûteuse est de répondre à une question causale par une corrélation : « les clients qui ont eu la remise ont acheté plus » ne veut pas dire que la remise les a fait acheter plus. Faire la différence est le cœur de ma formation en économétrie.

## 4. Vérifier ce qui rend la comparaison valable (questions causales)
Que se serait-il passé sans l'événement ? Quel groupe peut le représenter ? Quelle hypothèse rend la comparaison juste (par exemple, que les deux groupes suivaient la même tendance avant), et quel test pourrait la contredire (un *test placebo*, les tendances avant l'événement) ?

## 5. Auditer les données
Qui les produit, à quelle fréquence, sous quelle licence ? Que manque-t-il, où les définitions changent-elles, quelles valeurs paraissent fausses ? Les données auraient-elles été disponibles au moment de la décision, ou utilisent-elles des informations du futur ?

## 6. Estimer
Commencer par le modèle crédible le plus simple. Exprimer l'effet en unités métier (euros, points de pourcentage, nombre de défauts pour 10 000 prêts), pas seulement en coefficients.

## 7. Éprouver le résultat
Essayer d'autres spécifications, d'autres fenêtres de temps, d'autres groupes de comparaison. Se demander à quel point les hypothèses devraient être fausses pour changer la décision. Compter combien de résultats « significatifs » le hasard seul produirait (*tests multiples*).

## 8. Rédiger avec les limites
Une note d'une page ([modèle](templates/decision_memo.md), en anglais) avec la recommandation d'abord, un niveau de confiance et ce qui me ferait changer d'avis. Pour un modèle, une fiche ([modèle](templates/model_card.md), en anglais) avec son objectif, ses données, ses performances, ses limites et son suivi. Un journal de l'IA qui consigne ce qu'un outil d'IA a produit et ce qui était faux.
