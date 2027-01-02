<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.svg">
  <img src="assets/banner.svg" alt="" width="100%">
</picture>

# Open Intelligence Casebook

Quatre études en sources ouvertes et un exercice d’investigation réseau, en français. Chaque étude pose une question, explique ce que les sources permettent d'établir et indique ce qui reste incertain.

Pour une première visite, le guide présente les sujets et le vocabulaire en quelques minutes. Pour une étude précise, le catalogue donne accès à sa synthèse, à son PDF et à sa carte des preuves.

[Guide de lecture](READING_GUIDE.md) · [Guide PDF](READING_GUIDE.pdf) · [Catalogue des études](#les-casebooks) · [Vérifier l’édition](publication/README.md)

## Les casebooks

### 01 — Titane

Que révèlent les importations sur la dépendance européenne au titane ?

[Synthèse](cases/case-01-titanium/README.md#en-deux-minutes) · [Rapport](cases/case-01-titanium/report.md) · [PDF](cases/case-01-titanium/report.pdf) · [Preuves](cases/case-01-titanium/evidence-map.md)

### 02 — Portal Kombat

Que permettent d'établir les liens entre les sites du réseau Pravda ?

[Synthèse](cases/case-02-portal-kombat/README.md#en-deux-minutes) · [Rapport](cases/case-02-portal-kombat/report.md) · [PDF](cases/case-02-portal-kombat/report.pdf) · [Preuves](cases/case-02-portal-kombat/evidence-map.md)

### 03 — GNSS

Que documentent les sources sur les perturbations de la navigation aérienne ?

[Synthèse](cases/case-03-gnss-interference/README.md#en-deux-minutes) · [Rapport](cases/case-03-gnss-interference/report.md) · [PDF](cases/case-03-gnss-interference/report.pdf) · [Preuves](cases/case-03-gnss-interference/evidence-map.md)

### 04 — XZ Utils

Comment la compromission du logiciel a-t-elle été découverte et circonscrite ?

[Synthèse](cases/case-04-xz-utils/README.md#en-deux-minutes) · [Rapport](cases/case-04-xz-utils/report.md) · [PDF](cases/case-04-xz-utils/report.pdf) · [Preuves](cases/case-04-xz-utils/evidence-map.md)

### 05 — NetSupport (exercice)

Quel poste communique avec un serveur de contrôle à distance, et que prouve la capture réseau ?

[Synthèse](cases/case-05-netsupport/README.md#en-deux-minutes) · [Rapport](cases/case-05-netsupport/report.md) · [PDF](cases/case-05-netsupport/report.pdf) · [Preuves](cases/case-05-netsupport/evidence-map.md)

Titane porte sur les flux commerciaux. Portal Kombat étudie les liens documentés et laisse ouverte la question de leur contrôle et de leur impact. GNSS est une étude documentaire. XZ Utils retrace la compromission et conserve les questions ouvertes sur l'identité et l'exploitation réelle. NetSupport est un exercice sur une capture d'entraînement : il relie un compte à un poste, sans identifier la personne présente.

## Trois états à distinguer

- **Éditions publiées.** Les cinq rapports couvrent chacun un périmètre défini. Les dates des données figurent dans les rapports.
- **Validation technique.** Les tests de construction, de provenance et d'intégrité sont documentés dans la [checklist de publication](publication/release-checklist.md) et les [exécutions GitHub Actions](https://github.com/AtomCrtr/open-intelligence-casebook/actions/workflows/build-publication.yml).
- **Revues.** Des vérifications analytiques restent ouvertes. Les tests de compréhension avec des débutants et les essais avec un lecteur d'écran restent à faire. La [transparence IA](AI_TRANSPARENCY.md) décrit les contributions documentées par cas.

## Méthode commune

La synthèse vient en premier. La carte des preuves permet de remonter d'une affirmation aux sources, aux transformations et à leurs limites.

![Comment lire une preuve avec Portal Kombat. L'export étudié contient 371 observations, correspondant à 370 domaines distincts. Ces deux chiffres décrivent le fichier étudié.](assets/lire-une-preuve.svg)

Consulter [l'affirmation C2-PUB-001 et ses sources](cases/case-02-portal-kombat/evidence-map.md#c2-pub-001), le [cycle analytique](methodology/analytical-cycle.md), l'[évaluation des sources](methodology/source-evaluation.md) et les [hypothèses et niveaux de confiance](methodology/confidence-and-hypotheses.md).

## Reproduire un résultat

- **Titane.** Recalculer les comparaisons de concentration sur le sous-ensemble normalisé Eurostat/Comext livré. [Parcours Titane](cases/case-01-titanium/REPRODUCE.md)
- **Portal Kombat.** Recalculer les décomptes de domaines et certaines métriques du graphe à partir de deux fichiers VIGINUM figés par commit et empreinte. [Parcours Portal Kombat](cases/case-02-portal-kombat/REPRODUCE.md)
- **NetSupport.** Repartir de la capture publique et reconstruire la chronologie et le graphe avec Zeek, Suricata et Python. [Parcours NetSupport](cases/case-05-netsupport/REPRODUCE.md)

[Guide de construction des PDF](BUILD.md) · [Empreintes SHA-256](publication/checksums.sha256) · [Manifeste public](publication/public-manifest.csv)

## Tester la lecture

Le [questionnaire débutant](BEGINNER_READING_TEST.md) est disponible [en PDF](BEGINNER_READING_TEST.pdf). Le [guide de découverte](READING_GUIDE.md#prochain-sujet-en-préparation--rotterdam) présente aussi le pilote Rotterdam, en cours : huit décisions sur dix sont codées.

## Publication responsable

Le [guide de vérification de l’édition](publication/README.md) regroupe l’inventaire, les empreintes, les droits et les contrôles de construction.

Les éditions publiques sont préparées selon les droits de redistribution et le périmètre de chaque étude. Consulter la [revue des droits](publication/rights-review.md), le [guide de contribution](CONTRIBUTING.md) et l'[avertissement](DISCLAIMER.md).

## Réutilisation

Le code original est sous licence Apache 2.0. Les textes, diagrammes et figures originaux sont sous licence CC BY 4.0. Les contenus tiers conservent leurs conditions d'origine. [Licences](LICENSE) · [Notice](NOTICE.md) · [Citation du projet](CITATION.cff)

<details>
<summary>English summary</summary>

Four French-language open-source intelligence case studies and one network forensics exercise, with executive summaries, evidence maps, source provenance and downloadable PDFs. Selected Titanium and Portal Kombat results and the NetSupport exercise can be reproduced with Python.

</details>
