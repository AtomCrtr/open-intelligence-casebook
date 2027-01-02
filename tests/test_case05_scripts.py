"""Scripts du cas 05 exécutés sur des données entièrement fabriquées : aucune capture tierce."""
import csv
import json
import re
import struct
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parents[1] / "cases" / "case-05-netsupport" / "scripts"
PC, OTHER, DC, C2 = "10.2.28.50", "10.2.28.60", "10.2.28.2", "198.51.100.7"
PC_MAC, DC_MAC = bytes.fromhex("020000000001"), bytes.fromhex("020000000002")


def run(script, cwd, *args):
    return subprocess.run([sys.executable, "-X", "utf8", str(SCRIPTS / script), *args],
                          cwd=cwd, capture_output=True, text=True, encoding="utf-8", timeout=60)


PERSON = "Alice <Exemple> & Cie"
TIMELINE = """heure_utc,phase,evenement,preuve,statut
1970-01-01 00:14:50.000,Capture,Premier paquet de la capture,"capture, paquet 1",fait
1970-01-01 00:15:00.000,Identité,Début de l'échange DHCP de PC-TEST.example (02:00:00:00:00:01) pour l'adresse 10.2.28.50,dhcp.log,fait
1970-01-01 00:15:50.000,Identité,Authentification Kerberos réussie du compte alice,kerberos.log,fait
1970-01-01 00:15:50.100,Identité,L'annuaire associe alice à Alice <Exemple> & Cie,"capture, paquet 7",fait
1970-01-01 00:16:00.000,Contexte,Partage réseau ouvert : \\\\DC\\partage,smb_mapping.log,fait
1970-01-01 00:16:39.000,Contexte,"Résolution DNS de contexte.example, juste avant celle du serveur de contrôle",dns.log,fait ; lien non établi
1970-01-01 00:16:40.200,Contrôle,controle[.]example est résolu en 198.51.100[.]7,dns.log,fait
1970-01-01 00:16:40.500,Contrôle,Connexion de 10.2.28.50 vers 198.51.100[.]7:443,conn.log,fait
1970-01-01 00:16:41.000,Contrôle,"Première requête NetSupport dans cette connexion, en HTTP non chiffré sur le port 443",http.log,fait
1970-01-01 00:18:01.000,Contexte,Partage réseau ouvert : \\\\DC\\tardif,smb_mapping.log,fait
1970-01-01 00:20:21.000,Contrôle,Dernière des 4 requêtes HTTP de cette même connexion ; intervalle médian 60.0 s,http.log,fait
1970-01-01 02:46:40.000,Capture,"Dernier paquet de la capture ; connexion de contrôle encore ouverte","capture, paquet 99, et conn.log",fait
"""


def fake_logs():
    """Le poste étudié (PC), un autre poste (OTHER) et des leurres que le script doit écarter."""
    def conn(uid, ts, port, host=PC):
        return {"uid": uid, "ts": ts, "duration": 400.0, "id.orig_h": host, "id.orig_p": port, "id.resp_h": C2, "id.resp_p": 443,
                "orig_bytes": 300, "resp_bytes": 20, "conn_state": "S1", "community_id": "1:partage"}

    def auth(ts, client, success=True, host=PC):
        return {"ts": ts, "client": f"{client}/EXAMPLE", "request_type": "AS", "success": success, "id.orig_h": host}

    return {
        # Deux connexions partagent le même Community ID (port réutilisé) : seule l'heure les distingue.
        "conn": [conn("C1", 1000.5, 50000), conn("C2", 9000.5, 50000), conn("C3", 1000.5, 50000, OTHER)],
        "dhcp": [{"ts": 890.0, "mac": "02:00:00:00:00:09", "client_fqdn": "AUTRE.example", "assigned_addr": OTHER},
                 {"ts": 900.0, "mac": "02:00:00:00:00:01", "client_fqdn": "PC-TEST.example", "assigned_addr": PC}],
        "kerberos": [auth(910.0, "bob", host=OTHER), auth(920.0, "PC-TEST$"), auth(930.0, "echec", success=False), auth(950.0, "alice"),
                     {**auth(915.0, "service"), "request_type": "TGS"}],
        # Un autre poste résout un autre nom vers le même serveur, avant le poste étudié.
        "dns": [{"ts": 940.0, "id.orig_h": OTHER, "query": "autre.example", "answers": [C2]},
                {"ts": 999.0, "id.orig_h": PC, "query": "contexte.example", "answers": ["203.0.113.9"]},
                {"ts": 1000.2, "id.orig_h": PC, "query": "controle.example", "answers": [C2]},
                {"ts": 1000.4, "id.orig_h": OTHER, "query": "autre.example", "answers": [C2]}],
        # Intervalles de 60, 60 et 100 s ; la requête de C2 appartient à une autre connexion.
        "http": [{"ts": ts, "uid": uid} for ts, uid in ((1121.0, "C1"), (1001.0, "C1"), (1061.0, "C1"), (1221.0, "C1"), (9001.0, "C2"))],
        "ssl": [{"id.orig_h": PC, "id.resp_h": "203.0.113.9", "cert_chain_fps": ["ab" * 32]}],
        "x509": [{"fingerprint": "ab" * 32, "certificate.subject": "CN=site.example"}],
        "smb_mapping": [{"ts": 1081.0, "id.orig_h": PC, "path": "\\\\DC\\tardif"}, {"ts": 960.0, "id.orig_h": PC, "path": "\\\\DC\\partage"},
                        {"ts": 961.0, "id.orig_h": OTHER, "path": "\\\\DC\\autre"}, {"ts": 962.0, "id.orig_h": PC, "path": "\\\\DC\\IPC$"}],
    }


def fake_alert(**changes):
    alert = {"event_type": "alert", "timestamp": "1970-01-01T00:16:41+0000", "community_id": "1:partage", "proto": "TCP",
             "src_ip": PC, "src_port": 50000, "dest_ip": C2, "dest_port": 443,
             "flow": {"start": "1970-01-01T00:16:40.500000+0000"},
             "alert": {"signature_id": 1, "signature": "TEST NetSupport"}} | changes
    return {key: value for key, value in alert.items() if value is not None}


def fake_identity():
    def reply(client, account, name):
        return {"ts": 950.1, "packet": 7, "client": client, "account": account, "name": name}

    return {"packets": 99, "first": 890.0, "last": 10000.0, "macs": {PC: {"02:00:00:00:00:01": 9}},
            "samr": [reply(OTHER, "alice", "Autre Poste"), reply(PC, "bob", "Autre Compte"), reply(PC, "Alice", PERSON)]}


def build(tmp_path, logs=None, alerts=None, identity=None):
    (tmp_path / "logs/zeek").mkdir(parents=True, exist_ok=True)
    (tmp_path / "logs/suricata").mkdir(exist_ok=True)
    for name, records in (logs or fake_logs()).items():
        (tmp_path / f"logs/zeek/{name}.log").write_text("\n".join(map(json.dumps, records)), encoding="utf-8")
    (tmp_path / "logs/suricata/eve.json").write_text("\n".join(map(json.dumps, alerts or [fake_alert()])), encoding="utf-8")
    (tmp_path / "logs/identity.json").write_text(json.dumps(identity or fake_identity()), encoding="utf-8")
    return run("build.py", tmp_path)


def test_timeline_and_diagram_describe_only_the_studied_host(tmp_path):
    ping = fake_alert(proto="ICMP", src_port=None, dest_port=None, community_id="1:icmp")
    result = build(tmp_path, alerts=[fake_alert(), ping])
    assert result.returncode == 0, result.stderr
    assert "Jointure : 1 alertes, chacune rattachée à une seule connexion Zeek ; 1 sans ports" in result.stdout
    timeline = (tmp_path / "resultats/chronologie.csv").read_text(encoding="utf-8")
    assert list(csv.reader(timeline.splitlines())) == list(csv.reader(TIMELINE.splitlines()))
    diagram = (tmp_path / "resultats/graphe.svg").read_text(encoding="utf-8")
    words = [node.text for node in ET.fromstring(diagram).iter("{http://www.w3.org/2000/svg}text")]
    assert {PERSON, "alice", "PC-TEST", "contexte.example", "4 requêtes", "1 alertes, 1 règles"} <= set(words)
    # Pointillé : deux cadres (personne au clavier, site au rôle inconnu) et la seule relation non établie.
    assert len(re.findall(r"<rect[^>]*stroke-dasharray", diagram)) == 2
    assert len(re.findall(r"<path[^>]*stroke-dasharray", diagram)) == 1
    for published in (timeline, diagram):
        assert C2 not in published and "controle.example" not in published
    # 840 unités de large pour environ 499 points sur la page A4 : 14 unités donnent au moins 8 points.
    assert float(re.search(r'viewBox="0 0 (\d+)', diagram)[1]) <= 840
    assert min(map(float, re.findall(r'font-size="([\d.]+)"', diagram))) >= 14


@pytest.mark.parametrize("change, message", [
    ({"community_id": "1:inconnu"}, "0 connexion Zeek correspondante"),
    ({"src_port": 50001}, "0 connexion Zeek correspondante"),
    ({"flow": {"start": "1970-01-01T01:00:00.000000+0000"}}, "0 connexion Zeek correspondante"),
    ({"flow": None}, "connexion non précisée par Suricata"),
])
def test_an_alert_without_its_own_connection_stops_the_script(tmp_path, change, message):
    (tmp_path / "resultats").mkdir()
    (tmp_path / "resultats/chronologie.csv").write_text("ancien résultat", encoding="utf-8")
    result = build(tmp_path, alerts=[fake_alert(), fake_alert(**change)])
    assert result.returncode != 0 and message in result.stderr
    assert not (tmp_path / "resultats/chronologie.csv").exists()


def without(log, keep):
    return {"logs": {**fake_logs(), log: [r for r in fake_logs()[log] if keep(r)]}}


@pytest.mark.parametrize("data, message", [
    ({"alerts": [fake_alert(), fake_alert(flow={"start": "1970-01-01T02:30:00.500000+0000"})]}, "2 connexion(s) NetSupport"),
    ({"identity": {**fake_identity(), "macs": {PC: {"02:00:00:00:00:01": 9, "02:00:00:00:00:02": 1}}}}, "ne correspond pas aux trames"),
    ({"identity": {**fake_identity(), "samr": fake_identity()["samr"][:2]}}, "Nom associé au compte alice : introuvable"),
    (without("kerberos", lambda r: not r["client"].startswith("alice")), "Authentification d'un compte utilisateur : introuvable"),
    (without("dns", lambda r: r["id.orig_h"] == OTHER or r["ts"] < 1000), "Domaine du serveur de contrôle : introuvable"),
    (without("http", lambda r: r["ts"] in (1001.0, 9001.0)), "1 requête HTTP"),
], ids=["deux serveurs", "deux MAC", "nom absent", "compte absent", "domaine absent", "une seule requête"])
def test_missing_or_ambiguous_evidence_stops_the_script(tmp_path, data, message):
    result = build(tmp_path, **data)
    assert result.returncode != 0 and message in result.stderr and "Traceback" not in result.stderr
    assert not list((tmp_path / "resultats").iterdir())


def smb_packet(ts, reply, pdu):
    smb = bytearray(64 + (48 if reply else 56))
    smb[:4], smb[12:14], smb[16] = b"\xfeSMB", b"\x0b\0", reply
    struct.pack_into("<II", smb, 64 + (32 if reply else 24), len(smb), len(pdu))
    smb += pdu
    payload = len(smb).to_bytes(4, "big") + smb
    ends, ports, macs = ((DC, PC), (445, 50001), PC_MAC + DC_MAC) if reply else ((PC, DC), (50001, 445), DC_MAC + PC_MAC)
    ip = struct.pack(">BBHHHBBH", 0x45, 0, 40 + len(payload), 0, 0, 64, 6, 0) + b"".join(bytes(map(int, a.split("."))) for a in ends)
    return record(ts, macs + b"\x08\0" + ip + struct.pack(">HHIIBBHHH", *ports, 0, 0, 0x50, 0x18, 0, 0, 0) + payload)


def record(ts, frame):
    return struct.pack("<IIII", int(ts), round(ts % 1 * 1e6), len(frame), len(frame)) + frame


def rpc(kind, call_id, body, flags=3):
    return struct.pack("<BBBBIHHIIHH", 5, 0, kind, flags, 16, 24 + len(body), 0, call_id, len(body), 0, 36 if kind == 0 else 0) + body


def user_info(*texts, level=21):
    """Réponse SAMR fabriquée : partie fixe de 336 octets, puis textes alignés sur 8 octets."""
    stub = bytearray(336)
    struct.pack_into("<H", stub, 8, level)
    for i, value in enumerate(texts):
        raw = value.encode("utf-16-le")
        struct.pack_into("<HHxxxxQ", stub, 64 + 16 * i, len(raw), len(raw), 0x20000)
        stub += struct.pack("<QQQ", len(value), 0, len(value)) + raw
        stub += bytes(-len(stub) % 8)
    return bytes(stub)


@pytest.mark.parametrize("call_id, flags, reply, name", [
    (4, 3, user_info("alice", "Alice Exemple", "\\\\DC\\home"), "Alice Exemple"),
    (4, 3, user_info("alice", "Alice\u00a0Exemple", "\\\\DC\\home"), "Alice\u00a0Exemple"),
    (4, 3, user_info("alice", "X", "\\\\DC\\home"), "X"),
    (4, 3, user_info("alice", "", "\\\\DC\\home"), None),
    (4, 3, user_info("alice", "Alice\x00Exemple"), None),
    (4, 3, user_info("alice", "Alice Exemple", level=5), None),
    (4, 3, user_info("alice", "Alice Exemple")[:-8], None),
    (5, 3, user_info("alice", "Alice Exemple"), None),
    (4, 1, user_info("alice", "Alice Exemple"), None),
], ids=["nom lu", "espace insécable", "une lettre", "nom vide", "caractère nul", "autre format", "nom tronqué", "autre appel", "réponse fragmentée"])
def test_samr_name_comes_from_its_own_field_in_the_matching_reply(tmp_path, call_id, flags, reply, name):
    (tmp_path / "zeek").mkdir()
    (tmp_path / "zeek/dce_rpc.log").write_text(json.dumps({
        "ts": 950.1, "operation": "SamrQueryInformationUser", "id.orig_h": PC, "id.orig_p": 50001, "id.resp_h": DC, "id.resp_p": 445}), encoding="utf-8")
    (tmp_path / "test.pcap").write_bytes(
        b"\xd4\xc3\xb2\xa1" + bytes(20)
        + smb_packet(950.1, 0, rpc(0, 4, bytes(20)))
        + smb_packet(950.2, 1, rpc(2, call_id, reply, flags))
        + record(960.5, DC_MAC + PC_MAC + b"\x08\x06" + bytes(28)))  # trame ARP : la capture finit ici
    result = run("extract_identity.py", tmp_path, "test.pcap", "zeek", "identity.json")
    assert (result.returncode == 0) is (name is not None), result.stderr
    assert (tmp_path / "identity.json").exists() is (name is not None)
    if name:
        found = json.loads((tmp_path / "identity.json").read_text(encoding="utf-8"))
        assert (found["packets"], found["first"], found["last"]) == (3, 950.1, 960.5)
        assert found["macs"] == {PC: {PC_MAC.hex(":"): 1}, DC: {DC_MAC.hex(":"): 1}}
        reply = found["samr"][0]
        assert (reply["account"], reply["name"], reply["client"]) == ("alice", name, PC)
        assert (reply["request_packet"], reply["packet"]) == (1, 2)
