---
title: "Portal Kombat / Pravda : comprendre un écosystème informationnel par l'OSINT"
subtitle: "Case 02 - Structure, expansion, dissémination et limites d'attribution"
author: "Emeline Cartier - Open Intelligence Casebook"
date: "Présentation et traçabilité révisées — 17 novembre 2026 ; données historiques"
lang: fr-FR
---

> **Diffusion : public - TLP:CLEAR.** Collecte passive, résultats dérivés et sources ouvertes. Les corpus amont aux droits de redistribution incertains ne sont pas recopiés dans ce dépôt.

<!-- READER_SUMMARY_START -->

# L’essentiel en deux minutes

**La question.** Quand de nombreux sites reprennent des informations similaires, quels liens peut-on réellement établir entre eux ?

**Ce que montre l’étude.** Les données publiques décrivent un ensemble de portails reliés et une circulation de leurs contenus. Une structure partagée peut coexister avec des façons différentes de diffuser l’information. C’est l’hypothèse de travail privilégiée, avec une confiance limitée (« faible à moyenne » dans l’étude).

**Un chiffre pour comprendre.** L’export examiné contient **371 observations correspondant à 370 domaines distincts**. Un domaine est un nom de site ; une observation est un élément du fichier. Compter ces éléments ne mesure pas le nombre de lecteurs.

**La limite essentielle.** Une ressemblance ou un lien technique ne prouve pas un responsable unique. Une citation sur Wikipedia ou X ne prouve pas que quelqu’un a lu, cru ou changé d’avis à cause du contenu.

**À quoi sert cette analyse ?** Elle permet de cartographier les liens décrits par les sources et de comparer plusieurs explications. Les liens importants demandent encore des vérifications indépendantes avant d’en déduire qui contrôle le réseau.

**Les données.** Exports publics réels, figés aux dates précisées dans le rapport. L’étude est livrée dans ce périmètre ; elle ne suit pas le réseau en temps réel.

**Pour vérifier.** Voir les [sources](sources.md), la [carte des preuves](evidence-map.md) et les résultats détaillés après le sommaire. La révision du 14 novembre 2026 améliore la présentation ; elle n’actualise pas les données.

> **Mise à jour du 23 décembre 2026.** Le 15 juillet 2025, le Conseil de l'Union européenne a sanctionné TigerWeb et son fondateur. Selon le [règlement d'exécution (UE) 2025/1444](http://data.europa.eu/eli/reg_impl/2025/1444/oj), l'entreprise gère le projet « Portal Kombat » et participe à des actions attribuables au gouvernement russe. Cette édition aurait dû le signaler. Il s'agit de la position officielle de l'Union ; les motifs publiés n'exposent pas les preuves. Les conclusions de ce casebook, tirées de ses propres données, ne changent pas.

<!-- READER_SUMMARY_END -->

# Repères de lecture

## Les mots utiles

- **Domaine** : nom qui permet de retrouver un site sur Internet.
- **Graphe** : représentation d'objets (nœuds) reliés par des liens (arêtes).
- **STIX** : format structuré pour décrire des objets et des relations ; le graphe étudié reprend le modèle de sa source.
- **Dissémination** : circulation ou reprise d'un lien ou d'un contenu dans les données étudiées.
- **ACH** : comparaison de plusieurs hypothèses en recherchant ce qui les soutient et ce qui les affaiblit.
- **Snapshot** : copie figée d'un ensemble de données à une date donnée.

**Pour lire les chiffres.** Une observation est une ligne ou un élément du corpus. Plusieurs observations peuvent concerner le même domaine. Un lien sur Wikipedia ou X ne donne pas le nombre de lecteurs ni leur adhésion.

**Parcours.** Lire la synthèse, puis la structure du réseau, les hypothèses et les limites. La [carte des preuves](evidence-map.md) et les [sources](sources.md) permettent d'approfondir. La présentation a été révisée le 14 novembre 2026 ; les données et conclusions conservent les dates de l'étude.

# Résultats et chiffres de référence

**Vérifier les conclusions.** La [carte des preuves](evidence-map.md) repère les affirmations `C2-PUB-001` à `C2-PUB-008` et les relie aux sources. Le [parcours de reproduction](REPRODUCE.md) permet de recalculer les résultats sélectionnés.

Portal Kombat / Pravda est un ensemble de portails d'information automatisés et localisés, documenté par VIGINUM et plusieurs organisations de recherche. L'objectif de ce casebook n'est pas de répéter une attribution, mais de montrer **ce qu'une analyse structurée en sources ouvertes peut établir** sur la chronologie, la structure, la visibilité et les hypothèses de coordination.

Le snapshot étudié contient **371 observations correspondant à 370 domaines distincts**, dont **232 datées** et **139 sans date**. Le paquet STIX comprend **609 objets non relationnels** et **1 013 relations**. La dissémination figée contient **1 932 observations Wikipedia réparties entre 44 éditions linguistiques** et **2 018 observations X**. Ces métriques décrivent un corpus observé ; elles ne mesurent ni l'adhésion humaine, ni l'audience, ni un effet électoral.

La meilleure hypothèse de travail reste un **modèle hybride** : une couche structurelle partagée coexiste avec des profils linguistiques et des chemins de diffusion hétérogènes. Cette hypothèse conserve une confiance **faible à moyenne** et ne prouve ni un opérateur éditorial unique ni une attribution étatique.

## Chiffres clés

- **371 observations correspondant à 370 domaines distincts** dans l'export VIGINUM figé.
- **31** observations datées de mars 2024 dans la vague `pravda-*`.
- **609 nœuds / 1 013 relations** dans le graphe STIX.
- composante principale : **604 nœuds** dans le modèle initial ; **602** sans les liens des nœuds campagne ; **305** sans `amplifies` ; **560** sans `uses`.
- **1 932** observations Wikipedia réparties entre **44 éditions linguistiques** : `ru=922`, `uk=580`, `en=133`, `fr=28`.
- **2 018** observations X, dont **94** en code langue `fr` et **130** vers des domaines France-compatibles.
- **101 profils de portails** dans les agrégats CheckFirst et **4 572** lignes portail-langue pour **47** codes.
- H4 - modèle hybride - reste la **meilleure hypothèse de travail**, pas une attribution.

# 1. Le défi analytique : ne pas confondre présence, coordination et impact

Sur Internet, le même récit peut apparaître sur de nombreux sites pour des raisons très différentes : syndication automatique, optimisation pour les moteurs de recherche, opportunisme commercial, infrastructure mutualisée ou campagne coordonnée.

Une enquête OSINT sérieuse doit donc progresser par niveaux de preuve. Le fait que deux sites se ressemblent n'établit pas un commandement commun. Le fait qu'un domaine soit cité sur Wikipedia n'établit pas qu'il a été lu ou cru. Le fait qu'un chatbot cite un site n'établit pas que ce site a « empoisonné » son entraînement.

![Niveaux de preuve](figures/evidence_ladder.svg)

> **À retenir.** La principale discipline du Case 02 est d'empêcher le passage automatique de « visible » à « coordonné », puis de « coordonné » à « attribué », et enfin de « attribué » à « impactant ».

# 2. Question centrale et périmètre

**Que peut-on établir, à partir de sources publiques figées, sur l'expansion, la structure, la localisation et la visibilité de l'écosystème Portal Kombat / Pravda, et que reste-t-il non démontré sur la coordination ?**

Le périmètre privilégie France et Union européenne, avec contexte international lorsque nécessaire. Aucune intrusion n'est réalisée. Les personnes privées, e-mails et identifiants inutiles sont exclus des sorties publiques.

## 2.1 Couverture des besoins prioritaires en renseignement (PIR)

Les six PIR du dossier canonique sont conservées comme grille de contrôle. La question centrale est bien caractérisée, mais deux couches restent volontairement partielles : la production éditoriale au niveau article et l'identification indépendante d'un opérateur.

<div class="reader-card">

**PIR-01**

- **Question résumée :** vagues d'expansion géographique et linguistique
- **Statut :** **répondu avec limites**
- **Confiance :** moyenne
- **Lacune résiduelle :** 139 domaines sans date ; `valid_from` n'est pas une date de première publication indépendante

</div>

<div class="reader-card">

**PIR-02**

- **Question résumée :** liens techniques et éditoriaux entre portails
- **Statut :** **répondu avec limites**
- **Confiance :** moyenne
- **Lacune résiduelle :** pas de comparaison indépendante DNS/certificats/hébergement dans le snapshot

</div>

<div class="reader-card">

**PIR-03**

- **Question résumée :** sélection, reformulation et localisation des contenus
- **Statut :** **partiel**
- **Confiance :** faible
- **Lacune résiduelle :** pas de corpus article sous licence pour tester duplication, traduction et transformation

</div>

<div class="reader-card">

**PIR-04**

- **Question résumée :** acteurs ou sources alimentant le réseau
- **Statut :** **partiel**
- **Confiance :** faible
- **Lacune résiduelle :** le contrôle opérateur n'est pas établi indépendamment ; identifiants personnels exclus

</div>

<div class="reader-card">

**PIR-05**

- **Question résumée :** chemins de dissémination hors des portails
- **Statut :** **répondu avec limites**
- **Confiance :** élevée
- **Lacune résiduelle :** un lien observé ne mesure ni audience, ni croyance, ni appartenance à un corpus d'entraînement

</div>

<div class="reader-card">

**PIR-06**

- **Question résumée :** niveau de coordination démontrable
- **Statut :** **hypothèse de travail**
- **Confiance :** faible ; H4 faible à moyenne
- **Lacune résiduelle :** pas de preuve au niveau des articles, de la propriété ou de la chaîne de commandement ; attribution étatique non établie

</div>


> **À retenir.** Le produit répond donc à la question décisionnelle sans masquer ses lacunes : la dissémination est la couche la mieux étayée ; la production éditoriale, les acteurs et la coordination restent les couches les plus incertaines.


# 3. Méthode : quatre couches complémentaires

1. **chronologie** : dates de domaines et publications institutionnelles ;
2. **graphe STIX** : structure source-modélisée et analyse de sensibilité ;
3. **dissémination** : observations Wikipedia et X dans des snapshots figés ;
4. **ACH et triangulation** : hypothèses concurrentes confrontées à des publications dont la lignée informationnelle est évaluée avant de parler d'indépendance.

STIX est un format structuré utilisé pour représenter des objets et relations. DISARM fournit un vocabulaire de techniques de manipulation de l'information. ACH (Analysis of Competing Hypotheses) évite de chercher uniquement des éléments favorables à une conclusion préférée.

# 4. Chronologie : une expansion par vagues

**Preuves et limites :** [C2-PUB-001](evidence-map.md#c2-pub-001) · [C2-PUB-002](evidence-map.md#c2-pub-002).

![Chronologie](figures/timeline.svg)

L'export VIGINUM contient **371 observations correspondant à 370 domaines distincts**. **232** observations portent une date `valid_from`, **139** restent non datées. Les concentrations annuelles datées apparaissent notamment en 2013, 2018, 2022 et 2024.

Le maximum mensuel récent du snapshot est **mars 2024 avec 31 observations**, toutes au schéma `pravda-xx[.]com`. VIGINUM décrit cette vague ; EDMO la relaie et la contextualise à partir de cette divulgation. Le décompte local reproduit l'export VIGINUM : ces trois présentations ne constituent donc pas trois observations primaires indépendantes.

Les phases 2024 tardif et 2025 sont davantage documentées par des publications ultérieures (notamment DFRLab) que par le graphe STIX figé de février 2024. Elles sont donc traitées comme **rapportées**, pas comme entièrement observées dans le même snapshot.

# 5. Structure du réseau : expliquer sans surinterpréter

**Preuves et limites :** [C2-PUB-003](evidence-map.md#c2-pub-003).

![Structure simplifiée](figures/network_explainer.svg)

Le paquet STIX figé contient **609 objets non relationnels** et **1 013 relations**. La composante principale contient **604 nœuds**.

La structure est cohérente avec une couche technique ou organisationnelle partagée, mais un graphe source-modélisé n'est pas une photographie directe du contrôle réel. Certaines relations traduisent le choix du modélisateur et doivent être testées en sensibilité.

# 6. Que devient le réseau si l’on retire certains liens ?

**Preuves et limites :** [C2-PUB-004](evidence-map.md#c2-pub-004).

![Sensibilité du graphe](figures/graph_sensitivity.svg)

| Scénario | Nœuds | Arêtes | Composante principale |
|---|---:|---:|---:|
| Modèle initial | 609 | 1 013 | 604 |
| Sans les liens des nœuds campagne | 609 | 703 | 602 |
| Sans relations `amplifies` | 609 | 709 | 305 |
| Sans relations `uses` | 609 | 668 | 560 |

Les nœuds sont les objets du modèle ; les arêtes sont leurs liens. La composante principale est le plus grand ensemble d’objets reliés. Les deux objets « campagne » restent comptés dans ce test : seuls leurs liens sont retirés.

Deux enseignements :

- le grand ensemble connecté **subsiste quand les liens des nœuds campagne sont retirés** ;
- les relations `amplifies` contribuent fortement à la connectivité du modèle, et leur retrait fragmente fortement le graphe.

Cela décrit une sensibilité de modélisation, pas une preuve de chaîne de commandement.

# 7. France et Union européenne

**Preuves et limites :** [C2-PUB-006](evidence-map.md#c2-pub-006).

![Focus France](figures/france_focus.svg)

Le ciblage français est documenté, mais la France n'est pas dominante dans la couche Wikipedia.

- domaines dont le libellé matche la France : **4 / 371** ;
- degré du canal STIX `pravda-fr[.]com` : **184** ;
- Wikipedia code `fr` : **28 / 1 932** ;
- X code langue `fr` : **94 / 2 018** ;
- X vers domaines France-compatibles : **130 / 2 018** ;
- agrégats France-compatibles : **2 / 101 profils de portails**.

Ces décomptes mesurent une présence dans le corpus, pas une audience ni une adhésion.

# 8. Dissémination Wikipedia et X

**Preuves et limites :** [C2-PUB-005](evidence-map.md#c2-pub-005).

![Langues Wikipedia](figures/wikipedia_languages.svg)

Les **1 932 observations Wikipedia**, réparties entre **44 éditions linguistiques**, se concentrent surtout en russe et ukrainien : `ru=922`, `uk=580`, devant `en=133` et `fr=28`. Le domaine `crimea-news[.]com` représente **245** observations dans le snapshot cité par les analyses publiques.

Sur X, le snapshot contient **2 018 observations**. Un post ou un lien établit une présence dans la collecte ; il ne permet pas de conclure au nombre de personnes exposées, à leur croyance ou à un effet causal.

# 9. Techniques et narratifs source-modélisés

Le catalogue source-modélisé retient **21 techniques DISARM**, parmi lesquelles la réutilisation de contenu existant, le copypasta, l'établissement de faux sites d'information, la création de contenu localisé et l'optimisation pour les moteurs de recherche.

Trois narratifs apparaissent dans le modèle : justifier l'« opération militaire spéciale », dénigrer l'Ukraine et critiquer l'« Occident collectif ».

Ces étiquettes sont utiles pour structurer la lecture, mais elles doivent rester rattachées à leur source de modélisation. Le casebook n'infère pas une intention individuelle à partir d'une technique DISARM isolée.

# 10. Hypothèses concurrentes

![Hypothèses ACH](figures/ach_hypotheses.svg)

<div class="reader-card">

**H1 - coordination centralisée**

- **Évaluation :** compatible avec certains objets, mais pas de preuve de contrôle
- **Confiance :** faible

</div>

<div class="reader-card">

**H2 - fournisseur / infrastructure partagée**

- **Évaluation :** compatible avec les éléments TigerWeb et infrastructure
- **Confiance :** faible

</div>

<div class="reader-card">

**H3 - agrégation indépendante**

- **Évaluation :** compatible avec l'hétérogénéité observée ; elle ne peut pas être rejetée à partir des données publiques. La composante géante et la vague `pravda-*` réduisent toutefois son pouvoir explicatif
- **Confiance :** faible

</div>

<div class="reader-card">

**H4 - modèle hybride**

- **Évaluation :** **meilleure hypothèse de travail**
- **Confiance :** **faible à moyenne**

</div>


H4 signifie seulement que **structure partagée et variations locales coexistent dans le corpus**. Elle n'est pas une attribution.

# 11. La question LLM : « grooming » ou vides informationnels ?

American Sunlight Project et NewsGuard interprètent le faible trafic humain combiné à un fort volume de publication comme une stratégie visant les systèmes d'IA. Une publication académique ultérieure propose une explication concurrente : certaines citations de chatbots peuvent refléter des **vides informationnels** plutôt qu'une manipulation démontrée des modèles.

Le casebook conserve ces lectures concurrentes. Il ne possède pas les données nécessaires pour établir l'appartenance des contenus aux corpus d'entraînement, ni pour démontrer un empoisonnement causal.

> **Ce que cela change.** Lorsqu'un modèle cite un domaine de ce réseau, la réponse doit être corroborée par des sources indépendantes. La citation constitue un signal de qualité de source, pas une preuve du mécanisme qui l'a produite.

# 12. Portal Kombat n'est pas automatiquement « False Facade »

L'EEAS décrit séparément l'opération **False Facade**, fondée sur des sites imitant des médias occidentaux. Le réseau Pravda a pu amplifier certains contenus associés, mais aucun ensemble local du casebook n'autorise à fusionner les deux dispositifs en une seule entité analytique.

Conserver des frontières entre opérations adjacentes évite d'étendre artificiellement les preuves de l'une à l'autre.

# 13. Ce qui est établi - et ce qui ne l'est pas

| Établi / observable | Non démontré |
|---|---|
| 371 observations correspondant à 370 domaines distincts dans le snapshot | contrôle éditorial centralisé |
| structure STIX fortement connectée | chaîne de commandement réelle |
| expansion de mars 2024 décrite par VIGINUM, contextualisée par EDMO et recomptée dans le même export | attribution étatique par ce casebook |
| visibilité Wikipedia/X | audience, croyance ou effet électoral |
| agrégation automatisée rapportée dans une étude commune DFRLab/CheckFirst et reproduite depuis les mêmes snapshots | empoisonnement démontré des modèles d'IA |
| présence France/UE | effet causal sur l'opinion française |

# 14. Recommandations conditionnelles

Ces actions s’appuient sur [C2-PUB-007](evidence-map.md#c2-pub-007) (hypothèse de travail) et [C2-PUB-008](evidence-map.md#c2-pub-008) (effets non démontrés) dans la [carte des preuves](evidence-map.md).

## 14.1 Tenir une liste défangée de domaines pour la veille

La liste sert à la qualification de sources et au suivi des nouvelles vagues. Elle ne constitue pas une liste de blocage automatique.

## 14.2 Surveiller les reprises Wikipedia

Une hausse des liens peut signaler une diffusion ou un mécanisme de laundering informationnel. Elle ne mesure pas l'audience.

## 14.3 Traiter les citations par les LLM comme un signal de fiabilité insuffisante

Lorsqu'une réponse de modèle cite un domaine du réseau, exiger une corroboration indépendante. Ne pas transformer ce constat en preuve de « grooming ».

## 14.4 Ne pas déduire un impact social d'un volume de publication

Le volume décrit une capacité de production ou d'agrégation. Pour mesurer un impact, il faudrait des données d'audience, d'exposition, de croyance ou de comportement adaptées.

# 15. Limites

- snapshot figé au **27 août 2026** pour les artefacts locaux ;
- pas de corpus article sous licence permettant une analyse éditoriale exhaustive ;
- pas d'historique DNS, certificats ou WHOIS collecté indépendamment ;
- **139 domaines sans date** ;
- pas de mesure d'audience, de croyance ou d'effet électoral ;
- pas de test d'appartenance aux corpus d'entraînement des LLM ;
- données Wikipedia/X publiées uniquement sous forme de métriques dérivées ;
- personnes privées et e-mails masqués dans les sorties publiques.

# 16. Reproductibilité et droits

Le tableau `data/key_metrics.csv` publie seulement des métriques dérivées. Les rapports et corpus amont VIGINUM, CheckFirst, DFRLab, EDMO, EEAS, ASP, NewsGuard et Harvard restent accessibles à leurs adresses d'origine.

La revue canonique de licence applique une règle prudente : **URL publique ≠ droit de redistribution intégrale**. Les fichiers source `review-required` ou narratifs `link-only` ne sont pas copiés ici.

# 17. Glossaire

**OSINT** : renseignement en sources ouvertes.  
**FIMI** : Foreign Information Manipulation and Interference - manipulation et ingérence informationnelles étrangères.  
**STIX** : format structuré pour représenter des objets et relations liés à des menaces ou campagnes.  
**DISARM** : cadre décrivant des tactiques et techniques de manipulation de l'information.  
**ACH** : méthode d'analyse d'hypothèses concurrentes.  
**Défanger** : modifier l'écriture d'un domaine ou d'une URL pour éviter un clic accidentel.  
**LLM** : grand modèle de langage.

# 18. Sources sélectionnées

Le Case 02 privilégie les liens vers les publications et dépôts d'origine. Les corpus dont les droits amont sont incertains ne sont pas recopiés dans cette édition. La liste complète, avec la règle de traitement, se trouve dans [sources.md](sources.md).

1. [S-008 — VIGINUM, export public de domaines Portal Kombat](https://raw.githubusercontent.com/VIGINUM-FR/Rapports-Techniques/main/202402%20-%20Portal%20Kombat/20241227_SGDSN_VIGINUM_NP_TLP-CLEAR_Portal-Kombat-domains.csv) - chronologie et décompte des observations de domaines.
2. [S-031 — VIGINUM, paquet STIX figé](https://raw.githubusercontent.com/VIGINUM-FR/Rapports-Techniques/main/202402%20-%20Portal%20Kombat/20240212_VIGINUM_TLP%20CLEAR_Portal%20Kombat%20A%20structured%20and%20coordinated%20pro-Russian%20propaganda%20network_full.json) - structure STIX analysée localement.
3. [S-001 — VIGINUM, rapport Portal Kombat partie 1](https://www.sgdsn.gouv.fr/files/files/20240212_NP_SGDSN_VIGINUM_PORTAL-KOMBAT-NETWORK_ENG_VF.pdf) - caractérisation initiale.
4. [S-003 — VIGINUM, rapport Portal Kombat partie 3](https://www.sgdsn.gouv.fr/files/files/Publications/20240428_NP_SGDSN_VIGINUM_PORTAL-KOMBAT-NETWORK-REPORT_NEW%20DOMAIN%20NAME_%28PART3%29_ENG_VF.pdf) - expansion paneuropéenne de 2024.
5. [S-010 — CheckFirst, dépôt pravda-network](https://github.com/CheckFirstHQ/pravda-network) - agrégats publics et travaux de recherche.
6. [S-011 — CheckFirst, données de dissémination](https://github.com/CheckFirstHQ/pravda-network-dissemination-data) - source amont des métriques dérivées Wikipedia/X.
7. [S-024 — EDMO, expansion du réseau Pravda dans l'UE](https://edmo.eu/publications/russian-disinformation-network-pravda-grew-bigger-in-the-eu-even-after-its-uncovering) - contextualisation secondaire de la divulgation VIGINUM, pas observation primaire indépendante.
8. [S-015 — DFRLab, expansion mondiale](https://dfrlab.org/2025/02/24/russia-pravda-network-expands-worldwide) - phases ultérieures et contexte international.
9. [S-016 — DFRLab, Wikipedia, LLM et X](https://dfrlab.org/2025/03/12/pravda-network-wikipedia-llm-x) - publication de l'étude commune DFRLab/CheckFirst.
10. [S-030 — CheckFirst, résumé de la même étude](https://checkfirst.network/pravda-network-worldwide-expansion-and-llm-wikipedia-pollution/) - seconde publication de la même lignée informationnelle, pas corroboration indépendante.
11. [S-025/S-026 — EEAS / EUvsDisinfo, False Facade](https://euvsdisinfo.eu/building-a-false-facade) - opération adjacente conservée séparée analytiquement.
12. [S-027 — American Sunlight Project, rapport sur le « LLM grooming »](https://americansunlight.org/s/PK-Report.pdf) - hypothèse de ciblage des systèmes d'IA.
13. [S-029 — Harvard Misinformation Review, « grooming » ou vides informationnels ?](https://misinforeview.hks.harvard.edu/article/llms-grooming-or-data-voids-llm-powered-chatbot-references-to-kremlin-disinformation-reflect-information-gaps-not-manipulation) - explication concurrente limitée au mécanisme de citation par les modèles ; elle ne contredit pas la structure du réseau.

La table [provenance.csv](provenance.csv) distingue ces lignées publication par publication. Elle empêche de compter une republication ou le recomptage d'un même snapshot comme une nouvelle source indépendante.

> **Transparence IA.** L'IA générative a pu assister la structuration éditoriale et technique de cette édition. Les sources, chiffres, jugements et décisions de publication restent soumis à validation humaine. Voir [AI_TRANSPARENCY.md](../../AI_TRANSPARENCY.md) à la racine du dépôt.
