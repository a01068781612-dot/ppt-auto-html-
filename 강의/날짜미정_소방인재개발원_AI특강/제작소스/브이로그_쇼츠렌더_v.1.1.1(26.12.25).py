#!/usr/bin/env python3
"""소방인재개발원 AI 특강 쇼츠(1080x1920) v.1.1.1 — 정지 화면 fps 30 고정(영상·자막 어긋남 수정), 강의실 들어가는 영상(20261222_083643) 8배속 추가, 컷 더 짧게 — 썸네일 Z0 0.5초 + 본편 약 43초 + 아웃트로 5.5초 = 60초 미만(상업곡 BGM 규칙)
계단 장면 뺌(롱폼에서 두 번 나와 지루함), 컷 짧게. 색 BT.709 통일, 한 줄 큰 자막.
사용: python3 이스크립트.py <data 폴더> <Jua.ttf> <썸네일.jpg> <플레이리스트.mp3> <BGM편집.py> <작업폴더> <출력.mp4> <add_outro.sh>"""
import os, sys, subprocess, json, re
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter
DATA, FONT, THUMB, PLAYLIST, BGMPY, TMP, OUTMP4, OUTRO = sys.argv[1:9]; os.makedirs(TMP, exist_ok=True)
V = f"{DATA}/vlog_1221"; L = f"{DATA}/in_1221"; PR = f"{DATA}/out/언론보도"
REC = f"{L}/녹화_2026_12_21_09_05_52_941.mp4"; DJI = f"{L}/DJI_20261221090544_0006_D.MP4"
KK = sorted(f"{L}/{f}" for f in os.listdir(L) if f.startswith("KakaoTalk"))
W, H, FPS, SR = 1080, 1920, 30, 48000
YEL, WHT, INK, CREAM = "#FFE24A", "white", (40, 36, 32), (250, 245, 235)
TAGS709 = ["-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv"]
HLG = "zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p"
SDR = "scale=in_color_matrix=auto:out_color_matrix=bt709:in_range=auto:out_range=tv,format=yuv420p"
SETP = "setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv"
PORT = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}"
LAND = (f"split[a][b];[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=40:6,eq=brightness=-0.1[bg];"
        f"[b]scale=-2:960,crop={W}:960[fg];[bg][fg]overlay=0:(H-h)/2-40")
def ff(*a): subprocess.run(["ffmpeg", "-v", "error", "-y", *a], check=True)
def probe(src):
    o = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,color_transfer:stream_side_data=rotation", "-of", "default=nw=1", src]).decode()
    d = dict(l.split("=", 1) for l in o.split() if "=" in l); w, h = int(d["width"]), int(d["height"])
    if d.get("rotation", "0").lstrip("-") in ("90", "270"): w, h = h, w
    return w, h, d.get("color_transfer") == "arib-std-b67"
caps, _n = [], [0]
def _save(im): _n[0] += 1; p = f"{TMP}/cap{_n[0]:03d}.png"; im.save(p); return p
def cap(text, s0, s1, color=YEL, size=104, y=None):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    while d.textlength(text, font=ImageFont.truetype(FONT, size)) > 1000: size -= 2
    fo = ImageFont.truetype(FONT, size); w = d.textlength(text, font=fo); yy = 1430 if y is None else y
    d.text(((W - w) / 2, yy), text, font=fo, fill=color, stroke_width=max(8, size // 9), stroke_fill="black"); caps.append((_save(im), s0, s1))
def tag(text, s0, s1):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); fo = ImageFont.truetype(FONT, 56)
    w = d.textlength(text, font=fo); d.rounded_rectangle((56, 260, 56 + w + 64, 350), 45, fill=CREAM); d.text((88, 270), text, font=fo, fill=INK); caps.append((_save(im), s0, s1))
segs = []
def now(): return sum(d for _, d in segs)
def clip(name, src, ss, dur, speed=1.0):
    w, h, hdr = probe(src); vf = (HLG if hdr else SDR) + "," + (PORT if w / h < 1 else LAND); p = f"{TMP}/{name}.mp4"
    ff("-ss", f"{ss:.3f}", "-t", f"{dur * speed + .2:.3f}", "-i", src, "-filter_complex",
       f"[0:v]{vf},setpts=PTS/{speed},fps={FPS},format=yuv420p,{SETP}[v]", "-map", "[v]", "-an", "-frames:v", str(int(round(dur * FPS))),
       "-c:v", "libx264", "-crf", "18", "-preset", "fast", *TAGS709, p)
    segs.append((p, round(dur * FPS) / FPS)); return segs[-1][1]
def still(name, im, dur, zoom=1.0):
    im = im.convert("RGB")
    if im.size != (W, H):
        bg = im.resize((int(im.width * H / im.height), H)); bg = bg.crop(((bg.width - W) // 2, 0, (bg.width - W) // 2 + W, H)).filter(ImageFilter.GaussianBlur(40))
        fg = im.resize((int(im.width * 960 / im.height), 960)); fg = fg.crop(((fg.width - W) // 2, 0, (fg.width - W) // 2 + W, 960)); bg.paste(fg, (0, (H - 960) // 2 - 40)); im = bg
    pth = f"{TMP}/{name}.png"; im.save(pth); n = int(round(dur * FPS)); p = f"{TMP}/{name}.mp4"
    z = f"zoompan=z='1+({zoom}-1)*on/{n}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d={n}:s={W}x{H}:fps={FPS}," if zoom > 1 else ""
    ff("-loop", "1", "-t", f"{dur:.3f}", "-i", pth, "-filter_complex", f"[0:v]scale={W}:{H},{z}fps={FPS},scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,{SETP}[v]",
       "-map", "[v]", "-frames:v", str(n), "-c:v", "libx264", "-crf", "18", "-preset", "fast", *TAGS709, p)
    segs.append((p, n / FPS)); return n / FPS
def frame(src, t):
    p = f"{TMP}/fr_{os.path.basename(src)}_{t}.png"; ff("-ss", str(t), "-i", src, "-frames:v", "1", p); return Image.open(p).convert("RGB")
def blur_boxes(im, boxes):
    for b in boxes: im.paste(im.crop(b).filter(ImageFilter.GaussianBlur(18)), b[:2])
    return im
events, duck = [], []
def wav(src, ss, dur):
    p = f"{TMP}/a_{abs(hash((src, round(ss, 3), round(dur, 3))))}.wav"
    if not os.path.exists(p): ff("-ss", f"{ss:.3f}", "-t", f"{dur:.3f}", "-i", src, "-vn", "-ac", "2", "-ar", str(SR), p)
    y, _ = sf.read(p); return y if y.ndim == 2 else np.stack([y, y], 1)
def edge(y, ms=30):
    n = min(int(ms / 1000 * SR), len(y) // 2); r = np.linspace(0, 1, n)[:, None]; y = y.copy(); y[:n] *= r; y[len(y) - n:] *= r[::-1]; return y
def speech(at, src, ss, dur, g=1.6): events.append((at, edge(wav(src, ss, dur)) * g)); duck.append((at, at + dur))

still("thumb", Image.open(THUMB), 0.5)
t = now(); clip("hook", f"{V}/20261221_075452.mp4", 3.2, 1.6); speech(t, f"{V}/20261221_075452.mp4", 3.2, 1.6); cap("와 눈입니다 눈!", t, now())
t = now()
for i, k in enumerate(KK[:4]): clip(f"kk_h{i}", k, 5.0, .4)
cap("말 한마디로 AI 영상?!", t, now(), WHT); T1 = now()
t = now(); clip("home", f"{V}/20261221_072303.mp4", 3.3, 1.5); cap("새벽 7시, 출발!", t, now())
t = now(); clip("car", f"{V}/B612_20261221_073026_520.mp4", 7.0, 4.3); speech(t, f"{V}/B612_20261221_073026_520.mp4", 7.0, 4.3, 1.4); cap("12월 마지막 강의 하러 갑니다!", t, now())
t = now(); clip("snow", f"{V}/20261221_073305.mp4", 0.0, 3.3); speech(t, f"{V}/20261221_073305.mp4", 0.0, 3.3); cap("와 눈이 엄청나게!", t + .2, now())
t = now(); clip("road1", f"{V}/20261221_075452.mp4", 6.6, 3.9); speech(t, f"{V}/20261221_075452.mp4", 6.6, 3.9)
cap("경남에 눈이라니", t, now()); cap("설산!!", t + 2.9, now(), WHT, 170, y=380)
t = now(); clip("road2", f"{V}/20261221_075452.mp4", 18.1, 3.6); speech(t, f"{V}/20261221_075452.mp4", 18.1, 3.6); cap("오늘은 AI 강의하러 가는 날!", t, now())
t = now(); clip("enter", f"{V}/20261222_083643.mp4", 1.0, 4.4, speed=8); cap("강의실로 GO!", t, now()); tag("소방인재개발원", t, now())
t = now(); clip("hall", f"{V}/20261221_090324.mp4", 2.0, 2.8, speed=3); cap("도착!", t + .2, now())
t = now(); clip("dji1", DJI, 3600, 2.2); cap("AI 트렌드도 보고", t, now())
t = now(); still("pickle", Image.open(f"{PR}/사진2_피클소개.jpg"), 2.2, 1.05); cap("AI 비서 피클도 써 보고", t, now())
t = now(); still("call", blur_boxes(frame(REC, 2823), [(150, 300, 790, 440), (250, 570, 470, 612)]), 4.2, 1.06)
speech(t, REC, 2821.0, 4.2, 1.3); cap("AI가 전화도 걸어요?!", t, now())
DROP = now(); t = now()
for i, k in enumerate(KK): clip(f"kk{i}", k, 3.0, 1.2)
cap("실습까지!", t, t + 2.4); cap("직접 만든 AI 영상", t + 2.4, now(), WHT)
qa = frame(REC, 4100); d = ImageDraw.Draw(qa); px = qa.getpixel((1100, 800)); d.rectangle((1120, 815, 1160, 860), fill=px)
t = now(); clip("crowd", f"{V}/20261221_090324.mp4", 5.5, 2.6); cap("이틀간 약 200명과 함께!", t, now())
t = now(); clip("dji_end", DJI, 2580, 2.2); cap("오늘도 즐거운 강의 끝!", t, now())
END = now()
lst = f"{TMP}/list.txt"; open(lst, "w").write("".join(f"file '{p}'\n" for p, _ in segs))
raw = f"{TMP}/raw.mp4"; ff("-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", raw)
inputs = ["-i", raw]; fc = ""; last = "0:v"
for i, (p, s0, s1) in enumerate(caps):
    inputs += ["-i", p]; fc += f"[{last}][{i+1}:v]overlay=0:0:enable='between(t,{s0:.3f},{s1:.3f})'[v{i}];"; last = f"v{i}"
vid = f"{TMP}/vid.mp4"; ff(*inputs, "-filter_complex", fc + f"[{last}]format=yuv420p,{SETP}[vo]", "-map", "[vo]", "-c:v", "libx264", "-crf", "19", "-preset", "medium", *TAGS709, vid)
bgmw = f"{TMP}/bgm.wav"; subprocess.run(["python3", BGMPY, PLAYLIST, bgmw, f"{END:.2f}", f"{T1:.2f}", f"{DROP:.2f}"], check=True)
mix = np.zeros((int(END * SR) + SR, 2))
def add(at, y): i = int(at * SR); n = min(len(y), len(mix) - i); mix[i:i + n] += y[:n]
b, _ = sf.read(bgmw); b = b[: len(mix)]; tt = np.arange(len(b)) / SR
g = np.interp(tt, [0, .5, T1, DROP - .3, DROP, END - 1.2, END], [0, .55, .55, .55, .72, .72, 0])
for a0, z in duck: g = np.where((tt > a0 - .2) & (tt < z + .2), np.minimum(g, .12), g)
add(0, b * g[:, None])
for at, y in events: add(at, y)
mix = mix[: int(END * SR)]; mix /= max(1.0, np.max(np.abs(mix)) / .95); aw = f"{TMP}/mix.wav"; sf.write(aw, mix, SR)
m = subprocess.run(["ffmpeg", "-i", aw, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
j = json.loads(re.search(r"\{[^{}]*\}", m[m.rfind("Parsed_loudnorm"):], re.S).group())
ln = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
body = f"{TMP}/body.mp4"; ff("-i", vid, "-i", aw, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-af", ln + ",aresample=48000", "-shortest", body)
subprocess.run(["bash", OUTRO, body, OUTMP4], check=True); print("본편", f"{END:.1f}s", "T1", f"{T1:.1f}", "DROP", f"{DROP:.1f}")
