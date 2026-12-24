import os,sys,json,urllib.request,urllib.parse
TEXT="""👇 AI 활용 같이 나누는 톡방 (오픈채팅)
(클릭!) https://open.kakao.com/o/gKwfMOUi
💬 온라인·오프라인 모임도 하고 있어요!

📌 강의 자료·프로필: ssca1612.pages.dev
▲ 타임라인은 설명란에 있어요 ▲

이 영상에서 궁금한 점은 댓글로 남겨 주세요!"""
d=urllib.parse.urlencode(dict(client_id=os.environ["YT_CLIENT_ID"],client_secret=os.environ["YT_CLIENT_SECRET"],refresh_token=os.environ["YT_REFRESH_TOKEN"],grant_type="refresh_token")).encode()
tok=json.load(urllib.request.urlopen("https://oauth2.googleapis.com/token",d))["access_token"]
H={"Authorization":"Bearer "+tok,"Content-Type":"application/json"}
for vid in sys.argv[1:]:
    v=json.load(urllib.request.urlopen(urllib.request.Request(f"https://www.googleapis.com/youtube/v3/videos?part=status,snippet&id={vid}",headers=H)))["items"][0]
    print(vid, v["status"]["privacyStatus"], v["snippet"]["title"])
    if v["status"]["privacyStatus"]!="public": print("  공개 전이라 건너뜀"); continue
    body={"snippet":{"videoId":vid,"topLevelComment":{"snippet":{"textOriginal":TEXT}}}}
    try:
        r=json.load(urllib.request.urlopen(urllib.request.Request("https://www.googleapis.com/youtube/v3/commentThreads?part=snippet",data=json.dumps(body).encode(),headers=H,method="POST")))
        print("  댓글 OK", r["id"])
    except urllib.error.HTTPError as e: print("  오류", e.code, e.read()[:300])
