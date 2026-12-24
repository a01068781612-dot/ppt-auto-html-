#!/usr/bin/env python3
"""브이로그 롱폼 타임라인 장면 프리뷰 그리드 (플랜 v.1.2.0)
사용: python3 이스크립트.py <data 폴더> <폰트 폴더> <썸네일 jpg> <작업 폴더> <출력 jpg>"""
import os, sys, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter
DATA, FD, THUMB, WK, OUT = sys.argv[1:6]; os.makedirs(WK, exist_ok=True)
V = f"{DATA}/vlog_1221"; L = f"{DATA}/in_1221"
REC = f"{L}/녹화_2026_12_21_09_05_52_941.mp4"; DJI = f"{L}/DJI_20261221090544_0006_D.MP4"
TM = "zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p"
KK = sorted(f for f in os.listdir(L) if f.startswith("KakaoTalk"))
jua = lambda s: ImageFont.truetype(f"{FD}/Jua-Regular.ttf", s)
W, H = 1920, 1080
def grab(src, t, hdr=False):
    p = f"{WK}/{os.path.basename(src)}_{t}.png"
    if not os.path.exists(p):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", src, "-frames:v", "1"] + (["-vf", TM] if hdr else []) + [p], check=True)
    return Image.open(p).convert("RGB")
def canvas(im):
    if im.width / im.height > 1.5: return im.resize((W, H))
    bg = im.resize((W, int(im.height * W / im.width))).crop((0, 0, W, H)).filter(ImageFilter.GaussianBlur(40))
    fg = im.resize((int(im.width * H / im.height), H)); bg.paste(fg, ((W - fg.width) // 2, 0)); return bg
def sub(c, t, top=None, tag=None):
    d = ImageDraw.Draw(c)
    if t:
        s = 112
        while d.textlength(t, font=jua(s)) > 1760: s -= 4
        d.text((W / 2, H - 70), t, font=jua(s), fill=(255, 230, 80), anchor="ms", stroke_width=10, stroke_fill="black")
    if top: d.text((W / 2, 200), top, font=jua(170), fill="white", anchor="ms", stroke_width=12, stroke_fill="black")
    if tag:
        tw = d.textlength(tag, font=jua(56)); d.rounded_rectangle((50, 50, 50 + tw + 60, 140), 45, fill=(250, 240, 215)); d.text((80, 95), tag, font=jua(56), fill=(60, 50, 40), anchor="lm")
    return c
def kk4():
    c = Image.new("RGB", (W, H)); 
    for i, k in enumerate(KK[:4]): c.paste(grab(f"{L}/{k}", 5).resize((W // 2, H // 2)), ((i % 2) * W // 2, (i // 2) * H // 2))
    return c
S = [
 ("0:00", "눈길 첫 마디", sub(canvas(grab(f"{V}/20261221_075452.mp4", 1.5, True)), "와 눈입니다 눈!")),
 ("0:03", "교육생 AI 영상 몽타주", sub(kk4(), "말 한마디로 AI 영상?!")),
 ("0:05", "타이틀 (썸네일 T3)", Image.open(THUMB).convert("RGB").resize((W, H))),
 ("0:08", "새벽 출발 셀카", sub(canvas(grab(f"{V}/20261221_072303.mp4", 4.3, True)), "새벽 7시, 출발!")),
 ("0:11", "차 안 셀카 멘트", sub(canvas(grab(f"{V}/B612_20261221_073026_520.mp4", 8)), "12월 마지막 강의 하러 갑니다!")),
 ("0:18", "설산 (짧게)", sub(canvas(grab(f"{V}/20261221_073305.mp4", 3, True)), "와 눈이 엄청나게!")),
 ("0:22", "눈길 (짧게)", sub(canvas(grab(f"{V}/20261221_075452.mp4", 8, True)), "경남에 눈이라니", top="설산!!")),
 ("0:28", "고속도로 멘트", sub(canvas(grab(f"{V}/20261221_075452.mp4", 20, True)), "오늘은 AI 강의하러 가는 날!")),
 ("0:32", "[추가] 계단 (강의실로)", sub(canvas(grab(f"{V}/20261221_072303.mp4", 19, True)), "강의실로 GO!")),
 ("0:37", "대강당 도착", sub(canvas(grab(f"{V}/20261221_090324.mp4", 6.3, True)), "도착!", tag="소방인재개발원")),
 ("0:45", "강의 컷", sub(canvas(grab(DJI, 2580)), "AI 트렌드도 보고")),
 ("0:51", "피클 슬라이드", sub(canvas(grab(REC, 900)), "AI 비서 피클도 써 보고")),
 ("0:57", "피클이 전화 거는 장면", sub(canvas(grab(REC, 2823)), "AI가 전화도 걸어요?!")),
 ("1:02", "교육생 AI 영상", sub(canvas(grab(f"{L}/{KK[2]}", 5)), "실습까지! 직접 만든 AI 영상")),
 ("1:12", "마무리 슬라이드", sub(canvas(grab(REC, 4100)), "이틀간 약 200명과 함께!")),
 ("1:18", "대강당 무대", sub(canvas(grab(f"{V}/20261221_090324.mp4", 1, True)), "오늘도 즐거운 강의 끝!")),
]
cw, ch, lab, g, cols = 480, 270, 44, 12, 4
rows = (len(S) + cols - 1) // cols
grid = Image.new("RGB", (cols * cw + (cols + 1) * g, 70 + rows * (ch + lab + g) + g), (240, 236, 228)); d = ImageDraw.Draw(grid)
d.text((g, 14), "AI 특강 VLOG 롱폼 장면 미리보기 v.1.1.0 (약 1분 23초 + 아웃트로, 드라이브 줄이고 계단 추가)", font=jua(38), fill=(40, 36, 32))
for i, (t, cap, im) in enumerate(S):
    r, q = divmod(i, cols); x = g + q * (cw + g); y = 70 + g + r * (ch + lab + g)
    d.rounded_rectangle((x, y, x + 78, y + 36), 8, fill=(255, 107, 44)); d.text((x + 39, y + 18), t, font=jua(26), fill="white", anchor="mm")
    d.text((x + 90, y + 18), cap, font=jua(26), fill=(40, 36, 32), anchor="lm"); grid.paste(im.resize((cw, ch), Image.LANCZOS), (x, y + lab))
    if cap.startswith('['): d.rectangle((x - 4, y + lab - 4, x + cw + 4, y + lab + ch + 4), outline=(230, 30, 30), width=6)
grid.save(OUT, quality=88); print(OUT)
