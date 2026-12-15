#!/usr/bin/env python3
"""Assemble le rapport de suivi complet (Markdown et Word) a partir des documents du depot.

Sources : docs/rapport/*.md (introduction, resumes par sprint, annexes), docs/sprints/sprint-N/*.md,
docs/bilan-mvp.md, docs/backlog.md, docs/reflexion.md. Rien n'est recopie a la main : si un journal de
sprint change, relancer ce script regenere le rapport.

Usage : python scripts/build_rapport.py        (necessite : pip install python-docx)
Sorties : docs/rapport-de-suivi.md et docs/rapport-de-suivi.docx
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"

SPRINTS = {
    1: "Fondations techniques et première structure du site",
    2: "Un joueur peut se connecter et voir les cartes",
    3: "Le parcours de scan fonctionne de bout en bout",
    4: "Collection personnelle, RGPD et IA mesurable",
}
SPRINT_DOCS = [
    ("planning.md", "Planning du sprint"),
    ("journal-technique.md", "Journal technique"),
    ("revue.md", "Revue de sprint"),
    ("retro-et-feedback.md", "Rétrospective et feedback"),
]


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def clean_links(text: str) -> str:
    """Les liens vers d'autres fichiers .md n'ont pas de sens dans un document unique : on garde le texte."""
    return re.sub(r"\[([^\]]+)\]\((?!https?://)[^)]*\)", r"\1", text)


def shift_headings(text: str, by: int, drop_title: bool = True) -> str:
    """Decale les titres de `by` niveaux (hors blocs de code) ; supprime le titre H1 d'ouverture si demande."""
    out, in_code, first = [], False, True
    for line in text.splitlines():
        if line.startswith("```"):
            in_code = not in_code
        m = re.match(r"^(#{1,6}) (.*)", line) if not in_code else None
        if m:
            if first and drop_title and len(m.group(1)) == 1:
                first = False
                continue
            first = False
            out.append("#" * min(6, len(m.group(1)) + by) + " " + m.group(2))
        else:
            if line.strip():
                first = False
            out.append(line)
    return "\n".join(out).strip() + "\n"


def build_markdown() -> str:
    intro = clean_links(read(DOCS / "rapport" / "00-intro.md"))
    intro = intro.replace("## Contexte du projet", "# Chapitre 1 : Contexte du projet")
    for h in ("Vision produit", "Architecture imposée", "Périmètre du MVP"):
        intro = intro.replace(f"### {h}", f"## {h}")
    intro = intro.replace("## Méthode Scrum appliquée", "# Chapitre 2 : Méthode Scrum appliquée et vue d'ensemble\n\n## Organisation Scrum")

    parts = [intro]
    for n, title in SPRINTS.items():
        parts.append(f"# Chapitre {n + 2} : Sprint {n}, {title}\n")
        parts.append(clean_links(read(DOCS / "rapport" / f"S{n}-resume.md")))
        for filename, heading in SPRINT_DOCS:
            body = shift_headings(clean_links(read(DOCS / "sprints" / f"sprint-{n}" / filename)), 1)
            parts.append(f"## {heading}\n\n{body}")

    parts.append("# Chapitre 7 : Synthèse et bilan du MVP\n")
    parts.append(shift_headings(clean_links(read(DOCS / "bilan-mvp.md")), 1))
    parts.append("## Backlog produit\n\n" + shift_headings(clean_links(read(DOCS / "backlog.md")), 1))
    parts.append("# Chapitre 8 : Réflexion finale\n")
    parts.append(shift_headings(clean_links(read(DOCS / "reflexion.md")), 1))
    parts.append("# Annexes\n")
    parts.append(clean_links(read(DOCS / "rapport" / "90-annexes.md")))
    slides = ["## Annexe F : Comptes rendus de sprint (une page par sprint)\n",
              "Une diapositive par sprint, au format demandé : titre du sprint, backlog du sprint, revue de sprint (feedbacks), "
              "rétrospective, objectif et captures de l'incrément.\n"]
    slides += [f"![Compte rendu du sprint {n}](compte-rendu/slides/sprint-{n}.png)\n" for n in SPRINTS]
    parts.append("\n".join(slides))

    text = "\n\n".join(p.strip() + "\n" for p in parts)

    # Sommaire des chapitres, insere apres le bloc de presentation
    chapters = re.findall(r"^# (.+)$", text, flags=re.M)[1:]
    toc = "## Sommaire\n\n" + "\n".join(f"- {c}" for c in chapters) + "\n"
    marker = "## Comment lire ce rapport"
    text = text.replace(marker, toc + "\n" + marker, 1)
    return text


# ---------------------------------------------------------------- Word

def build_docx(markdown: str, out: Path) -> None:
    from docx import Document
    from docx.enum.table import WD_TABLE_ALIGNMENT
    from docx.enum.section import WD_ORIENT, WD_SECTION
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Cm, Pt, RGBColor

    doc = Document()
    section = doc.sections[0]
    section.page_width, section.page_height = Cm(21.0), Cm(29.7)  # A4
    section.left_margin = section.right_margin = Cm(2)
    section.top_margin = section.bottom_margin = Cm(2)

    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(10.5)
    normal.element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")
    teal = RGBColor(0x0F, 0x76, 0x6E)
    for name, size in (("Heading 1", 20), ("Heading 2", 15), ("Heading 3", 12.5), ("Heading 4", 11)):
        st = doc.styles[name]
        st.font.name = "Calibri"
        st.font.size = Pt(size)
        st.font.bold = True
        st.font.color.rgb = teal
        st.element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")

    # numero de page en pied de page
    p = section.footer.paragraphs[0]
    p.alignment = 1
    run = p.add_run("Rapport de suivi DechetsMasters, page ")
    run.font.size = Pt(8.5)
    for kind, text in (("begin", None), (None, "PAGE"), ("end", None)):
        r = p.add_run()
        r.font.size = Pt(8.5)
        if kind:
            fc = OxmlElement("w:fldChar")
            fc.set(qn("w:fldCharType"), kind)
            r._r.append(fc)
        else:
            it = OxmlElement("w:instrText")
            it.set(qn("xml:space"), "preserve")
            it.text = text
            r._r.append(it)

    inline = re.compile(r"(\*\*[^*]+\*\*|`[^`]+`|\[[^\]]+\]\(https?://[^)]+\)|~~[^~]+~~)")

    def add_inline(par, text: str, size=None, bold=False):
        for chunk in inline.split(text):
            if not chunk:
                continue
            if chunk.startswith("**") and chunk.endswith("**"):
                r = par.add_run(chunk[2:-2]); r.bold = True
            elif chunk.startswith("`") and chunk.endswith("`"):
                r = par.add_run(chunk[1:-1]); r.font.name = "Consolas"; r.font.size = Pt((size or 10.5) - 1)
                rpr = r._r.get_or_add_rPr(); rpr.rFonts.set(qn("w:eastAsia"), "Consolas")
            elif chunk.startswith("["):
                m = re.match(r"\[([^\]]+)\]\((https?://[^)]+)\)", chunk)
                r = par.add_run(f"{m.group(1)} ({m.group(2)})")
            elif chunk.startswith("~~"):
                r = par.add_run(chunk[2:-2]); r.font.strike = True
            else:
                r = par.add_run(chunk)
            if size:
                r.font.size = Pt(size)
            if bold:
                r.bold = True

    def shade(cell, color):
        tcpr = cell._tc.get_or_add_tcPr()
        shd = OxmlElement("w:shd")
        shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto"); shd.set(qn("w:fill"), color)
        tcpr.append(shd)

    def add_table(rows: list[list[str]]):
        # Un tableau a en-tete vide (| | |) est une fiche « libelle : valeur » : pas de ligne d'en-tete, 1re colonne en gras
        keyvalue = all(not c for c in rows[0])
        if keyvalue:
            rows = rows[1:]
        ncols = max(len(r) for r in rows)
        table = doc.add_table(rows=len(rows), cols=ncols)
        table.style = "Table Grid"
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        table.autofit = False
        total = 17.0
        if ncols == 2:
            widths = [4.2, total - 4.2]
        else:
            # largeur de chaque colonne proportionnelle a la longueur de son contenu (bornee), pour eviter les colonnes etroites illisibles
            plain = lambda t: re.sub(r"[*`]|\[([^\]]+)\]\([^)]*\)", r"\1", t)
            weights = []
            for j in range(ncols):
                longest = max((len(plain(r[j])) for r in rows if j < len(r)), default=0)
                weights.append(min(max(longest, 7), 48) ** 0.85)
            widths = [max(1.5, total * w / sum(weights)) for w in weights]
            widths = [w * total / sum(widths) for w in widths]
        for i, row in enumerate(rows):
            trpr = table.rows[i]._tr.get_or_add_trPr()
            cant = OxmlElement("w:cantSplit"); trpr.append(cant)
            if i == 0 and not keyvalue:
                head = OxmlElement("w:tblHeader"); trpr.append(head)
            for j in range(ncols):
                cell = table.cell(i, j)
                cell.width = Cm(widths[j])
                cell.text = ""
                par = cell.paragraphs[0]
                par.paragraph_format.space_after = Pt(1)
                is_head = (i == 0 and not keyvalue)
                add_inline(par, row[j] if j < len(row) else "", size=8.5, bold=is_head or (keyvalue and j == 0))
                if is_head:
                    shade(cell, "D9ECE8")
                elif keyvalue and j == 0:
                    shade(cell, "EEF6F4")
        doc.add_paragraph().paragraph_format.space_after = Pt(2)

    lines = markdown.splitlines()
    landscape = [False]
    images_done = 0
    i, first_h1, in_code, code_buf = 0, True, False, []
    while i < len(lines):
        line = lines[i]
        if line.startswith("```"):
            if in_code:
                par = doc.add_paragraph()
                par.paragraph_format.left_indent = Cm(0.5)
                r = par.add_run("\n".join(code_buf)); r.font.name = "Consolas"; r.font.size = Pt(8.5)
                code_buf, in_code = [], False
            else:
                in_code = True
            i += 1
            continue
        if in_code:
            code_buf.append(line); i += 1; continue

        if line.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if not (any(cells) and all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c)):
                    rows.append(cells)
                i += 1
            add_table(rows)
            continue

        m = re.match(r"^(#{1,6}) (.*)", line)
        if m:
            level, text = len(m.group(1)), m.group(2)
            if level == 1 and first_h1:
                t = doc.add_paragraph(); t.alignment = 1
                r = t.add_run(text); r.bold = True; r.font.size = Pt(26); r.font.color.rgb = teal
                first_h1 = False
            else:
                if text.startswith("Annexe F"):
                    sec = doc.add_section(WD_SECTION.NEW_PAGE)
                    sec.orientation = WD_ORIENT.LANDSCAPE
                    sec.page_width, sec.page_height = sec.page_height, sec.page_width
                    sec.left_margin = sec.right_margin = Cm(1.5)
                    sec.top_margin = sec.bottom_margin = Cm(1.2)
                    landscape[0] = True
                h = doc.add_heading(level=min(level, 4))
                if level == 1 or (level == 2 and text in ("Sommaire", "Comment lire ce rapport")):
                    h.paragraph_format.page_break_before = not (level == 2 and text.startswith("Annexe F"))
                add_inline(h, text)
            i += 1
            continue

        im = re.match(r"^!\[[^\]]*\]\(([^)]+)\)", line)
        if im:
            par = doc.add_paragraph()
            par.alignment = 1
            if images_done > 0:
                par.paragraph_format.page_break_before = True
            width = Cm(26.0) if landscape[0] else Cm(16.5)
            par.add_run().add_picture(str(DOCS / im.group(1)), width=width)
            images_done += 1
        elif re.match(r"^\s*[-*] ", line):
            par = doc.add_paragraph(style="List Bullet")
            add_inline(par, re.sub(r"^\s*[-*] ", "", line))
        elif re.match(r"^\s*\d+\. ", line):
            par = doc.add_paragraph(style="List Number")
            add_inline(par, re.sub(r"^\s*\d+\. ", "", line))
        elif line.startswith(">"):
            par = doc.add_paragraph()
            par.paragraph_format.left_indent = Cm(0.8)
            add_inline(par, line.lstrip("> ").strip())
            for r in par.runs:
                r.italic = True
        elif line.strip():
            add_inline(doc.add_paragraph(), line.strip())
        i += 1

    doc.save(out)


def main() -> int:
    markdown = build_markdown()
    if "—" in markdown:
        print("Attention : tiret cadratin present dans le rapport", file=sys.stderr)
        return 1
    (DOCS / "rapport-de-suivi.md").write_text(markdown, encoding="utf-8")
    print(f"docs/rapport-de-suivi.md : {len(markdown.split())} mots")
    try:
        build_docx(markdown, DOCS / "rapport-de-suivi.docx")
        print("docs/rapport-de-suivi.docx")
    except ImportError:
        print("python-docx absent : pip install python-docx pour generer le fichier Word", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
