"""Genere les images de demo de docs/demo/ (formes simples). Ce ne sont PAS de vraies photos :
elles servent a demontrer les parcours avec le classifieur mock, dont le nom de fichier pilote le resultat."""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parent.parent / "docs" / "demo"
OUT.mkdir(parents=True, exist_ok=True)

SCENES = {
    "megot": ((222, 205, 170), "Mégot (identifié)"),
    "canette-aluminium": ((200, 205, 210), "Canette (identifiée)"),
    "bouteille-plastique": ((190, 225, 240), "Bouteille (identifiée)"),
    "photo-flou": ((180, 180, 180), "Photo floue (incertain)"),
    "objet-inconnu": ((120, 100, 140), "Objet inconnu (choix manuel)"),
}

try:
    font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 28)
except OSError:
    font = ImageFont.load_default()

for name, (color, caption) in SCENES.items():
    image = Image.new("RGB", (480, 480), color)
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((170, 110, 310, 370), radius=30, fill=(255, 255, 255), outline=(40, 60, 55), width=6)
    draw.ellipse((205, 60, 275, 130), fill=(40, 60, 55))
    draw.text((240, 430), caption, fill=(20, 40, 35), font=font, anchor="mm")
    image.save(OUT / f"{name}.png", optimize=True)
print("images ecrites dans", OUT)
