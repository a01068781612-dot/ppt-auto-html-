#!/usr/bin/env python3
"""피클 시연 영상 2편 + PPT용 캡처 생성. 실행: python3 -I make.py <data폴더>"""
import os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

D = os.path.abspath(sys.argv[1])
OUT = os.path.join(D, "out"); TMP = os.path.join(D, "build", "tmp")
os.makedirs(OUT, exist_ok=True); os.makedirs(TMP, exist_ok=True)
FD = os.path.expanduser("~/.fonts/")
def font(w, s): return ImageFont.truetype(FD + f"Pretendard-{w}.otf", s)

BG, TXT, SUB, CAP, ORG, CARD, LINE = "#0C0B0B", "#F4F4F2", "#D6D2C9", "#A59F98", "#FF5A1F", "#1D1A19", "#3A3533"
W, H = 1920, 1080
PX, PY, PW, PH = 200, 40, 462, 1000          # 폰 화면 자리
TX = 780                                      # 오른쪽 글자 시작

REST = os.path.join(D, "pickle/Screen_Recording_20261125_110909_Pickle.mp4")
TEL = os.path.join(D, "pickle/Screen_Recording_20261124_192936_Pickle.mp4")
BRW = os.path.join(D, "edu/Screen_Recording_20261124_192000_Samsung Browser.mp4")

def base():
    im = Image.new("RGB", (W, H), BG)
    g = Image.new("L", (W, H), 0); ImageDraw.Draw(g).ellipse((-300, -500, W + 300, H + 500), fill=60)
    im.paste(Image.new("RGB", (W, H), "#252220"), (0, 0), g.filter(ImageFilter.GaussianBlur(250)))
    return im

def wrap(dr, text, f, maxw):
    lines = []
    for para in text.split("\n"):
        cur = ""
        for ch in para:
            if dr.textlength(cur + ch, font=f) > maxw and cur:
                cut = cur.rfind(" ")
                if cut > 0: lines.append(cur[:cut]); cur = cur[cut + 1:] + ch
                else: lines.append(cur); cur = ch
            else: cur += ch
        lines.append(cur)
    return lines

def panel(name, tag, head, sub="", note="", chat=None):
    im = base(); dr = ImageDraw.Draw(im)
    dr.rounded_rectangle((PX - 6, PY - 6, PX + PW + 6, PY + PH + 6), 26, outline=LINE, width=3)
    y = 150
    if tag:
        f = font("Bold", 30); tw = dr.textlength(tag, font=f)
        dr.rounded_rectangle((TX, y, TX + tw + 44, y + 54), 27, fill=ORG); dr.text((TX + 22, y + 9), tag, font=f, fill="#FFFFFF")
        y += 95
    f = font("Black", 66)
    for ln in wrap(dr, head, f, 1060): dr.text((TX, y), ln, font=f, fill=TXT); y += 88
    if sub:
        y += 20; dr.line((TX, y, TX + 1040, y), fill="#55504C", width=2); y += 34
        f = font("SemiBold", 40)
        for ln in wrap(dr, sub, f, 1040): dr.text((TX, y), ln, font=f, fill=SUB); y += 60
    if chat:
        y += 10
        for who, t in chat:
            me = who == "피클"; f = font("Bold", 38); lines = wrap(dr, t, f, 720)
            bh = 30 + 54 * len(lines); x0 = TX + (0 if not me else 170); x1 = x0 + 880
            dr.rounded_rectangle((x0, y, x1, y + bh), 24, fill="#2A2523" if me else CARD, outline=ORG if me else LINE, width=3 if me else 2)
            dr.text((x0 + 26, y + 14), who, font=font("Bold", 26), fill=ORG if me else CAP)
            for i, ln in enumerate(lines): dr.text((x0 + 120, y + 12 + 54 * i), ln, font=f, fill=TXT)
            y += bh + 22
    if note:
        f = font("SemiBold", 28); dr.text((W - 60 - dr.textlength(note, font=f), H - 64), note, font=f, fill=CAP)
    p = os.path.join(TMP, name + ".png"); im.save(p); return p

def card(name, small, big, sub=""):
    im = base(); dr = ImageDraw.Draw(im)
    f1, f2, f3 = font("Bold", 40), font("Black", 92), font("SemiBold", 44)
    ys = 380 if sub else 410
    dr.text(((W - dr.textlength(small, font=f1)) / 2, ys), small, font=f1, fill=ORG)
    dr.text(((W - dr.textlength(big, font=f2)) / 2, ys + 70), big, font=f2, fill=TXT)
    if sub: dr.text(((W - dr.textlength(sub, font=f3)) / 2, ys + 210), sub, font=f3, fill=SUB)
    p = os.path.join(TMP, name + ".png"); im.save(p); return p

def blur_chain(boxes, inp="[0:v]"):
    """boxes: (x0,y0,x1,y1[,enable]) 원본 1080x2340 좌표"""
    if not boxes: return inp.strip("[]") and f"{inp}null[b]"
    parts = [f"{inp}split={len(boxes)+1}[m0]" + "".join(f"[s{i}]" for i in range(len(boxes)))]
    for i, b in enumerate(boxes):
        x0, y0, x1, y1 = b[:4]; en = f":enable='{b[4]}'" if len(b) > 4 else ""
        parts.append(f"[s{i}]crop={x1-x0}:{y1-y0}:{x0}:{y0},boxblur={min(28,(y1-y0)//4, (x1-x0)//4)}:3[c{i}]")
        parts.append(f"[m{i}][c{i}]overlay={x0}:{y0}{en}[m{i+1}]")
    parts.append(f"[m{len(boxes)}]null[b]")
    return ";".join(parts)

SEG = []
def clip(name, src, ss, dur, speed, pnl, boxes=()):
    out = os.path.join(TMP, name + ".mp4")
    fc = blur_chain(list(boxes)) + f";[b]setpts=(PTS-STARTPTS)/{speed},fps=30,scale={PW}:{PH}[v];[1:v][v]overlay={PX}:{PY},format=yuv420p[o]"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(ss), "-t", str(dur), "-i", src, "-loop", "1", "-i", pnl,
                    "-filter_complex", fc, "-map", "[o]", "-t", f"{dur/speed:.3f}", "-r", "30", "-c:v", "libx264", "-crf", "20", "-an", out], check=True)
    SEG.append(out)

def still(name, src, t, sec, pnl, boxes=(), cap=None):
    raw = os.path.join(TMP, name + "_raw.png")
    fc = blur_chain(list(boxes)) + ";[b]null[o]"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", src, "-frames:v", "1", "-filter_complex", fc, "-map", "[o]", raw], check=True)
    if cap: Image.open(raw).save(cap)
    out = os.path.join(TMP, name + ".mp4")
    fc2 = f"[0:v]scale={PW}:{PH}[v];[1:v][v]overlay={PX}:{PY},format=yuv420p[o]"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", raw, "-loop", "1", "-i", pnl, "-filter_complex", fc2, "-map", "[o]",
                    "-t", str(sec), "-r", "30", "-c:v", "libx264", "-crf", "20", out], check=True)
    SEG.append(out)

def cardclip(name, png, sec):
    out = os.path.join(TMP, name + ".mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", png, "-vf", "format=yuv420p", "-t", str(sec), "-r", "30", "-c:v", "libx264", "-crf", "20", out], check=True)
    SEG.append(out)

def capture(name, src, t, boxes=()):
    p = os.path.join(OUT, "캡처", name + ".png"); os.makedirs(os.path.dirname(p), exist_ok=True)
    fc = blur_chain(list(boxes)) + ";[b]null[o]"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", src, "-frames:v", "1", "-filter_complex", fc, "-map", "[o]", p], check=True)

def render(fname):
    lst = os.path.join(TMP, "list.txt")
    open(lst, "w").write("".join(f"file '{s}'\n" for s in SEG))
    vids = os.path.join(OUT, fname)
    # 무음 트랙 포함(PPT·플레이어 호환)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
                    "-shortest", "-c:v", "libx264", "-crf", "20", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-movflags", "+faststart", vids], check=True)
    SEG.clear(); print("완료:", vids)

# ---------- 가릴 곳(원본 1080x2340 좌표) ----------
R_STAGE = (600, 190, 1070, 400)          # "식당 몇시전화해? 화면녹화하려구해" 말풍선
R_CALL = (20, 1290, 1060, 1830)          # 통화 중 대화창(연락처 포함)
R_TOP = (0, 0, 1080, 210)                # 상단 알림 배너
R_NAME = (60, 1050, 620, 1150)           # 예약 카드 예약자·연락처
R_HEAD = (130, 135, 520, 240)            # 상단 머리글 (010-…)
T_MAIL = (150, 1870, 820, 1990, "gte(t,3.3)")  # 캘린더 상세 메일주소

V = sys.argv[2] if len(sys.argv) > 2 else "v.1.0.0(26.12.08)"

# ================= 영상 1: 식당 예약 =================
cardclip("r0", card("r0", "피클 시연 01", "식당 예약, AI가 대신 전화합니다", "요청 → 전화 → 예약 확정까지 실제 화면"), 3.5)
clip("r1", REST, 0, 6, 1, panel("r1p", "STEP 1 · 요청", "“11시 5분에 식당에 전화해서 예약해 줘”", "시간만 정해 주면, 그 시간에 알아서 전화를 겁니다", "실제 사용 화면"), [R_STAGE])
clip("r2", REST, 50, 8, 1, panel("r2p", "STEP 2 · 전화 걸기", "약속한 시간, 피클이 직접 전화를 겁니다", "‘본집 아구이야기 본점’으로 발신", "실제 사용 화면"), [R_STAGE])
clip("r3", REST, 86, 10, 1, panel("r3p", "STEP 3 · 스스로 판단", "번호가 끊기자, 다른 번호로 다시 겁니다", "일반 번호가 7초 만에 끊김 → 매장 안심번호를 찾아 바로 재발신", "실제 사용 화면"))
talk = [
    [("피클", "이번 주 토요일 저녁 5시, 성인 5명 룸 예약 가능할까요?"), ("식당", "잠시만요. 네, 가능합니다.")],
    [("피클", "그럼 토요일 오후 5시, 성인 5명 룸으로 예약 부탁드립니다."), ("식당", "본점으로 오시는 거 맞으실까요?")],
    [("피클", "네, 본점 맞습니다. 연락처는 010-****-0037입니다."), ("식당", "네, 알겠습니다.")],
    [("피클", "단품 주문 예정인데, 룸 이용 조건이 있을까요?"), ("식당", "아니요."), ("피클", "네, 토요일 오후 5시에 뵙겠습니다.")],
]
for i, c in enumerate(talk):
    clip(f"r4{i}", REST, 96 + 29 * i, 29, 4, panel(f"r4p{i}", "STEP 4 · 통화", "식당 직원과 실제 통화", "", "4배속 · 통화 내용 요약", c), [R_CALL, R_TOP])
still("r5", REST, 219, 5.5, panel("r5p", "STEP 5 · 예약 확정", "통화 결과를 한 장으로 정리", "날짜 · 인원 · 룸 · 위치 · 지도까지", "실제 사용 화면"), [R_NAME])
still("r6", REST, 230, 5.5, panel("r6p", "STEP 6 · 다음 일까지", "“구글 캘린더에도 넣어 둘까요?”", "시키지 않은 다음 단계까지 먼저 제안", "실제 사용 화면"), [R_HEAD])
cardclip("r7", card("r7", "정리", "전화 한 통, 이제 AI가 대신 겁니다", "판단(재발신) · 대화 · 결과 정리까지 스스로"), 3.5)
render(f"피클시연①_식당예약_{V}.mp4")

# ================= 영상 2: 통신비 =================
cardclip("t0", card("t0", "피클 시연 02", "통신비, AI와 함께 줄이기", "요금제 추천 → 통신사 확인 → 약정 알림 등록"), 3.5)
still("t1", BRW, 1, 5, panel("t1p", "STEP 1 · 추천", "조건을 비교해 알뜰폰 요금제 추천", "“월 3,000원 · 이심비 무료” 같은 조건까지 따져 줍니다", "실제 사용 화면"))
clip("t2", BRW, 34, 12, 1, panel("t2p", "STEP 2 · 확인", "“지금 쓰는 통신사가 어디야?”", "문자를 읽고, 번호이동 때 고를 항목까지 알려 줌", "실제 사용 화면"))
cardclip("t3", card("t3", "중간 과정", "가입 · 개통은 직접 진행", "(개인정보 입력 단계라 생략)"), 2.5)
clip("t4", TEL, 150, 75, 8, panel("t4p", "STEP 3 · 요청", "“할인 기간 끝나기 전에 바꾸게 캘린더에 기록하고 알림도 설정해 줘”", "", "8배속 · 실제 사용 화면"))
clip("t5", TEL, 258, 20, 1.5, panel("t5p", "STEP 4 · 자동 등록", "개통 문자 확인 → 일정 4개 자동 등록", "할인 종료 20일 전 · 해제 가능일 다음 날 알림", "실제 사용 화면"))
clip("t6", TEL, 291.5, 9, 1, panel("t6p", "STEP 5 · 결과", "구글 캘린더에 등록 완료", "통신사 · 개통일 · 할인 조건까지 메모로 남김", "실제 사용 화면"), [T_MAIL])
cardclip("t7", card("t7", "정리", "말로 맡기면, 기억은 AI가 합니다", "추천 · 확인 · 일정 관리까지 한 번에"), 3.5)
render(f"피클시연②_통신비_{V}.mp4")

# ================= PPT용 캡처 =================
capture("①-1_요청", REST, 2, [R_STAGE]); capture("①-2_재발신", REST, 93); capture("①-3_통화", REST, 176, [R_CALL])
capture("①-4_예약확정", REST, 219, [R_NAME]); capture("①-5_캘린더제안", REST, 230, [R_HEAD])
capture("②-1_요금제추천", BRW, 1); capture("②-2_통신사확인", BRW, 44); capture("②-3_요청", TEL, 222)
capture("②-4_자동등록", TEL, 275); capture("②-5_캘린더일정", TEL, 293); capture("②-6_일정상세", TEL, 298, [T_MAIL[:4]])
print("캡처:", os.path.join(OUT, "캡처"))
