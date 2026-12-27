#!/usr/bin/env python3
"""피클 시연 영상 2편 v.1.2 — 폰 화면 확대(잘라서 크게), 통화 실제 속도, 개인정보 자동 가림.
실행: python3 -I make2.py <data폴더> <버전문자열>"""
import os, subprocess, sys
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

D = os.path.abspath(sys.argv[1]); V = sys.argv[2]
OUT = os.path.join(D, "out"); TMP = os.path.join(D, "build", "tmp2")
os.makedirs(OUT, exist_ok=True); os.makedirs(TMP, exist_ok=True)
FD = os.path.expanduser("~/.fonts/")
def font(w, s): return ImageFont.truetype(FD + f"Pretendard-{w}.otf", s)

BG, TXT, SUB, CAP, ORG, CARD, LINE = "#0C0B0B", "#F4F4F2", "#D6D2C9", "#A59F98", "#FF5A1F", "#1D1A19", "#3A3533"
W, H, FPS = 1920, 1080, 30
CH = 1400                      # 폰 화면에서 잘라 쓰는 높이(원본 1080 x 1400)
PW, PH = 771, 1000             # 화면에 놓는 크기 (원본 대비 0.714배 → 이전보다 글자 1.7배)
PX, PY = 110, 40
TX, TW = 960, 880              # 오른쪽 설명 영역

REST = os.path.join(D, "pickle/Screen_Recording_20261125_110909_Pickle.mp4")
TEL = os.path.join(D, "pickle/Screen_Recording_20261124_192936_Pickle.mp4")
BRW = os.path.join(D, "edu/Screen_Recording_20261124_192000_Samsung Browser.mp4")
NEW = os.path.join(D, "pickle/Screen_Recording_20261208_200345_Pickle.mp4")

# ---------- 개인정보 자동 가림(템플릿 매칭) ----------
def grab(src, t, x, y, w, h, name):
    p = os.path.join(TMP, name + ".png")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", src, "-frames:v", "1", "-vf", f"crop={w}:{h}:{x}:{y}", p], check=True)
    g = cv2.cvtColor(cv2.imread(p), cv2.COLOR_BGR2GRAY)
    return cv2.resize(g, (w // 2, h // 2), interpolation=cv2.INTER_AREA)
TPL = [
    (grab(REST, 257, 365, 1372, 307, 50, "t_trans"), 0.70),   # 통화기록 큰 글씨 전화번호
    (grab(REST, 219, 220, 1080, 305, 45, "t_card"), 0.70),    # 예약 카드 전화번호
    (grab(REST, 197, 320, 1340, 320, 36, "t_small"), 0.62),   # 통화 중 작은 글씨 전화번호
    (grab(NEW, 20, 125, 345, 485, 47, "t_mail"), 0.70),       # 메일주소
]
FIXED = {}   # 소스별 고정 가림 상자(원본 좌표, 시작초, 끝초)
FIXED[REST] = [(600, 190, 1070, 400, 0, 60)]          # "식당 몇시전화해? 화면녹화하려구해"
FIXED[TEL] = [(150, 1870, 820, 1990, 294.5, 999)]     # 캘린더 상세 메일주소

def protect(f, src, t):
    h, w = f.shape[:2]
    g = cv2.resize(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), (w // 2, h // 2), interpolation=cv2.INTER_AREA)
    for tp, thr in TPL:
        th, tw = tp.shape
        r = cv2.matchTemplate(g, tp, cv2.TM_CCOEFF_NORMED)
        for y, x in zip(*np.where(r >= thr)):
            y0, y1, x0, x1 = max(0, 2 * y - 14), min(h, 2 * (y + th) + 14), max(0, 2 * x - 14), min(w, 2 * (x + tw) + 14)
            f[y0:y1, x0:x1] = cv2.GaussianBlur(f[y0:y1, x0:x1], (0, 0), 16)
    for x0, y0, x1, y1, a, b in FIXED.get(src, []):
        if a <= t <= b: f[y0:y1, x0:x1] = cv2.GaussianBlur(f[y0:y1, x0:x1], (0, 0), 16)
    return f

# ---------- 화면 구성 ----------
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

def panel(tag, head, sub="", note="실제 사용 화면", bullets=None):
    im = base(); dr = ImageDraw.Draw(im)
    dr.rounded_rectangle((PX - 6, PY - 6, PX + PW + 6, PY + PH + 6), 26, outline=LINE, width=3)
    y = 120
    if tag:
        f = font("Bold", 30); tw = dr.textlength(tag, font=f)
        dr.rounded_rectangle((TX, y, TX + tw + 44, y + 54), 27, fill=ORG); dr.text((TX + 22, y + 9), tag, font=f, fill="#FFFFFF"); y += 92
    f = font("Black", 60)
    for ln in wrap(dr, head, f, TW): dr.text((TX, y), ln, font=f, fill=TXT); y += 80
    if sub or bullets:
        y += 18; dr.line((TX, y, TX + TW, y), fill="#55504C", width=2); y += 32
    if sub:
        f = font("SemiBold", 38)
        for ln in wrap(dr, sub, f, TW): dr.text((TX, y), ln, font=f, fill=SUB); y += 56
        y += 14
    if bullets:
        f = font("SemiBold", 36)
        for who, t in bullets:
            col = ORG if who == "피클" else CAP
            dr.text((TX, y), who, font=font("Bold", 30), fill=col)
            for i, ln in enumerate(wrap(dr, t, f, TW - 110)): dr.text((TX + 110, y - 3 + 50 * i), ln, font=f, fill=TXT)
            y += 50 * len(wrap(dr, t, f, TW - 110)) + 16
    if note:
        f = font("SemiBold", 28); dr.text((W - 60 - dr.textlength(note, font=f), H - 64), note, font=f, fill=CAP)
    return cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR)

def card(small, big, sub=""):
    im = base(); dr = ImageDraw.Draw(im)
    f1, f2, f3 = font("Bold", 40), font("Black", 92), font("SemiBold", 44)
    ys = 380 if sub else 410
    dr.text(((W - dr.textlength(small, font=f1)) / 2, ys), small, font=f1, fill=ORG)
    dr.text(((W - dr.textlength(big, font=f2)) / 2, ys + 70), big, font=f2, fill=TXT)
    if sub: dr.text(((W - dr.textlength(sub, font=f3)) / 2, ys + 210), sub, font=f3, fill=SUB)
    return cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR)

MASK = np.zeros((PH, PW), np.uint8); cv2.rectangle(MASK, (0, 0), (PW, PH), 255, -1)
def compose(bg, f, y0):
    win = f[y0:y0 + CH]
    out = bg.copy(); out[PY:PY + PH, PX:PX + PW] = cv2.resize(win, (PW, PH), interpolation=cv2.INTER_AREA)
    return out

# ---------- 영상 쓰기 ----------
class Writer:
    def __init__(self, path):
        self.path = path; self.n = 0
        self.p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                                   "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-shortest", "-c:v", "libx264", "-crf", "20", "-preset", "medium",
                                   "-pix_fmt", "yuv420p", "-c:a", "aac", "-movflags", "+faststart", path], stdin=subprocess.PIPE)
    def put(self, img, sec=None):
        for _ in range(int(round((sec or 1 / FPS) * FPS))): self.p.stdin.write(img.tobytes()); self.n += 1
    def close(self):
        self.p.stdin.close(); self.p.wait(); print(f"완료: {self.path} ({self.n / FPS:.1f}초)")

def frames(src, ss, dur, speed=1.0):
    """원본에서 ss부터 dur초를 speed배로, 출력 30fps 기준 프레임을 꺼냄"""
    cap = cv2.VideoCapture(src); cap.set(cv2.CAP_PROP_POS_MSEC, ss * 1000)
    n = int(round(dur / speed * FPS)); last = None; ok, f = cap.read(); ft = cap.get(cv2.CAP_PROP_POS_MSEC) / 1000
    for i in range(n):
        want = ss + i * speed / FPS
        while ok and ft < want:
            last = f; ok, f = cap.read(); ft = cap.get(cv2.CAP_PROP_POS_MSEC) / 1000 if ok else 1e9
        yield want, (f if ok and (last is None or ft - want < 1 / FPS) else last)

def seg(w, src, ss, dur, y0, pnl, speed=1.0):
    for t, f in frames(src, ss, dur, speed):
        w.put(compose(pnl, protect(f.copy(), src, t), y0))

def still(w, src, t, sec, y0, pnl, capname=None):
    for back in (0, 0.3, 0.6, 1.0):
        cap = cv2.VideoCapture(src); cap.set(cv2.CAP_PROP_POS_MSEC, (t - back) * 1000); ok, f = cap.read()
        if ok: break
    f = protect(f, src, t)
    if capname:
        os.makedirs(os.path.join(OUT, "캡처"), exist_ok=True)
        cv2.imwrite(os.path.join(OUT, "캡처", capname + ".png"), f)
    w.put(compose(pnl, f, y0), sec)

ONLY = sys.argv[3] if len(sys.argv) > 3 else "12"
# ================= 영상 1: 식당 예약 =================
if "1" in ONLY:
  w = Writer(os.path.join(OUT, f"피클시연①_식당예약_{V}.mp4"))
  w.put(card("피클 시연 01", "식당 예약, AI가 대신 전화합니다", "요청 → 전화 → 예약 확정까지 실제 화면"), 4)
  p = panel("STEP 1 · 요청", "“11시 5분에 식당에 전화해서 예약해 줘”", "시간만 정해 주면, 그 시간에 알아서 전화를 겁니다")
  still(w, REST, 2, 9, 130, p, "①-1_요청")
  seg(w, REST, 48, 12, 130, panel("STEP 2 · 전화 걸기", "약속한 시간, 피클이 직접 전화를 겁니다", "‘본집 아구이야기 본점’으로 발신"))
  p = panel("STEP 3 · 스스로 판단", "번호가 끊기자, 다른 번호로 다시 겁니다", "일반 번호가 7초 만에 끊김 → 매장 안심번호를 찾아 바로 재발신")
  seg(w, REST, 84, 9, 300, p); still(w, REST, 93, 5, 300, p, "①-2_재발신")
  talk = [("피클", "이번 주 토요일 저녁 5시~5시 반, 성인 5명 룸 예약 가능할까요?"), ("식당", "잠시만요. 네, 가능합니다."),
          ("피클", "그럼 토요일 오후 5시, 성인 5명 룸으로 예약 부탁드립니다."), ("식당", "본점으로 오시는 거 맞으실까요?"),
          ("피클", "네, 본점 맞습니다."), ("피클", "단품 주문 예정인데 룸 이용 조건이 있을까요?"), ("식당", "아니요.")]
  seg(w, REST, 96, 120, 500, panel("STEP 4 · 통화 (실제 속도)", "식당 직원과 실제 통화", "", "실제 속도 · 연락처만 가림", talk))
  seg(w, REST, 239, 24.5, 400, panel("STEP 4 · 통화 기록", "통화 내용 다시 보기", "통화가 끝나면 대화 전체가 글로 남습니다", "통화 기록 화면 · 연락처만 가림"))
  seg(w, REST, 216, 3, 500, panel("STEP 5 · 예약 확정", "통화 결과를 한 장으로 정리", "날짜 · 인원 · 룸 · 위치 · 지도까지"))
  still(w, REST, 219, 7, 500, panel("STEP 5 · 예약 확정", "통화 결과를 한 장으로 정리", "날짜 · 인원 · 룸 · 위치 · 지도까지"), "①-3_예약확정")
  still(w, REST, 230, 7, 500, panel("STEP 6 · 다음 일까지", "“구글 캘린더에도 넣어 둘까요?”", "시키지 않은 다음 단계까지 먼저 제안"), "①-4_캘린더제안")
  w.put(card("정리", "전화 한 통, 이제 AI가 대신 겁니다", "판단(재발신) · 대화 · 결과 정리까지 스스로"), 4)
  w.close()

# ================= 영상 2: 통신비 =================
if "2" in ONLY:
  w = Writer(os.path.join(OUT, f"피클시연②_통신비_{V}.mp4"))
  w.put(card("피클 시연 02", "통신비, AI와 함께 줄이기", "요금제 검색 → 선택 → 통신사 확인 → 약정 알림 등록"), 4)
  p = panel("STEP 1 · 명령", "조건을 말로 정해서 요금제 검색 요청",
            "통화·데이터 무제한 · 소진 후 3Mbps 이상 · 모요·알닷에서 검색 · 가장 싼 순서로 정렬")
  seg(w, NEW, 98, 18, 100, p); still(w, NEW, 116.5, 7, 100, p, "②-1_명령")
  seg(w, NEW, 117, 175, 100, panel("STEP 2 · 검색", "피클이 직접 검색 중 (약 3분)", "모요 · 알닷 사이트를 돌며 조건에 맞는 요금제 수집", "20배속 · 실제 사용 화면"), 20)
  seg(w, NEW, 292, 6, 100, panel("STEP 3 · 결과", "조건에 맞는 요금제를 다 모았어요", "비교 사이트 링크까지 함께 정리"))
  p = panel("STEP 3 · 결과", "가장 싼 순서로 정렬한 순위표", "1위 비즈인모바일 0원(4개월) · 2위 LG헬로 · 3위 알닷 … 할인 끝난 뒤 요금까지 비교")
  seg(w, NEW, 413, 6, 100, p); still(w, NEW, 420, 9, 100, p, "②-2_순위표")
  p = panel("STEP 3 · 결과", "요금제별 핵심 포인트와 바로가기", "주의할 점(90일 이내 재개통 제한 등)까지 짚어 줌")
  seg(w, NEW, 427, 9, 100, p); still(w, NEW, 436, 6, 100, p, "②-3_핵심포인트")
  still(w, BRW, 1, 6, 100, panel("STEP 4 · 선택", "1위 비즈인모바일 선택", "추천 링크로 가입 페이지 바로 이동"), "②-4_선택")
  p = panel("STEP 5 · 확인", "“지금 쓰는 통신사가 어디야?”", "문자를 읽고, 번호이동 때 고를 항목까지 알려 줌")
  seg(w, BRW, 34, 12, 100, p); still(w, BRW, 46, 5, 100, p, "②-5_통신사확인")
  w.put(card("중간 과정", "가입 · 개통은 직접 진행", "(개인정보 입력 단계라 생략)"), 3)
  p = panel("STEP 6 · 명령 1", "“종료 20일 전에 교체해야 하는 거 알 수 있게 캘린더에 기록해 줘”", "피클: “어떤 KT 알뜰폰인지 메일이랑 확인해서 정리해 둘게요”")
  seg(w, TEL, 134, 12, 100, p); still(w, TEL, 145, 6, 100, p, "②-6_명령1")
  p = panel("STEP 6 · 명령 2", "“방금 개통했어. 문자 확인하고, 캘린더 기록·알람 설정해 줘”", "할인 기간 끝나기 전에 다른 요금제로 바꾸려는 목적까지 전달")
  seg(w, TEL, 214, 14, 100, p); still(w, TEL, 228, 6, 100, p, "②-7_명령2")
  p = panel("STEP 7 · 자동 등록", "개통 문자 확인 → 일정 자동 등록", "할인 종료 20일 전 · 해제 가능일 다음 날 알림")
  seg(w, TEL, 256, 24.5, 100, p); still(w, TEL, 280, 6, 100, p, "②-8_자동등록")
  p = panel("STEP 8 · 결과", "구글 캘린더에 등록 완료", "통신사 · 개통일 · 할인 조건까지 메모로 남김")
  seg(w, TEL, 291.5, 9, 100, p); still(w, TEL, 298, 5, 100, p, "②-9_일정상세")
  w.put(card("정리", "말로 맡기면, 기억은 AI가 합니다", "검색 · 비교 · 확인 · 일정 관리까지 한 번에"), 4)
  w.close()
