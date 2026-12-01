#!/usr/bin/env python3
"""
Convertit les photos ZENIT (HEIC) en WebP et vérifie chaque conversion.
Usage (depuis la racine du projet, là où se trouve index.html) :
    pip install pillow pillow-heif
    python3 convert_zenit.py
N'écrase jamais un fichier existant (relancez avec --force pour regénérer ZENIT uniquement).
"""
import re, sys
from pathlib import Path
from PIL import Image, ImageOps
import pillow_heif
pillow_heif.register_heif_opener()

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "assets/images/products"
DST = ROOT / "assets/images/products/collection/zenit"
MAXW, QUALITY = 1400, 78
FORCE = "--force" in sys.argv

# dossier source -> (dossier destination, genre, {n° lunette: nb photos attendu})
PLAN = {
    "zenit femme": ("femme", {1: 4}),
    "zenit homme": ("homme", {1: 3, 2: 4, 3: 3}),
}
# tolère la faute « lunnette » visible dans le dossier zenit femme
PAT = re.compile(r"^lun+ette\s+(\d+)\s+position\s+(\d+)\.heic$", re.I)

ok = err = 0
for folder, (gender, expected) in PLAN.items():
    out = DST / gender
    out.mkdir(parents=True, exist_ok=True)
    found = {}
    for f in sorted((SRC / folder).iterdir()):
        m = PAT.match(f.name)
        if m:
            found.setdefault(int(m[1]), {})[int(m[2])] = f
        elif not f.name.startswith("."):
            print(f"  ? ignoré : {f.name}")
    for model, count in expected.items():
        for pos in range(1, count + 1):
            name = f"zenit-{gender}-{model:02d}-{pos}.webp"
            dest = out / name
            src = found.get(model, {}).get(pos)
            if src is None:
                print(f"ERREUR  source manquante : {folder}/lunette {model} position {pos}"); err += 1; continue
            if dest.exists() and not FORCE:
                print(f"SKIP    {dest.relative_to(ROOT)} existe déjà"); continue
            try:
                im = ImageOps.exif_transpose(Image.open(src))
                if im.mode not in ("RGB", "RGBA"): im = im.convert("RGB")
                if im.width > MAXW:
                    im = im.resize((MAXW, round(im.height * MAXW / im.width)), Image.LANCZOS)
                im.save(dest, "WEBP", quality=QUALITY, method=6)
                chk = Image.open(dest); chk.load()          # vérification : relecture complète
                assert chk.format == "WEBP" and chk.width > 0
                print(f"OK      {src.name} -> {dest.relative_to(ROOT)}  {chk.width}x{chk.height}  {dest.stat().st_size//1024} Ko")
                ok += 1
            except Exception as e:
                print(f"ERREUR  {src.name}: {e}"); err += 1
print(f"\n{ok} converties, {err} erreur(s). Attendu : 14 photos (4 femme + 10 homme).")
sys.exit(1 if err else 0)
