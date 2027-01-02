# Vérifier l’édition publique

Cette page donne les points d’entrée de la livraison. Pour lire une étude, revenir au [catalogue](../README.md#les-casebooks).

| Besoin | Document |
|---|---|
| Connaître les fichiers livrés et leurs règles de publication | [Manifeste public](public-manifest.csv) |
| Vérifier les empreintes des données, figures et PDF couverts | [Empreintes SHA‑256](checksums.sha256) |
| Consulter les contrôles exécutés sur la livraison | [Checklist technique et engagements de publication](release-checklist.md) |
| Vérifier les droits de redistribution | [Revue des droits](rights-review.md) |
| Refaire les PDF et les contrôles | [Guide de construction](../BUILD.md) |
| Recalculer des résultats sélectionnés | [Parcours Titane](../cases/case-01-titanium/REPRODUCE.md) · [Parcours Portal Kombat](../cases/case-02-portal-kombat/REPRODUCE.md) · [Parcours NetSupport](../cases/case-05-netsupport/REPRODUCE.md) |

## Organisation des cas publiés

Chaque dossier sous [`cases/`](../cases/) expose une synthèse `README.md`, un rapport `report.md` et son PDF, ainsi qu’une carte des preuves, les sources et une table de provenance. Les dossiers Titane, Portal Kombat et NetSupport comprennent aussi un parcours de reproduction. La [méthode d’analyse](../methodology/analytical-cycle.md) explique la relation entre synthèse, preuve et confiance.

## Vérification d’une pull request

Le [workflow de vérification](../.github/workflows/verify-publication.yml) compare le manifeste aux fichiers versionnés et analyse les SVG. Il compare ensuite les fichiers proposés à leurs [empreintes](checksums.sha256), avant toute reconstruction. Ce contrôle repère un fichier qui ne correspond plus à la liste ; il ne repère pas un PDF plus ancien que son rapport si les empreintes concordent. Le manifeste versionné fixe le périmètre de la livraison. Le build l’utilise pour calculer les empreintes et vérifier les ressources déclarées. Le workflow construit enfin les documents et vérifie les tests et empreintes sur le résultat. Cette exécution a des droits de lecture sur le dépôt. Le statut technique de la checklist décrit uniquement les contrôles exécutés. La revue des droits et la décision humaine se consignent séparément pour la version examinée.
