#!/usr/bin/env python3
from __future__ import annotations

import csv
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

# Fixed reproducible-build epoch for the public v1 series.
os.environ.setdefault('SOURCE_DATE_EPOCH', '1788048000')

from pathlib import Path
from urllib.parse import quote, unquote, urlsplit, urlunsplit

import fitz
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

if __package__:
    from .check_public_inventory import read_manifest, validate_svgs
else:
    from check_public_inventory import read_manifest, validate_svgs

ROOT = Path(__file__).resolve().parents[1]
C1 = ROOT / 'cases/case-01-titanium'
C2 = ROOT / 'cases/case-02-portal-kombat'
C3 = ROOT / 'cases/case-03-gnss-interference'
C4 = ROOT / 'cases/case-04-xz-utils'
C5 = ROOT / 'cases/case-05-netsupport'
PUB = ROOT / 'publication'
CSS = ROOT / 'tools/report.css'
REPO_URL = 'https://github.com/AtomCrtr/open-intelligence-casebook'

plt.rcParams.update({'font.family': 'Noto Sans', 'font.size': 10, 'svg.hashsalt': 'open-intelligence-casebook-v1'})


def run(*args: str, cwd: Path = ROOT) -> None:
    env = os.environ.copy()
    dll_dirs = env.get('WEASYPRINT_DLL_DIRECTORIES', '')
    if dll_dirs:
        env['PATH'] = dll_dirs + os.pathsep + env.get('PATH', '')
    subprocess.run(args, cwd=cwd, check=True, env=env)

def command(name: str) -> str:
    """Resolve a CLI installed beside the active Python on Windows."""
    resolved = shutil.which(name)
    if resolved:
        return resolved
    suffix = '.exe' if os.name == 'nt' else ''
    candidate = Path(sys.executable).with_name(f'{name}{suffix}')
    return str(candidate) if candidate.exists() else name


def read_case1_rows():
    rows = []
    with (C1 / 'data/key_metrics.csv').open(encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f):
            rows.append((
                r['cn8'], r['forme'], float(r['hhi_2017']), float(r['hhi_2025']),
                r['partenaire_2017'], float(r['part_2017_pct']),
                r['partenaire_2025'], float(r['part_2025_pct']), r['conclusion_limitee'],
            ))
    return rows


def ensure_dirs() -> None:
    for p in [C1/'figures', C2/'figures', PUB]:
        p.mkdir(parents=True, exist_ok=True)


def hypothesis_panel(path: Path, rows: list[list[str]], title: str) -> None:
    """Qualitative assessments have no numerical bar height or probability scale."""
    fig, ax = plt.subplots(figsize=(10.5, 3.8))
    ax.axis('off')
    table = ax.table(cellText=rows, colLabels=['Hypothèse', 'Évaluation', 'Confiance'],
                     colWidths=[.39, .39, .22], cellLoc='left', loc='center', bbox=[0, .14, 1, .74])
    table.auto_set_font_size(False); table.set_fontsize(9)
    for (row, col), cell in table.get_celld().items():
        cell.set_edgecolor('#d8e0e7')
        if row == 0:
            cell.set_facecolor('#173d6b'); cell.get_text().set_color('white')
        elif row % 2 == 0:
            cell.set_facecolor('#f2f6f8')
    ax.set_title(title, pad=12)
    fig.text(.5, .03, 'Appréciations qualitatives, pas des probabilités. Source : rapport, section des hypothèses.',
             ha='center', fontsize=8)
    fig.tight_layout()
    fig.savefig(path, bbox_inches='tight'); plt.close(fig)


def generate_figures() -> None:
    ensure_dirs()
    case1_rows = read_case1_rows()
    sys.path.insert(0, str(ROOT))
    from tools.reproduce_results import reproduce_titanium
    reproduce_titanium(ROOT)
    with (C2/'data/key_metrics.csv').open(encoding='utf-8', newline='') as handle:
        metrics2 = {row['metric']: int(row['value']) for row in csv.DictReader(handle)}
    labels = [r[1].replace(' agrégées', '') for r in case1_rows]
    y = range(len(labels))

    fig, ax = plt.subplots(figsize=(10, 6.3))
    ax.barh([i + .18 for i in y], [r[2] for r in case1_rows], height=.34, label='2017', alpha=.75, hatch='//')
    ax.barh([i - .18 for i in y], [r[3] for r in case1_rows], height=.34, label='2025', alpha=.9)
    ax.set_yticks(list(y), labels); ax.invert_yaxis(); ax.set_xlabel('HHI parmi les origines identifiées')
    ax.set_title('Concentration des origines extra-UE : 2017 vs 2025')
    ax.axvline(2500, ls='--', lw=1)
    ax.annotate('repère 2 500', xy=(2500, 0), xycoords=('data', 'axes fraction'),
                xytext=(4, 6), textcoords='offset points', fontsize=8)
    ax.legend(frameon=False); ax.grid(axis='x', alpha=.2)
    with (C1/'data/uncertainty.csv').open(encoding='utf-8', newline='') as handle:
        uncertainty = list(csv.DictReader(handle))
    bars2017 = next(row for row in uncertainty if row['cn8'] == '81089030' and row['year'] == '2017')
    fig.text(.01, .01, 'Source : Eurostat/Comext, snapshot juillet 2026 ; six CN8, UE27 extra-UE, masse nette.\n'
             f"Barres 2017 : couverture {float(bars2017['identified_coverage_pct']):.2f} % ; enveloppe sur le total "
             f"{float(bars2017['hhi_lower_bound_total']):.1f}–{float(bars2017['hhi_upper_bound_total']):.1f}.\n"
             'Barres du graphique : HHI renormalisé sur les origines identifiées. Enveloppe : autre dénominateur, pas un intervalle statistique.', fontsize=8)
    fig.subplots_adjust(bottom=.19)
    fig.savefig(C1/'figures/hhi_2017_2025.svg' , bbox_inches='tight'); plt.close(fig)

    fig, ax = plt.subplots(figsize=(10, 6.4))
    for i, r in enumerate(case1_rows):
        ax.plot([r[5], r[7]], [i, i], lw=2, alpha=.55)
        ax.scatter(r[5], i, s=55, marker='o', label='2017' if i == 0 else None)
        ax.scatter(r[7], i, s=65, marker='s', label='2025' if i == 0 else None)
        ax.text(r[5], i+.18, f'{r[4]} {r[5]:.1f} %', ha='center', fontsize=8)
        ax.text(r[7], i-.25, f'{r[6]} {r[7]:.1f} %', ha='center', fontsize=8)
    ax.set_yticks(list(y), labels); ax.invert_yaxis(); ax.set_xlabel('Part du premier partenaire (%)')
    ax.set_xlim(15, 66); ax.margins(y=.16); ax.set_title("Poids du partenaire dominant : changer d'origine ne signifie pas baisser automatiquement la concentration")
    ax.legend(frameon=False); ax.grid(axis='x', alpha=.2)
    fig.tight_layout(); fig.savefig(C1/'figures/dominant_partner.svg', bbox_inches='tight'); plt.close(fig)

    fig, ax = plt.subplots(figsize=(11, 3.8)); ax.set_xlim(0, 11); ax.set_ylim(0, 3.8); ax.axis('off')
    steps = ['Capacité\nphysique','Qualification\nmatière/procédé/site','Approbation\nclient','Accès\ncontractuel','Livraison\nattribuable','Substitution\nopérationnelle']
    xs = [.2, 2.05, 4.05, 5.9, 7.65, 9.35]
    for idx, (x, lab) in enumerate(zip(xs, steps)):
        ax.add_patch(FancyBboxPatch((x,1.25),1.45,1.1,boxstyle='round,pad=0.08,rounding_size=0.08',linewidth=1.2,facecolor='white'))
        ax.text(x+.725, 1.8, lab, ha='center', va='center', fontsize=9, weight='bold')
        if idx < len(xs)-1:
            ax.add_patch(FancyArrowPatch((x+1.48,1.8),(xs[idx+1]-.05,1.8),arrowstyle='-|>',mutation_scale=14,lw=1.2))
    ax.text(.2,3.05,'Une porte franchie ne transfère jamais automatiquement la preuve à la suivante.',fontsize=11,weight='bold')
    ax.text(.2,.45,'Lecture publique : une capacité nouvelle peut améliorer l’offre potentielle sans être encore mobilisable par un équipementier aéronautique.',fontsize=9)
    fig.tight_layout(); fig.savefig(C1/'figures/qualification_gates.svg', bbox_inches='tight'); plt.close(fig)

    hypothesis_panel(C1/'figures/hypotheses.svg', [
        ['H1 — Exposition persistante', 'Partiellement soutenue', 'Modérée'],
        ['H2 — Diversification effective', 'Non concluante', 'Faible'],
        ['H3 — Exposition déplacée', 'Partiellement soutenue', 'Faible'],
        ['H4 — Hétérogénéité', 'Partiellement soutenue', 'Modérée'],
    ], 'Titane : comparer les explications possibles')

    fig, ax = plt.subplots(figsize=(10.5, 4.4)); ax.axis('off'); ax.set_xlim(0,10.5); ax.set_ylim(0,4.4)
    scenarios = [
        ('SCE-01','Diversification progressive','Qualification contrainte','Exposition persistante par maillon'),
        ('SCE-02','Capacité + qualification convergent','Substitution améliorée mais conditionnelle','Exposition réduite, non supprimée'),
        ('SCE-03','Capacités inégales / retards','Substitution fortement contrainte','Exposition élevée'),
    ]
    for i, (sid,a,b,c) in enumerate(scenarios):
        x=.3+i*3.4; ax.add_patch(FancyBboxPatch((x,.7),2.9,2.8,boxstyle='round,pad=.08',facecolor='white',linewidth=1.2))
        ax.text(x+1.45,3.12,sid,ha='center',weight='bold',fontsize=12); ax.text(x+1.45,2.55,a,ha='center',fontsize=9)
        ax.text(x+1.45,1.85,b,ha='center',fontsize=9); ax.text(x+1.45,1.12,c,ha='center',fontsize=9,weight='bold')
    ax.text(.3,4.05,'Trois futurs exploratoires - aucun ordre de probabilité implicite',weight='bold',fontsize=11)
    fig.tight_layout(); fig.savefig(C1/'figures/scenarios_2030.svg', bbox_inches='tight'); plt.close(fig)

    # Case 02 timeline (labels staggered to avoid overlap)
    fig, ax = plt.subplots(figsize=(10.8,4.7)); ax.set_xlim(2012.5,2025.8); ax.set_ylim(0,1.08); ax.set_yticks([]); ax.hlines(.43,2013,2025.1,lw=2)
    events = [
        (2013,'Écosystèmes\nhistoriques',.70,0,'center'), (2018,'Concentration\ndatée',.72,0,'center'),
        (2022,'Cluster post-2022\n(-news.ru)',.70,0,'center'), (2024.25,f"Mars 2024\n{metrics2['domaines_mars_2024']} observations pravda-*",.86,-.10,'right'),
        (2025.05,'Expansion mondiale\nrapportée 2024-2025',.62,.18,'left'),
    ]
    for x,t,ty,dx,ha in events:
        ax.scatter([x],[.43],s=85,zorder=3); ax.vlines(x,.43,ty-.05,lw=1); ax.text(x+dx,ty,t,ha=ha,va='bottom',fontsize=8.8)
    ax.set_xticks([2013,2018,2022,2024,2025]); ax.set_title('Chronologie synthétique de l’écosystème Portal Kombat / Pravda')
    for spine in ['left','right','top']: ax.spines[spine].set_visible(False)
    fig.tight_layout(pad=.7)
    timeline_svg = C2/'figures/timeline.svg'
    fig.savefig(timeline_svg, bbox_inches='tight')
    plt.close(fig)
    timeline_text = timeline_svg.read_text(encoding='utf-8')
    timeline_svg.write_text(
        '\n'.join(line.rstrip() for line in timeline_text.rstrip().splitlines()) + '\n',
        encoding='utf-8',
        newline='\n',
    )

    labels2 = ['Modèle initial','Sans liens des nœuds campagne','Sans relations amplifies','Sans relations uses']; vals=[metrics2[key] for key in ['composante_principale', 'composante_sans_liens_campagne', 'composante_sans_amplifies', 'composante_sans_uses']]
    fig, ax = plt.subplots(figsize=(9.5,5.3)); bars=ax.barh(labels2,vals,alpha=.85,hatch=['','//','xx','..']); ax.invert_yaxis()
    ax.set_xlabel('Taille de la composante principale (nœuds)'); ax.set_title('Retirer certains liens change la taille du réseau connecté')
    for b,v in zip(bars,vals): ax.text(v+8,b.get_y()+b.get_height()/2,str(v),va='center',fontsize=9)
    ax.set_xlim(0,650); ax.grid(axis='x',alpha=.2); fig.tight_layout(); fig.savefig(C2/'figures/graph_sensitivity.svg',bbox_inches='tight'); plt.close(fig)

    fig, ax = plt.subplots(figsize=(9.7,5.1)); langs=['ru','uk','en','fr']; vals=[metrics2['wikipedia_'+lang] for lang in langs]
    bars=ax.bar(langs,vals,alpha=.85,hatch=['//','..','xx','--']); ax.set_ylabel('Observations Wikipedia'); ax.set_title('Dissémination observée sur Wikipedia : la couche francophone reste minoritaire')
    for b,v in zip(bars,vals): ax.text(b.get_x()+b.get_width()/2,v+18,str(v),ha='center',fontsize=9)
    ax.grid(axis='y',alpha=.2); fig.tight_layout(); fig.savefig(C2/'figures/wikipedia_languages.svg',bbox_inches='tight'); plt.close(fig)

    fig, axes = plt.subplots(2, 2, figsize=(9.8, 4.5))
    for ax, value, label in zip(axes.flat, [metrics2[key] for key in ['wikipedia_fr', 'x_fr', 'x_fr_domains', 'stix_degre_pravda_fr']], [
        'Observations Wikipedia\nÉdition française', 'Observations X\nCode de langue fr',
        'Observations X\nVers des domaines France-compatibles',
        'Degré du nœud pravda-fr\nLiens dans le modèle STIX',
    ]):
        ax.axis('off')
        ax.text(.5, .65, str(value), ha='center', va='center', fontsize=26, color='#173d6b')
        ax.text(.5, .25, label, ha='center', va='center', fontsize=10)
    fig.suptitle('France : quatre indicateurs différents, sans mesure d’audience')
    fig.text(.5, .015, 'Unités distinctes : ne pas additionner ces valeurs. Source : rapport Portal Kombat, focus France.', ha='center', fontsize=8)
    fig.tight_layout(rect=(0, .06, 1, .94))
    fig.savefig(C2/'figures/france_focus.svg', bbox_inches='tight'); plt.close(fig)

    # Evidence ladder, shortened labels to avoid cross-box overflow
    fig, ax = plt.subplots(figsize=(10.8,4.2)); ax.axis('off'); ax.set_xlim(0,10.8); ax.set_ylim(0,4.2)
    ladder=[('Visibilité','OBSERVÉE','liens / domaines'),('Structure','COMPATIBLE','graphe / infra'),('Coordination','HYPOTHÈSE','modèle hybride'),('Attribution','NON DÉMONTRÉE','pas de commandement'),('Impact','NON MESURÉ','pas d’effet établi')]
    for i,(title,status,desc) in enumerate(ladder):
        x=.18+i*2.12; ax.add_patch(FancyBboxPatch((x,1.0),1.82,2.1,boxstyle='round,pad=.06',facecolor='white',linewidth=1.15))
        ax.text(x+.91,2.68,title,ha='center',va='center',weight='bold',fontsize=9); ax.text(x+.91,2.04,status,ha='center',va='center',fontsize=8.4,weight='bold')
        ax.text(x+.91,1.42,desc,ha='center',va='center',fontsize=7.8)
        if i<4: ax.add_patch(FancyArrowPatch((x+1.84,2.03),(x+2.04,2.03),arrowstyle='-|>',mutation_scale=11,lw=1))
    ax.text(.18,3.68,'Ne pas franchir les niveaux de preuve par simple glissement narratif',fontsize=11,weight='bold')
    ax.text(.18,.42,'Une présence observable peut soutenir une hypothèse de structure ou de coordination, mais elle ne devient jamais automatiquement une attribution ou une mesure d’impact.',fontsize=8.5)
    fig.tight_layout(pad=.7); fig.savefig(C2/'figures/evidence_ladder.svg',bbox_inches='tight'); plt.close(fig)

    hypothesis_panel(C2/'figures/ach_hypotheses.svg', [
        ['H1 — Coordination centralisée', 'Compatible, contrôle non prouvé', 'Faible'],
        ['H2 — Infrastructure partagée', 'Compatible', 'Faible'],
        ['H3 — Agrégation indépendante', 'Compatible, non rejetée', 'Faible'],
        ['H4 — Modèle hybride', 'Hypothèse de travail privilégiée', 'Faible à moyenne'],
    ], 'Portal Kombat : comparer les explications possibles')

    fig, ax = plt.subplots(figsize=(10.5,5.0)); ax.axis('off'); ax.set_xlim(0,10.5); ax.set_ylim(0,5)
    boxes=[(.5,2.0,2.0,1.1,'Couche technique\npartagée'),(4.25,3.1,2.0,1.1,'Portails\nlocalisés'),(4.25,1.0,2.0,1.1,'Contenus\nagrégés'),(8.0,3.1,2.0,1.1,'Wikipedia'),(8.0,1.0,2.0,1.1,'X / autres\nreprises')]
    for x,y0,w,h,t in boxes:
        ax.add_patch(FancyBboxPatch((x,y0),w,h,boxstyle='round,pad=.07',facecolor='white',linewidth=1.2)); ax.text(x+w/2,y0+h/2,t,ha='center',va='center',weight='bold',fontsize=9)
    for a,b in [((2.5,2.55),(4.2,3.6)),((2.5,2.55),(4.2,1.55)),((6.25,3.6),(7.95,3.6)),((6.25,1.55),(7.95,1.55)),((6.25,3.35),(7.95,1.8))]:
        ax.add_patch(FancyArrowPatch(a,b,arrowstyle='-|>',mutation_scale=13,lw=1.1))
    ax.text(.5,4.55,'Lecture simplifiée : structure partagée + localisation + dissémination hétérogène',weight='bold',fontsize=11)
    ax.text(.5,.35,'Ce schéma explique le modèle analytique ; il ne démontre ni un opérateur unique ni un contrôle éditorial centralisé.',fontsize=8.7)
    fig.tight_layout(); fig.savefig(C2/'figures/network_explainer.svg',bbox_inches='tight'); plt.close(fig)


def position_reader_summary(html: str) -> str:
    """Move the explicitly delimited lead before the TOC, retaining anchors."""
    start, end = '<!-- READER_SUMMARY_START -->', '<!-- READER_SUMMARY_END -->'
    if start not in html and end not in html:
        return html
    if html.count(start) != 1 or html.count(end) != 1:
        raise ValueError('Une seule synthèse complète est attendue')
    before, _, rest = html.partition(start)
    summary, _, after = rest.partition(end)
    if end in before or '</header>' not in before:
        raise ValueError('Synthèse mal positionnée ou couverture absente')
    body = before + after
    return body.replace('</header>', '</header>\n<section class="reader-summary">'
                        + summary + '</section>\n', 1)


def validate_text_layer(path: Path) -> None:
    """Fail on corrupt encoding even when the rendered page looks correct."""
    with fitz.open(path) as doc:
        text = ''.join(page.get_text() for page in doc)
    invalid = [c for c in text if (ord(c) < 32 and c not in '\n\r\t') or c == '\ufffd']
    if invalid:
        raise RuntimeError(f'{path}: texte PDF corrompu ({len(invalid)} caractères invalides)')


def normalize_structure_ids(doc: fitz.Document) -> None:
    """WeasyPrint 68 uses process memory IDs for tagged table headers.

    Replace those IDs and their cell references together, before saving. This
    preserves the accessibility relationships and makes repeated builds stable.
    """
    elements = [xref for xref in range(1, doc.xref_length())
                if doc.xref_get_key(xref, 'Type')[1] == '/StructElem']
    identifiers = {}
    for xref in elements:
        kind, value = doc.xref_get_key(xref, 'ID')
        if kind == 'string':
            identifiers[value] = f'structure-{xref}'
            doc.xref_set_key(xref, 'ID', fitz.get_pdf_str(identifiers[value]))
    for xref in elements:
        kind, value = doc.xref_get_key(xref, 'A/Headers')
        if kind != 'array':
            continue
        def replace(match: re.Match) -> str:
            original = match.group(1)
            if original not in identifiers:
                raise RuntimeError(f'En-tête de tableau PDF non résolu : {original}')
            return fitz.get_pdf_str(identifiers[original])
        doc.xref_set_key(xref, 'A/Headers', re.sub(r'\((\d+)\)', replace, value))


def build_pdf(case_dir: Path, title: str, keywords: str, stem: str = 'report') -> None:
    source = (case_dir/f'{stem}.md').read_text(encoding='utf-8')
    if not source.startswith('---\n'):
        source = ('---\ntitle: ' + json.dumps(title, ensure_ascii=False) + '\n'
                  'author: "Emeline Cartier — Open Intelligence Casebook"\n'
                  'date: "Présentation révisée — 14 novembre 2026"\nlang: fr-FR\n---\n\n' + source)

    def public_link(match: re.Match) -> str:
        target = match.group(2)
        parts = urlsplit(target)
        if parts.scheme or parts.netloc or target.startswith('#'):
            return match.group(0)
        path = (case_dir / unquote(parts.path)).resolve().relative_to(ROOT.resolve()).as_posix()
        suffix = urlunsplit(('', '', quote(path), parts.query, parts.fragment))
        return f'{match.group(1)}({REPO_URL}/blob/main/{suffix})'

    # Evidence links must work after download; images stay local for PDF embedding.
    source = re.sub(r'(?<!!)(\[[^\]\n]*\])\(([^)\s]+)\)', public_link, source)
    with tempfile.TemporaryDirectory() as td:
        td = Path(td); md = td/'report.md'; html = td/'report.html'; raw = td/'raw.pdf'
        md.write_text(source, encoding='utf-8')
        if shutil.which('pandoc'):
            run('pandoc', str(md), '--standalone', '--from=gfm', '--to=html5',
                '--table-of-contents', '--toc-depth=2', '--metadata=toc-title:Sommaire',
                '--template', str(ROOT/'tools/report.html'), '-o', str(html))
        else:
            try:
                import pypandoc
            except ImportError as exc:
                raise RuntimeError('pandoc absent et pypandoc non installé') from exc
            pypandoc.convert_file(
                str(md), 'html5', format='gfm', outputfile=str(html),
                extra_args=['--standalone', '--table-of-contents', '--toc-depth=2',
                            '--metadata=toc-title:Sommaire', '--template', str(ROOT/'tools/report.html')],
            )
        html.write_text(position_reader_summary(html.read_text(encoding='utf-8')), encoding='utf-8')
        # Preserve WeasyPrint's font mappings. Ghostscript pdfwrite corrupted
        # the bold/heading text of the full Titane and Portal Kombat reports.
        run(command('weasyprint'), '-u', str(case_dir), '-s', str(CSS), '--optimize-images',
            '--pdf-tags', str(html), str(raw))
        doc = fitz.open(raw)
        normalize_structure_ids(doc)
        out = case_dir/f'{stem}.pdf'
        normalized_pdf = td/'normalized.pdf'
        doc.save(normalized_pdf, garbage=4, deflate=True, clean=True, no_new_id=True)
        doc.close()
        normalized_pdf.replace(out)

        # Apply metadata in a second pass. Cairo-produced Info dictionaries can
        # survive a same-pass clean/save on Windows even after set_metadata().
        doc = fitz.open(out)
        metadata = {
            key: value if isinstance(value, str) else str(value)
            for key, value in (doc.metadata or {}).items()
        }
        metadata.update({'title': title, 'author': 'Emeline Cartier', 'subject': 'Open Intelligence Casebook - édition pédagogique publique', 'keywords': keywords, 'creator': 'Open Intelligence Casebook', 'producer': 'Open Intelligence Casebook', 'creationDate': '', 'modDate': ''})
        doc.set_metadata(metadata)
        metadata_pdf = td/'metadata.pdf'
        doc.save(metadata_pdf, garbage=4, deflate=True, clean=True, no_new_id=True)
        doc.close()
        metadata_pdf.replace(out)

        # PyMuPDF preserves the upstream trailer /ID, which may vary
        # even when every content byte is stable. Normalize only
        # the two fixed-width 16-byte IDs without changing file offsets.
        pdf = out.read_bytes()
        marker = b'/ID[<'
        start = pdf.rfind(marker)
        if start < 0:
            trailer = re.search(
                rb'trailer\s*<<(.*?)>>\s*startxref\s*\d+\s*%%EOF\s*$',
                pdf,
                re.DOTALL,
            )
            if trailer is None:
                raise RuntimeError(f'{out}: trailer PDF introuvable')
            stable_id = hashlib.sha256(pdf).hexdigest()[:32].upper().encode('ascii')
            trailer_id = b'\n/ID[<' + stable_id + b'><' + stable_id + b'>]'
            pdf = pdf[:trailer.end(1)] + trailer_id + pdf[trailer.end(1):]
            out.write_bytes(pdf)
            start = pdf.rfind(marker)
        first_start = start + len(marker)
        first_end = pdf.find(b'>', first_start)
        second_start = pdf.find(b'<', first_end) + 1
        second_end = pdf.find(b'>', second_start)
        if first_end - first_start != 32 or second_end - second_start != 32:
            raise RuntimeError(f'{out}: format /ID inattendu')
        zeros = b'0' * 32
        normalized = (pdf[:first_start] + zeros + pdf[first_end:second_start] +
                      zeros + pdf[second_end:])
        stable_id = hashlib.sha256(normalized).hexdigest()[:32].upper().encode('ascii')
        normalized = (normalized[:first_start] + stable_id + normalized[first_end:second_start] +
                      stable_id + normalized[second_end:])
        out.write_bytes(normalized)
        validate_text_layer(out)


def validate_pdf_repository_links(links: list[dict], declared: set[str]) -> None:
    prefix = f'{REPO_URL}/blob/main/'
    prefix_path = urlsplit(prefix).path
    invalid = set()
    for link in links:
        uri = link.get('uri') or ''
        if uri.startswith(prefix):
            target = unquote(urlsplit(uri).path.removeprefix(prefix_path))
            if target not in declared:
                invalid.add(target)
    if invalid:
        raise RuntimeError(f'Liens PDF vers des fichiers hors manifeste : {", ".join(sorted(invalid))}')


def validate_pdf_internal_links(doc: fitz.Document, links: list[dict]) -> None:
    destinations = doc.resolve_names()
    for link in links:
        if link['kind'] not in {fitz.LINK_GOTO, fitz.LINK_NAMED}:
            continue
        page = link.get('page', -1)
        if page < 0 and link['kind'] == fitz.LINK_NAMED:
            # The annotation's PDF string preserves accented names in MuPDF.
            kind, name = doc.xref_get_key(link['xref'], 'Dest')
            if kind == 'null':
                kind, name = doc.xref_get_key(link['xref'], 'A/D')
            if kind == 'name':
                name = name.removeprefix('/')
            page = destinations.get(name, {}).get('page', -1)
        if not 0 <= page < len(doc):
            raise RuntimeError(f'{doc.name}: destination interne PDF introuvable (xref {link["xref"]})')


def validate_pdf(path: Path, expected_title: str, min_pages: int = 8,
                 min_text: int = 10000, min_links: int = 8) -> None:
    validate_text_layer(path)
    doc = fitz.open(path)
    if len(doc) < min_pages: raise RuntimeError(f'{path}: rapport trop court ({len(doc)} pages)')
    if not all(abs(p.rect.width-595.28) < 1.0 and abs(p.rect.height-841.89) < 1.0 for p in doc): raise RuntimeError(f'{path}: format non A4')
    if sum(len(p.get_text().strip()) for p in doc) < min_text: raise RuntimeError(f'{path}: texte insuffisant / non sélectionnable')
    links = []
    for page in doc:
        links.extend(page.get_links())
    bad = [x for x in links if (x.get('uri') or '').lower().startswith('file:')]
    if bad: raise RuntimeError(f'{path}: liens file:// détectés')
    if [x for x in links if x.get('kind') == fitz.LINK_LAUNCH]: raise RuntimeError(f'{path}: liens vers des fichiers locaux détectés')
    validate_pdf_repository_links(links, read_manifest(ROOT))
    validate_pdf_internal_links(doc, links)
    if len([x for x in links if x.get('uri')]) < min_links: raise RuntimeError(f'{path}: trop peu de liens sources')
    if doc.metadata.get('title') != expected_title: raise RuntimeError(f'{path}: métadonnée titre incorrecte')
    doc.close()


def sha256(path: Path) -> str:
    h=hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda:f.read(1024*1024), b''): h.update(chunk)
    return h.hexdigest()


def write_publication_files() -> None:
    """Write the checksums without modifying the declared publication inventory."""
    declared = sorted(ROOT / path for path in read_manifest(ROOT))
    inventory = set(declared)
    checksummed = []
    for case in (C1, C2, C3, C4, C5):
        if case in (C1, C2):
            checksummed.append(case / 'data/key_metrics.csv')
        checksummed.append(case / 'provenance.csv')
        checksummed.extend(
            path for path in declared if path.parent == case / 'figures' and path.suffix == '.svg'
        )
        checksummed.append(case / 'report.pdf')
    checksummed.extend([ROOT / 'READING_GUIDE.pdf', ROOT / 'BEGINNER_READING_TEST.pdf'])
    checksummed.extend(
        path for path in declared
        if path.parent in (C1 / 'data', C2 / 'data', C5 / 'data') and path.name != 'key_metrics.csv'
    )
    undeclared = set(checksummed) - inventory
    if undeclared:
        paths = ', '.join(path.relative_to(ROOT).as_posix() for path in sorted(undeclared))
        raise RuntimeError(f'Artefacts à vérifier absents du manifeste : {paths}')

    lines = [
        f'{sha256(path)}  {path.relative_to(ROOT).as_posix()}'
        for path in checksummed
    ]
    (PUB / 'checksums.sha256').write_text('\n'.join(lines) + '\n', encoding='utf-8', newline='\n')


def validate_public_provenance() -> None:
    required = {
        'claim_id', 'source_id', 'evidence_role', 'information_lineage',
        'independence_note', 'scope_limit',
    }
    tables = {}
    for case_dir in (C1, C2, C3, C4, C5):
        with (case_dir/'provenance.csv').open(encoding='utf-8', newline='') as f:
            reader = csv.DictReader(f)
            if not required.issubset(reader.fieldnames or []):
                raise RuntimeError(f'{case_dir}: schéma de provenance incomplet')
            rows = list(reader)
        if len({row['claim_id'] for row in rows}) < 8:
            raise RuntimeError(f'{case_dir}: moins de huit affirmations publiques tracées')
        if any(not row['information_lineage'] for row in rows):
            raise RuntimeError(f'{case_dir}: lignée informationnelle manquante')
        tables[case_dir.name] = rows

    case2 = tables[C2.name]
    shared = {
        row['source_id']: row['information_lineage']
        for row in case2 if row['source_id'] in {'S-016', 'S-030'}
    }
    if shared != {
        'S-016': 'DFRLAB-CHECKFIRST-SHARED-STUDY',
        'S-030': 'DFRLAB-CHECKFIRST-SHARED-STUDY',
    }:
        raise RuntimeError('Case 02: étude commune DFRLab/CheckFirst mal déclarée')
    if any(row['source_id'] == 'S-029' and row['claim_id'] != 'C2-PUB-008' for row in case2):
        raise RuntimeError('Case 02: la source data-void dépasse son périmètre LLM')


FORBIDDEN_TOKENS = ['/mnt/data/','C:\\Users\\','file://','private-user-images.githubusercontent.com']


def public_text_files() -> list[Path]:
    """Audience-facing documentation and data declared in the publication inventory."""
    paths = sorted(ROOT / name for name in read_manifest(ROOT))
    return [
        path for path in paths
        if path.suffix.lower() in {'.md', '.csv', '.json', '.sha256'}
        and path.relative_to(ROOT).parts[0] not in {'.github', 'tests', 'tools'}
        and path != PUB / 'release-checklist.md'
    ]


def validate_repository() -> None:
    validate_public_provenance()
    validate_svgs(ROOT, read_manifest(ROOT))

    # Sensitive/local-path scan over audience-facing documentation and data.
    # Build tooling is excluded because it necessarily contains the patterns used by the scanner itself.
    forbidden=FORBIDDEN_TOKENS
    for p in public_text_files():
        try: text=p.read_text(encoding='utf-8')
        except UnicodeDecodeError: continue
        for token in forbidden:
            if token in text: raise RuntimeError(f'{p}: token interdit {token}')

    validate_pdf(C1/'report.pdf','Titane et résilience de la filière aéronautique civile européenne - Case 01')
    validate_pdf(C3/'report.pdf','Interférences GNSS et aviation civile européenne - Case 03', min_pages=8)
    validate_pdf(C2/'report.pdf','Portal Kombat / Pravda - comprendre un écosystème informationnel par l’OSINT - Case 02')
    validate_pdf(C4/'report.pdf','XZ Utils - comprendre une compromission logicielle - Case 04', min_pages=8)
    validate_pdf(C5/'report.pdf','NetSupport - identifier un poste contrôlé à distance - Case 05', min_pages=6)
    validate_pdf(ROOT/'READING_GUIDE.pdf','Comprendre le renseignement et lire les quatre études',
                 min_pages=3, min_text=4000, min_links=8)

    validate_pdf(ROOT/'BEGINNER_READING_TEST.pdf', 'Tester la compréhension des casebooks',
                 min_pages=2, min_text=3000, min_links=1)

    # checksums verify
    for line in (PUB/'checksums.sha256').read_text(encoding='utf-8').splitlines():
        digest, rel=line.split('  ',1)
        if sha256(ROOT/rel)!=digest: raise RuntimeError(f'Checksum incorrect: {rel}')


def write_release_checklist() -> None:
    """Write the release checklist from checks executed by this build.

    Called only after validate_repository() has passed. Automated lines report what was
    actually checked; commitments that no code verifies are listed separately.
    """
    sys.path.insert(0, str(ROOT/'tools'))
    import check_case

    cases = (C1, C2, C3, C4, C5)
    common_files = ("report.md", "evidence-map.md", "provenance.csv", "sources.md")
    case4_files = ("citations-ledger.json", "source-extracts.md", "evidence-register.md")
    problems = {
        case.name: check_case.check_case(
            case, required_files=common_files + (case4_files if case == C4 else ())
        )
        for case in cases
    }
    failing = {name: issues for name, issues in problems.items() if issues}
    if failing:
        raise RuntimeError(f'Traçabilité des cas en échec : {failing}')
    for path in public_text_files():
        if not path.is_relative_to(C4):
            continue
        text = path.read_text(encoding='utf-8')
        if 'avatars.githubusercontent.com' in text or 'VERDICT DU TEST DU WORKSPACE' in text:
            raise RuntimeError(f'{path}: assainissement du Case 04 incomplet')

    def claims(case_dir: Path) -> int:
        with (case_dir/'provenance.csv').open(encoding='utf-8', newline='') as f:
            return len({row['claim_id'] for row in csv.DictReader(f)})

    def pdf_facts(path: Path) -> str:
        doc = fitz.open(path)
        uri = sum(1 for page in doc for link in page.get_links() if link.get('uri'))
        facts = f'{len(doc)} pages, {uri} liens web'
        doc.close()
        return facts

    svg_count = sum(path.endswith('.svg') for path in read_manifest(ROOT))
    checksum_lines = (PUB/'checksums.sha256').read_text(encoding='utf-8').splitlines()
    case_list = ', '.join(f'`{name}`' for name in problems)
    tokens = ', '.join(f'`{token}`' for token in FORBIDDEN_TOKENS)
    lines = [
        '# Contrôle de publication — édition publique',
        '',
        '**État des contrôles automatiques : PASS.** Rapport produit à la fin de la construction. '
        'La revue humaine et la décision de publication se consignent séparément pour chaque édition.',
        '',
        '## Contrôles automatiques',
        '',
        f'- [x] Traçabilité de chaque cas (`tools/check_case.py`) : {case_list} — aucun problème.',
        f'- [x] Provenance publique : Case 01 : {claims(C1)} affirmations ; Case 02 : {claims(C2)} ; '
        f'Case 03 : {claims(C3)} ; Case 04 : {claims(C4)} ; Case 05 : {claims(C5)} (minimum 8 par cas, lignée informationnelle renseignée).',
        '- [x] Case 02 : étude commune DFRLab / CheckFirst déclarée comme une seule lignée ; source S-029 bornée à C2-PUB-008.',
        '- [x] Case 04 : aucune URL d\'avatar ni section interne d\'évaluation dans les fichiers publiés.',
        f'- [x] Fichiers SVG : {svg_count} fichiers analysés sans erreur.',
        f'- [x] PDF : Case 01 ({pdf_facts(C1/"report.pdf")}), Case 02 ({pdf_facts(C2/"report.pdf")}), '
        f'Case 03 ({pdf_facts(C3/"report.pdf")}), Case 04 ({pdf_facts(C4/"report.pdf")}), Case 05 ({pdf_facts(C5/"report.pdf")}), '
        f'guide de lecture ({pdf_facts(ROOT/"READING_GUIDE.pdf")}), '
        f'test débutant ({pdf_facts(ROOT/"BEGINNER_READING_TEST.pdf")}) ; '
        'format A4, texte sélectionnable, titre conforme, aucun lien `file://` ni lien vers un fichier local.',
        f'- [x] Recherche de motifs interdits ({tokens}) dans {len(public_text_files())} fichiers publics : aucune occurrence.',
        f'- [x] Empreintes SHA-256 : {len(checksum_lines)} fichiers générés vérifiés (`checksums.sha256`).',
        '',
        '## Revue humaine de l’édition',
        '',
        '- Vérifier le périmètre du snapshot, l’historique exporté et la minimisation.',
        '- Vérifier les droits de redistribution et l’attribution des sources. Voir la [revue des droits](rights-review.md).',
        '- Confirmer la cohérence entre conclusions, preuves et limites, pour chaque cas.',
        '- Contrôler l’accessibilité des documents et les mentions de licence et de transparence IA.',
        '- Consigner la décision de publication pour la version et les empreintes examinées.',
        '',
        '```text',
        'TECHNICAL CHECKS: PASS',
        '```',
        '',
    ]
    (PUB/'release-checklist.md').write_text('\n'.join(lines), encoding='utf-8', newline='\n')


def main() -> None:
    generate_figures()
    build_pdf(C1, 'Titane et résilience de la filière aéronautique civile européenne - Case 01', 'OSINT, aéronautique, titane, supply chain, résilience, Europe, data engineering')
    build_pdf(C2, 'Portal Kombat / Pravda - comprendre un écosystème informationnel par l’OSINT - Case 02', 'OSINT, FIMI, Portal Kombat, Pravda, DISARM, ACH, graphe, Europe')
    build_pdf(C3, 'Interférences GNSS et aviation civile européenne - Case 03', 'OSINT, GNSS, brouillage, leurrage, aviation civile, EASA, OACI, ACH, Europe')
    build_pdf(C4, 'XZ Utils - comprendre une compromission logicielle - Case 04', 'OSINT, cyber, XZ Utils, chronologie, sources, limites')
    build_pdf(C5, 'NetSupport - identifier un poste contrôlé à distance - Case 05', 'investigation réseau, NetSupport, Zeek, Suricata, Python, exercice')
    build_pdf(ROOT, 'Comprendre le renseignement et lire les quatre études',
              'renseignement, OSINT, initiation, analyse criminelle, guide', stem='READING_GUIDE')
    build_pdf(ROOT, 'Tester la compréhension des casebooks',
              'lecture, débutants, questionnaire, compréhension', stem='BEGINNER_READING_TEST')
    write_publication_files()
    validate_repository()
    write_release_checklist()
    print('PUBLICATION_BUILD=PASS')
    print(f'CASE01_PAGES={len(fitz.open(C1/"report.pdf"))}')
    print(f'CASE02_PAGES={len(fitz.open(C2/"report.pdf"))}')
    print(f'CASE03_PAGES={len(fitz.open(C3/"report.pdf"))}')
    print(f'CASE04_PAGES={len(fitz.open(C4/"report.pdf"))}')
    print(f'CASE05_PAGES={len(fitz.open(C5/"report.pdf"))}')
    print(f'GUIDE_PAGES={len(fitz.open(ROOT/"READING_GUIDE.pdf"))}')

if __name__=='__main__':
    main()
