#!/usr/bin/env python3
"""쇼츠 썸네일 v.1.3.0 — 벤치마킹만 하고 다르게: 빨간 라벨은 맨 위에 크게, '소방인재개발원'·아래 한영 소개 제거, 'AI'·'소방관' 파란색
사용: python3 이스크립트.py <정복사진 폴더> <Pretendard 폰트 폴더> <출력 폴더>"""
import os, sys
from PIL import Image, ImageDraw, ImageFont, ImageOps
SRC, PD, OUT = sys.argv[1:4]; os.makedirs(OUT, exist_ok=True)
W, H = 1080, 1920; RED = (235, 45, 45); WHT = (255, 255, 255); BLU = (70, 150, 255); INK = (20, 20, 24)
P = lambda w, s: ImageFont.truetype(f"{PD}/Pretendard-{w}.otf", s)
def load(n): return ImageOps.exif_transpose(Image.open(f"{SRC}/{n}")).convert("RGB")
def fit(im, w, h, cx=.5, cy=.5):
    s = max(w / im.width, h / im.height); im = im.resize((int(im.width * s) + 1, int(im.height * s) + 1), Image.LANCZOS)
    x0 = int(max(0, min(im.width - w, cx * im.width - w / 2))); y0 = int(max(0, min(im.height - h, cy * im.height - h / 2))); return im.crop((x0, y0, x0 + w, y0 + h))
def shade(c, y0, y1, a0, a1):
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(g)
    for y in range(min(y0, y1), max(y0, y1)):
        k = (y - y0) / (y1 - y0); d.line((0, y, W, y), fill=(0, 0, 0, int(a0 + (a1 - a0) * k)))
    c.alpha_composite(g)
def rich(d, x, y, parts, f, anchor_center=False):
    if anchor_center: x = (W - sum(d.textlength(t, font=f) for t, _ in parts)) / 2
    for t, col in parts: d.text((x, y), t, font=f, fill=col); x += d.textlength(t, font=f)
def top_label(d, text="FIREFIGHTER × AI", size=72, y=110, center=False, pill=False):
    f = P("Black", size); w = d.textlength(text, font=f); x = (W - w) / 2 if center else 70
    if pill: d.rounded_rectangle((x - 30, y - 14, x + w + 30, y + size * 1.25), 50, fill=RED); d.text((x, y), text, font=f, fill=WHT)
    else: d.text((x, y), text, font=f, fill=RED)
SO, AI = ("소방관", BLU), ("AI", BLU)
U2, U1, U5 = "_R8A4965---_완료.jpg", "1717570697861_완료.jpg", "_R8A4947---_완료.jpg"
def a():   # 라벨 맨 위 왼쪽, 제목 아래 왼쪽 2줄
    c = fit(load(U2), W, H, .5, .5).convert("RGBA"); shade(c, 0, 380, 170, 0); shade(c, 1000, H, 0, 245); d = ImageDraw.Draw(c)
    top_label(d); F = P("Black", 150); rich(d, 70, 1380, [SO, ("의 하루;", WHT)], F); rich(d, 70, 1560, [AI, (" 특강", WHT)], F); return c
def b():   # 라벨 맨 위 가운데 빨간 알약, 제목 아래 가운데
    c = fit(load(U2), W, H, .5, .5).convert("RGBA"); shade(c, 1000, H, 0, 245); d = ImageDraw.Draw(c)
    top_label(d, center=True, pill=True, y=120); F = P("Black", 150); rich(d, 0, 1380, [SO, ("의 하루;", WHT)], F, True); rich(d, 0, 1560, [AI, (" 특강", WHT)], F, True); return c
def c_():  # 위 라벨 + 제목도 위쪽(사진은 아래), 위쪽만 어둡게
    c = fit(load(U2), W, H, .5, .35).convert("RGBA"); shade(c, 0, 900, 235, 0); d = ImageDraw.Draw(c)
    top_label(d, y=100); F = P("Black", 150); rich(d, 70, 220, [AI, (" 강의하는", WHT)], F); rich(d, 70, 400, [SO, ("의 하루;", WHT)], F); return c
def d_():  # 아래 흰 띠 + 검정 제목, 라벨 맨 위
    c = fit(load(U2), W, H, .5, .45).convert("RGBA"); d = ImageDraw.Draw(c); top_label(d, size=80)
    d.rectangle((0, 1400, W, H), fill=(250, 250, 250)); F = P("Black", 140)
    rich(d, 0, 1470, [SO, ("의 하루;", INK)], F, True); rich(d, 0, 1650, [AI, (" 특강", INK)], F, True); return c
def e():   # 3줄 크게: AI 강의하는 / 소방관의 / 하루;
    c = fit(load(U1), W, H, .5, .4).convert("RGBA"); shade(c, 900, H, 0, 240); d = ImageDraw.Draw(c); top_label(d, size=76)
    F = P("Black", 160); rich(d, 70, 1220, [AI, (" 강의하는", WHT)], F); rich(d, 70, 1410, [SO, ("의", WHT)], F); rich(d, 70, 1600, [("하루;", WHT)], F); return c
def f():   # 흑백 사진 + 파란 포인트만 컬러
    c = fit(load(U5), W, H, .5, .45).convert("RGBA"); shade(c, 1000, H, 0, 230); d = ImageDraw.Draw(c); top_label(d, center=True, size=80)
    F = P("Black", 150); rich(d, 0, 1380, [SO, ("의 하루;", WHT)], F, True); rich(d, 0, 1560, [AI, (" 특강", WHT)], F, True); return c
V = [("A", a()), ("B", b()), ("C", c_()), ("D", d_()), ("E", e()), ("F", f())]
for n, im in V: im.convert("RGB").save(f"{OUT}/shorts_thumb_{n}.jpg", quality=92)
cw, ch, lab, g = 360, 640, 50, 16; G = Image.new("RGB", (3 * cw + 4 * g, 2 * (ch + lab + g) + g + 70), (240, 236, 228)); d = ImageDraw.Draw(G)
d.text((g, 18), "쇼츠 썸네일 v.1.3.0 — 라벨 맨 위·크게, 부제·소개 제거", font=P("Bold", 32), fill=INK)
for i, (n, im) in enumerate(V):
    r, q = divmod(i, 3); x = g + q * (cw + g); y = 70 + g + r * (ch + lab + g)
    d.rounded_rectangle((x, y, x + 60, y + 42), 10, fill=(255, 107, 44)); d.text((x + 30, y + 21), n, font=P("Bold", 28), fill="white", anchor="mm")
    G.paste(im.convert("RGB").resize((cw, ch), Image.LANCZOS), (x, y + lab))
G.save(f"{OUT}/shorts_thumb_grid.jpg", quality=90); print("ok")
