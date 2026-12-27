#!/usr/bin/env python3
"""소방인재개발원 AI 특강 VLOG 롱폼 썸네일 8종 (Inside AX V3 폴라로이드 표본 기반)
사용: python3 이스크립트.py <사진 폴더> <폰트 폴더> <출력 폴더>"""
import os, sys, math
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter
SRC, FD, OUT = sys.argv[1:4]; os.makedirs(OUT, exist_ok=True)
W, H = 1280, 720
FONTS = {"jua": "Jua-Regular.ttf", "pen": "NanumPenScript-Regular.ttf"}
f = lambda k, s: ImageFont.truetype(os.path.join(FD, FONTS[k]), int(s))
CREAM, INK, YEL, PINK, WHT, SKY = (250, 245, 235), (40, 36, 32), (255, 224, 102), (255, 170, 170), (255, 255, 255), (150, 200, 255)
TITLE, SUB = "AI 특강 VLOG", "눈 오는 날, 12월 마지막 강의"
def load(n):
    for ext in (".png", ".jpg"):
        p = os.path.join(SRC, n + ext)
        if os.path.exists(p): return ImageOps.exif_transpose(Image.open(p)).convert("RGB")
def fit(im, w, h, cx=.5, cy=.5):
    s = max(w / im.width, h / im.height); im = im.resize((int(im.width * s) + 1, int(im.height * s) + 1), Image.LANCZOS)
    x0 = int(max(0, min(im.width - w, cx * im.width - w / 2))); y0 = int(max(0, min(im.height - h, cy * im.height - h / 2)))
    return im.crop((x0, y0, x0 + w, y0 + h))
def shadow_text(c, xy, t, font, fill=WHT, off=4, blur=6, anchor="la"):
    layer = Image.new("RGBA", c.size, (0, 0, 0, 0)); ImageDraw.Draw(layer).text((xy[0] + off, xy[1] + off), t, font=font, fill=(0, 0, 0, 120), anchor=anchor)
    c.alpha_composite(layer.filter(ImageFilter.GaussianBlur(blur))); ImageDraw.Draw(c).text(xy, t, font=font, fill=fill, anchor=anchor)
def highlight(c, x, y, w, h, color=YEL, a=220):
    layer = Image.new("RGBA", c.size, (0, 0, 0, 0)); ImageDraw.Draw(layer).rounded_rectangle((x, y, x + w, y + h), h // 2, fill=color + (a,)); c.alpha_composite(layer)
def polaroid(im, w, h, angle, cap=None):
    pad, bot = 16, 56; card = Image.new("RGBA", (w + 2 * pad, h + pad + bot), WHT + (255,)); card.paste(im if im.size == (w, h) else fit(im, w, h), (pad, pad))
    if cap: ImageDraw.Draw(card).text(((w + 2 * pad) / 2, h + pad + bot / 2), cap, font=f("pen", 46), fill=INK, anchor="mm")
    sh = Image.new("RGBA", (card.width + 40, card.height + 40), (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle((24, 28, card.width + 18, card.height + 22), fill=(0, 0, 0, 80))
    sh = sh.filter(ImageFilter.GaussianBlur(10)); sh.alpha_composite(card, (14, 14))
    return sh.rotate(angle, expand=True, resample=Image.BICUBIC)
def tape(c, x, y, angle=-12):
    t = Image.new("RGBA", (130, 38), (255, 236, 170, 190)); c.alpha_composite(t.rotate(angle, expand=True), (x, y))
def star(d, cx, cy, r, color):
    d.polygon([(cx + (r if i % 2 == 0 else r * .45) * math.cos(math.pi / 2 + i * math.pi / 5), cy - (r if i % 2 == 0 else r * .45) * math.sin(math.pi / 2 + i * math.pi / 5)) for i in range(10)], fill=color)
def flake(d, cx, cy, r, color=WHT, w=4):
    for k in range(3):
        a = k * math.pi / 3; dx, dy = r * math.cos(a), r * math.sin(a); d.line((cx - dx, cy - dy, cx + dx, cy + dy), fill=color, width=w)
def vlog_tag(d, x, y, size=34, bg=INK, fg=WHT):
    tw = d.textlength("VLOG", font=f("jua", size)); d.rounded_rectangle((x, y, x + tw + 30, y + size * 1.35), size * .6, fill=bg); d.text((x + 15, y + size * .12), "VLOG", font=f("jua", size), fill=fg)
I = {k: load(k) for k in ("snow", "road", "hall", "hall2", "desk", "home", "car2", "lecture", "1", "2", "3", "4")}
def title_band(c, y=70, size=88):
    d = ImageDraw.Draw(c); tw = d.textlength(TITLE, font=f("jua", size)); highlight(c, W / 2 - tw / 2 - 40, y - 4, tw + 80, size * .9); ImageDraw.Draw(c).text((W / 2, y + size * .4), TITLE, font=f("jua", size), fill=INK, anchor="mm")
def v1():  # V3 폴라로이드: 설산 / 강의 / AI 실습
    c = Image.new("RGBA", (W, H), CREAM + (255,))
    for k, (x, y, a, cap, cx, cy) in {"snow": (40, 190, 8, "설산!", .35, .6), "lecture": (420, 160, -4, "AI 특강", .5, .4), "3": (830, 200, 7, "AI 실습", .5, .5)}.items():
        c.alpha_composite(polaroid(fit(I[k], 360, 300, cx, cy), 360, 300, a, cap), (x, y))
    tape(c, 520, 150); tape(c, 120, 182, 14); tape(c, 930, 192, -6); title_band(c); d = ImageDraw.Draw(c); star(d, 1150, 80, 30, PINK); flake(d, 120, 90, 22, SKY, 5); return c
def v2():  # V3 폴라로이드: 출발 셀카 / 설산 도로 / 강당
    c = Image.new("RGBA", (W, H), CREAM + (255,))
    for k, (x, y, a, cap, cx, cy) in {"home": (40, 200, -7, "새벽 출발", .5, .62), "road": (420, 165, 4, "눈길 뚫고", .5, .35), "hall": (830, 195, -6, "200명!", .5, .55)}.items():
        c.alpha_composite(polaroid(fit(I[k], 360, 300, cx, cy), 360, 300, a, cap), (x, y))
    tape(c, 540, 150, 10); tape(c, 110, 190, -14); tape(c, 940, 185, 8); title_band(c); d = ImageDraw.Draw(c); flake(d, 1160, 80, 26, SKY, 5); star(d, 110, 85, 22, YEL); return c
def v3():  # 설산 풀사진 + 하단 제목
    c = fit(I["snow"], W, H, .4, .55).convert("RGBA")
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
    for i in range(280): gd.line((0, H - i, W, H - i), fill=(0, 0, 0, int(160 * (1 - i / 280))))
    c.alpha_composite(g); shadow_text(c, (60, 490), TITLE, f("jua", 104)); shadow_text(c, (64, 670), SUB, f("pen", 56), fill=YEL, anchor="ls")
    d = ImageDraw.Draw(c); [flake(d, x, y, r) for x, y, r in ((1100, 90, 24), (1200, 180, 16), (980, 160, 14))]; return c
def v4():  # 강당 풀사진 + 동그란 셀카
    c = fit(I["hall"], W, H, .5, .55).convert("RGBA")
    face = fit(I["home"], 340, 340, .5, .62); m = Image.new("L", (340, 340), 0); ImageDraw.Draw(m).ellipse((0, 0, 340, 340), fill=255)
    ring = Image.new("RGBA", (360, 360), (0, 0, 0, 0)); ImageDraw.Draw(ring).ellipse((0, 0, 360, 360), fill=WHT); ring.paste(face, (10, 10), m); c.alpha_composite(ring, (880, 320))
    highlight(c, 50, 470, 700, 110, WHT, 235); d = ImageDraw.Draw(c); d.text((80, 525), TITLE, font=f("jua", 88), fill=INK, anchor="lm")
    d.text((84, 640), "약 200명과 함께", font=f("pen", 62), fill=WHT, anchor="lm", stroke_width=3, stroke_fill=(0, 0, 0)); return c
def v5():  # 필름 4컷: 출발 설산 강의 AI영상
    c = Image.new("RGBA", (W, H), (30, 28, 26, 255)); d = ImageDraw.Draw(c)
    for y in (12, H - 34):
        for x in range(10, W, 46): d.rounded_rectangle((x, y, x + 24, y + 22), 4, fill=(240, 235, 225))
    w4 = (W - 5 * 12) // 4
    for i, (k, cx, cy) in enumerate((("home", .5, .62), ("snow", .3, .6), ("lecture", .5, .4), ("3", .5, .5))): c.paste(fit(I[k], w4, 300, cx, cy), (12 + i * (w4 + 12), 50))
    d.text((W / 2, 470), TITLE, font=f("jua", 104), fill=WHT, anchor="mm"); d.text((W / 2, 575), SUB, font=f("pen", 60), fill=YEL, anchor="mm"); return c
def v6():  # 왼쪽 큰 강의 사진 + 오른쪽 메모장
    c = Image.new("RGBA", (W, H), CREAM + (255,)); c.paste(fit(I["lecture"], 760, H, .5, .45), (0, 0)); d = ImageDraw.Draw(c)
    for y in range(150, 700, 70): d.line((800, y, 1250, y), fill=(225, 215, 195), width=3)
    d.text((1025, 150), "소방인재개발원", font=f("jua", 64), fill=INK, anchor="mm"); d.text((1025, 262), "AI 특강", font=f("jua", 120), fill=(40, 110, 220), anchor="mm")
    vlog_tag(d, 930, 345, 64, INK, WHT); d.text((1025, 520), "설산 뚫고 다녀온 날", font=f("pen", 66), fill=INK, anchor="mm"); d.text((1025, 600), "2026.12.21", font=f("pen", 52), fill=(150, 140, 125), anchor="mm")
    flake(d, 1210, 60, 24, SKY, 5); return c
def v7():  # 2x2 콜라주 + 가운데 원형 스티커
    c = Image.new("RGBA", (W, H), WHT + (255,)); w2, h2 = (W - 30) // 2, (H - 30) // 2
    for i, (k, cx, cy) in enumerate((("snow", .35, .6), ("lecture", .5, .4), ("hall", .5, .55), ("3", .5, .5))):
        r, q = divmod(i, 2); c.paste(fit(I[k], w2, h2, cx, cy), (10 + q * (w2 + 10), 10 + r * (h2 + 10)))
    d = ImageDraw.Draw(c); d.ellipse((W / 2 - 220, H / 2 - 220, W / 2 + 220, H / 2 + 220), fill=CREAM, outline=WHT, width=10)
    d.text((W / 2, H / 2 - 60), "AI 특강", font=f("jua", 110), fill=(40, 110, 220), anchor="mm"); vlog_tag(d, W / 2 - 75, H / 2 + 40, 52, INK, WHT); return c
def v8():  # V3 변형: 폴라로이드 4장 흩뿌림 + 눈송이
    c = Image.new("RGBA", (W, H), (236, 244, 252, 255))
    for k, (x, y, a, cap, cx, cy) in {"home": (20, 230, -9, "출발", .5, .62), "snow": (300, 170, 5, "설산!", .35, .6), "lecture": (600, 220, -5, "AI 특강", .5, .4), "3": (900, 175, 8, "AI 실습", .5, .5)}.items():
        c.alpha_composite(polaroid(fit(I[k], 300, 250, cx, cy), 300, 250, a, cap), (x, y))
    tape(c, 400, 160, 8); tape(c, 1000, 165, -8); title_band(c); d = ImageDraw.Draw(c); [flake(d, x, y, r, SKY, 4) for x, y, r in ((80, 80, 22), (1190, 70, 26), (1230, 640, 18), (40, 650, 16))]; return c
cells = []
for i, fn in enumerate((v1, v2, v3, v4, v5, v6, v7, v8), 1):
    im = fn().convert("RGB"); n = f"T{i}"; im.save(os.path.join(OUT, f"vlog_thumb_{n}.jpg"), quality=92); cells.append((n, im))
cw, ch, lab, g = 640, 360, 50, 14
grid = Image.new("RGB", (2 * cw + 3 * g, 4 * (ch + lab + g) + g + 80), (240, 236, 228)); d = ImageDraw.Draw(grid)
d.text((g, 18), "AI 특강 VLOG 썸네일 8종", font=f("jua", 40), fill=INK)
for i, (n, im) in enumerate(cells):
    r, q = divmod(i, 2); x = g + q * (cw + g); y = 80 + g + r * (ch + lab + g)
    d.rounded_rectangle((x, y, x + 84, y + 42), 10, fill=(255, 107, 44)); d.text((x + 18, y + 4), n, font=f("jua", 32), fill="white"); grid.paste(im.resize((cw, ch), Image.LANCZOS), (x, y + lab))
grid.save(os.path.join(OUT, "vlog_thumb_grid.jpg"), quality=90); print("ok")
