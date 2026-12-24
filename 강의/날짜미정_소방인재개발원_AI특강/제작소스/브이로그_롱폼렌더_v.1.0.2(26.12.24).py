#!/usr/bin/env python3
"""소방인재개발원 AI 특강 VLOG 롱폼(1920x1080) 렌더 v.1.0.2 (BGM = 드라이브 플레이리스트 Price Tag + Party in the U.S.A., 마무리 장면 교체, 음량 2단계 맞춤) — 플랜 v.1.2.0, 썸네일 T3.
표본: youtube_contents/08_press-vlog/tools/make_long.py (색 BT.709 통일, 한 줄 큰 자막, BGM 자동 낮춤)
사용: python3 이스크립트.py <data 폴더> <Jua.ttf> <썸네일T3.jpg> <bgm.wav> <작업폴더> <출력.mp4> <add_outro.sh>"""
import os, sys, subprocess
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter
DATA, FONT, TITLE_IMG, BGM, TMP, OUTMP4, OUTRO = sys.argv[1:8]; os.makedirs(TMP, exist_ok=True)
V = f"{DATA}/vlog_1221"; L = f"{DATA}/in_1221"; PR = f"{DATA}/out/언론보도"
REC = f"{L}/녹화_2026_12_21_09_05_52_941.mp4"; DJI = f"{L}/DJI_20261221090544_0006_D.MP4"
KK = sorted(f"{L}/{f}" for f in os.listdir(L) if f.startswith("KakaoTalk"))
W, H, FPS, SR = 1920, 1080, 30, 48000
YEL, WHT, INK, CREAM = "#FFE24A", "white", (40, 36, 32), (250, 245, 235)
TAGS709 = ["-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv"]
HLG = "zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p"
SDR = "scale=in_color_matrix=auto:out_color_matrix=bt709:in_range=auto:out_range=tv,format=yuv420p"
SETP = "setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv"
VERT = ("split[a][b];[a]scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,boxblur=40:6,eq=brightness=-0.08[bg];"
        "[b]scale=-2:1080[fg];[bg][fg]overlay=(W-w)/2:0")
FULL = "scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080"
def ff(*a): subprocess.run(["ffmpeg", "-v", "error", "-y", *a], check=True)
def probe(src):
    o = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,color_transfer:stream_side_data=rotation", "-of", "default=nw=1", src]).decode()
    d = dict(l.split("=", 1) for l in o.split() if "=" in l); w, h = int(d["width"]), int(d["height"])
    if d.get("rotation", "0").lstrip("-") in ("90", "270"): w, h = h, w
    return w, h, d.get("color_transfer") == "arib-std-b67"
# ---------- 자막 ----------
caps, _n = [], [0]
def _save(im): _n[0] += 1; p = f"{TMP}/cap{_n[0]:03d}.png"; im.save(p); return p
def cap(text, s0, s1, color=YEL, size=112, y=None):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    while d.textlength(text, font=ImageFont.truetype(FONT, size)) > 1760: size -= 2
    fo = ImageFont.truetype(FONT, size); w = d.textlength(text, font=fo); yy = (H - 40 - size * 1.15) if y is None else y
    d.text(((W - w) / 2, yy), text, font=fo, fill=color, stroke_width=max(8, size // 9), stroke_fill="black"); caps.append((_save(im), s0, s1))
def tag(text, s0, s1):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); fo = ImageFont.truetype(FONT, 56)
    w = d.textlength(text, font=fo); d.rounded_rectangle((56, 56, 56 + w + 64, 146), 45, fill=CREAM); d.text((88, 66), text, font=fo, fill=INK); caps.append((_save(im), s0, s1))
# ---------- 영상 조각 ----------
segs = []
def now(): return sum(d for _, d in segs)
def clip(name, src, ss, dur, speed=1.0):
    w, h, hdr = probe(src); vf = (HLG if hdr else SDR) + "," + (VERT if w / h < 1.3 else FULL)
    p = f"{TMP}/{name}.mp4"
    ff("-ss", f"{ss:.3f}", "-t", f"{dur * speed + .2:.3f}", "-i", src, "-filter_complex",
       f"[0:v]{vf},setpts=PTS/{speed},fps={FPS},format=yuv420p,{SETP}[v]", "-map", "[v]", "-an", "-frames:v", str(int(round(dur * FPS))),
       "-c:v", "libx264", "-crf", "18", "-preset", "fast", *TAGS709, p)
    segs.append((p, round(dur * FPS) / FPS)); return segs[-1][1]
def still(name, im, dur, zoom=1.06):
    pth = f"{TMP}/{name}.png"; im.convert("RGB").resize((W, H)).save(pth); n = int(round(dur * FPS)); p = f"{TMP}/{name}.mp4"
    ff("-loop", "1", "-t", f"{dur:.3f}", "-i", pth, "-filter_complex",
       f"[0:v]scale={W*2}:{H*2},zoompan=z='1+({zoom}-1)*on/{n}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d={n}:s={W}x{H}:fps={FPS},scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,{SETP}[v]",
       "-map", "[v]", "-frames:v", str(n), "-c:v", "libx264", "-crf", "18", "-preset", "fast", *TAGS709, p)
    segs.append((p, n / FPS)); return n / FPS
def frame(src, t):
    p = f"{TMP}/fr_{os.path.basename(src)}_{t}.png"; ff("-ss", str(t), "-i", src, "-frames:v", "1", p); return Image.open(p).convert("RGB")
def blur_boxes(im, boxes):
    for b in boxes: im.paste(im.crop(b).filter(ImageFilter.GaussianBlur(18)), b[:2])
    return im
# ---------- 소리 ----------
events, duck = [], []
def wav(src, ss, dur):
    p = f"{TMP}/a_{abs(hash((src, round(ss, 3), round(dur, 3))))}.wav"
    if not os.path.exists(p): ff("-ss", f"{ss:.3f}", "-t", f"{dur:.3f}", "-i", src, "-vn", "-ac", "2", "-ar", str(SR), p)
    y, _ = sf.read(p); return y if y.ndim == 2 else np.stack([y, y], 1)
def edge(y, ms=30):
    n = min(int(ms / 1000 * SR), len(y) // 2); r = np.linspace(0, 1, n)[:, None]; y = y.copy(); y[:n] *= r; y[len(y) - n:] *= r[::-1]; return y
def speech(at, src, ss, dur, g=1.6):
    events.append((at, edge(wav(src, ss, dur)) * g)); duck.append((at, at + dur))

# ===== 1) 훅 =====
t = now(); d = clip("hook", f"{V}/20261221_075452.mp4", 0.8, 3.9); speech(t, f"{V}/20261221_075452.mp4", 0.8, 3.9); cap("와 눈입니다 눈!", t + .4, now())
t = now()
for i, k in enumerate(KK[:4]): clip(f"kk_h{i}", k, 5.0, .5)
cap("말 한마디로 AI 영상?!", t, now(), WHT)
t = now(); still("title", Image.open(TITLE_IMG), 3.0, 1.05); BGM_IN = 0.0
# ===== 2) 출발 > 이동 =====
t = now(); clip("home", f"{V}/20261221_072303.mp4", 2.8, 3.0); cap("새벽 7시, 출발!", t, now()); tag("12월 21일 아침", t, now())
t = now(); clip("car", f"{V}/B612_20261221_073026_520.mp4", 4.2, 7.1); speech(t, f"{V}/B612_20261221_073026_520.mp4", 4.2, 7.1, 1.4)
cap("반갑습니다!", t, t + 2.6, WHT); cap("12월 마지막 강의 하러 갑니다!", t + 2.6, now())
t = now(); clip("snow", f"{V}/20261221_073305.mp4", 0.0, 3.4); speech(t, f"{V}/20261221_073305.mp4", 0.0, 3.4); cap("와 눈이 엄청나게!", t + .3, now())
t = now(); clip("road1", f"{V}/20261221_075452.mp4", 6.6, 5.7); speech(t, f"{V}/20261221_075452.mp4", 6.6, 5.7)
cap("경남에 눈이라니", t, now()); cap("설산!!", t + 3.0, now(), WHT, 170, y=90)
t = now(); clip("road2", f"{V}/20261221_075452.mp4", 18.1, 3.6); speech(t, f"{V}/20261221_075452.mp4", 18.1, 3.6); cap("오늘은 AI 강의하러 가는 날!", t, now())
# ===== 3) 도착 =====
t = now(); clip("stairs", f"{V}/20261221_072303.mp4", 14.0, 4.4, speed=2); cap("강의실로 GO!", t, now())
t = now(); clip("hall", f"{V}/20261221_090324.mp4", 2.0, 7.0, speed=2.4); cap("도착!", t + .5, now()); tag("소방인재개발원", t, now())
# ===== 4) 강의 =====
t = now(); clip("dji1", DJI, 3600, 3.0); clip("dji2", DJI, 3000, 3.0); cap("AI 트렌드도 보고", t, now())
t = now(); still("pickle", Image.open(f"{PR}/사진2_피클소개.jpg"), 3.0, 1.06); clip("dji3", DJI, 2000, 3.0); cap("AI 비서 피클도 써 보고", t, now())
t = now(); still("call", blur_boxes(frame(REC, 2823), [(150, 300, 790, 440), (250, 570, 470, 612)]), 5.2, 1.08)
speech(t, REC, 2821.0, 5.2, 1.3); cap("AI가 전화도 걸어요?!", t, now())
# ===== 5) 실습 (BGM 드롭) =====
DROP = now(); t = now()
for i, k in enumerate(KK): clip(f"kk{i}", k, 3.0, 2.0)
cap("실습까지!", t, t + 3.0); cap("직접 만든 AI 영상", t + 3.0, now(), WHT)
# ===== 6) 마무리 =====
qa = frame(REC, 4100); d = ImageDraw.Draw(qa); px = qa.getpixel((1100, 800)); d.rectangle((1120, 815, 1160, 860), fill=px)
t = now(); still("qa", qa, 2.5, 1.05); clip("crowd", f"{V}/20261221_090324.mp4", 5.5, 3.5); cap("이틀간 약 200명과 함께!", t, now())
t = now(); clip("dji_end", DJI, 2580, 3.5); cap("오늘도 즐거운 강의 끝!", t, now())
END = now()
# ---------- 합치기 ----------
lst = f"{TMP}/list.txt"; open(lst, "w").write("".join(f"file '{p}'\n" for p, _ in segs))
raw = f"{TMP}/raw.mp4"; ff("-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", raw)
inputs = ["-i", raw]; fc = ""; last = "0:v"
for i, (p, s0, s1) in enumerate(caps):
    inputs += ["-i", p]; fc += f"[{last}][{i+1}:v]overlay=0:0:enable='between(t,{s0:.3f},{s1:.3f})'[v{i}];"; last = f"v{i}"
vid = f"{TMP}/vid.mp4"; ff(*inputs, "-filter_complex", fc + f"[{last}]format=yuv420p,{SETP}[vo]", "-map", "[vo]", "-c:v", "libx264", "-crf", "19", "-preset", "medium", *TAGS709, vid)
mix = np.zeros((int(END * SR) + SR, 2))
def add(at, y): i = int(at * SR); n = min(len(y), len(mix) - i); mix[i:i + n] += y[:n]
b, _ = sf.read(BGM); b = b[: len(mix)]; tt = np.arange(len(b)) / SR
g = np.interp(tt, [0, 4.7, 7.7, DROP - .3, DROP, END - 1.5, END], [.30, .30, .55, .55, .7, .7, 0])
for a, z in duck: g = np.where((tt > a - .2) & (tt < z + .2), np.minimum(g, .12), g)
add(0, b * g[:, None])
for at, y in events: add(at, y)
mix = mix[: int(END * SR)]; mix /= max(1.0, np.max(np.abs(mix)) / .95); aw = f"{TMP}/mix.wav"; sf.write(aw, mix, SR)
body = f"{TMP}/body.mp4"
import json, re
m = subprocess.run(["ffmpeg", "-i", aw, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
j = json.loads(re.search(r"\{[^{}]*\}", m[m.rfind("Parsed_loudnorm"):], re.S).group())
ln = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}"
      f":measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
ff("-i", vid, "-i", aw, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-af", ln + ",aresample=48000", "-shortest", body)
subprocess.run(["bash", OUTRO, body, OUTMP4], check=True); print("본편", f"{END:.1f}s", "DROP", f"{DROP:.1f}")
