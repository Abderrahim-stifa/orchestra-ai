from PIL import Image, ImageDraw, ImageFilter
import math
from pathlib import Path

SIZE = 1024
OUT = Path(__file__).resolve().parents[1] / "src-tauri" / "icons"
OUT.mkdir(parents=True, exist_ok=True)

# Deep navy canvas with a restrained blue-violet radial glow.
im = Image.new("RGB", (SIZE, SIZE), "#071329")
px = im.load()
for y in range(SIZE):
    for x in range(SIZE):
        dx, dy = (x - 510) / 720, (y - 470) / 720
        glow = max(0.0, 1.0 - math.sqrt(dx * dx + dy * dy))
        px[x, y] = (int(7 + 8 * glow), int(17 + 22 * glow), int(42 + 49 * glow))

# Rounded-square app silhouette.
mask = Image.new("L", (SIZE, SIZE), 0)
ImageDraw.Draw(mask).rounded_rectangle((14, 14, 1010, 1010), radius=220, fill=255)
base = Image.new("RGB", (SIZE, SIZE), "#071329")
base.paste(im, (0, 0), mask)
im = base

# Soft luminous rings.
glow_layer = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
gd = ImageDraw.Draw(glow_layer)
gd.ellipse((220, 220, 804, 804), outline=(52, 203, 255, 150), width=34)
gd.ellipse((285, 285, 739, 739), outline=(155, 111, 255, 110), width=28)
glow_layer = glow_layer.filter(ImageFilter.GaussianBlur(34))
im = Image.alpha_composite(im.convert("RGBA"), glow_layer)
d = ImageDraw.Draw(im)

# Gradient orbital ring, drawn as short colored arc segments.
cx, cy = 512, 492
for i in range(360):
    a0, a1 = math.radians(i), math.radians(i + 1.7)
    t = i / 360
    if t < .38:
        u = t / .38
        c = (int(30 + 25*u), int(220 - 45*u), 255)
    elif t < .72:
        u = (t - .38) / .34
        c = (int(55 + 115*u), int(175 - 75*u), 255)
    else:
        u = (t - .72) / .28
        c = (int(170 - 125*u), int(100 + 120*u), 255)
    box = (cx - 230, cy - 230, cx + 230, cy + 230)
    d.arc(box, start=i, end=i+2, fill=(*c, 255), width=38)

# Sweeping orbit crossing the central ring.
orbit = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
od = ImageDraw.Draw(orbit)
od.ellipse((170, 375, 850, 635), outline=(77, 198, 255, 235), width=22)
orbit = orbit.rotate(-31, resample=Image.Resampling.BICUBIC, center=(cx, cy))
orbit = orbit.filter(ImageFilter.GaussianBlur(1.5))
im = Image.alpha_composite(im, orbit)
d = ImageDraw.Draw(im)

# Central neural-brain mark: two hemispheres and connected circuit paths.
cyan, violet, white = (92, 229, 255, 255), (190, 142, 255, 255), (222, 242, 255, 255)
d.arc((360, 330, 525, 650), 205, 155, fill=cyan, width=20)
d.arc((499, 330, 664, 650), 25, 335, fill=violet, width=20)
d.line((512, 350, 512, 650), fill=white, width=12)
left_paths = [
    [(493,390),(445,390),(420,420),(420,455)],
    [(493,455),(455,455),(435,480),(435,520)],
    [(493,535),(460,535),(440,560),(440,590)],
]
right_paths = [
    [(531,390),(579,390),(604,420),(604,455)],
    [(531,455),(569,455),(589,480),(589,520)],
    [(531,535),(564,535),(584,560),(584,590)],
]
for pts in left_paths:
    d.line(pts, fill=cyan, width=13, joint="curve")
    x, y = pts[-1]
    d.ellipse((x-13,y-13,x+13,y+13), fill=cyan)
for pts in right_paths:
    d.line(pts, fill=violet, width=13, joint="curve")
    x, y = pts[-1]
    d.ellipse((x-13,y-13,x+13,y+13), fill=violet)

# Small constellation nodes around the main emblem.
for x, y, color in [(280,350,cyan),(744,350,violet),(280,650,violet),(744,650,cyan)]:
    d.ellipse((x-12,y-12,x+12,y+12), fill=color)

# Export a crisp PNG and a multi-resolution Windows ICO.
png = OUT / "icon.png"
ico = OUT / "icon.ico"
im.convert("RGB").resize((512,512), Image.Resampling.LANCZOS).save(png, optimize=True)
im.convert("RGB").resize((256,256), Image.Resampling.LANCZOS).save(
    ico, format="ICO", sizes=[(256,256),(128,128),(64,64),(48,48),(32,32),(16,16)]
)
print(f"Generated {png} and {ico}")
