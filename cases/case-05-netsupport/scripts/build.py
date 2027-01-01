"""Construit la chronologie et le graphe à partir des journaux Zeek et Suricata.
Sorties : resultats/chronologie.csv, graphe.graphml (complet), graphe.svg (sous-graphe d'enquête)."""
import csv
import datetime as dt
import json
import pathlib
import statistics
from html import escape

import duckdb
import networkx as nx

OUT = pathlib.Path("resultats")
OUT.mkdir(exist_ok=True)
db = duckdb.connect()
for log in ("conn", "dhcp", "dns", "http", "kerberos", "ssl", "x509", "smb_mapping"):
    db.execute(f"create view {log} as select * from read_json_auto('logs/zeek/{log}.log', format='newline_delimited', sample_size=-1)")
identity = json.loads(pathlib.Path("logs/identity.json").read_text(encoding="utf-8"))
with open("logs/suricata/eve.json", encoding="utf-8") as f:
    alerts = [e for e in map(json.loads, f) if e["event_type"] == "alert"]


def rows(sql, *args):
    return db.execute(sql, args).fetchall()


def utc(ts):
    return dt.datetime.fromtimestamp(ts, dt.timezone.utc).strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]


# --- Point de départ : la connexion visée par les alertes NetSupport ---
rat = [a for a in alerts if "NetSupport" in a["alert"]["signature"]]
c2_ids = {a["community_id"] for a in rat}
assert len(c2_ids) == 1, "plusieurs connexions NetSupport : adapter le script"
c2_conn = rows('''select uid, "id.orig_h", "id.resp_h", "id.resp_p", ts, ts + duration, orig_bytes, resp_bytes, conn_state
                  from conn where community_id = ?''', c2_ids.pop())
assert len(c2_conn) == 1
uid, victim, c2, c2_port, c2_start, c2_end, sent, received, state = c2_conn[0]

# --- Identité du poste et du compte ---
lease_ts, mac, fqdn = rows("select ts, mac, client_fqdn from dhcp where assigned_addr = ?", victim)[0]
assert set(identity["macs"][victim]) == {mac}, "la MAC DHCP ne correspond pas aux trames"
logon_ts, client = rows('''select ts, client from kerberos where request_type = 'AS' and success
                           and "id.orig_h" = ? order by ts limit 1''', victim)[0]
account = client.split("/")[0]
samr = next(s for s in identity["samr"] if s["client"] == victim and s["strings"][0].lower() == account.lower())
person = samr["strings"][1]

# --- Serveur de contrôle et balises ---
c2_dns_ts, c2_domain = rows("select ts, query from dns where list_contains(answers, ?) order by ts limit 1", c2)[0]
beacons = [r[0] for r in rows("select ts from http where uid = ? order by ts", uid)]
gaps = [b - a for a, b in zip(beacons, beacons[1:])]
before = rows('''select min(ts), query from dns where "id.orig_h" = ? and ts between ? - 2 and ? and query <> ?
                 group by query order by 1''', victim, c2_dns_ts, c2_dns_ts, c2_domain)
first, last = rows("select min(ts), max(ts + coalesce(duration, 0)) from conn")[0]

# Horodatage faux : Suricata date du premier paquet les alertes émises à l'expiration du flux.
late = [a for a in alerts if a.get("pkt_src") == "stream (flow timeout)"]

events = [
    (first, "Capture", "Premier paquet de la capture", "conn.log", "fait"),
    (lease_ts, "Identité", f"Début de l'échange DHCP qui attribue {victim} à {fqdn} ({mac})", "dhcp.log", "fait"),
    (logon_ts, "Identité", f"Authentification Kerberos réussie du compte {account}", "kerberos.log", "fait"),
    (samr["ts"], "Identité", f"L'annuaire associe {account} à {person}", f"capture, paquet {samr['packet']}", "fait"),
    *((ts, "Contexte", f"Partage réseau ouvert : {path}", "smb_mapping.log", "fait")
      for ts, path in rows("""select ts, path from smb_mapping where "id.orig_h" = ? and not ends_with(path, 'IPC$')""", victim)),
    *((ts, "Contexte", f"Résolution DNS de {q}, juste avant celle du serveur de contrôle", "dns.log", "fait ; lien non établi")
      for ts, q in before),
    (c2_dns_ts, "Contrôle", f"{c2_domain} est résolu en {c2}", "dns.log", "fait"),
    (c2_start, "Contrôle", f"Connexion de {victim} vers {c2}:{c2_port}", "conn.log", "fait"),
    (beacons[0], "Contrôle", "Première requête NetSupport, en HTTP non chiffré sur le port 443", "http.log", "fait"),
    (beacons[-1], "Contrôle", f"Dernière des {len(beacons)} requêtes ; intervalle médian {statistics.median(gaps):.1f} s",
     "http.log", "fait"),
    (last, "Capture", f"Fin de la capture ; connexion de contrôle {'encore ouverte' if state == 'S1' else state}", "conn.log", "fait"),
]
events.sort(key=lambda e: e[0])
with open(OUT / "chronologie.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["heure_utc", "phase", "evenement", "preuve", "statut"])
    w.writerows([utc(e[0]), *e[1:]] for e in events)

# --- Graphe complet ---
g = nx.MultiDiGraph()


def link(a, kind_a, b, kind_b, relation, proof, count=1, core=False):
    for n, k in ((a, kind_a), (b, kind_b)):
        g.add_node(n, type=k)
        g.nodes[n]["enquete"] = g.nodes[n].get("enquete", False) or core
    g.add_edge(a, b, relation=relation, preuve=proof, nombre=count, enquete=core)


link(person, "personne", account, "compte", "titulaire de", f"capture, paquet {samr['packet']}", core=True)
link(account, "compte", fqdn, "poste", "ouvre une session sur", "kerberos.log", core=True)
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
                               join x509 x on list_contains(s.cert_chain_fps, x.fingerprint)'''):
    link(ip, "ip externe", f"{subject.split(',')[0]} [{fp[:8]}]", "certificat", "présente", "ssl.log, x509.log")
signatures = {}
for a in alerts:
    remote = a["dest_ip"] if a["src_ip"] == victim else a["src_ip"]
    key = (remote, a["alert"]["signature"])
    signatures[key] = signatures.get(key, 0) + 1
for (ip, sig), n in signatures.items():
    link(ip, "ip externe", sig, "alerte", "déclenche", "eve.json", n, ip == c2)
nx.write_graphml(g, OUT / "graphe.graphml")

# --- Dessin du sous-graphe d'enquête, en colonnes ---
sub = nx.MultiDiGraph(g.edge_subgraph([(u, v, k) for u, v, k, d in g.edges(keys=True, data=True) if d["enquete"]]))
COLUMNS = [["personne"], ["compte", "mac"], ["poste"], ["ip interne"], ["domaine"], ["ip externe"], ["alerte"]]
TITLES = ["Personne", "Compte / carte réseau", "Poste", "Adresse interne", "Domaines", "Adresses externes", "Alertes Suricata"]
W, H, STEP, TOP, HEIGHT = 196, 54, 276, 92, 460
red = {c2, c2_domain} | {s for (ip, s) in signatures if ip == c2}
place = {}
for col, kinds in enumerate(COLUMNS):
    # Les éléments reliés au serveur de contrôle restent sur la ligne du haut, le contexte en dessous.
    nodes = sorted((n for n, d in sub.nodes(data=True) if d["type"] in kinds), key=lambda n: (n not in red, kinds.index(sub.nodes[n]["type"]), n))
    for i, n in enumerate(nodes):
        place[n] = (20 + col * STEP, TOP + (i + 0.5) * (HEIGHT - TOP - 20) / len(nodes) - H / 2)


def wrap(text, size=27):
    lines = [""]
    for word in text.replace(".easyas", " .easyas").split(" "):
        joined = (lines[-1] + ("" if word.startswith(".easyas") else " ") + word).strip()
        if len(joined) <= size:
            lines[-1] = joined
        else:
            lines.append(word)
    return [x for x in lines if x]


width = 40 + (len(COLUMNS) - 1) * STEP + W
svg = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {HEIGHT + 40}" font-family="Segoe UI, Arial, sans-serif" role="img">',
       f"<title>Graphe d'enquête : {escape(person)}, {escape(fqdn)}, {escape(c2)}</title>",
       f'<rect width="{width}" height="{HEIGHT + 40}" fill="#fff"/>',
       '<defs><marker id="f" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="#5b6470"/></marker></defs>']
for col, title in enumerate(TITLES):
    svg.append(f'<text x="{20 + col * STEP + W / 2}" y="34" text-anchor="middle" font-size="14" font-weight="600" fill="#3b424c">{title}</text>')
merged = {}
for u, v, d in sub.edges(data=True):
    merged.setdefault((u, v), []).append(d["relation"] + (f" ({d['nombre']})" if d["nombre"] > 1 else ""))
for (u, v), labels in sorted(merged.items()):
    (x1, y1), (x2, y2) = place[u], place[v]
    x1, y1, y2 = x1 + W, y1 + H / 2, y2 + H / 2
    if x2 - x1 > STEP:  # lien qui saute une colonne : il passe au-dessus des boîtes
        lane = TOP - 30
        svg.append(f'<path d="M{x1 - W / 2} {y1 - H / 2}V{lane}H{x2 + W / 2}V{y2 - H / 2}" fill="none" stroke="#5b6470" stroke-width="1.5" marker-end="url(#f)"/>')
        svg.append(f'<text x="{(x1 + x2) / 2}" y="{lane - 6}" text-anchor="middle" font-size="11" fill="#3b424c">{escape(", ".join(labels))}</text>')
        continue
    svg.append(f'<path d="M{x1} {y1}L{x2} {y2}" stroke="#5b6470" stroke-width="1.5" marker-end="url(#f)"/>')
    for i, t in enumerate(wrap(", ".join(labels), 13)):
        # Fond blanc puis texte : WeasyPrint ignore paint-order et masquerait le libellé.
        for style in ('stroke="#fff" stroke-width="4"', 'fill="#3b424c"'):
            svg.append(f'<text x="{(x1 + x2) / 2}" y="{(y1 + y2) / 2 + 4 + i * 12}" text-anchor="middle" font-size="11" {style}>{escape(t)}</text>')
for n, (x, y) in place.items():
    fill, stroke = ("#fdecea", "#b3261e") if n in red else ("#eef3fb", "#2f5d9b")
    svg.append(f'<rect x="{x}" y="{y}" width="{W}" height="{H}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>')
    lines = wrap(n)
    for i, t in enumerate(lines):
        svg.append(f'<text x="{x + W / 2}" y="{y + H / 2 + 4 + (i - (len(lines) - 1) / 2) * 15}" text-anchor="middle" font-size="12.5" fill="#1c2128">{escape(t)}</text>')
svg.append(f'<text x="20" y="{HEIGHT + 20}" font-size="12" fill="#3b424c">Rouge : lié au serveur de contrôle. Bleu : identité et contexte. Entre parenthèses : nombre d\'occurrences.</text></svg>')
(OUT / "graphe.svg").write_text("\n".join(svg) + "\n", encoding="utf-8", newline="\n")

# --- Contrôles : le script échoue si un résultat ne tient pas ---
assert nx.has_path(g, person, c2), "aucun chemin entre la personne et le serveur de contrôle"
assert beacons[0] >= c2_start and beacons[-1] <= c2_end
assert nx.read_graphml(OUT / "graphe.graphml").number_of_edges() == g.number_of_edges()

for e in events:
    print(utc(e[0]), "|", *e[1:])
print(f"\nC2 : {len(beacons)} requêtes, écart médian {statistics.median(gaps):.1f} s (min {min(gaps):.1f}, max {max(gaps):.1f}), "
      f"{sent} octets envoyés, {received} reçus")
print(f"Alertes mal datées par Suricata : {len(late)} ({', '.join(sorted({a['alert']['signature'] for a in late}))})")
print(f"Graphe : {g.number_of_nodes()} nœuds, {g.number_of_edges()} liens ; enquête : {sub.number_of_nodes()} nœuds")
known = {a for (l,) in rows("select answers from dns where answers is not null") for a in l}
print("IP externes sans résolution DNS :", [(n, d) for n, d in
      rows('''select "id.resp_h", count(*) from conn where "id.orig_h" = ? group by 1''', victim)
      if g.nodes.get(n, {}).get("type") == "ip externe" and n not in known])
