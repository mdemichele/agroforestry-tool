"""Copy the rendered PNGs in _work/out to photos/ as high-quality JPEGs (Etsy accepts both)."""
import glob, os
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
os.makedirs(os.path.join(HERE, "photos"), exist_ok=True)
for f in sorted(glob.glob(os.path.join(HERE, "_work", "out", "*.png"))):
    out = os.path.join(HERE, "photos", os.path.basename(f)[:-4] + ".jpg")
    Image.open(f).convert("RGB").save(out, quality=92, optimize=True, subsampling=0)
    print(out)
