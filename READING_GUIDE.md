---
title: "Comprendre le renseignement et lire les quatre études"
subtitle: "Guide de découverte — aucune connaissance technique nécessaire"
author: "Emeline Cartier — Open Intelligence Casebook"
date: "15 novembre 2026"
lang: fr-FR
reading-guide: true
---

<!-- READER_SUMMARY_START -->

# Commencer en deux minutes

**Le renseignement**, ici, est une analyse qui aide à comprendre une situation et à décider. On part d’une question, on vérifie les informations, puis on explique ce qui est établi et ce qui reste incertain.

**Les quatre cas utilisent des sources réelles.** Titane étudie des échanges commerciaux ; Portal Kombat des liens entre sites ; GNSS des documents sur la navigation aérienne ; XZ Utils une compromission logicielle. Ils montrent des compétences utiles à l’analyse, sans constituer quatre enquêtes criminelles. Un cinquième dossier, NetSupport, est un **exercice** : il analyse une capture réseau d’entraînement, avec une entreprise et une personne de scénario.

**Pour commencer**, choisissez un rapport et lisez sa synthèse juste après la couverture. Essayez ensuite d’expliquer sa question, son résultat et sa principale limite avec vos mots. Les sources et les détails permettent de vérifier votre compréhension.

**Le prochain cas en préparation** porte sur les décisions pénales publiées concernant le port de Rotterdam. Un pilote de dix décisions doit vérifier ce que l’on peut comparer. Les accusations, les faits retenus et les acquittements seront distingués. JuicyFields reste un sujet de repli.

**Pour tester la lecture**, utilisez le [questionnaire débutant](BEGINNER_READING_TEST.md). Aucun résultat de test auprès de débutants n’est encore disponible.

<!-- READER_SUMMARY_END -->


# Commencer ici

Un **casebook** est un dossier d'étude : il pose une question, rassemble des informations, compare des explications et présente une réponse avec ses limites. Ce portfolio contient quatre études publiées et un exercice d’investigation réseau, dont les revues restent ouvertes. Elles servent à apprendre et à montrer une méthode d'analyse.

**Parcours conseillé :** lire ce guide, choisir un sujet dans le tableau, puis lire l'introduction du rapport. Les sources et les tableaux détaillés permettent ensuite de vérifier le raisonnement. Chaque étude existe en Markdown, lisible sur GitHub, et en PDF, téléchargeable et imprimable.

## Les cas sont-ils finis ?

| Étude | Statut de l'édition | Ce qui reste inconnu ou hors périmètre |
|---|---|---|
| Titane | Terminée et publiée | Les données douanières ne décrivent pas directement les achats et qualifications d'un constructeur. |
| Portal Kombat | Terminée et publiée | Le contrôle du réseau et son effet sur les opinions ne sont pas démontrés par l'étude. |
| GNSS | Terminée et publiée comme étude documentaire | La couche de mesures propres à partir de trajectoires et de données GPSJAM n'a pas été réalisée. |
| XZ Utils | Terminée et publiée | L'identité réelle des auteurs et une exploitation réelle restent non établies. |
| NetSupport (exercice) | Terminé, réponses comparées au corrigé | L'origine de l'infection n'est pas visible dans la capture. |

**Terminé signifie : une réponse livrée pour une question et un périmètre définis.** Cela ne signifie pas que toutes les inconnues ont disparu, que le sujet est clos pour toujours ou que les résultats sont actualisés en continu. Les dates des données et des sources restent celles indiquées dans chaque rapport. L'harmonisation éditoriale du 14 novembre 2026 n'est pas une nouvelle collecte.

## Choisir une première lecture

| Pour comprendre… | Lire | PDF |
|---|---|---|
| Comment des chiffres deviennent une analyse utile | [Titane](cases/case-01-titanium/README.md) | [Rapport Titane](cases/case-01-titanium/report.pdf) |
| Comment étudier un réseau et vérifier ses liens | [Portal Kombat](cases/case-02-portal-kombat/README.md) | [Rapport Portal Kombat](cases/case-02-portal-kombat/report.pdf) |
| Comment raisonner quand les mesures sont incomplètes | [GNSS](cases/case-03-gnss-interference/README.md) | [Rapport GNSS](cases/case-03-gnss-interference/report.pdf) |
| Comment reconstituer une séquence à partir de sources publiques | [XZ Utils](cases/case-04-xz-utils/README.md) | [Rapport XZ Utils](cases/case-04-xz-utils/report.pdf) |
| Comment passer d'une alerte réseau à un constat vérifiable | [NetSupport](cases/case-05-netsupport/README.md) | [Rapport NetSupport](cases/case-05-netsupport/report.pdf) |

# Qu'est-ce que le renseignement ?

Dans ce guide, le **renseignement** désigne le résultat d'un travail d'analyse qui aide une personne à comprendre une situation et à décider. On part d'une question ; on évalue les informations disponibles ; on explique ce qu'elles permettent de conclure et ce qu'il faudrait encore vérifier.

Une donnée isolée peut être exacte sans répondre à la question. L'analyse lui donne un contexte, teste des explications et indique ses limites.

## Un exemple tiré de Portal Kombat

L’export étudié contient 371 observations correspondant à 370 domaines distincts. Cela décrit le fichier examiné. Ce comptage ne donne ni le nombre de lecteurs, ni leur opinion, ni l’identité du responsable du réseau. L’analyse consiste précisément à séparer ces questions et à rechercher les preuves adaptées à chacune.

| Étape | Question simple |
|---|---|
| Besoin | Quelle décision faut-il éclairer ? |
| Collecte | Quelles informations peut-on obtenir dans le périmètre autorisé ? |
| Vérification | D'où viennent-elles et sont-elles fiables pour cette question ? |
| Analyse | Quelles explications résistent aux éléments disponibles ? |
| Restitution | Que sait-on, avec quelle confiance, et que vérifier ensuite ? |
| Réévaluation | Quelle information ferait changer la conclusion ? |

## OSINT, Data et renseignement criminel

**OSINT** signifie « renseignement en sources ouvertes » : il utilise des informations publiquement accessibles. La qualité vient de leur vérification et de leur analyse. Une donnée inventée pour un exercice reste une donnée synthétique, même si elle ressemble à une page web publique.

**La Data** apporte des moyens de structurer, nettoyer et rapprocher les données. Python et SQL peuvent aider à reconstruire une chronologie ou à tester des liens. Un graphique ou un score ne suffit pas à expliquer une situation.

**Le renseignement criminel** applique l'analyse à des phénomènes et activités criminels : modes opératoires, réseaux, évolutions et priorités de vérification. Il peut éclairer des choix à long terme, l'organisation d'une réponse ou un dossier précis. Le niveau stratégique et l'appui à une enquête sont donc des usages possibles ; ils ne se résument pas à une opposition entre deux métiers.

**L'analyse criminelle judiciaire**, dont les fonctions ANACRIM évoquées dans le projet professionnel, s'exerce dans un cadre et avec des formations propres. Ce portfolio est un travail personnel d'apprentissage. Il ne confère ni qualification ANACRIM ni statut de preuve judiciaire à ses résultats.

# Lire une conclusion avec ses limites

## Les mots employés dans les rapports

| Mot | Sens dans ce portfolio |
|---|---|
| Source | Document, organisme ou jeu de données d'où vient l'information. |
| Fait observé | Élément directement présent dans les données examinées. |
| Fait rapporté | Élément décrit par une source ; le projet ne l'a pas observé directement. |
| Hypothèse | Explication possible à confronter aux éléments disponibles. |
| Jugement analytique | Conclusion argumentée, accompagnée de son périmètre et de sa confiance. |
| Confiance | Solidité de l'appui disponible pour un jugement ; ce n'est pas un pourcentage de probabilité. |
| Attribution | Identification d'un responsable ; elle exige des éléments adaptés à cette question. |
| Provenance | Chemin permettant de retrouver l'origine d'une information et ses transformations. |
| Lignée informationnelle | Origine commune de plusieurs publications : dix reprises d'un même rapport restent dépendantes de ce rapport. |
| Graphe | Représentation d'objets et de relations ; chaque lien doit avoir une justification. |

Les termes « élevée », « modérée » et « faible » expriment la confiance. Certains tableaux historiques conservent des libellés anglais (HIGH, MEDIUM, LOW) ou des appréciations intermédiaires : leur formulation d'origine est conservée. Une confiance élevée ne supprime pas les limites de périmètre.

## Trois précautions de lecture

- Une relation technique commune peut venir d'un prestataire partagé ; elle n'établit pas automatiquement un contrôle commun.
- Une information absente peut être simplement indisponible ; elle ne prouve pas que l'événement n'a pas eu lieu.
- Une étude finalisée peut conserver des hypothèses non départagées et des questions ouvertes.

## Retrouver les preuves

Dans chaque dossier, le **rapport** explique le raisonnement. La **carte des preuves** (`evidence-map.md`) relie les affirmations aux éléments utilisés. Les **sources** (`sources.md`) permettent de retrouver les publications. La **table de provenance** (`provenance.csv`) décrit leur origine et leurs dépendances. Pour XZ Utils, le registre et les extraits de citations complètent ce parcours.

Les sources tierces conservent leurs droits. Certaines sont seulement liées et ne sont pas reproduites dans le portfolio. L'[usage de l'IA](AI_TRANSPARENCY.md) est déclaré ; une réponse d'IA ne constitue pas une source.

# Prochain sujet en préparation : Rotterdam

**Statut : pilote privé en cours, huit décisions codées sur dix.** La question est : **que permettent d’établir les décisions pénales publiées entre 2019 et 2025 sur les rôles internes et les actes examinés en lien avec l’importation de cocaïne au port de Rotterdam ?** La période désigne la date des décisions, qui peut différer de celle des faits et de leur publication.

Le protocole prévoit un registre de recherche, une grille versionnée et un échantillon contrasté de dix décisions. Les condamnations, acquittements et issues mixtes sont admissibles. Chaque valeur doit renvoyer à un passage en néerlandais, à sa traduction et à la voix qui s’exprime : parquet, défense ou tribunal. Un acte retenu doit être appuyé par les faits déclarés prouvés par le tribunal.

Les [décisions publiées](https://www.rechtspraak.nl/uitspraken) et le [service Open Data officiel](https://www.rechtspraak.nl/uitspraken/open-data) constituent les sources de départ. Leur [sélection de publication](https://www.rechtspraak.nl/uitspraken/selectiecriteria) empêche d’assimiler le corpus à tous les jugements rendus ou à toute la criminalité portuaire. Une première instance ne signifie pas une décision définitive ; sans vérification des suites, le recours reste inconnu.

L’unité d’analyse sera la décision. Le graphe envisagé reliera des catégories de fonctions et d’actes, avec leurs pièces, et non des personnes réidentifiées. Les pseudonymes identiques dans deux décisions ne suffisent pas à relier des individus. Les valeurs manquantes distingueront « non précisé », « absent selon le tribunal » et « sans objet ».

Le codage humain, la vérification des traductions et le recodage de trois décisions à une semaine d’intervalle restent à réaliser. Le pilote déterminera si une comparaison structurée est possible ou si une série qualitative de cas est plus adaptée. Aucun résultat n’est annoncé à ce stade.

**Repli : JuicyFields**, sur documents publics réels, si le corpus Rotterdam ne permet pas le travail prévu. Ce choix de repli ne constitue pas une étude déjà produite.
