#!/usr/bin/env python3
"""쇼츠 썸네일 v.1.6.1 — "가르치면?" 물음표, 훈련 사진, 옆 사람은 얼굴만 흐리게(사람은 화면에 남김), SODA 제거
사진 크기(확대 정도)별 비교: Z0 원본 전체 → Z1 → Z2 → Z3(가장 가깝게). 빈 곳은 같은 사진을 크게 흐려서 채움
사용: python3 이스크립트.py <사진.jpg> <Pretendard 폰트 폴더> <출력 폴더>"""
import os, sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
SRCF, PD, OUT = sys.argv[1:4]; os.makedirs(OUT, exist_ok=True)
W, H = 1080, 1920; RED = (235, 45, 45); WHT = (255, 255, 255); BLU = (70, 150, 255); INK = (20, 20, 24)
P = lambda w, s: ImageFont.truetype(f"{PD}/Pretendard-{w}.otf", s)
bgr = cv2.imread(SRCF); h0, w0 = bgr.shape[:2]; k = w0 / 2000
m = np.zeros((h0, w0), np.uint8); cv2.rectangle(m, (int(1660 * k), int(1340 * k)), (int(1950 * k), int(1450 * k)), 255, -1)
bgr = cv2.inpaint(bgr, m, 9, cv2.INPAINT_TELEA)
src = Image.fromarray(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB))
fm = Image.new("L", src.size, 0); ImageDraw.Draw(fm).ellipse((int(140 * k), int(40 * k), int(800 * k), int(760 * k)), fill=255)   # 옆 사람 얼굴
src.paste(src.filter(ImageFilter.GaussianBlur(int(45 * k))), (0, 0), fm.filter(ImageFilter.GaussianBlur(int(25 * k))))
bg = src.resize((int(src.width * H / src.height), H)); bg = bg.crop(((bg.width - W) // 2, 0, (bg.width - W) // 2 + W, H)).filter(ImageFilter.GaussianBlur(40))
bg = Image.blend(bg, Image.new("RGB", (W, H)), .35)
def make(x0, y_top):
    crop = src.crop((int(x0 * k), 0, w0, h0)); s = W / crop.width; ph = crop.resize((W, int(crop.height * s)), Image.LANCZOS)
    c = bg.copy(); c.paste(ph, (0, y_top)); c = c.convert("RGBA")
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(g)
    for y in range(1150, H): d.line((0, y, W, y), fill=(0, 0, 0, int(235 * min(1, (y - 1150) / 500))))
    c.alpha_composite(g); d = ImageDraw.Draw(c)
    d.text((W / 2, 150), "FIREFIGHTER × AI", font=P("Black", 104), fill=RED, anchor="mm", stroke_width=3, stroke_fill=WHT)
    for y, parts in ((1440, [("소방관", BLU), ("이", WHT)]), (1620, [("AI", BLU), ("를 가르치면?", WHT)])):
        F = P("Black", 156); x = (W - sum(d.textlength(t, font=F) for t, _ in parts)) / 2
        for t, col in parts: d.text((x, y), t, font=F, fill=col); x += d.textlength(t, font=F)
    return c
V = [("Z0 원본", make(0, 470)), ("Z1", make(450, 330)), ("Z2", make(750, 300)), ("Z3", make(950, 300))]
for n, im in V: im.convert("RGB").save(f"{OUT}/shorts_thumb_{n.split()[0]}.jpg", quality=92)
cw, ch, lab, g = 360, 640, 50, 16; G = Image.new("RGB", (4 * cw + 5 * g, ch + lab + 2 * g + 70), (240, 236, 228)); d = ImageDraw.Draw(G)
d.text((g, 18), "쇼츠 썸네일 v.1.6.1 — 사진 크기별 (원본 > 가깝게), 옆 사람 얼굴만 블러", font=P("Bold", 30), fill=INK)
for i, (n, im) in enumerate(V):
    x = g + i * (cw + g); y = 70 + g; tw = d.textlength(n, font=P("Bold", 28)) + 30
    d.rounded_rectangle((x, y, x + tw, y + 42), 10, fill=(255, 107, 44)); d.text((x + 15, y + 6), n, font=P("Bold", 28), fill="white")
    G.paste(im.convert("RGB").resize((cw, ch), Image.LANCZOS), (x, y + lab))
G.save(f"{OUT}/shorts_thumb_grid.jpg", quality=90); print("ok")
