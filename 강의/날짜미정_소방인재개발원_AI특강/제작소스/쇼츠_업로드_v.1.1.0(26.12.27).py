#!/usr/bin/env python3
"""소방인재개발원 AI 특강 쇼츠 — 유튜브 예약 업로드 + 인스타 릴스 게시 (v.1.1.0: 인스타는 Zernio 연결 계정으로 게시 — IG 토큰 만료 문제 없음)
사용:
  python3 이스크립트.py youtube <영상.mp4> <썸네일.jpg> <공개시각 RFC3339, 예 2026-12-27T09:00:00Z>
  python3 이스크립트.py url <영상.mp4>            → 인스타용 공개 주소(Zernio, 7일 유효) 출력
  python3 이스크립트.py zernio_ig <공개주소> [예약시각 ISO]   → Zernio에 연결된 inside_ax 인스타로 릴스 게시(권장, 예약 가능)
  python3 이스크립트.py instagram <공개주소>       → 그 주소로 릴스 바로 게시(인스타 API는 예약이 없어 게시 시각에 실행)
환경 변수: YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN / IG_ACCESS_TOKEN / ZERNIO_API_KEY
쇼츠·인스타 설명란 링크는 플랫폼이 클릭을 막음 → 형식만 'Inside AX 바로가기'로 통일, 인스타는 @inside_ax 태그로 연결. 소속은 쓰지 않음"""
import os, sys, json, time, urllib.request, urllib.parse, urllib.error
TITLE = "소방관이 AI를 가르치면? | 생성형 AI 특강 VLOG #shorts | Inside AX"
BGM = "🎵 BGM: Miley Cyrus - Party in the U.S.A. / Jessie J - Price Tag / AKMU - I Love You"
YT_DESC = f"""📌 Inside AX 바로가기
▶ 유튜브 채널: https://www.youtube.com/@inside_ax
▶ 홈페이지(협업·문의): https://ssca1612.pages.dev
▶ 풀영상(브이로그): https://youtu.be/kiKc3YDqmWU

소방관이 AI를 가르치면? 이틀간 약 200명과 함께한 생성형 AI 특강 🔥

{BGM}
#AI챔피언블랙 #생성형AI #AI특강 #피클 #AI비서 #소방관브이로그 #InsideAX #shorts"""
IG_CAPTION = f"""소방관이 AI를 가르치면? 🔥
이틀간 약 200명과 함께한 생성형 AI 특강 브이로그

📌 Inside AX 바로가기
▶ 유튜브·홈페이지: @inside_ax 프로필 링크 클릭!
▶ 유튜브에서 'Inside AX' 검색

{BGM}
#AI챔피언블랙 #생성형AI #AI특강 #피클 #AI비서 #소방관브이로그 #InsideAX"""
TAGS = ["AI 챔피언 블랙", "AI챔피언 블랙", "생성형 AI 특강", "생성형 AI 교육", "AI 특강", "AI 비서", "피클", "AI 비서 피클",
        "소방관 브이로그", "공무원 브이로그", "소방인재개발원", "공무원 AI", "AI 강의", "쇼츠", "Inside AX", "김경훈"]
def req(url, data=None, headers=None, method=None):
    if isinstance(data, dict): data = urllib.parse.urlencode(data).encode()
    r = urllib.request.Request(url, data=data, headers=headers or {}, method=method)
    try:
        with urllib.request.urlopen(r, timeout=900) as resp: return dict(resp.headers), resp.read()
    except urllib.error.HTTPError as e: raise SystemExit(f"HTTP {e.code} {url}\n{e.read()[:800].decode('utf-8', 'replace')}")
def youtube(video, thumb, publish_at):
    _, b = req("https://oauth2.googleapis.com/token", dict(client_id=os.environ["YT_CLIENT_ID"], client_secret=os.environ["YT_CLIENT_SECRET"],
               refresh_token=os.environ["YT_REFRESH_TOKEN"], grant_type="refresh_token")); tok = json.loads(b)["access_token"]
    meta = {"snippet": {"title": TITLE, "description": YT_DESC, "tags": TAGS, "categoryId": "22", "defaultLanguage": "ko", "defaultAudioLanguage": "ko"},
            "status": {"privacyStatus": "private", "publishAt": publish_at, "selfDeclaredMadeForKids": False, "embeddable": True, "publicStatsViewable": True}}
    h, _ = req("https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status", json.dumps(meta).encode(),
               {"Authorization": "Bearer " + tok, "Content-Type": "application/json; charset=UTF-8", "X-Upload-Content-Type": "video/mp4",
                "X-Upload-Content-Length": str(os.path.getsize(video))}, "POST")
    _, b = req(h.get("Location") or h.get("location"), open(video, "rb").read(), {"Authorization": "Bearer " + tok, "Content-Type": "video/mp4"}, "PUT")
    vid = json.loads(b)["id"]
    try: req(f"https://www.googleapis.com/upload/youtube/v3/thumbnails/set?videoId={vid}", open(thumb, "rb").read(), {"Authorization": "Bearer " + tok, "Content-Type": "image/jpeg"}, "POST"); t = "썸네일 OK"
    except SystemExit as e: t = f"썸네일 실패(쇼츠는 첫 화면이 썸네일): {str(e)[:120]}"
    print("YouTube:", f"https://youtube.com/shorts/{vid}", "예약", publish_at, t)
def public_url(video):
    k = os.environ["ZERNIO_API_KEY"]
    _, b = req("https://zernio.com/api/v1/media/presign", json.dumps({"filename": os.path.basename(video), "contentType": "video/mp4", "size": os.path.getsize(video)}).encode(),
               {"Authorization": "Bearer " + k, "Content-Type": "application/json"}, "POST")
    j = json.loads(b); req(j["uploadUrl"], open(video, "rb").read(), {"Content-Type": "video/mp4"}, "PUT"); print(j["publicUrl"])
def instagram(url):
    tok = os.environ["IG_ACCESS_TOKEN"]; G = "https://graph.instagram.com/v21.0"
    _, b = req(f"{G}/me?fields=user_id&access_token={tok}"); uid = json.loads(b)["user_id"]
    _, b = req(f"{G}/{uid}/media", dict(media_type="REELS", video_url=url, caption=IG_CAPTION, share_to_feed="true", thumb_offset="0", access_token=tok)); cid = json.loads(b)["id"]
    for _ in range(60):
        _, b = req(f"{G}/{cid}?fields=status_code,status&access_token={tok}"); st = json.loads(b)
        if st.get("status_code") == "FINISHED": break
        if st.get("status_code") == "ERROR": raise SystemExit(f"인스타 처리 오류: {st}")
        time.sleep(10)
    _, b = req(f"{G}/{uid}/media_publish", dict(creation_id=cid, access_token=tok)); mid = json.loads(b)["id"]
    _, b = req(f"{G}/{mid}?fields=permalink&access_token={tok}"); print("Instagram:", json.loads(b).get("permalink"))
def zernio_ig(url, at=None):
    import uuid; k = os.environ["ZERNIO_API_KEY"]; H = {"Authorization": "Bearer " + k, "Content-Type": "application/json", "Idempotency-Key": str(uuid.uuid4())}
    _, b = req("https://zernio.com/api/v1/accounts", headers={"Authorization": "Bearer " + k}); acc = [a["_id"] for a in json.loads(b)["accounts"] if a["platform"] == "instagram"][0]
    body = {"content": IG_CAPTION, "mediaItems": [{"type": "video", "url": url}], "platforms": [{"platform": "instagram", "accountId": acc, "platformOptions": {"shareToFeed": True}}]}
    body.update({"scheduledFor": at} if at else {"publishNow": True})
    _, b = req("https://api.zernio.com/v2/posts", json.dumps(body).encode(), H, "POST"); p = json.loads(b); p = p.get("post", p); print("Zernio 인스타:", p.get("_id") or p.get("id"), p.get("status"))
if __name__ == "__main__":
    m = sys.argv[1]
    if m == "youtube": youtube(*sys.argv[2:5])
    elif m == "url": public_url(sys.argv[2])
    elif m == "instagram": instagram(sys.argv[2])
    elif m == "zernio_ig": zernio_ig(*sys.argv[2:4])
