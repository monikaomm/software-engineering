from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter
import random

W, H = 1200, 800
OUTPUT = Path(__file__).resolve().parent.parent / "src" / "assets" / "campus-report.png"
img = Image.new("RGB", (W, H), "#efe6d5")
draw = ImageDraw.Draw(img)

# Sky gradient
for y in range(H):
    t = y / (H - 1)
    top = (239, 230, 213)
    bottom = (196, 208, 188)
    r = int(top[0] + (bottom[0] - top[0]) * t)
    g = int(top[1] + (bottom[1] - top[1]) * t)
    b = int(top[2] + (bottom[2] - top[2]) * t)
    draw.line([(0, y), (W, y)], fill=(r, g, b))

# Sun
sun = Image.new("RGBA", (W, H), (0, 0, 0, 0))
sd = ImageDraw.Draw(sun)
for radius, alpha in [(190, 14), (160, 18), (132, 24), (108, 255)]:
    sd.ellipse((900 - radius, 205 - radius, 900 + radius, 205 + radius), fill=(203, 139, 92, alpha))
img = Image.alpha_composite(img.convert("RGBA"), sun).convert("RGB")
draw = ImageDraw.Draw(img)

# Distant hills
draw.polygon([(0, 470), (130, 380), (260, 450), (400, 360), (555, 470), (710, 405), (870, 470), (1000, 390), (1200, 460), (1200, 800), (0, 800)], fill="#aebba5")
draw.polygon([(0, 510), (190, 420), (340, 500), (520, 410), (700, 505), (930, 425), (1200, 505), (1200, 800), (0, 800)], fill="#879b88")

# Ground
draw.rectangle((0, 585, W, H), fill="#9ea78e")
draw.rectangle((0, 655, W, H), fill="#b3ac90")

# Library building shadow
draw.ellipse((170, 670, 850, 748), fill="#7e8878")
# Main facade
draw.rectangle((245, 345, 765, 690), fill="#f1eadb")
# Roof
draw.polygon([(210, 345), (505, 250), (800, 345)], fill="#eadfc9")
draw.line((210, 345, 800, 345), fill="#8f8067", width=5)
# Pediment detail
draw.polygon([(390, 345), (505, 300), (620, 345)], fill="#d7c8ad")
draw.ellipse((485, 320, 525, 360), fill="#b56d4d")
# Side wings
draw.rectangle((150, 415, 245, 690), fill="#e3d8c3")
draw.rectangle((765, 415, 860, 690), fill="#e3d8c3")
draw.polygon([(130, 415), (197, 385), (265, 415)], fill="#d4c5ac")
draw.polygon([(745, 415), (812, 385), (880, 415)], fill="#d4c5ac")

# Columns
for x in [285, 345, 405, 465, 525, 585, 645, 705]:
    draw.rectangle((x, 395, x + 26, 690), fill="#f8f2e5")
    draw.rectangle((x - 7, 386, x + 33, 399), fill="#ded1b9")
    draw.rectangle((x - 7, 682, x + 33, 695), fill="#ded1b9")
    draw.line((x + 3, 405, x + 3, 675), fill="#e7dcc9", width=3)

# Entrance / arches
draw.rectangle((455, 505, 565, 690), fill="#31473d")
draw.pieslice((455, 450, 565, 560), 180, 360, fill="#31473d")
draw.rectangle((468, 520, 552, 690), fill="#4a5f52")
draw.rectangle((478, 535, 542, 690), fill="#263a31")
# Windows
for x in [300, 380, 620, 700]:
    draw.rectangle((x, 470, x + 48, 565), fill="#5f7466")
    draw.rectangle((x + 4, 474, x + 44, 561), fill="#8fa18f")
    draw.line((x + 24, 474, x + 24, 561), fill="#d9d0bb", width=4)
    draw.line((x + 4, 517, x + 44, 517), fill="#d9d0bb", width=4)

# Clock
draw.ellipse((478, 335, 532, 389), fill="#f5ede0", outline="#7d6d56", width=4)
draw.line((505, 361, 505, 344), fill="#7d6d56", width=4)
draw.line((505, 361, 520, 369), fill="#7d6d56", width=4)

# Steps
for i, y in enumerate([690, 708, 726, 744]):
    inset = i * 18
    draw.rectangle((215 - inset, y, 795 + inset, y + 18), fill="#d9cfba" if i % 2 == 0 else "#e7ddc9")

# Path
draw.polygon([(470, 762), (575, 762), (760, 800), (300, 800)], fill="#cfc5ab")
draw.polygon([(500, 762), (545, 762), (640, 800), (420, 800)], fill="#e0d6bc")
draw.line((605, 762, 786, 800), fill="#8f987f", width=3)
draw.line((405, 762, 262, 800), fill="#8f987f", width=3)

# Pines left and right
def pine(x, base_y, h, color):
    trunk_w = max(10, int(h * 0.055))
    draw.rectangle((x - trunk_w // 2, base_y - h * 0.18, x + trunk_w // 2, base_y), fill="#6f5b45")
    for i in range(4):
        top = base_y - h + i * h * 0.18
        half = h * (0.15 + i * 0.045)
        draw.polygon([(x, top), (x - half, top + h * 0.30), (x + half, top + h * 0.30)], fill=color)

for x, base, h, c in [(95, 735, 330, "#3f5e4e"), (160, 725, 260, "#4d6a56"), (905, 720, 300, "#3f5e4e"), (1000, 738, 355, "#496653"), (1085, 725, 245, "#5b7560")]:
    pine(x, base, h, c)

# Bushes
for x, y, r in [(220, 742, 52), (330, 758, 38), (800, 750, 46), (985, 762, 58), (1090, 752, 34)]:
    draw.ellipse((x - r, y - r * 0.65, x + r, y + r * 0.65), fill="#6f846e")
    draw.ellipse((x - r * 0.55, y - r * 0.85, x + r * 0.55, y + r * 0.15), fill="#7d927b")

# Foreground flowers / dots
random.seed(19)
for _ in range(90):
    x = random.randint(0, W - 1)
    y = random.randint(735, H - 1)
    r = random.choice([1, 1, 1, 2])
    draw.ellipse((x, y, x + r, y + r), fill=random.choice(["#e9dfc8", "#d7bb8a", "#8b9a7b"]))

# Subtle paper grain
noise = Image.effect_noise((W, H), 10).convert("L")
grain = Image.new("RGBA", (W, H), (255, 255, 255, 0))
grain.putalpha(noise.point(lambda p: int(p * 0.08)))
img = Image.alpha_composite(img.convert("RGBA"), grain).convert("RGB")

# Slight vignette
vignette = Image.new("L", (W, H), 0)
vd = ImageDraw.Draw(vignette)
for i in range(5):
    vd.rectangle((i * 18, i * 12, W - i * 18, H - i * 12), outline=255 - i * 35, width=18)
vignette = vignette.filter(ImageFilter.GaussianBlur(70))
shade = Image.new("RGBA", (W, H), (30, 45, 37, 50))
img = Image.composite(img.convert("RGBA"), Image.alpha_composite(img.convert("RGBA"), shade), vignette).convert("RGB")

img.save(OUTPUT, optimize=True)
print("saved", OUTPUT, img.size)
