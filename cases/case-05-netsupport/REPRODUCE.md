# Refaire l’analyse NetSupport

Ce parcours repart de la capture publique et reconstruit la [chronologie](data/chronologie.csv) et le [graphe](figures/graphe.svg). Il demande Docker (environ 1,4 Go d’images) et Python 3.11 ou plus récent.

**Précaution.** La capture est un exercice sur un logiciel malveillant. Elle reste dans un volume Docker : ne pas l’ouvrir ni en extraire des fichiers sous Windows.

Depuis la racine du dépôt, dans PowerShell, préparer un dossier de travail hors du dépôt :

```powershell
$cas = (Resolve-Path cases\case-05-netsupport).Path
mkdir -Force ..\netsupport-travail\logs\zeek, ..\netsupport-travail\logs\suricata
cd ..\netsupport-travail
python -m venv .venv
.venv\Scripts\python.exe -m pip install duckdb==2.0.1 networkx==3.6.1
$pcap = "/evidence/2026-02-28-traffic-analysis-exercise.pcap"
```

## 1. Télécharger

Seule cette étape utilise le réseau.

```powershell
docker run --rm -v casebook_evidence:/evidence -w /evidence --entrypoint curl jasonish/suricata:8.0.9 -fsSLO https://www.malware-traffic-analysis.net/2026/02/28/2026-02-28-traffic-analysis-exercise.pcap.zip
docker run --rm -v casebook_rules:/var/lib/suricata --entrypoint suricata-update jasonish/suricata:8.0.9
docker pull zeek/zeek:9.0.2
```

## 2. Ouvrir la capture

Le mot de passe de l’archive est expliqué sur la [page « About » du site](https://www.malware-traffic-analysis.net/about.html). Le script s’arrête si une empreinte diffère.

```powershell
$env:ZIP_PASSWORD = Read-Host "Mot de passe de l'archive"
docker run --rm --network none -e ZIP_PASSWORD -v casebook_evidence:/evidence -v "${cas}\scripts:/scripts:ro" --entrypoint python3 jasonish/suricata:8.0.9 -I /scripts/extract_capture.py /evidence
```

## 3. Analyser sans accès réseau

```powershell
docker run --rm --network none -v casebook_evidence:/evidence:ro -v "${PWD}\logs\zeek:/out" -w /out zeek/zeek:9.0.2 zeek -C -r $pcap local policy/tuning/json-logs.zeek policy/protocols/conn/community-id-logging.zeek 'Site::local_nets+={10.2.28.0/24}'

docker run --rm --network none -v casebook_evidence:/evidence:ro -v casebook_rules:/var/lib/suricata:ro -v "${PWD}\logs\suricata:/out" --entrypoint suricata jasonish/suricata:8.0.9 -r $pcap -l /out -k none --set outputs.1.eve-log.community-id=true --set 'vars.address-groups.HOME_NET=[10.2.28.0/24]'

docker run --rm --network none -v casebook_evidence:/evidence:ro -v "${cas}\scripts:/scripts:ro" -v "${PWD}:/work" -w /work --entrypoint python3 jasonish/suricata:8.0.9 -I /scripts/extract_identity.py $pcap logs/zeek logs/identity.json

.venv\Scripts\python.exe -X utf8 "$cas\scripts\build.py"
```

## 4. Comparer

Chaque ligne doit afficher `True`.

```powershell
(Get-FileHash resultats\chronologie.csv).Hash -eq (Get-FileHash "$cas\data\chronologie.csv").Hash
(Get-FileHash resultats\graphe.svg).Hash -eq (Get-FileHash "$cas\figures\graphe.svg").Hash
```

## Limites

- **Les règles ET Open changent chaque jour.** Le nombre d’alertes, et donc le schéma, peuvent varier avec une version plus récente. La chronologie ne dépend des alertes que pour repérer la connexion de départ.
- Le script est conçu pour cette capture : il s’arrête s’il trouve plusieurs connexions NetSupport.
- `resultats/graphe.graphml`, le graphe complet (272 éléments, 416 liens), s’ouvre dans Gephi. L’ordre de ses lignes varie d’une exécution à l’autre, pas son contenu.
