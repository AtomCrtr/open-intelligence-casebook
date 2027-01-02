"""Construit la chronologie et le graphe à partir des journaux Zeek et Suricata.
Sorties : resultats/chronologie.csv, graphe.graphml (complet), graphe.svg (schéma d'enquête)."""
import csv
import datetime as dt
import json
import pathlib
import statistics
import sys
from html import escape

import duckdb
import networkx as nx

OUT = pathlib.Path("resultats")
OUT.mkdir(exist_ok=True)
for name in ("chronologie.csv", "graphe.graphml", "graphe.svg"):
    (OUT / name).unlink(missing_ok=True)  # un échec ne doit pas laisser d'anciens résultats
db = duckdb.connect()
for log in ("conn", "dhcp", "dns", "http", "kerberos", "ssl", "x509", "smb_mapping"):
    db.execute(f"create view {log} as select * from read_json_auto('logs/zeek/{log}.log', format='newline_delimited', sample_size=-1)")
identity = json.loads(pathlib.Path("logs/identity.json").read_text(encoding="utf-8"))
with open("logs/suricata/eve.json", encoding="utf-8") as f:
    alerts = [e for e in map(json.loads, f) if e["event_type"] == "alert"]


def rows(sql, *args):
    return db.execute(sql, args).fetchall()


def first_row(what, sql, *args):
    found = rows(sql, *args)
    if not found:
        sys.exit(f"{what} : introuvable dans les journaux, adapter le script")
    return found[0]


def utc(ts):
    return dt.datetime.fromtimestamp(ts, dt.timezone.utc).strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]


# --- Jointure : chaque alerte doit désigner une seule connexion Zeek ---
# Le Community ID seul peut être partagé par plusieurs connexions ; l'heure de début lève l'ambiguïté.
# Sans ports, Zeek et Suricata ne calculent pas le même identifiant : ces alertes sont comptées à part.
unjoined = [a for a in alerts if a.get("proto") not in ("TCP", "UDP")]
alerts = [a for a in alerts if a.get("proto") in ("TCP", "UDP")]
conns = {}
for cid, conn_uid, start, *ends in rows('select community_id, uid, ts, "id.orig_h", "id.orig_p", "id.resp_h", "id.resp_p" from conn'):
    conns.setdefault(cid, []).append((start, {tuple(ends[:2]), tuple(ends[2:])}, conn_uid))
for a in alerts:
    if not {"flow", "community_id", "src_port", "dest_port"} <= a.keys():
        sys.exit(f"Alerte {a['alert']['signature_id']} : connexion non précisée par Suricata, adapter le script")
    begin = dt.datetime.fromisoformat(a["flow"]["start"]).timestamp()
    ends = {(a["src_ip"], a["src_port"]), (a["dest_ip"], a["dest_port"])}
    found = [c for c in conns.get(a["community_id"], []) if abs(c[0] - begin) < 1 and c[1] == ends]
    if len(found) != 1:
        sys.exit(f"Alerte {a['alert']['signature_id']} : {len(found)} connexion Zeek correspondante, 1 attendue")
    a["zeek_uid"] = found[0][2]

# --- Point de départ : la connexion visée par les alertes NetSupport ---
rat = [a for a in alerts if "NetSupport" in a["alert"]["signature"]]
c2_ids = {a["zeek_uid"] for a in rat}
if len(c2_ids) != 1:
    sys.exit(f"{len(c2_ids)} connexion(s) NetSupport, 1 attendue : adapter le script")
c2_conn = rows('''select uid, "id.orig_h", "id.resp_h", "id.resp_p", ts, ts + duration, orig_bytes, resp_bytes, conn_state
                  from conn where uid = ?''', c2_ids.pop())
uid, victim, c2, c2_port, c2_start, c2_end, sent, received, state = c2_conn[0]

# --- Identité du poste et du compte ---
lease_ts, mac, fqdn = first_row("Bail DHCP du poste", "select ts, mac, client_fqdn from dhcp where assigned_addr = ?", victim)
if set(identity["macs"].get(victim, [])) != {mac}:
    sys.exit("La MAC donnée par DHCP ne correspond pas aux trames du poste")
logon_ts, account = first_row("Authentification d'un compte utilisateur", '''select ts, split_part(client, '/', 1) from kerberos
    where request_type = 'AS' and success and "id.orig_h" = ? and not ends_with(split_part(client, '/', 1), '$')
    order by ts limit 1''', victim)
samr = next((s for s in identity["samr"] if s["client"] == victim and s["account"].lower() == account.lower()), None)
if not samr:
    sys.exit(f"Nom associé au compte {account} : introuvable, adapter le script")
person = samr["name"]

# --- Serveur de contrôle et requêtes ---
c2_dns_ts, c2_domain = first_row("Domaine du serveur de contrôle", '''select ts, query from dns where "id.orig_h" = ? and ts <= ?
                                  and list_contains(answers, ?) order by ts desc limit 1''', victim, c2_start, c2)
beacons = [r[0] for r in rows("select ts from http where uid = ? order by ts", uid)]
if len(beacons) < 2:
    sys.exit(f"{len(beacons)} requête HTTP dans la connexion de contrôle, 2 attendues au minimum")
gaps = [b - a for a, b in zip(beacons, beacons[1:])]
before = rows('''select min(ts), query from dns where "id.orig_h" = ? and ts between ? - 2 and ? and query <> ?
                 group by query order by 1''', victim, c2_dns_ts, c2_dns_ts, c2_domain)

def defang(text):
    """Neutralise les adresses malveillantes dans les fichiers publiés."""
    for address in (c2, c2_domain):
        head, tail = address.rsplit(".", 1)
        text = text.replace(address, f"{head}[.]{tail}")
    return text


# Horodatage faux : Suricata date du premier paquet les alertes émises à l'expiration du flux.
late = [a for a in alerts if a.get("pkt_src") == "stream (flow timeout)"]

events = [
    (identity["first"], "Capture", "Premier paquet de la capture", "capture, paquet 1", "fait"),
    (lease_ts, "Identité", f"Début de l'échange DHCP de {fqdn} ({mac}) pour l'adresse {victim}", "dhcp.log", "fait"),
    (logon_ts, "Identité", f"Authentification Kerberos réussie du compte {account}", "kerberos.log", "fait"),
    (samr["ts"], "Identité", f"L'annuaire associe {account} à {person}", f"capture, paquet {samr['packet']}", "fait"),
    *((ts, "Contexte", f"Partage réseau ouvert : {path}", "smb_mapping.log", "fait")
      for ts, path in rows("""select ts, path from smb_mapping where "id.orig_h" = ? and not ends_with(path, 'IPC$')""", victim)),
    *((ts, "Contexte", f"Résolution DNS de {q}, juste avant celle du serveur de contrôle", "dns.log", "fait ; lien non établi")
      for ts, q in before),
    (c2_dns_ts, "Contrôle", f"{c2_domain} est résolu en {c2}", "dns.log", "fait"),
    (c2_start, "Contrôle", f"Connexion de {victim} vers {c2}:{c2_port}", "conn.log", "fait"),
    (beacons[0], "Contrôle", "Première requête NetSupport dans cette connexion, en HTTP non chiffré sur le port 443", "http.log", "fait"),
    (beacons[-1], "Contrôle", f"Dernière des {len(beacons)} requêtes HTTP de cette même connexion ; intervalle médian {statistics.median(gaps):.1f} s",
     "http.log", "fait"),
    (identity["last"], "Capture", f"Dernier paquet de la capture ; connexion de contrôle {'encore ouverte' if state == 'S1' else state}",
     f"capture, paquet {identity['packets']}, et conn.log", "fait"),
]
events.sort(key=lambda e: e[0])

# --- Graphe complet ---
g = nx.MultiDiGraph()


def link(a, kind_a, b, kind_b, relation, proof, count=1, core=False):
    for n, k in ((a, kind_a), (b, kind_b)):
        g.add_node(n, type=k)
        g.nodes[n]["enquete"] = g.nodes[n].get("enquete", False) or core
    g.add_edge(a, b, relation=relation, preuve=proof, nombre=count, enquete=core)


link(person, "personne", account, "compte", "nom associé au compte", f"capture, paquet {samr['packet']}", core=True)
link(account, "compte", fqdn, "poste", "s'authentifie depuis", "kerberos.log", core=True)
link(mac, "mac", fqdn, "poste", "carte réseau de", "dhcp.log et trames", core=True)
link(fqdn, "poste", victim, "ip interne", "reçoit l'adresse", "dhcp.log", core=True)
for q, n, answers in rows('''select query, count(*), list_distinct(flatten(list(coalesce(answers, [])))) from dns
                             where "id.orig_h" = ? and query like '%.%' group by query''', victim):
    core = q == c2_domain or q in {b[1] for b in before}
    link(victim, "ip interne", q, "domaine", "résout", "dns.log", n, core)
    for a in answers:
        if a.replace(".", "").isdigit():
            link(q, "domaine", a, "ip interne" if a.startswith("10.2.28.") else "ip externe", "pointe vers", "dns.log", 1, core)
for ip, n in rows('''select "id.resp_h", count(*) from conn where "id.orig_h" = ? and "id.resp_h" similar to '[0-9.]+'
                     group by 1''', victim):
    internal = ip.startswith("10.2.28.")
    if not internal and 224 <= int(ip.split(".")[0]) <= 239:
        continue  # multicast local, pas un hôte externe
    link(victim, "ip interne", ip, "ip interne" if internal else "ip externe", "se connecte à", "conn.log", n, ip == c2)
for ip, subject, fp in rows('''select distinct s."id.resp_h", x."certificate.subject", x.fingerprint from ssl s
                               join x509 x on list_contains(s.cert_chain_fps, x.fingerprint)
                               where s."id.orig_h" = ?''', victim):
    link(ip, "ip externe", f"{subject.split(',')[0]} [{fp[:8]}]", "certificat", "présente", "ssl.log, x509.log")
signatures = {}
for a in alerts:
    remote = a["dest_ip"] if a["src_ip"] == victim else a["src_ip"]
    key = (remote, a["alert"]["signature"])
    signatures[key] = signatures.get(key, 0) + 1
for (ip, sig), n in signatures.items():
    link(ip, "ip externe", sig, "alerte", "déclenche", "eve.json", n, ip == c2)

# --- Contrôles, puis écriture : aucun fichier n'est produit si un résultat ne tient pas ---
assert nx.has_path(g, person, c2), "aucun chemin entre le nom et le serveur de contrôle"
assert beacons[0] >= c2_start and beacons[-1] <= c2_end, "requêtes hors de la connexion de contrôle"
with open(OUT / "chronologie.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["heure_utc", "phase", "evenement", "preuve", "statut"])
    w.writerows([utc(e[0]), *map(defang, e[1:])] for e in events)
nx.write_graphml(g, OUT / "graphe.graphml")

# --- Schéma d'enquête : trait plein pour une relation observée, pointillé pour ce qui n'est pas établi ---
W, H, LEFT, RIGHT, STEP = 250, 66, 150, 580, 138
context = before[-1][1] if before else None
c2_alerts = [n for (ip, _), n in signatures.items() if ip == c2]
boxes = {  # clé : (x, rang, style, type, valeur)
    "compte": (LEFT, 0, "bleu", "Compte", account),
    "nom": (RIGHT, 0, "bleu", "Nom dans l'annuaire", person),
    "poste": (LEFT, 1, "bleu", f"Poste, {victim}", fqdn.split(".")[0]),
    "clavier": (RIGHT, 1, "gris", "Personne au clavier", "inconnue"),
    "domaine": (LEFT, 2, "rouge", "Domaine", c2_domain),
    "serveur": (LEFT, 3, "rouge", "Serveur de contrôle", f"{c2}, port {c2_port}"),
    "alertes": (RIGHT, 3, "rouge", "Alertes Suricata", f"{sum(c2_alerts)} alertes, {len(c2_alerts)} règles"),
}
links = [
    ("compte", "nom", ["associé à", f"paquet {samr['packet']}"], True),
    ("compte", "poste", ["s'authentifie depuis", "Kerberos"], True),
    ("poste", "clavier", ["non établi"], False),
    ("poste", "domaine", ["résout", "DNS"], True),
    ("domaine", "serveur", ["pointe vers", "DNS"], True),
    ("serveur", "alertes", ["déclenche"], True),
]
if context:
    boxes["contexte"] = (RIGHT, 2, "gris", "Site consulté, rôle inconnu", context)
    links.append(("poste", "contexte", ["résout aussi"], True))
COLORS = {"bleu": ("#eef3fb", "#2f5d9b", ""), "rouge": ("#fdecea", "#b3261e", ""), "gris": ("#fff", "#5b6470", ' stroke-dasharray="6 4"')}
WIDTH, HEIGHT = RIGHT + W + 10, 3 * STEP + H + 70


def top(key):
    return 10 + boxes[key][1] * STEP


def label(x, y, lines, anchor="middle"):
    for i, line in enumerate(lines):
        # Fond blanc puis texte : WeasyPrint ignore paint-order et masquerait le libellé.
        for style in ('stroke="#fff" stroke-width="5"', 'fill="#3b424c"'):
            svg.append(f'<text x="{x}" y="{y + i * 18}" text-anchor="{anchor}" font-size="14" {style}>{escape(defang(line))}</text>')


def arrow(path, solid=True):
    dash = "" if solid else ' stroke-dasharray="6 4"'
    svg.append(f'<path d="{path}" fill="none" stroke="#5b6470" stroke-width="1.5"{dash} marker-end="url(#f)"/>')


svg = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}" font-family="Noto Sans, Segoe UI, Arial, sans-serif" role="img">',
       f"<title>Graphe d'enquête : {escape(account)}, {escape(fqdn)}, {escape(defang(c2))}</title>",
       f'<rect width="{WIDTH}" height="{HEIGHT}" fill="#fff"/>',
       '<defs><marker id="f" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="#5b6470"/></marker></defs>']
for a, b, text, solid in links:
    (xa, ra), (xb, rb) = boxes[a][:2], boxes[b][:2]
    if ra == rb:
        y = top(a) + H / 2
        arrow(f"M{xa + W} {y}H{xb}", solid)
        label((xa + W + xb) / 2, y - 8 - 18 * (len(text) - 1), text)
    elif xa == xb:
        arrow(f"M{xa + W / 2} {top(a) + H}V{top(b)}", solid)
        label(xa + W / 2 + 12, top(a) + H + 33, text, "start")
    else:
        bend = (xa + W + xb) / 2
        arrow(f"M{xa + W} {top(a) + H - 12}H{bend}V{top(b) + H / 2}H{xb}", solid)
        label(bend, (top(a) + top(b) + H) / 2 + 10, text)
# Connexion directe du poste au serveur, par la marge de gauche.
arrow(f"M{LEFT} {top('poste') + H / 2}H60V{top('serveur') + H / 2}H{LEFT}")
label(60, (top("poste") + top("serveur") + H) / 2 - 12, ["une connexion,", f"{len(beacons)} requêtes", "HTTP"])
for key, (x, _, style, kind, value) in boxes.items():
    fill, stroke, dash = COLORS[style]
    svg.append(f'<rect x="{x}" y="{top(key)}" width="{W}" height="{H}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="1.5"{dash}/>')
    svg.append(f'<text x="{x + W / 2}" y="{top(key) + 26}" text-anchor="middle" font-size="14" fill="#3b424c">{escape(kind)}</text>')
    svg.append(f'<text x="{x + W / 2}" y="{top(key) + 48}" text-anchor="middle" font-size="16" font-weight="600" fill="#1c2128">{escape(defang(value))}</text>')
svg.append(f'<text x="10" y="{HEIGHT - 28}" font-size="14" fill="#3b424c">Trait plein : relation observée dans la capture. Pointillé : non établi.</text>')
svg.append(f'<text x="10" y="{HEIGHT - 9}" font-size="14" fill="#3b424c">Rouge : lié au serveur de contrôle. Bleu : compte et poste.</text></svg>')
(OUT / "graphe.svg").write_text("\n".join(svg) + "\n", encoding="utf-8", newline="\n")

assert nx.read_graphml(OUT / "graphe.graphml").number_of_edges() == g.number_of_edges()

for e in events:
    print(utc(e[0]), "|", *e[1:])
print(f"\nC2 : {len(beacons)} requêtes, écart médian {statistics.median(gaps):.1f} s (min {min(gaps):.1f}, max {max(gaps):.1f}), "
      f"{sent} octets envoyés, {received} reçus")
print(f"Jointure : {len(alerts)} alertes, chacune rattachée à une seule connexion Zeek ; {len(unjoined)} sans ports, non rattachée(s)")
print(f"Alertes mal datées par Suricata : {len(late)} ({', '.join(sorted({a['alert']['signature'] for a in late}))})")
print(f"Graphe : {g.number_of_nodes()} nœuds, {g.number_of_edges()} liens")
known = {a for (l,) in rows("select answers from dns where answers is not null") for a in l}
print("IP externes sans résolution DNS :", [(n, d) for n, d in
      rows('''select "id.resp_h", count(*) from conn where "id.orig_h" = ? group by 1''', victim)
      if g.nodes.get(n, {}).get("type") == "ip externe" and n not in known])
