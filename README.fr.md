# Decision Lab

🇬🇧 [English](README.md) · 🇫🇷 Français

**De l'économétrie appliquée au service des décisions.** Chaque étude part d'une question floue de dirigeant, la transforme en hypothèse testable sur des données publiques, et se termine par une note de décision d'une page, qui dit aussi ce que l'analyse *ne permet pas* de conclure.

*Maxime Cambione — Master MIASHS Business & Data Analytics (économie appliquée et économétrie), Université Grenoble Alpes. Alternance à la CPAM de l'Isère (Assurance Maladie) : audit de processus, automatisation Python/VBA, tableaux de bord.*

---

## Résultats

### 02 — Crédits immobiliers octroyés en 2024 : quel risque, et en cas de crise ?
![Taux de défaut projeté par scénario](studies/02_credit_risk/results/proj_scenarios.png)

Un modèle logit entraîné sur les prêts Freddie Mac de 2007 et 2012, validé sur 2017 et recalé sur 2024, projette un taux de défaut à 24 mois de **1,7 %** pour les crédits 2024 (70 % de plus qu'en 2017), qui monte à **au moins 8,3 %** dans le scénario sévère 2026 de la Réserve fédérale (prix immobiliers −30 %). Les 20 % de prêts les plus risqués portent 64 % des défauts attendus. Un modèle de gradient boosting ne classe pas mieux les emprunteurs hors période et sous-estime de moitié les taux de défaut.
→ [Note de décision](studies/02_credit_risk/memo.fr.md) · [Fiche du modèle (EN)](studies/02_credit_risk/model_card.md) · [Méthode et résultats (EN)](studies/02_credit_risk/README.md)

### 01 — Les marchés ont-ils pricé l'IA générative au niveau des secteurs ?
![Rendements anormaux du panier tech autour des événements IA](studies/01_genai_repricing/results/tech_basket_ci.png)

Autour de la sortie de ChatGPT, de celle de GPT-4 et des résultats de Nvidia en mai 2023, un panier tech défini à l'avance ne montre **aucune réévaluation anormale** une fois les facteurs de risque standard contrôlés, et le nombre de secteurs « significatifs » ne dépasse pas ce que produit le hasard. Les études au niveau des entreprises trouvent, elles, une réévaluation : le thème a été pricé à l'intérieur des secteurs, pas entre eux.
→ [Note de décision](studies/01_genai_repricing/memo.fr.md) · [Méthode et données (EN)](studies/01_genai_repricing/README.md)

---

## Études

| # | Question de dirigeant | Méthode | Données (publiques) | Statut |
|---|---|---|---|---|
| 01 | Les marchés ont-ils réévalué les secteurs face à l'IA générative ? | Étude d'événement (5 facteurs Fama-French), inférence placebo, contrôle des tests multiples | Kenneth French Data Library | ✅ [Note](studies/01_genai_repricing/memo.fr.md) |
| 02 | Quels crédits immobiliers vont faire défaut, et combien en cas de crise ? | Logit contre gradient boosting, validation hors période, recalage, scénario de stress de la Fed, fiche du modèle | Freddie Mac Single-Family Loan-Level Dataset, indice FHFA | ✅ [Note](studies/02_credit_risk/memo.fr.md) |
| 03 | Quelles entreprises françaises risquent la défaillance ? | Prédiction du défaut à partir des comptes annuels, validation hors période | Comptes annuels INPI, BODACC, SIRENE (INSEE), Banque de France | 🔜 Prochaine |
| — | L'adoption de l'IA accélère-t-elle la R&D pharmaceutique ? (mémoire de master) | Différences de différences | PatentsView (USPTO) | Mémoire terminé, note à venir |

## Ma méthode

Chaque étude suit la même méthode en 8 étapes → [FRAMEWORK.fr.md](FRAMEWORK.fr.md)

1. Reformuler la **décision** derrière la question
2. Construire l'**arbre des indicateurs**
3. Qualifier la question : descriptive, prédictive, **causale** ou prescriptive
4. Expliciter les hypothèses d'**identification**, et les tester
5. **Auditer** les données
6. **Estimer**, en exprimant les effets en unités métier
7. Éprouver les résultats : **placebo**, spécifications alternatives, puissance
8. **Gouverner et communiquer** : fiche du modèle, journal de l'IA, note d'une page

**Sur les outils d'IA :** j'utilise des LLM pour aller plus vite (ébauches de code, documentation). Chaque contribution de l'IA est consignée, avec la façon dont elle a été vérifiée et ce qui était faux. Voir les fichiers `ai_log.md` de chaque étude.

## Compétences démontrées

| Domaine | Preuve dans ce dépôt |
|---|---|
| Inférence causale et économétrie | Étude d'événement, modèles à facteurs, tests placebo, contrôle des tests multiples, effet minimal détectable |
| Modélisation du risque de crédit | Score de probabilité de défaut, validation hors période, calibrage, modèles challengers, stress test sur scénario prudentiel |
| Transformer une question floue en décision | Notes de décision avec recommandation, niveau de confiance et « ce qui me ferait changer d'avis » |
| Gouvernance des modèles | Fiche du modèle (gestion du risque de modèle, AI Act européen), journal d'usage de l'IA |
| Ingénierie | Chaînes Python reproductibles (uv), testées sur données simulées à effet connu |

**Outils :** Python (pandas, statsmodels, scikit-learn) · R (fixest) · SQL · Excel/VBA · Power BI · Git

## Reproduire

Les commandes sont dans le [README en anglais](README.md#reproduce).

*Les fichiers techniques (code, README des études, fiche du modèle) sont en anglais ; les notes de décision et la méthode existent en français et en anglais.*
