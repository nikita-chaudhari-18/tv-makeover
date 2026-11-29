"""Personal TV theme from family photos: faint, purple-washed, face-aware 1920x1080 wallpapers that rotate (shuffle).
usage: python3 make_home_theme.py <dir of converted JPEGs> <faces.json>
Output: cleanyourtv/work/theme-home (git-ignored, so the photos never reach git)."""
import json, math, pathlib, random, shutil, sys
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageOps
SRC = pathlib.Path(sys.argv[1]); FACES = json.load(open(sys.argv[2]))
OUT = pathlib.Path("cleanyourtv/work/theme-home"); shutil.rmtree(OUT / "wallpapers", ignore_errors=True); (OUT / "wallpapers").mkdir(parents=True)
W, H = 1920, 1080
PURPLE_WASH = (40, 22, 82)
SCENIC = {"04": 0.30, "05": 0.33}     # no faces: full-bleed crop starting at this fraction of the height
MANUAL_FACES = {"06": [[0.69, 0.55, 0.07, 0.04]], "07": [[0.45, 0.52, 0.07, 0.04]]}   # face detection found no one: head position by eye
CROP_BOTTOM = {"17": 0.78}                                     # keep the top share (drops a burned-in caption)
random.seed(11)

def glow_base(seed):
    r = random.Random(seed)
    im = Image.new("RGB", (W, H), (9, 5, 20))
    specs = [((r.uniform(.15, .35), r.uniform(.45, .8), .65, .55), (122, 79, 196)), ((r.uniform(.8, .95), r.uniform(.1, .35), .40, .30), (255, 200, 107))]
    for (cx, cy, rad, st), col in specs:
        g = Image.new("L", (W // 4, H // 4)); px = g.load()
        for y in range(H // 4):
            for x in range(W // 4):
                px[x, y] = int(255 * st * max(0.0, 1 - math.hypot(x * 4 - cx * W, y * 4 - cy * H) / (rad * W)) ** 2)
        im = Image.composite(Image.new("RGB", (W, H), col), im, g.resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(20)))
    d = ImageDraw.Draw(im, "RGBA")
    for _ in range(60):
        x, y = r.randrange(W), r.randrange(int(H * .5)); d.ellipse([x, y, x + 2, y + 2], fill=(255, 235, 200, r.randrange(40, 120)))
    return im

def faces_union(boxes):
    if not boxes: return None
    hmax = max(b[3] for b in boxes); keep = [b for b in boxes if b[3] >= 0.4 * hmax]
    x0 = max(0, min(b[0] for b in keep)); y0 = max(0, min(b[1] for b in keep))
    x1 = min(1, max(b[0] + b[2] for b in keep)); y1 = min(1, max(b[1] + b[3] for b in keep))
    return x0, y0, x1, y1

def scenic(photo, frac):
    w = photo.width; h = round(w * 9 / 16); y0 = int(min(photo.height - h, photo.height * frac))
    im = photo.crop((0, y0, w, y0 + h)).resize((W, H), Image.LANCZOS)
    im = ImageEnhance.Brightness(ImageEnhance.Color(im).enhance(0.85)).enhance(0.62)
    im = Image.blend(im, Image.new("RGB", (W, H), PURPLE_WASH), 0.30)
    g = Image.new("L", (W, H)); px = g.load()
    for x in range(W):
        for y in range(H):
            px[x, y] = int(255 * (0.80 * max(0, 1 - x / (W * .75)) ** 1.5 + 0.35 * max(0, 1 - y / (H * .45))))
    return Image.composite(Image.new("RGB", (W, H), (6, 3, 14)), im, g.filter(ImageFilter.GaussianBlur(40)))

def panel(name, photo, boxes, seed, opacity=0.30):
    cb = CROP_BOTTOM.get(name)
    if cb:
        photo = photo.crop((0, 0, photo.width, int(photo.height * cb)))
        boxes = [[b[0], b[1] / cb, b[2], b[3] / cb] for b in boxes]
    u = faces_union(boxes) or (0.3, 0.3, 0.7, 0.6)
    fxl, fyt, fxr, fyb = u; fxc, fyc = (fxl + fxr) / 2, (fyt + fyb) / 2
    land = photo.width > photo.height
    Wp = round(min(760 if land else 640, 470 / max(fxr - fxl, 0.2)))
    ph = photo.resize((Wp, round(photo.height * Wp / photo.width)), Image.LANCZOS); Hp = ph.height
    ph = ImageEnhance.Brightness(ImageEnhance.Color(ph).enhance(0.9)).enhance(0.85)
    ph = Image.blend(ph, Image.new("RGB", ph.size, PURPLE_WASH), 0.12)
    x = round(1540 - fxc * Wp); y = round(640 - fyc * Hp)
    x = min(x, round(1890 - fxr * Wp)); x = max(x, round(1050 - fxl * Wp))      # faces stay in the right-hand 55% of the screen
    m = Image.new("L", ph.size, 0); mp = m.load()
    left_fade = max(0.10 * Wp, min(0.40 * Wp, fxl * Wp * 0.85))
    top_fade = max(0.05 * Hp, min(0.25 * Hp, fyt * Hp * 0.8))
    bot_fade = 0.16 * Hp
    for yy in range(Hp):
        fy_ = min(1, yy / top_fade) if y > 0 else 1.0
        fb = min(1, (Hp - yy) / bot_fade) if y + Hp < H else 1.0
        for xx in range(Wp):
            fx_ = min(1, xx / left_fade); fr = min(1, (Wp - xx) / (0.06 * Wp)) if x + Wp < W else 1.0
            mp[xx, yy] = int(255 * opacity * (fx_ ** 1.4) * fy_ * fb * fr)
    m = m.filter(ImageFilter.GaussianBlur(10))
    out = glow_base(seed); out.paste(ph, (x, y), m); return out

def save(im, name):
    for q in (86, 82, 78, 72, 66):
        p = OUT / "wallpapers" / name; im.save(p, "JPEG", quality=q, optimize=True, progressive=True)
        if p.stat().st_size < 300_000: break
    return p.stat().st_size // 1024

for i, f in enumerate(sorted(SRC.glob("[0-9][0-9].jpg"))):
    n = f.stem; photo = ImageOps.exif_transpose(Image.open(f)).convert("RGB")
    boxes = MANUAL_FACES.get(n) or FACES.get(f.name, [])
    img = scenic(photo, SCENIC[n]) if n in SCENIC else panel(n, photo, boxes, i)
    print(n, "scenic" if n in SCENIC else f"{len(boxes)} faces", save(img, f"p{n}.jpg"), "KB")
cfg = json.load(open("theme/home-config.json"))
cfg.pop("wallpaper_moods", None); cfg.update({"wallpaper": True, "wallpaper_rotation_minutes": 30, "wallpaper_order": "shuffle", "wallpaper_dim": 12, "home_idle_clock_minutes": 0, "app_keys": ["scan:425:com.google.android.youtube.tv", "scan:416:com.netflix.ninja", "scan:207:com.amazon.amazonvideo.livingroom"]})
json.dump(cfg, open(OUT / "config.json", "w"), indent=2); print("theme ->", OUT)
