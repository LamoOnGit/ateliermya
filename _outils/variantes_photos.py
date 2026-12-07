"""Crée les versions 400 et 600 px de chaque photo de assets/photos/ (pour les téléphones).
À lancer après avoir ajouté une photo :  python3 _outils/variantes_photos.py
(nécessite Pillow : pip install pillow). Les variantes existantes ne sont pas refaites :
supprimez-les pour les recréer."""
import glob, os
from PIL import Image

DOSSIER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "photos")
crees = 0
for f in sorted(glob.glob(os.path.join(DOSSIER, "*.webp"))):
    if f.endswith(("-800.webp", "-600.webp", "-400.webp")):
        continue
    base = f[:-5]
    im = Image.open(f)
    W, H = im.size
    for w in (400, 500, 600, 800):
        out = f"{base}-{w}.webp"
        if w >= W or os.path.exists(out):
            continue
        im.resize((w, round(H * w / W)), Image.LANCZOS).save(out, "WEBP", quality=70, method=6)
        crees += 1
print(f"{crees} variante(s) créée(s)")
