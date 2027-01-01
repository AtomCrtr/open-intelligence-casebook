"""Scripts du cas 05 exécutés sur des données entièrement fabriquées : aucune capture tierce."""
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


def run(script, cwd, *args):
    return subprocess.run([sys.executable, "-X", "utf8", str(SCRIPTS / script), *args],
                          cwd=cwd, capture_output=True, text=True, encoding="utf-8", timeout=60)


def write_logs(tmp_path, **alert_changes):
    def conn(uid, ts, port):
        return {"uid": uid, "ts": ts, "duration": 130.0, "id.orig_h": PC, "id.orig_p": port, "id.resp_h": C2, "id.resp_p": 443,
                "orig_bytes": 300, "resp_bytes": 20, "conn_state": "S1", "community_id": "1:partage"}

    logs = {
        # Deux connexions partagent le même Community ID (port réutilisé) : seule l'heure les distingue.
        "conn": [conn("C1", 1000.5, 50000), conn("C2", 9000.5, 50000)],
        "dhcp": [{"ts": 900.0, "mac": "02:00:00:00:00:01", "client_fqdn": "PC-TEST.example", "assigned_addr": PC}],
        "kerberos": [{"ts": 950.0, "client": "alice/EXAMPLE", "request_type": "AS", "success": True, "id.orig_h": PC}],
        # Un autre poste résout un autre nom vers le même serveur, avant le poste étudié.
        "dns": [{"ts": 940.0, "id.orig_h": OTHER, "query": "autre.example", "answers": [C2]},
                {"ts": 1000.2, "id.orig_h": PC, "query": "controle.example", "answers": [C2]},
                {"ts": 1000.4, "id.orig_h": OTHER, "query": "autre.example", "answers": [C2]}],
        "http": [{"ts": 1001.0 + 60 * i, "uid": "C1"} for i in range(3)],
        "ssl": [{"id.orig_h": PC, "id.resp_h": "203.0.113.9", "cert_chain_fps": ["ab" * 32]}],
        "x509": [{"fingerprint": "ab" * 32, "certificate.subject": "CN=site.example"}],
        "smb_mapping": [{"ts": 960.0, "id.orig_h": PC, "path": "\\\\DC\\partage"}],
    }
    (tmp_path / "logs/zeek").mkdir(parents=True)
    (tmp_path / "logs/suricata").mkdir()
    for name, records in logs.items():
        (tmp_path / f"logs/zeek/{name}.log").write_text("\n".join(map(json.dumps, records)), encoding="utf-8")
    alert = {"event_type": "alert", "timestamp": "1970-01-01T00:16:41+0000", "community_id": "1:partage",
             "src_ip": PC, "src_port": 50000, "dest_ip": C2, "dest_port": 443,
             "flow": {"start": "1970-01-01T00:16:40.500000+0000"},
             "alert": {"signature_id": 1, "signature": "TEST NetSupport"}} | alert_changes
    (tmp_path / "logs/suricata/eve.json").write_text(json.dumps(alert), encoding="utf-8")
    (tmp_path / "logs/identity.json").write_text(json.dumps({
        "macs": {PC: {"02:00:00:00:00:01": 9}},
        "samr": [{"ts": 950.1, "packet": 7, "client": PC, "strings": ["alice", "Alice Exemple"]}]}), encoding="utf-8")


def test_timeline_keeps_the_host_own_dns_and_resolves_a_shared_community_id(tmp_path):
    write_logs(tmp_path)
    result = run("build.py", tmp_path)
    assert result.returncode == 0, result.stderr
    timeline = (tmp_path / "resultats/chronologie.csv").read_text(encoding="utf-8")
    assert "controle[.]example est résolu en 198.51.100[.]7" in timeline
    assert "autre" not in timeline
    assert "Dernière des 3 requêtes HTTP de cette même connexion" in timeline
    diagram = (tmp_path / "resultats/graphe.svg").read_text(encoding="utf-8")
    ET.fromstring(diagram)
    for published in (timeline, diagram):
        assert C2 not in published and "controle.example" not in published
    # 840 unités de large pour environ 499 points sur la page A4 : 14 unités donnent au moins 8 points.
    assert float(re.search(r'viewBox="0 0 (\d+)', diagram)[1]) <= 840
    assert min(map(float, re.findall(r'font-size="([\d.]+)"', diagram))) >= 14


@pytest.mark.parametrize("change", [
    {"community_id": "1:inconnu"},
    {"src_port": 50001},
    {"flow": {"start": "1970-01-01T01:00:00.000000+0000"}},
])
def test_an_alert_without_its_own_connection_stops_the_script(tmp_path, change):
    write_logs(tmp_path, **change)
    result = run("build.py", tmp_path)
    assert result.returncode != 0
    assert "0 connexion Zeek correspondante" in result.stderr
    assert not (tmp_path / "resultats/chronologie.csv").exists()


def smb_packet(ts, reply, pdu):
    smb = bytearray(64 + (48 if reply else 56))
    smb[:4], smb[12:14], smb[16] = b"\xfeSMB", b"\x0b\0", reply
    struct.pack_into("<II", smb, 64 + (32 if reply else 24), len(smb), len(pdu))
    smb += pdu
    payload = len(smb).to_bytes(4, "big") + smb
    ends, ports = ((DC, PC), (445, 50001)) if reply else ((PC, DC), (50001, 445))
    ip = struct.pack(">BBHHHBBH", 0x45, 0, 40 + len(payload), 0, 0, 64, 6, 0) + b"".join(bytes(map(int, a.split("."))) for a in ends)
    frame = bytes(12) + b"\x08\0" + ip + struct.pack(">HHIIBBHHH", *ports, 0, 0, 0x50, 0x18, 0, 0, 0) + payload
    return struct.pack("<IIII", int(ts), round(ts % 1 * 1e6), len(frame), len(frame)) + frame


def rpc(kind, call_id, body, flags=3):
    return struct.pack("<BBBBIHHIIHH", 5, 0, kind, flags, 16, 24 + len(body), 0, call_id, len(body), 0, 36 if kind == 0 else 0) + body


def text(value):
    return struct.pack("<QQQ", len(value), 0, len(value)) + value.encode("utf-16-le")


@pytest.mark.parametrize("call_id, flags, accepted", [(4, 3, True), (5, 3, False), (4, 1, False)],
                         ids=["réponse appariée", "réponse d'un autre appel", "réponse fragmentée"])
def test_samr_name_comes_from_the_complete_matching_reply(tmp_path, call_id, flags, accepted):
    (tmp_path / "zeek").mkdir()
    (tmp_path / "zeek/dce_rpc.log").write_text(json.dumps({
        "ts": 950.1, "operation": "SamrQueryInformationUser", "id.orig_h": PC, "id.orig_p": 50001, "id.resp_h": DC, "id.resp_p": 445}), encoding="utf-8")
    (tmp_path / "test.pcap").write_bytes(
        b"\xd4\xc3\xb2\xa1" + bytes(20)
        + smb_packet(950.1, 0, rpc(0, 4, bytes(20)))
        + smb_packet(950.2, 1, rpc(2, call_id, text("alice") + text("Alice Exemple"), flags)))
    result = run("extract_identity.py", tmp_path, "test.pcap", "zeek", "identity.json")
    assert (result.returncode == 0) is accepted, result.stderr
    assert (tmp_path / "identity.json").exists() is accepted
    if accepted:
        found = json.loads((tmp_path / "identity.json").read_text(encoding="utf-8"))["samr"][0]
        assert found["strings"] == ["alice", "Alice Exemple"]
        assert (found["request_packet"], found["packet"]) == (1, 2)
