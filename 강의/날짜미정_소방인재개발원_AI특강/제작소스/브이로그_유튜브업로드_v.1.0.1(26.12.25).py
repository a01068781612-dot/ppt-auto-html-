#!/usr/bin/env python3
"""소방인재개발원 AI 특강 VLOG 롱폼 예약 업로드 + 썸네일 (표본: youtube_contents 08 upload_08.py) — v.1.0.1: 소속(경남소방본부·상황실) 비공개
사용: YT_* 환경 변수 / python3 이스크립트.py <영상.mp4> <썸네일.jpg> <공개시각 RFC3339>"""
import os, sys, json, urllib.request, urllib.parse
VIDEO, THUMB, AT = sys.argv[1:4]
TITLE = "생성형 AI 특강 VLOG | 소방관이 AI 비서 '피클' 실습 강의한 날 (26.12.21 소방인재개발원) | Inside AX"
DESC = """현직 소방관이 경남소방인재개발원에서 이틀간 약 200명을 대상으로 생성형 AI 특강을 진행한 브이로그입니다. AI 트렌드, AI 비서 '피클' 활용법, 실습까지 담았습니다.
협업·문의: ssca1612.pages.dev

0:00 시작
0:08 새벽 출발
0:19 눈 내린 설산 길
0:31 소방인재개발원 도착
0:43 AI 트렌드 · AI 비서 피클
1:00 실습 · 마무리

피클 AI 강의 시리즈: 1편 식당 예약 전화 / 2편 통신비 줄이기 / 3편 (채널에서 확인)

🎵 BGM: Miley Cyrus - Party in the U.S.A.
🎵 BGM: Jessie J - Price Tag
🎵 BGM: AKMU (악뮤) - I Love You

유튜브에서 Inside AX 검색
#AI챔피언블랙 #생성형AI #AI특강 #피클 #AI비서 #소방관브이로그 #공무원브이로그 #VLOG #공무원AI #소방인재개발원 #AI교육 #InsideAX"""
TAGS = ["AI 챔피언 블랙", "AI챔피언 블랙", "생성형 AI 특강", "생성형 AI 교육", "AI 특강", "AI 비서", "피클", "피클 AI", "AI 비서 피클",
        "소방관 브이로그", "공무원 브이로그", "소방인재개발원", "공무원 AI", "AI 강의", "Inside AX", "김경훈"]
def req(url, data=None, headers=None, method=None):
    r = urllib.request.Request(url, data=data, headers=headers or {}, method=method)
    try:
        with urllib.request.urlopen(r, timeout=900) as resp: return dict(resp.headers), resp.read()
    except urllib.error.HTTPError as e: raise SystemExit(f"HTTP {e.code} {url}\n{e.read()[:800].decode('utf-8','replace')}")
_, b = req("https://oauth2.googleapis.com/token", urllib.parse.urlencode(dict(client_id=os.environ["YT_CLIENT_ID"], client_secret=os.environ["YT_CLIENT_SECRET"],
           refresh_token=os.environ["YT_REFRESH_TOKEN"], grant_type="refresh_token")).encode())
tok = json.loads(b)["access_token"]; A = {"Authorization": "Bearer " + tok}
meta = {"snippet": {"title": TITLE, "description": DESC, "tags": TAGS, "categoryId": "22", "defaultLanguage": "ko", "defaultAudioLanguage": "ko"},
        "status": {"privacyStatus": "private", "publishAt": AT, "selfDeclaredMadeForKids": False}}
h, _ = req("https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status", json.dumps(meta).encode(),
           {**A, "Content-Type": "application/json; charset=UTF-8", "X-Upload-Content-Type": "video/mp4", "X-Upload-Content-Length": str(os.path.getsize(VIDEO))}, "POST")
_, b = req(h.get("Location") or h.get("location"), open(VIDEO, "rb").read(), {**A, "Content-Type": "video/mp4"}, "PUT")
vid = json.loads(b)["id"]; print("영상:", f"https://youtube.com/watch?v={vid}", "공개 예약", AT)
req(f"https://www.googleapis.com/upload/youtube/v3/thumbnails/set?videoId={vid}", open(THUMB, "rb").read(), {**A, "Content-Type": "image/jpeg"}, "POST"); print("썸네일 OK")
