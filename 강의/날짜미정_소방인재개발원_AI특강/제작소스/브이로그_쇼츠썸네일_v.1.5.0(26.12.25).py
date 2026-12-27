#!/usr/bin/env python3
"""쇼츠 썸네일 v.1.5.0 — A2 멘트("소방관이 / AI를 가르치면") 확정, 사진을 훈련 셀카로 교체
- 왼쪽 인물은 잘라내고 남은 가장자리는 흐리게, 오른쪽 아래 SODA 워터마크는 지움(인페인트) → 오른쪽 인물이 중심
- 빨간 라벨 맨 위 가운데·크게, 인물과 겹치지 않게 사진을 아래로 내림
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
def base(x0, top, blur_w):
    crop = src.crop((int(x0 * k), 0, w0, h0)); s = max(W / crop.width, (H - top) / crop.height); crop = crop.resize((int(crop.width * s) + 1, int(crop.height * s) + 1), Image.LANCZOS); crop = crop.crop((crop.width - W, 0, crop.width, crop.height))
    bw = int(blur_w * s * k)
    if bw > 0:   # 왼쪽 가장자리(옆 사람 남은 부분) 흐리게, 경계는 부드럽게
        bl = crop.filter(ImageFilter.GaussianBlur(35)); mask = Image.new("L", crop.size, 0); md = ImageDraw.Draw(mask)
        for x in range(bw + 80): md.line((x, 0, x, crop.height), fill=int(255 * min(1, max(0, (bw + 80 - x) / 80))))
        crop.paste(bl, (0, 0), mask)
    c = Image.new("RGB", (W, H)); band = crop.crop((0, 0, W, 30)).resize((W, top + 120)).filter(ImageFilter.GaussianBlur(25)); c.paste(band, (0, 0))
    c.paste(crop, (0, top), Image.linear_gradient("L").resize((W, crop.height)).point(lambda v: 255 if v > 12 else v * 20))
    c = c.convert("RGBA"); g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(g)
    for y in range(1080, H): d.line((0, y, W, y), fill=(0, 0, 0, int(240 * min(1, (y - 1080) / 560))))
    c.alpha_composite(g); return c
def make(x0, top, blur_w, label_size=104):
    c = base(x0, top, blur_w); d = ImageDraw.Draw(c)
    d.text((W / 2, 150), "FIREFIGHTER × AI", font=P("Black", label_size), fill=RED, anchor="mm", stroke_width=3, stroke_fill=(255, 255, 255))
    for y, parts in ((1440, [("소방관", BLU), ("이", WHT)]), (1620, [("AI", BLU), ("를 가르치면", WHT)])):
        F = P("Black", 156); x = (W - sum(d.textlength(t, font=F) for t, _ in parts)) / 2
        for t, col in parts: d.text((x, y), t, font=F, fill=col); x += d.textlength(t, font=F)
    return c
V = [("T1", make(1000, 300, 150)), ("T2", make(1080, 300, 90))]
for n, im in V: im.convert("RGB").save(f"{OUT}/shorts_thumb_{n}.jpg", quality=92)
cw, ch, lab, g = 360, 640, 50, 16; G = Image.new("RGB", (2 * cw + 3 * g, ch + lab + 2 * g + 70), (240, 236, 228)); d = ImageDraw.Draw(G)
d.text((g, 18), "쇼츠 썸네일 v.1.5.0 — A2 멘트, 훈련 사진 T1 넓게 · T2 가깝게", font=P("Bold", 30), fill=INK)
for i, (n, im) in enumerate(V):
    x = g + i * (cw + g); y = 70 + g
    d.rounded_rectangle((x, y, x + 70, y + 42), 10, fill=(255, 107, 44)); d.text((x + 35, y + 21), n, font=P("Bold", 28), fill="white", anchor="mm")
    G.paste(im.convert("RGB").resize((cw, ch), Image.LANCZOS), (x, y + lab))
G.save(f"{OUT}/shorts_thumb_grid.jpg", quality=90); print("ok")
