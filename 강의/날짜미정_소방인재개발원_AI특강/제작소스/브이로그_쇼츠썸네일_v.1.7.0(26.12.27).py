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
    for y in range(950, H): d.line((0, y, W, y), fill=(0, 0, 0, int(235 * min(1, (y - 950) / 380))))
    c.alpha_composite(g); d = ImageDraw.Draw(c)
    d.text((W / 2, 340), "FIREFIGHTER × AI", font=P("Black", 104), fill=RED, anchor="mm", stroke_width=3, stroke_fill=WHT)
    for y, parts in ((1270, [("소방관", BLU), ("이", WHT)]), (1450, [("AI", BLU), ("를 가르치면?", WHT)])):
        F = P("Black", 156); x = (W - sum(d.textlength(t, font=F) for t, _ in parts)) / 2
        for t, col in parts: d.text((x, y), t, font=F, fill=col); x += d.textlength(t, font=F)
    return c
V = [("Z0 원본", make(0, 470))]
for n, im in V: im.convert("RGB").save(f"{OUT}/shorts_thumb_{n.split()[0]}.jpg", quality=92)
full = V[0][1].convert("RGB"); ig = full.crop((0, 240, W, 1680))
yt = full.copy(); dy = ImageDraw.Draw(yt, "RGBA"); dy.rectangle((0, 1690, W, H), fill=(0, 0, 0, 120)); dy.text((40, 1760), "조회수 162회", font=P("Bold", 60), fill="white")
dg = ImageDraw.Draw(full, "RGBA"); dg.rectangle((0, 0, W, 240), fill=(255, 0, 0, 70)); dg.rectangle((0, 1680, W, H), fill=(255, 0, 0, 70))
ph = 640; cells = [("원본 9:16 (빨강 = 인스타 그리드에서 잘리는 곳)", full), ("인스타 프로필 그리드 3:4", ig), ("유튜브 Shorts 탭", yt)]
ws = [int(im.width * ph / im.height) for _, im in cells]; g = 20
G = Image.new("RGB", (sum(ws) + g * 4, ph + 140), (240, 236, 228)); d = ImageDraw.Draw(G)
d.text((g, 16), "쇼츠 썸네일 v.1.7.0 — 그리드 안전영역 확인", font=P("Bold", 30), fill=INK); x = g
for (n, im), w in zip(cells, ws):
    d.text((x, 70), n, font=P("Bold", 20), fill=INK); G.paste(im.resize((w, ph), Image.LANCZOS), (x, 110)); x += w + g
G.save(f"{OUT}/shorts_thumb_grid.jpg", quality=90); print("ok")
