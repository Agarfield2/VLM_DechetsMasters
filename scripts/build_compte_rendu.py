#!/usr/bin/env python3
"""Genere le compte rendu de sprint (une diapositive par sprint) au format du tableau de l'enseignant :
titre du sprint, backlog du sprint, revue de sprint (feedbacks), retrospective (3 cases),
objectif et captures de l'increment. Les captures sont de vraies captures de chaque version
(tags Git sprint-1 a sprint-4), dans docs/compte-rendu/captures/.

Usage : python scripts/build_compte_rendu.py        (pptx)
        python scripts/build_compte_rendu.py png    (PNG des diapositives, macOS)
(necessite : pip install python-pptx pillow)
Sortie : docs/compte-rendu/compte-rendu-sprints.pptx
"""
from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parent.parent
CAP = ROOT / "docs" / "compte-rendu" / "captures"
OUT = ROOT / "docs" / "compte-rendu" / "compte-rendu-sprints.pptx"

TEAL = RGBColor(0x0F, 0x76, 0x6E)
INK = RGBColor(0x12, 0x30, 0x2B)
LINE = RGBColor(0x2B, 0x3A, 0x37)
LIGHT = RGBColor(0xEE, 0xF6, 0xF4)
GOOD = RGBColor(0xE3, 0xF3, 0xE6)
BAD = RGBColor(0xFC, 0xEB, 0xD9)
ACT = RGBColor(0xE2, 0xEC, 0xF8)

SPRINTS = [
    {
        "n": 1, "points": "8 / 8 points livrés",
        "objectif": "Poser les fondations techniques et obtenir une première version structurée du site : page d'accueil, navigation mobile first et base de données de 30 cartes de déchets.",
        "backlog": ["Page d'accueil et navigation : 3 pts", "Base de données des cartes : 5 pts", "Aussi : charte graphique, dépôt Git, docker-compose"],
        "feedbacks": ["Accueil compris en quelques secondes.", "Onglet Scan à mettre plus en avant (backlog).", "Peu commune et rare trop proches : légende ajoutée au Sprint 2."],
        "bien": ["30 cartes chargées du premier coup", "Tests de navigation : 2 défauts trouvés tôt"],
        "moins": ["Commits d'Armand en cours de sprint : conflits", "Docker non testé (absent de la machine)"],
        "actions": ["Vérifier Docker (Armand)", "Point de synchro en début de sprint", "Branche avant le 1er commit"],
        "captures": [("s1-1-accueil.jpg", "Accueil"), ("s1-2-apercu-cartes.jpg", "Aperçu des cartes"), ("s1-3-catalogue-provisoire.jpg", "Page provisoire"), ("s1-4-page-404.jpg", "Page 404"), ("s1-5-accueil-ordinateur.jpg", "Version ordinateur")],
        "chiffres": [("5", "tests Vitest"), ("30", "cartes en base"), ("7", "familles de déchets"), ("375 px", "vérifié mobile")],
    },
    {
        "n": 2, "points": "10 / 10 points engagés (capacité 12)",
        "objectif": "Un joueur peut créer un compte, se connecter, puis parcourir le catalogue et ouvrir une carte, avec sa rareté clairement indiquée.",
        "backlog": ["Création de compte et connexion : 5 pts", "Affichage des cartes : 3 pts", "Système de rareté : 2 pts", "2 points de marge laissés libres"],
        "feedbacks": ["Raretés comprises grâce aux couleurs.", "« Apparitions » ambigu : à reformuler.", "Source des durées de dégradation à citer."],
        "bien": ["Tests : 2 bugs d'interface vus avant les joueurs", "Backend sûr : JWT falsifié, injection SQL testés"],
        "moins": ["2 tests faux écrits sur des hypothèses", "Docker et GitHub toujours non vérifiés"],
        "actions": ["Cadrage IA avec Armand", "Relire les 30 cartes (PO)", "Mettre en place la CI"],
        "captures": [("s2-1-inscription.jpg", "Inscription"), ("s2-2-erreurs-formulaire.jpg", "Erreurs de saisie"), ("s2-3-catalogue-filtres.jpg", "Catalogue"), ("s2-4-filtre-legendaire.jpg", "Filtre Légendaire"), ("s2-5-fiche-carte.jpg", "Fiche d'une carte")],
        "chiffres": [("41", "tests PHPUnit"), ("22", "tests Vitest"), ("4", "niveaux de rareté"), ("8 à 72", "caractères du mot de passe")],
    },
    {
        "n": 3, "points": "12 / 12 points livrés",
        "objectif": "Le parcours de scan fonctionne de bout en bout : consentement, photo, identification par l'IA, correction manuelle quand elle doute. L'application marche même sans modèle entraîné.",
        "backlog": ["Recherche et scan des déchets : 8 pts", "Reconnaissance IA, part 1 : 4 pts sur 13", "Service IA, classifieur de démo, mapping des classes"],
        "feedbacks": ["Consentement clair et rassurant.", "Écran « pas sûr » compris, « 41 % » peu lisible.", "Tester sacs transparents et objets mouillés."],
        "bien": ["Test sur pile réelle : bug invisible trouvé", "Détecteur d'Armand intégré sans le modifier"],
        "moins": ["Modèle réel non exécuté (disque plein)", "Capacité pleine (12/12), aucune marge"],
        "actions": ["Test de bout en bout dans la définition de terminé", "Mesurer le modèle sur de vraies photos", "Accès GitHub à débloquer"],
        "captures": [("s3i-1-page-scan.jpg", "Page de scan"), ("s3i-2-apercu-photo.jpg", "Aperçu de la photo"), ("s3i-3-incertain.jpg", "L'IA hésite (41 %)"), ("s3i-4-correction-manuelle.jpg", "Correction manuelle"), ("s3i-5-fiche-carte.jpg", "Fiche de la carte")],
        "icones": True,
        "chiffres": [("64", "tests PHPUnit"), ("54", "tests Python"), ("37", "tests Vitest"), ("12/12", "parcours de bout en bout")],
    },
    {
        "n": 4, "points": "8 / 8 points livrés",
        "objectif": "Le joueur retrouve ses cartes dans sa collection (doublons, progression par famille). Le minimum RGPD est respecté, l'IA est mesurable, le projet se lance et se démontre depuis le README.",
        "backlog": ["Collection personnelle : 5 pts", "Reconnaissance IA, part 2 : 3 pts sur 13", "Aussi : RGPD, CI, README, démo, bilan"],
        "feedbacks": ["Progression par famille motivante.", "Cartes verrouillées : curiosité, indice à ajouter.", "Export des données demandé (backlog)."],
        "bien": ["Test a trouvé un bug réel (dernier exemplaire)", "Script de bout en bout : 17 vérifications"],
        "moins": ["Docker et CI jamais exécutés", "Actions externes revenues 4 sprints de suite"],
        "actions": ["Docker + CI à vérifier sur GitHub", "Mesurer l'IA (essais Qwen concluants)", "Faites depuis : cartes relues, dépôt poussé"],
        "captures": [("s4i-1-collection.jpg", "Ma collection"), ("s4i-2-cartes-doublon.jpg", "Cartes et doublon ×2"), ("s4i-3-nouvelle-carte.jpg", "Nouvelle carte"), ("s4i-4-suppression-compte.jpg", "Suppression de compte"), ("s4i-5-confidentialite.jpg", "Confidentialité")],
        "icones": True,
        "chiffres": [("0,95", "confiance moyenne, bonne réponse (mesure de l'équipe)"), ("0,47", "confiance moyenne, mauvaise réponse (mesure de l'équipe)"), ("198", "tests : 79 PHP, 53 interface, 66 Python"), ("17/17", "parcours de bout en bout")],
    },
]


def box(slide, x, y, w, h, fill=None, line=LINE, width=1.5):
    s = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    s.shadow.inherit = False
    if fill is None:
        s.fill.background()
    else:
        s.fill.solid(); s.fill.fore_color.rgb = fill
    s.line.color.rgb = line
    s.line.width = Pt(width)
    return s


def text(slide, x, y, w, h, paragraphs, size=11, bold=False, color=INK, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, bullet=False):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Inches(0.06)
    tf.margin_top = tf.margin_bottom = Inches(0.03)
    items = paragraphs if isinstance(paragraphs, list) else [paragraphs]
    for i, p in enumerate(items):
        par = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        par.alignment = align
        par.space_after = Pt(1.5)
        r = par.add_run()
        r.text = ("• " + p) if bullet else p
        r.font.size = Pt(size); r.font.bold = bold; r.font.color.rgb = color; r.font.name = "Arial"
    return tb


def label(slide, x, y, w, caption, size=12):
    text(slide, x, y, w, 0.3, caption, size=size, bold=True, color=TEAL)


def picture(slide, path: Path, x, y, w, h):
    """Place l'image dans le cadre (x, y, w, h) en conservant ses proportions, centree."""
    with Image.open(path) as im:
        iw, ih = im.size
    scale = min(w / iw, h / ih)
    pw, ph = iw * scale, ih * scale
    px, py = x + (w - pw) / 2, y + (h - ph) / 2
    slide.shapes.add_picture(str(path), Inches(px), Inches(py), Inches(pw), Inches(ph))
    frame = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(px), Inches(py), Inches(pw), Inches(ph))
    frame.fill.background(); frame.line.color.rgb = LINE; frame.line.width = Pt(1); frame.shadow.inherit = False


def build_slide(prs, d):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    n = d["n"]
    # --- colonne gauche
    box(slide, 0.3, 0.3, 4.55, 0.85, fill=TEAL)
    text(slide, 0.3, 0.3, 4.55, 0.85, [f"SPRINT {n}", d["points"]], size=13, color=RGBColor(255, 255, 255), anchor=MSO_ANCHOR.MIDDLE, align=PP_ALIGN.CENTER)
    slide.shapes[-1].text_frame.paragraphs[0].runs[0].font.size = Pt(24)
    slide.shapes[-1].text_frame.paragraphs[0].runs[0].font.bold = True

    box(slide, 0.3, 1.25, 4.55, 1.35)
    label(slide, 0.35, 1.27, 4.4, "BACKLOG DU SPRINT")
    text(slide, 0.35, 1.58, 4.45, 1.0, d["backlog"], size=10.5, bullet=True)

    box(slide, 0.3, 2.7, 4.55, 1.55)
    label(slide, 0.35, 2.72, 4.4, "REVUE DE SPRINT : feedbacks (simulés)")
    text(slide, 0.35, 3.03, 4.45, 1.2, d["feedbacks"], size=10.5, bullet=True)

    box(slide, 0.3, 4.35, 4.55, 2.85)
    label(slide, 0.35, 4.37, 4.4, "RÉTROSPECTIVE")
    cases = [("Ce qui a bien marché", d["bien"], GOOD), ("Moins bien marché", d["moins"], BAD), ("Actions", d["actions"], ACT)]
    y = 4.7
    for title, items, color in cases:
        box(slide, 0.4, y, 4.35, 0.8, fill=color, width=1)
        text(slide, 0.42, y + 0.01, 4.3, 0.22, title, size=9.5, bold=True, color=TEAL)
        text(slide, 0.42, y + 0.2, 4.3, 0.6, items, size=9, bullet=True)
        y += 0.83

    # --- colonne droite
    box(slide, 5.05, 0.3, 7.98, 1.2)
    label(slide, 5.1, 0.32, 3, "OBJECTIF")
    text(slide, 5.1, 0.62, 7.85, 0.85, d["objectif"], size=13)

    box(slide, 5.05, 1.6, 7.98, 5.6)
    if d.get("icones"):
        label(slide, 5.1, 1.63, 7.8, "CAPTURES DE L'INCRÉMENT : interface avec icônes (les emoji ont été remplacés par des icônes)", size=11.5)
        text(slide, 5.1, 1.88, 7.8, 0.22, "Mise à jour visuelle réalisée après le Sprint 4 ; les écrans sont ceux du sprint, vus avec la nouvelle interface.", size=8.5, color=LINE)
    else:
        label(slide, 5.1, 1.63, 7.5, f"CAPTURES DE L'INCRÉMENT (version du tag sprint-{n}, emoji, écran de téléphone 375 px)", size=11.5)
    slot_w, gap = 1.44, 0.1
    x0 = 5.05 + (7.98 - (5 * slot_w + 4 * gap)) / 2
    for i, (file, caption) in enumerate(d["captures"]):
        x = x0 + i * (slot_w + gap)
        picture(slide, CAP / file, x, 2.15, slot_w, 3.15)
        text(slide, x - 0.04, 5.33, slot_w + 0.08, 0.42, caption, size=9, bold=True, align=PP_ALIGN.CENTER)
    # chiffres cles
    tile_w = 1.85
    tx0 = 5.05 + (7.98 - (4 * tile_w + 3 * 0.12)) / 2
    for i, (value, caption) in enumerate(d["chiffres"]):
        x = tx0 + i * (tile_w + 0.12)
        box(slide, x, 5.95, tile_w, 1.1, fill=LIGHT, line=TEAL, width=1)
        text(slide, x, 6.0, tile_w, 0.55, value, size=22, bold=True, color=TEAL, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        text(slide, x, 6.55, tile_w, 0.45, caption, size=10, align=PP_ALIGN.CENTER)
    return slide


def render_pngs(width: int = 3200) -> list[Path]:
    """Rend chaque diapositive en PNG (macOS : QuickLook, qlmanage). Sert a inserer les diapositives dans le rapport Word."""
    import shutil
    import subprocess
    import tempfile

    target = ROOT / "docs" / "compte-rendu" / "slides"
    target.mkdir(parents=True, exist_ok=True)
    pngs: list[Path] = []
    with tempfile.TemporaryDirectory() as tmp:
        for d in SPRINTS:
            single = Path(tmp) / f"sprint-{d['n']}.pptx"
            main(d["n"], single)
            subprocess.run(["qlmanage", "-t", "-s", str(width), "-o", tmp, str(single)], check=True, capture_output=True)
            dest = target / f"sprint-{d['n']}.png"
            shutil.copy(Path(tmp) / f"sprint-{d['n']}.pptx.png", dest)
            pngs.append(dest)
    return pngs


def main(only: int | None = None, out: Path = OUT) -> int:
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
    for d in SPRINTS:
        if only is None or d["n"] == only:
            build_slide(prs, d)
    prs.save(out)
    print(out)
    return 0


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "png":
        print("\n".join(str(p) for p in render_pngs()))
        sys.exit(0)
    sys.exit(main(int(sys.argv[1]) if len(sys.argv) > 1 else None))
