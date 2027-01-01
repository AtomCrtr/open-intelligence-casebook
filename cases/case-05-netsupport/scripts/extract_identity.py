"""Lit la capture brute (dans Docker, sans réseau) pour ce que Zeek ne journalise pas :
les chaînes de la réponse SAMR QueryInformationUser et les adresses MAC vues par IP.
shortcut: un message SMB2 par segment TCP, sans réassemblage ; utiliser tshark si un appel reste non décodé.
Usage : extract_identity.py capture.pcap dossier_logs_zeek sortie.json"""
import collections
import json
import struct
import sys

pcap, zeek, out = sys.argv[1:]
with open(f"{zeek}/dce_rpc.log", encoding="utf-8") as f:
    calls = [r for r in map(json.loads, f) if r.get("operation") == "SamrQueryInformationUser"]


def rpc_pdu(payload):
    """PDU DCE/RPC complet et en clair transporté par un IOCTL SMB2, sinon None."""
    smb = payload[4:]
    if len(smb) < 120 or int.from_bytes(payload[1:4], "big") != len(smb) or smb[:4] != b"\xfeSMB" or smb[12:14] != b"\x0b\0":
        return None
    is_reply = smb[16] & 1
    start, size = struct.unpack_from("<II", smb, 64 + (32 if is_reply else 24))
    pdu = smb[start:start + size]
    if len(pdu) < 24 or pdu[0] != 5 or pdu[2] != (2 if is_reply else 0) or pdu[3] & 3 != 3:
        return None
    frag, auth = struct.unpack_from("<HH", pdu, 8)
    return pdu if frag == len(pdu) and auth == 0 else None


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
macs, samr, pending, pos, number = collections.defaultdict(collections.Counter), [], {}, 24, 0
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
    if 445 not in (sport, dport):
        continue
    end = 14 + struct.unpack_from(">H", p, 16)[0]  # longueur IP : écarte le bourrage Ethernet
    pdu = rpc_pdu(p[tcp + (p[tcp + 12] >> 4) * 4:end])
    if not pdu:
        continue
    ts, call_id = sec + usec / 1e6, struct.unpack_from("<I", pdu, 12)[0]
    if dport == 445:
        # 36 : SamrQueryInformationUser. Zeek confirme que l'appel passe bien par l'interface SAMR.
        if struct.unpack_from("<H", pdu, 22)[0] == 36 and any(
                (src, sport, dst) == (c["id.orig_h"], c["id.orig_p"], c["id.resp_h"]) and abs(ts - c["ts"]) < 0.001 for c in calls):
            pending[src, sport, dst, call_id] = number
    elif (dst, dport, src, call_id) in pending:
        request = pending.pop((dst, dport, src, call_id))
        samr.append({"ts": ts, "packet": number, "request_packet": request, "client": dst, "strings": ndr_strings(pdu[24:])})
if len(samr) != len(calls):
    sys.exit(f"{len(calls)} appel(s) SAMR selon Zeek, {len(samr)} réponse(s) décodée(s) : arrêt")

with open(out, "w", encoding="utf-8") as f:
    json.dump({"packets": number, "macs": macs, "samr": samr}, f, indent=1, ensure_ascii=False)
print("paquets", number, "| SAMR", samr)
