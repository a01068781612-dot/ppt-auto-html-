#!/usr/bin/env python3
"""쇼츠 썸네일 v.1.2.0 (U2 확정, AI도 파란색) — 「소방관의 하루;」 틀 + 정복 사진(드라이브), '소방관'은 파란색 포인트 (1080x1920)
사용: python3 이스크립트.py <정복사진 폴더> <Pretendard 폰트 폴더> <출력 폴더>"""
import os, sys
from PIL import Image, ImageDraw, ImageFont, ImageOps
SRC, PD, OUT = sys.argv[1:4]; os.makedirs(OUT, exist_ok=True)
W, H = 1080, 1920; RED = (230, 40, 40); WHT = (255, 255, 255); BLU = (70, 150, 255); YEL = (255, 214, 64)
P = lambda w, s: ImageFont.truetype(f"{PD}/Pretendard-{w}.otf", s)
def load(n): return ImageOps.exif_transpose(Image.open(f"{SRC}/{n}")).convert("RGB")
def fit(im, w, h, cx=.5, cy=.5):
    s = max(w / im.width, h / im.height); im = im.resize((int(im.width * s) + 1, int(im.height * s) + 1), Image.LANCZOS)
    x0 = int(max(0, min(im.width - w, cx * im.width - w / 2))); y0 = int(max(0, min(im.height - h, cy * im.height - h / 2))); return im.crop((x0, y0, x0 + w, y0 + h))
def grad(c, y0, a=240):
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(g)
    for y in range(y0, H): d.line((0, y, W, y), fill=(0, 0, 0, int(a * min(1, (y - y0) / (H - y0) * 1.7))))
    c.alpha_composite(g)
def rich(d, x, y, parts, f):
    for t, col in parts: d.text((x, y), t, font=f, fill=col); x += d.textlength(t, font=f)
    return x
def thumb(photo, cx, cy, l1, l2, sub="", label="DAY 01 — FIREFIGHTER × AI", zoom=1.0):
    im = load(photo)
    if zoom > 1: w, h = int(im.width / zoom), int(im.height / zoom); x0 = int(cx * im.width - w / 2); y0 = int(cy * im.height - h / 2); im = im.crop((max(0, x0), max(0, y0), max(0, x0) + w, max(0, y0) + h))
    c = fit(im, W, H, cx, cy).convert("RGBA"); grad(c, 900); d = ImageDraw.Draw(c); x = 70; F = P("Black", 132)
    d.text((x, 1190), label, font=P("Bold", 40), fill=RED)
    rich(d, x, 1250, l1, F); e = rich(d, x, 1410, l2, F)
    if sub: d.text((e + 22, 1472), sub, font=P("ExtraBold", 54), fill=WHT)
    d.rectangle((x, 1600, x + 70, 1608), fill=RED)
    d.text((x, 1635), "상황실 소방관이 AI 강사로 출근하는 날", font=P("SemiBold", 36), fill=(235, 235, 235))
    d.text((x, 1685), "A firefighter who teaches AI in Korea", font=P("Regular", 30), fill=(200, 200, 200))
    return c
A, S_ = [("AI 강의하는", WHT)], [("소방관", BLU), ("의 하루;", WHT)]
V = [
 ("U1", thumb("1717570697861_완료.jpg", .5, .42, A, S_)),
 ("U2", thumb("_R8A4965---_완료.jpg", .5, .5, S_, [("AI", BLU), (" 특강", WHT)], "소방인재개발원")),
 ("U3", thumb("1717570697674_완료.jpg", .5, .45, A, S_)),
 ("U4", thumb("1717570697425_완료.jpg", .5, .4, [("200명 앞에서", WHT)], [("AI 강의한 ", WHT), ("소방관", BLU)])),
 ("U5", thumb("_R8A4947---_완료.jpg", .5, .45, A, S_)),
 ("U6", thumb("1717570697861_완료.jpg", .5, .42, [("AI", YEL), (" 강의하는", WHT)], S_)),
]
for n, im in V: im.convert("RGB").save(f"{OUT}/shorts_thumb_{n}.jpg", quality=92)
cw, ch, lab, g = 360, 640, 50, 16; G = Image.new("RGB", (3 * cw + 4 * g, 2 * (ch + lab + g) + g + 70), (240, 236, 228)); d = ImageDraw.Draw(G)
d.text((g, 18), "쇼츠 썸네일 v.1.1.0 — 정복 사진 · '소방관' 파란색 포인트", font=P("Bold", 32), fill=(30, 28, 26))
for i, (n, im) in enumerate(V):
    r, q = divmod(i, 3); x = g + q * (cw + g); y = 70 + g + r * (ch + lab + g)
    d.rounded_rectangle((x, y, x + 80, y + 42), 10, fill=(255, 107, 44)); d.text((x + 40, y + 21), n, font=P("Bold", 28), fill="white", anchor="mm")
    G.paste(im.convert("RGB").resize((cw, ch), Image.LANCZOS), (x, y + lab))
G.save(f"{OUT}/shorts_thumb_grid.jpg", quality=90); print("ok")
