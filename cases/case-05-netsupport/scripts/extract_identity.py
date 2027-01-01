"""Lit la capture brute (dans Docker, sans réseau) pour ce que Zeek ne journalise pas :
les chaînes de la réponse SAMR QueryInformationUser et les adresses MAC vues par IP.
Usage : extract_identity.py capture.pcap dossier_logs_zeek sortie.json"""
import collections
import json
import struct
import sys

pcap, zeek, out = sys.argv[1:]
with open(f"{zeek}/dce_rpc.log", encoding="utf-8") as f:
    calls = [r for r in map(json.loads, f) if r.get("operation") == "SamrQueryInformationUser"]


def ndr_strings(b):
    """Chaînes UTF-16 en NDR64 (Windows 64 bits) : taille max, décalage nul, longueur, puis texte."""
    found, i = [], 0
    while i + 24 <= len(b):
        size, offset, length = struct.unpack_from("<QQQ", b, i)
        raw = b[i + 24:i + 24 + 2 * length]
        if offset == 0 and 2 <= length <= size <= 256 and len(raw) == 2 * length:
            text = raw.decode("utf-16-le", "replace")
            if text.isprintable() and "\ufffd" not in text:
                found.append(text)
                i += 24 + 2 * length
                continue
        i += 1
    return found


with open(pcap, "rb") as f:
    data = f.read()
assert data[:4] == b"\xd4\xc3\xb2\xa1", "format attendu : pcap classique, microsecondes"
macs, samr, pos, number = collections.defaultdict(collections.Counter), [], 24, 0
while pos < len(data):
    sec, usec, caplen, _ = struct.unpack_from("<IIII", data, pos)
    p, pos, number = data[pos + 16:pos + 16 + caplen], pos + 16 + caplen, number + 1
    if p[12:14] != b"\x08\x00":
        continue
    src, dst = (".".join(map(str, p[i:i + 4])) for i in (26, 30))
    macs[src][p[6:12].hex(":")] += 1
    if p[23] != 6:
        continue
    tcp = 14 + (p[14] & 15) * 4
    sport, dport = struct.unpack_from(">HH", p, tcp)
    ts = sec + usec / 1e6
    for c in calls:
        reply = (src, sport, dst, dport) == (c["id.resp_h"], c["id.resp_p"], c["id.orig_h"], c["id.orig_p"])
        if reply and 0 <= ts - c["ts"] < c.get("rtt", 0) + 0.001:
            strings = ndr_strings(p[tcp + (p[tcp + 12] >> 4) * 4:])
            if strings:
                samr.append({"ts": ts, "packet": number, "client": dst, "strings": strings})

with open(out, "w", encoding="utf-8") as f:
    json.dump({"packets": number, "macs": macs, "samr": samr}, f, indent=1, ensure_ascii=False)
print("paquets", number, "| SAMR", samr)
