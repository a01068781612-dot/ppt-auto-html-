#!/usr/bin/env python3
"""쇼츠 썸네일 v.1.4.0 — A안 확정 틀: 빨간 라벨 맨 위 가운데·더 크게(인물과 안 겹치게 사진을 아래로 내림), 제목 멘트 6종 비교
사용: python3 이스크립트.py <정복사진 폴더> <Pretendard 폰트 폴더> <출력 폴더>"""
import os, sys
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter
SRC, PD, OUT = sys.argv[1:4]; os.makedirs(OUT, exist_ok=True)
W, H = 1080, 1920; RED = (235, 45, 45); WHT = (255, 255, 255); BLU = (70, 150, 255); INK = (20, 20, 24)
P = lambda w, s: ImageFont.truetype(f"{PD}/Pretendard-{w}.otf", s)
TOP = 300   # 이 높이까지는 라벨 자리(인물 없음)
def base():
    im = ImageOps.exif_transpose(Image.open(f"{SRC}/_R8A4965---_완료.jpg")).convert("RGB")
    h = H - TOP + 60; s = h / im.height; im = im.resize((int(im.width * s), h), Image.LANCZOS); x0 = (im.width - W) // 2; im = im.crop((x0, 0, x0 + W, h))
    c = Image.new("RGB", (W, H)); band = im.crop((0, 0, W, 40)).resize((W, TOP)).filter(ImageFilter.GaussianBlur(20)); c.paste(band, (0, 0)); c.paste(im, (0, TOP - 60))
    m = Image.new("L", (W, 120), 0); ImageDraw.Draw(m).rectangle((0, 0, W, 120), fill=255)   # 이음새 부드럽게
    c.paste(band.resize((W, 120)), (0, TOP - 60), Image.linear_gradient("L").resize((W, 120)).transpose(Image.FLIP_TOP_BOTTOM))
    c = c.convert("RGBA"); g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(g)
    for y in range(1050, H): d.line((0, y, W, y), fill=(0, 0, 0, int(245 * min(1, (y - 1050) / 600))))
    c.alpha_composite(g); return c
def make(l1, l2):
    c = base(); d = ImageDraw.Draw(c); f = P("Black", 104); t = "FIREFIGHTER × AI"
    d.text((W / 2, 150), t, font=f, fill=RED, anchor="mm")
    for y, parts in ((1420, l1), (1600, l2)):
        F = P("Black", 150)
        while sum(d.textlength(s, font=F) for s, _ in parts) > 960: F = P("Black", F.size - 6)
        x = (W - sum(d.textlength(s, font=F) for s, _ in parts)) / 2
        for s, col in parts: d.text((x, y), s, font=F, fill=col); x += d.textlength(s, font=F)
    return c
B = lambda s: (s, BLU); Wt = lambda s: (s, WHT)
V = [
 ("A1", make([Wt("현직 "), B("소방관"), Wt("의")], [B("AI"), Wt(" 특강")])),
 ("A2", make([B("소방관"), Wt("이")], [B("AI"), Wt("를 가르치면")])),
 ("A3", make([B("119"), Wt(" 상황실에서")], [B("AI"), Wt(" 강단으로")])),
 ("A4", make([B("소방관"), Wt("이 알려주는")], [B("AI"), Wt(" 비서")])),
 ("A5", make([Wt("200명 앞에 선")], [B("소방관"), Wt("의 "), B("AI"), Wt(" 수업")])),
 ("A6", make([B("119"), Wt(" 소방관,")], [B("AI"), Wt(" 강단에 서다")])),
]
for n, im in V: im.convert("RGB").save(f"{OUT}/shorts_thumb_{n}.jpg", quality=92)
cw, ch, lab, g = 360, 640, 50, 16; G = Image.new("RGB", (3 * cw + 4 * g, 2 * (ch + lab + g) + g + 70), (240, 236, 228)); d = ImageDraw.Draw(G)
d.text((g, 18), "쇼츠 썸네일 v.1.4.0 — A안 틀, 제목 멘트 6종", font=P("Bold", 32), fill=INK)
for i, (n, im) in enumerate(V):
    r, q = divmod(i, 3); x = g + q * (cw + g); y = 70 + g + r * (ch + lab + g)
    d.rounded_rectangle((x, y, x + 70, y + 42), 10, fill=(255, 107, 44)); d.text((x + 35, y + 21), n, font=P("Bold", 28), fill="white", anchor="mm")
    G.paste(im.convert("RGB").resize((cw, ch), Image.LANCZOS), (x, y + lab))
G.save(f"{OUT}/shorts_thumb_grid.jpg", quality=90); print("ok")
