import re
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent / "assets/images/products/collection"
n = 0
for f in ROOT.rglob("*.webp"):
    if re.search(r"-(480|900)\.webp$", f.name):
        continue
    im = Image.open(f); im.load()
    for w in (480, 900):
        out = f.with_name(f"{f.stem}-{w}.webp")
        if out.exists():
            continue
        v = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS) if im.width > w else im
        v.save(out, "WEBP", quality=72, method=6)
        n += 1
print(n, "fichiers créés")
