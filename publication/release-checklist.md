# Contrôle de publication — édition publique

**État des contrôles automatiques : PASS.** Rapport produit à la fin de la construction. La revue humaine et la décision de publication se consignent séparément pour chaque édition.

## Contrôles automatiques

- [x] Traçabilité de chaque cas (`tools/check_case.py`) : `case-01-titanium`, `case-02-portal-kombat`, `case-03-gnss-interference`, `case-04-xz-utils`, `case-05-netsupport` — aucun problème.
- [x] Provenance publique : Case 01 : 8 affirmations ; Case 02 : 8 ; Case 03 : 12 ; Case 04 : 13 ; Case 05 : 10 (minimum 8 par cas, lignée informationnelle renseignée).
- [x] Case 02 : étude commune DFRLab / CheckFirst déclarée comme une seule lignée ; source S-029 bornée à C2-PUB-008.
- [x] Case 04 : aucune URL d'avatar ni section interne d'évaluation dans les fichiers publiés.
- [x] Fichiers SVG : 18 fichiers analysés sans erreur.
- [x] PDF : Case 01 (17 pages, 27 liens web), Case 02 (16 pages, 33 liens web), Case 03 (14 pages, 33 liens web), Case 04 (30 pages, 49 liens web), Case 05 (10 pages, 14 liens web), guide de lecture (8 pages, 17 liens web), test débutant (3 pages, 1 liens web) ; format A4, texte sélectionnable, titre conforme, aucun lien `file://` ni lien vers un fichier local.
- [x] Recherche de motifs interdits (`/mnt/data/`, `C:\Users\`, `file://`, `private-user-images.githubusercontent.com`) dans 57 fichiers publics : aucune occurrence.
- [x] Empreintes SHA-256 : 33 fichiers générés vérifiés (`checksums.sha256`).

## Revue humaine de l’édition

- Vérifier le périmètre du snapshot, l’historique exporté et la minimisation.
- Vérifier les droits de redistribution et l’attribution des sources. Voir la [revue des droits](rights-review.md).
- Confirmer la cohérence entre conclusions, preuves et limites, pour chaque cas.
- Contrôler l’accessibilité des documents et les mentions de licence et de transparence IA.
- Consigner la décision de publication pour la version et les empreintes examinées.

```text
TECHNICAL CHECKS: PASS
```
