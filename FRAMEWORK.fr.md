# D'une question floue à une décision — ma méthode en 8 étapes

🇬🇧 [English](FRAMEWORK.md) · 🇫🇷 Français

Les décideurs posent rarement des questions bien formulées. « L'IA est-elle une menace pour nos clients ? » ou « Pourquoi nos marges baissent-elles ? » sont des points de départ, pas des cahiers des charges. Voici la méthode que j'applique à chacune.

## 1. Reformuler la décision
- Qui décide, quelles sont les options, et pour quand ?
- En une phrase : *« Nous devons choisir entre A et B ; l'analyse doit dire laquelle crée le plus de valeur, et avec quel degré de certitude. »*
- Si aucune décision ne dépend de la réponse, le dire : c'est du suivi, pas de l'analyse.

## 2. Arbre des indicateurs
- Décomposer le résultat visé en leviers mesurables (par exemple marge = volume × prix − coût).
- Choisir **un** indicateur principal et 2 ou 3 indicateurs secondaires. Les définir précisément (unité, fréquence, périmètre).

## 3. Type de question → méthode
| La question est… | Exemple | Outil |
|---|---|---|
| Descriptive | « Que s'est-il passé ? » | Tableau de bord, décomposition |
| Prédictive | « Qui va faire défaut ? » | Machine learning ou score, validation hors échantillon |
| **Causale** | « La mesure, l'événement ou la campagne en est-il la cause ? » | Différences de différences, étude d'événement, variables instrumentales, régression sur discontinuité, Double ML |
| Prescriptive | « Que devons-nous faire ? » | Estimation causale + modèle de coûts + scénarios |

L'erreur la plus fréquente, et la plus coûteuse, est de répondre à une question causale par une corrélation. **C'est à cette étape que j'apporte le plus de valeur.**

## 4. Identification (questions causales uniquement)
- Quel est le contrefactuel ? Quel groupe de comparaison le représente ?
- Quelle hypothèse rend la comparaison valide (tendances parallèles, restriction d'exclusion, absence d'anticipation…) ?
- Quel test peut la réfuter (tendances antérieures, placebo, sur-identification) ?

## 5. Audit des données
- Source, propriétaire, fréquence de mise à jour, licence.
- Couverture, valeurs manquantes, ruptures de définition, valeurs aberrantes.
- La donnée est-elle disponible au moment de la décision (pas d'information du futur) ?

## 6. Estimation
- D'abord un modèle de référence, la spécification crédible la plus simple.
- Exprimer l'effet en unités métier (€, %, points de base), pas seulement en coefficients.

## 7. Robustesse
- Spécifications, fenêtres et groupes de comparaison alternatifs.
- Tests placebo et analyse de sensibilité : *à quel point les hypothèses devraient-elles être fausses pour changer la décision ?*

## 8. Gouvernance et communication
- **Fiche du modèle** : objectif, données, performance, limites, responsable, date de revue ([modèle](templates/model_card.md), en anglais).
- **Journal de l'IA** : ce qu'un LLM a produit, ce qui a été vérifié, ce qui était faux.
- **Note de décision d'une page** ([modèle](templates/decision_memo.md), en anglais) : la recommandation d'abord, le niveau de confiance, ce qui me ferait changer d'avis.
