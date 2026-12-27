#!/usr/bin/env python3
"""소방인재개발원 AI 특강 쇼츠 썸네일 시안 (1080x1920)
S1~S4: 벤치마킹 「소방관의 하루;」 틀(인스타 minki_ban) / S5~S6: 기존 확정 B2 틀(위아래 사진 + 가운데 키워드)
사용: python3 이스크립트.py <사진 폴더> <Jua 폰트 폴더> <Pretendard 폰트 폴더> <출력 폴더>"""
import os, sys
from PIL import Image, ImageDraw, ImageFont, ImageOps
SRC, FD, PD, OUT = sys.argv[1:5]; os.makedirs(OUT, exist_ok=True)
W, H = 1080, 1920; RED = (230, 40, 40); WHT = (255, 255, 255); YEL = (255, 224, 102); INK = (30, 28, 26)
P = lambda w, s: ImageFont.truetype(f"{PD}/Pretendard-{w}.otf", s); J = lambda s: ImageFont.truetype(f"{FD}/Jua-Regular.ttf", s)
def load(n):
    for e in (".png", ".jpg"):
        p = f"{SRC}/{n}{e}"
        if os.path.exists(p): return Image.open(p).convert("RGB")
def fit(im, w, h, cx=.5, cy=.5):
    s = max(w / im.width, h / im.height); im = im.resize((int(im.width * s) + 1, int(im.height * s) + 1), Image.LANCZOS)
    x0 = int(max(0, min(im.width - w, cx * im.width - w / 2))); y0 = int(max(0, min(im.height - h, cy * im.height - h / 2))); return im.crop((x0, y0, x0 + w, y0 + h))
def grad(c, y0, a=235):
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(g)
    for y in range(y0, H): d.line((0, y, W, y), fill=(0, 0, 0, int(a * min(1, (y - y0) / (H - y0) * 1.6))))
    c.alpha_composite(g)
def minki(photo, cx, cy, label, l1, l2, sub, tag_ko, tag_en):
    c = fit(load(photo), W, H, cx, cy).convert("RGBA"); grad(c, 760); d = ImageDraw.Draw(c); x = 70
    d.text((x, 1180), label, font=P("Bold", 40), fill=RED)
    d.text((x, 1240), l1, font=P("Black", 132), fill=WHT)
    d.text((x, 1400), l2, font=P("Black", 132), fill=WHT); w2 = d.textlength(l2, font=P("Black", 132))
    d.text((x + w2 + 20, 1462), sub, font=P("ExtraBold", 54), fill=WHT)
    d.rectangle((x, 1590, x + 70, 1598), fill=RED)
    d.text((x, 1625), tag_ko, font=P("SemiBold", 36), fill=(235, 235, 235)); d.text((x, 1675), tag_en, font=P("Regular", 30), fill=(200, 200, 200))
    return c
def b2(top, tcx, tcy, bot, bcx, bcy, k1, k2, badge):
    c = Image.new("RGBA", (W, H), (250, 245, 235, 255)); c.paste(fit(load(top), W, 760, tcx, tcy), (0, 0)); c.paste(fit(load(bot), W, 760, bcx, bcy), (0, 1160))
    d = ImageDraw.Draw(c)
    for i, k in enumerate((k1, k2)):
        f = J(130)
        while d.textlength(k, font=f) > 960: f = J(f.size - 4)
        d.text((W / 2, 870 + i * 150), k, font=f, fill=INK if i == 0 else (40, 110, 220), anchor="mm")
    d.ellipse((830, 640, 1050, 860), fill=YEL, outline=WHT, width=10); d.text((940, 750), badge, font=J(78 if len(badge) < 4 else 62), fill=INK, anchor="mm")
    return c
TK, TE = "상황실 소방관이 AI 강사로 출근하는 날", "A firefighter who teaches AI in Korea"
LB = "DAY 01 — FIREFIGHTER × AI"
V = [
 ("S1", minki("lecture", .47, .5, LB, "AI 강의하는", "소방관의 하루;", "", TK, TE)),
 ("S2", minki("lecture", .47, .5, LB, "소방관의 하루;", "AI 특강", "소방인재개발원", TK, TE)),
 ("S3", minki("hall", .5, .6, LB, "200명 앞에서", "AI 강의;", "AI 비서 피클 실습", TK, TE)),
 ("S4", minki("road", .5, .45, LB, "설산 뚫고", "AI 강의 가는 날;", "", TK, TE)),
 ("S5", b2("snow", .35, .55, "lecture", .47, .45, "눈길 뚫고", "AI 비서 특강", "200명")),
 ("S6", b2("lecture", .47, .45, "3", .5, .5, "말 한마디로", "AI 영상 실습", "피클")),
]
for n, im in V: im.convert("RGB").save(f"{OUT}/shorts_thumb_{n}.jpg", quality=92)
cw, ch, lab, g = 360, 640, 50, 16; G = Image.new("RGB", (3 * cw + 4 * g, 2 * (ch + lab + g) + g + 70), (240, 236, 228)); d = ImageDraw.Draw(G)
d.text((g, 16), "쇼츠 썸네일 6종 (S1~S4 소방관의 하루 틀 / S5~S6 기존 B2 틀)", font=J(34), fill=INK)
for i, (n, im) in enumerate(V):
    r, q = divmod(i, 3); x = g + q * (cw + g); y = 70 + g + r * (ch + lab + g)
    d.rounded_rectangle((x, y, x + 80, y + 42), 10, fill=(255, 107, 44)); d.text((x + 40, y + 21), n, font=J(30), fill="white", anchor="mm")
    G.paste(im.convert("RGB").resize((cw, ch), Image.LANCZOS), (x, y + lab))
G.save(f"{OUT}/shorts_thumb_grid.jpg", quality=90); print("ok")
