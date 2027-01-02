# Case 05 - NetSupport : identifier un poste contrôlé à distance

**Exercice d’investigation réseau — revue personnelle à documenter.**

> **Question :** des alertes signalent un serveur NetSupport. Quel poste est concerné, quel compte l’utilisait, et que permet d’établir la capture ?

Ce dossier diffère des quatre études en sources ouvertes : il porte sur une **capture réseau d’entraînement** publiée par [Malware-Traffic-Analysis.net](https://www.malware-traffic-analysis.net/2026/02/28/index.html). L’entreprise, le compte et la personne appartiennent au scénario.

[Rapport](report.md) · [PDF](report.pdf) · [Preuves](evidence-map.md) · [Sources](sources.md) · [Provenance](provenance.csv) · [Reproduire](REPRODUCE.md)

## En deux minutes

- Le poste `DESKTOP-TEYQ2NR` (`10.2.28.88`), depuis lequel le compte `brolf` s’est authentifié, a envoyé **264 requêtes en 4 h 20** à un serveur NetSupport, dans une seule connexion. Confiance élevée.
- Le serveur et le poste **s’identifient eux-mêmes** comme NetSupport dans les échanges : la conclusion ne repose pas seulement sur une alerte.
- Les **cinq réponses demandées concordent** avec le corrigé de l’auteur.
- **L’origine de l’infection reste inconnue.** Deux hypothèses sont comparées : un programme déjà présent sur le poste, ou un fichier ouvert juste avant la connexion. La capture ne permet pas de choisir.

![Graphe d’enquête : compte brolf, associé à Becka Rolf dans l’annuaire ; poste DESKTOP-TEYQ2NR ; domaine vadusa[.]xyz ; serveur 45.131.214[.]85 ; personne au clavier inconnue](figures/graphe.svg)

## Établi / non démontré

| Établi par la capture | Non démontré |
|---|---|
| le poste, son adresse et le compte authentifié | qui était devant l’écran, et le type de session |
| une connexion durable et des requêtes régulières vers un serveur NetSupport | le contenu des échanges, et des instructions envoyées par un attaquant |
| `vadusa[.]xyz` pointe vers le serveur de contrôle | un rôle de `www.fmcsa.dot.gov` dans l’attaque |
| aucune propagation visible depuis ce poste | l’absence d’autres machines infectées |

## Ce que montre le dossier

- Une chaîne d’analyse reproductible : Zeek, Suricata, Python, DuckDB et NetworkX.
- Une preuve par réponse, avec le numéro du paquet.
- Une [erreur de datation repérée et corrigée](report.md#une-erreur-corrigée-en-cours-denquête) en comparant deux outils.

**Usage de l’IA.** L’analyse, les scripts et la rédaction ont été réalisés avec Claude. La [transparence IA](../../AI_TRANSPARENCY.md) précise ce qui reste à refaire personnellement.

[← Retour au casebook](../../README.md)
