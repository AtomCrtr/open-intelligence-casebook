# Refaire l’analyse NetSupport

Ce parcours repart de la capture publique et reconstruit la [chronologie](data/chronologie.csv) et le [graphe](figures/graphe.svg). Il demande Docker (environ 1,4 Go d’images) et Python 3.11 ou plus récent, sauf 3.14.1, que NetworkX refuse.

**Précaution.** La capture est un exercice sur un logiciel malveillant. Elle reste dans un volume Docker : ne pas l’ouvrir ni en extraire des fichiers sous Windows.

Depuis la racine du dépôt, dans PowerShell, préparer un dossier de travail hors du dépôt :

```powershell
$cas = (Resolve-Path cases\case-05-netsupport).Path
mkdir -Force ..\netsupport-travail\logs\zeek, ..\netsupport-travail\logs\suricata
cd ..\netsupport-travail
python -m venv .venv
.venv\Scripts\python.exe -m pip install duckdb==2.0.1 networkx==3.6.1
$pcap = "/evidence/2026-02-28-traffic-analysis-exercise.pcap"
$zeek = "zeek/zeek:9.0.2@sha256:3e411089767bdcb3c5e6c07c1326d8bbad95a7a5515c7fc345ca48373ca66366"
$suricata = "jasonish/suricata:8.0.9@sha256:d9c4e269b2b461f7dad9a4a69ca5d94e41abaa05524e48e2aac3f837b1a169e4"
```

## 1. Télécharger

Cette étape et l’installation Python ci-dessus utilisent le réseau. La suite n’en a pas besoin.

```powershell
docker run --rm -v casebook_evidence:/evidence -w /evidence --entrypoint curl $suricata -fsSLO https://www.malware-traffic-analysis.net/2026/02/28/2026-02-28-traffic-analysis-exercise.pcap.zip
docker run --rm -v casebook_rules:/var/lib/suricata --entrypoint suricata-update $suricata
docker pull $zeek
```

## 2. Ouvrir la capture

Le mot de passe de l’archive est expliqué sur la [page « About » du site](https://www.malware-traffic-analysis.net/about.html). Le script s’arrête si une empreinte diffère.

```powershell
$env:ZIP_PASSWORD = Read-Host "Mot de passe de l'archive"
docker run --rm --network none -e ZIP_PASSWORD -v casebook_evidence:/evidence -v "${cas}\scripts:/scripts:ro" --entrypoint python3 $suricata -I /scripts/extract_capture.py /evidence
```

## 3. Analyser sans accès réseau

```powershell
docker run --rm --network none -v casebook_evidence:/evidence:ro -v "${PWD}\logs\zeek:/out" -w /out $zeek zeek -C -r $pcap local policy/tuning/json-logs.zeek policy/protocols/conn/community-id-logging.zeek 'Site::local_nets+={10.2.28.0/24}'

docker run --rm --network none -v casebook_evidence:/evidence:ro -v casebook_rules:/var/lib/suricata:ro -v "${PWD}\logs\suricata:/out" --entrypoint suricata $suricata -r $pcap -l /out -k none --set outputs.1.eve-log.community-id=true --set outputs.1.eve-log.append=no --set 'vars.address-groups.HOME_NET=[10.2.28.0/24]'

docker run --rm --network none -v casebook_evidence:/evidence:ro -v "${cas}\scripts:/scripts:ro" -v "${PWD}:/work" -w /work --entrypoint python3 $suricata -I /scripts/extract_identity.py $pcap logs/zeek logs/identity.json

.venv\Scripts\python.exe -X utf8 "$cas\scripts\build.py"
```

L’option `append=no` évite que Suricata ajoute ses alertes à celles d’un passage précédent.

## 4. Comparer

Chaque ligne doit afficher `True`.

```powershell
(Get-FileHash resultats\chronologie.csv).Hash -eq (Get-FileHash "$cas\data\chronologie.csv").Hash
(Get-FileHash resultats\graphe.svg).Hash -eq (Get-FileHash "$cas\figures\graphe.svg").Hash
```

## Limites

- **Les images sont figées par leur empreinte, pas les règles ET Open.** Elles changent chaque jour et l’ancienne version n’est pas archivée ici. Le jeu utilisé a pour SHA-256 `170bdef907a3d14f396636e4930297b53c6e291bdc3eceab3463a7b4e41dbc9b`. Avec un autre jeu, le nombre d’alertes affiché dans le graphe peut différer, et le second contrôle afficher `False`.
- Le script est conçu pour cette capture. Il s’arrête s’il trouve plusieurs connexions NetSupport, une alerte TCP ou UDP sans connexion Zeek unique, ou une réponse d’annuaire incomplète ou sans nom lisible. Les alertes sans ports, comme ICMP, sont comptées à part.
- Les [tests des scripts](../../tests/test_case05_scripts.py) utilisent des données fabriquées. Ils couvrent la jointure, l’identité, les heures, la neutralisation des adresses et les arrêts prévus. Ils ne vérifient ni la capture, ni toutes les variantes possibles d’une autre capture.
- `resultats/graphe.graphml`, le graphe complet (272 éléments, 416 liens), s’ouvre dans Gephi. Il contient les adresses malveillantes sans neutralisation. L’ordre de ses lignes varie d’une exécution à l’autre, pas son contenu.
