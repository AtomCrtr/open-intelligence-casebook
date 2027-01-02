# Sources - Case 05

Toutes les sources sont **link-only** : ni la capture, ni le corrigé, ni les règles de détection ne sont redistribués. Consultation le **2027-01-01**.

| ID | Source | Type | Utilisation | Lien |
|---|---|---|---|---|
| S-001 | Malware-Traffic-Analysis.net, « Easy as 123 » | énoncé d’exercice | question et contexte | [lien](https://www.malware-traffic-analysis.net/2026/02/28/index.html) |
| S-002 | Capture `2026-02-28-traffic-analysis-exercise.pcap` | donnée primaire de l’exercice | toutes les observations | [page de l’exercice](https://www.malware-traffic-analysis.net/2026/02/28/index.html) |
| S-003 | Corrigé de l’auteur | document de contrôle | comparaison finale | [lien](https://www.malware-traffic-analysis.net/2026/02/28/page2.html) |
| S-004 | Règles ET Open, version du 1er janvier 2027 | règles de détection, SHA-256 du jeu `170bdef907a3d14f396636e4930297b53c6e291bdc3eceab3463a7b4e41dbc9b` | alertes Suricata : règles 2035892, 2035895 et 2013926 | [lien](https://rules.emergingthreats.net/open/) |
| S-005 | Unit 42, campagne NetSupport de 2020 | analyse fournisseur | caractère générique de `/fakeurl.htm` | [lien](https://unit42.paloaltonetworks.com/cortex-xdr-detects-netsupport-manager-rat-campaign) |
| S-006 | Pen Test Partners, étude du protocole NetSupport | analyse technique | caractère générique de `/fakeurl.htm` | [lien](https://pentestpartners.com/security-blog/how-to-reverse-engineer-a-protocol) |
| S-007 | MITRE ATT&CK, T1219.002, T1071.001 et T1571 | référentiel | noms des techniques | [lien](https://attack.mitre.org/techniques/T1219/002/) |

S-005 et S-006 ont été lues intégralement par l’assistant. Leurs exemples montrent le même chemin, le même `User-Agent` et les mêmes commandes, avec d’autres serveurs.
