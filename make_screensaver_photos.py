"""Face-centred 16:9 frames for the Photo screensaver add-on (full screen, nothing dimmed).
usage: python3 make_screensaver_photos.py <dir of converted JPEGs> <faces.json> [out dir]
Output goes to cleanyourtv/addons/photo-screensaver/pictures (git-ignored)."""
import json, pathlib, shutil, sys
from PIL import Image, ImageOps
SRC = pathlib.Path(sys.argv[1]); FACES = json.load(open(sys.argv[2]))
OUT = pathlib.Path(sys.argv[3] if len(sys.argv) > 3 else "cleanyourtv/addons/photo-screensaver/pictures")
shutil.rmtree(OUT, ignore_errors=True); OUT.mkdir(parents=True)
MANUAL = {"06": [[0.69, 0.55, 0.07, 0.04]], "07": [[0.45, 0.52, 0.07, 0.04]], "15": [[0.35, 0.30, 0.3, 0.2]]}   # no face found
FOCUS_Y = {"04": 0.52, "05": 0.55}                      # scenery: vertical centre of the frame, as a fraction of the height
CROP_BOTTOM = {"17": 0.78}                              # drop a burned-in caption
def centre(boxes):
    if not boxes: return None
    hmax = max(b[3] for b in boxes); keep = [b for b in boxes if b[3] >= 0.4 * hmax]
    return (min(b[1] for b in keep) + max(b[1] + b[3] for b in keep)) / 2
for f in sorted(SRC.glob("[0-9][0-9].jpg")):
    n = f.stem; im = ImageOps.exif_transpose(Image.open(f)).convert("RGB")
    boxes = MANUAL.get(n) or FACES.get(f.name, [])
    if n in CROP_BOTTOM:
        cb = CROP_BOTTOM[n]; im = im.crop((0, 0, im.width, int(im.height * cb))); boxes = [[b[0], b[1] / cb, b[2], b[3] / cb] for b in boxes]
    fy = FOCUS_Y.get(n) or centre(boxes) or 0.4
    h = round(im.width * 9 / 16)
    if h >= im.height: frame = im                                             # already landscape-ish
    else:
        y0 = int(max(0, min(im.height - h, fy * im.height - h * 0.45)))       # faces a little above the middle
        frame = im.crop((0, y0, im.width, y0 + h))
    frame = frame.resize((1920, 1080), Image.LANCZOS)
    frame.save(OUT / f"family-{n}.jpg", "JPEG", quality=88, optimize=True)
print(len(list(OUT.glob("*.jpg"))), "frames ->", OUT, sum(p.stat().st_size for p in OUT.glob("*.jpg")) // 1024, "KB")
