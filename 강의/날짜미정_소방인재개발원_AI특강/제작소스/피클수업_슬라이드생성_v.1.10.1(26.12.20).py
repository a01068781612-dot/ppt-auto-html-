# 피클 수업 HTML 슬라이드 생성기 (미리보기용 정적 버전)
# 사용: python3 -I deck.py <출력 index.html 경로>
import sys, html

OUT = sys.argv[1]
B = lambda s: s.replace('**', '\x00').split('\x00')


def rich(s):
    parts = s.split('**')
    return ''.join(f'<b>{html.escape(p)}</b>' if i % 2 else html.escape(p) for i, p in enumerate(parts)).replace('\n', '<br>')


slides = []


def tg(tag, suf=''):
    import re
    m = re.match(r'^(\d-\d) · (.*)$', tag)
    if m:
        return f'<div class="tag tgn"><span class="no">{m.group(1)}</span><b>{html.escape(m.group(2) + suf)}</b></div>'
    return f'<div class="tag"><b>{html.escape(tag + suf)}</b></div>'


def old(title, sub):
    slides.append(f'''<section class="s old"><div class="oldbox"><div class="oldtag">예전 PPT 그대로</div>
<div class="oldt">{html.escape(title)}</div><div class="olds">{html.escape(sub)}</div></div></section>''')


def news(lbl, ttl, src, lines, nxt, nsub, img, url, badge='실제 기사'):
    ln = ''.join(f'<div class="ln"><i></i><span>{rich(l)}</span></div>' for l in lines)
    import re
    m = re.match(r'^(\d-\d) · (.*)$', lbl)
    lb = f'<div class="lbl lbn"><span class="no">{m.group(1)}</span>{html.escape(m.group(2))}</div>' if m else f'<div class="lbl">{html.escape(lbl)}</div>'
    slides.append(f'''<section class="s news"><div class="ghost gh">News.</div>{lb}
<div class="ttl">{rich(ttl)}</div><div class="src"><b>출처</b>{html.escape(src)}</div><div class="lines">{ln}</div>
<div class="next"><span class="pl"></span><div><b>{html.escape(nxt)}</b><em>{html.escape(nsub)}</em></div></div>
<div class="win"><div class="bar"><i></i><i></i><i></i><div class="url">🔒 {html.escape(url)}</div></div>
<div class="view"><img class="shot" src="{img}"></div><div class="badge">{badge}</div></div></section>''')


def yt(vid, title, ch, length):
    slides.append(f'''<section class="s yt" data-yt="{vid}"><div class="poster">
<div class="ytbig"></div><div class="ytt">{html.escape(title)}</div><div class="yts">{html.escape(ch)}</div>
<div class="ytguide">▶ 이 화면에서 바로 재생됩니다</div></div></section>''')


def video(src, poster, title, length):
    slides.append(f'''<section class="s vid" data-video="{src}"><img class="vposter" src="{poster}">
<div class="vlabel">🎬 {html.escape(title)} · {length} · 전체화면 재생</div></section>''')


def oldv(n, label=''):
    lb = f'<div class="vlabel">🎬 {html.escape(label)}</div>' if label else '<div class="vlabel old">예전 PPT {n}장</div>'
    slides.append(f'''<section class="s vid" data-video="a/old/s{n}.mp4"><img class="vposter" src="a/old/s{n}.jpg">{lb}</section>''')


def summ(tag, ttl, cards, key, hi=1, v=''):
    cs = ''.join(f'''<div class="card{' hi' if i == hi else ''}"><div class="num">{i+1:02d}</div><div class="cl"></div>
<div class="pt">{rich(c)}</div></div>''' for i, c in enumerate(cards))
    slides.append(f'''<section class="s sum{' v-' + v if v else ''}"><div class="tag"><b>{html.escape(tag)} · 정리</b></div><div class="ghost gs">Summary.</div>
<div class="sttl">{rich(ttl)}</div><div class="hl"></div><div class="cards">{cs}</div>
<div class="key"><span class="kl">KEY</span><div class="kt">{rich(key)}</div></div></section>''')


def sumx(tag, ttl, v, body):
    slides.append(f'''<section class="s sum sx sx-{v}">{tg(tag, ' · 정리')}
<div class="sttl">{rich(ttl)}</div><div class="body">{body}</div></section>''')


def sx_figs(tag, ttl, figs, lines):
    f = ''.join(f'<div class="fig"><div class="n">{rich(n)}</div><div class="c">{rich(c)}</div></div>' for n, c in figs)
    l = ''.join(f'<div class="it">{rich(t)}</div>' for t in lines)
    sumx(tag, ttl, 'figs', f'<div class="figs">{f}</div><div class="xls">{l}</div>')


def sx_flow(tag, ttl, steps, note):
    st = ''.join(f'<div class="it"><i></i><div class="w1">{rich(a)}</div><div class="w2">{rich(b)}</div></div>' for a, b in steps)
    sumx(tag, ttl, 'flow', f'<div class="line"></div><div class="flw">{st}</div><div class="strip">{rich(note)}</div>')


def sx_chat(tag, ttl, msgs, phone):
    m = ''.join(f'<div class="it bub {w}">{"<em>피클</em>" if w == "ai" else ""}{rich(t)}</div>' for w, t in msgs)
    sumx(tag, ttl, 'chat', f'<div class="chat">{m}</div><img class="fig ph" src="a/{phone}">')


def sx_split(tag, ttl, mine, theirs, big, sub):
    l = ''.join(f'<div class="it"><b class="ck">✓</b><span>{rich(t)}</span></div>' for t in mine)
    sumx(tag, ttl, 'split', f'<div class="half"></div><div class="lft"><div class="lb">{theirs}</div>{l}</div>'
         f'<div class="rgt"><div class="lb">내가 합니다</div><div class="fig big">{rich(big)}</div><div class="sb">{rich(sub)}</div></div>')


def sx_type(tag, ttl, lines):
    sumx(tag, ttl, 'type', ''.join(f'<div class="it">{rich(t)}</div>' for t in lines))


def sx_pics(tag, ttl, pics):
    sumx(tag, ttl, 'pics', '<div class="ar">→</div>'.join(f'<figure class="it"><img src="a/{f}"><figcaption>{rich(c)}</figcaption></figure>' for f, c in pics))


def sx_poster(tag, ttl, big, cols):
    c = ''.join(f'<div class="it"><div class="w2">{rich(a)}</div><div class="w1">{rich(b)}</div></div>' for a, b in cols)
    sumx(tag, ttl, 'poster', f'<div class="fig stm">{rich(big)}</div><div class="cols">{c}</div>')


def sx_night(tag, ttl, pts, big):
    c = ''.join(f'<div class="it p{x}" style="left:{x}%"><i></i><div class="tm">{t}</div><div class="w1">{rich(a)}</div></div>' for x, t, a in pts)
    sumx(tag, ttl, 'night', f'<div class="bar"></div>{c}<div class="fig stm">{rich(big)}</div>')


def sx_browser(tag, ttl, url, rows, big):
    r = ''.join(f'<div class="it"><b class="ck">▸</b><span>{rich(t)}</span></div>' for t in rows)
    sumx(tag, ttl, 'browser', f'<div class="win2 fig"><div class="tb"><i></i><i></i><i></i><span>{url}</span></div><div class="rows">{r}</div></div><div class="stm"><span>{rich(big)}</span></div>')


def sx_bands(tag, ttl, bands):
    sumx(tag, ttl, 'bands', ''.join(f'<div class="it bd{i}"><span>{rich(t)}</span></div>' for i, t in enumerate(bands)))


def sx_film(tag, ttl, frames, note):
    f = ''.join(f'<figure class="it"><img src="a/{im}"><div class="tm">{t}</div><div class="w1">{rich(c)}</div></figure>' for im, t, c in frames)
    sumx(tag, ttl, 'film', f'<div class="frames">{f}</div><div class="strip">{rich(note)}</div>')


def shots(tag, ttl, imgs):
    ph = ''.join(f'<figure><img src="a/{f}"><figcaption>{html.escape(c)}</figcaption></figure>' for f, c in imgs)
    slides.append(f'''<section class="s shots">{tg(tag)}
<div class="sttl">{rich(ttl)}</div><div class="phones n{len(imgs)}">{ph}</div></section>''')


def img(src):
    slides.append(f'<section class="s full"><img src="{src}"></section>')



def prof1():
    stats = [("BLACK", "", "AI 챔피언 최고등급", "행정안전부 인증 · 거점 리더"),
             ("10", "건", "AI·데이터 분야 수상", "1위 5건 · 장관상(대상) 포함"),
             ("ON-SITE", "", "현장 출강·자문·협업", "중앙부처 · 지자체 · 공공기관 · 대학"),
             ("ONLINE", "", "국가인재개발원 e러닝", "공무원 대상 AI 활용 과정")]
    st = ''.join(f'<div class="pst"><div class="pn">{f'<span class="cnt" data-to="{n}">{n}</span>' if n.isdigit() else n}<em>{u}</em></div><div class="pl1">{a}</div><div class="pl2">{b}</div></div>' for n, u, a, b in stats)
    aw = [("1위", "AI 재난 원패스(Disaster One-Pass)", "대상 · 행정안전부 장관상", "2026"),
          ("1위", "119원패스 AI 플랫폼 구축에 관한 연구", "경상남도 도지사 표창", "2026"),
          ("1위", "농촌 소방 AI 지능형 훈련 시스템", "최우수 · 소방청장상", "2025"),
          ("1위", "500m 격자별 소방력 최적화 배치 분석", "최우수 · KISTI 원장상", "2024"),
          ("1위", "이 골목, 소방차가 들어갈 수 있습니까?(119 스마트 진입로 판정)", "AI 챔피언 블랙 과정 팀 프로젝트", "2026"),
          ("2위", "농촌 재난 골든타임 확보(마을 정보 AI 전환)", "우수상 · 경상남도지사상", "2026"),
          ("3위", "FIREWAY 119", "장려 · 인사혁신처장상", "2026"),
          ("3위", "AI 기반 소방 민원 답변 자동화", "장려 · 인사혁신처장상", "2025"),
          ("3위", "119 세이프 리스트", "우수상 · 소방 안전 빅데이터 활용", "2026"),
          ("3위", "기후재난 위험징후 분석·실시간 공유 서비스", "우수상 · 소방 안전 빅데이터 활용", "2025")]
    rows = ''.join(f'<div class="arow"><span class="rk{" g" if r == "1위" else ""}">{r}</span><b>{t}</b><i>{o}</i><u>{y}</u></div>' for r, t, o, y in aw)
    slides.append(f"""<section class="s prof"><div class="ghost gs">Profile.</div><div class="ptg"><b>NO.01 PROFILE 2026</b> · PUBLIC SECTOR AI</div>
<div class="phd">외부 강사가 아닌, 현직 공무원이<br>공공의 업무와 보안 환경에 맞춘 <b>AI 활용·업무자동화</b>를 가르칩니다</div>
<div class="pstats">{st}</div>
<div class="ph2"><b>01</b>수상 내역<em>AWARDS</em></div><div class="awards">{rows}</div></section>""")


def prof2():
    tch = [("ONLINE", "국가인재개발원 AI 활용 e러닝 강사", "인사혁신처 국가인재개발원"),
           ("2026", "경상남도 AI 활용 대표 강사", "내부강사 15명 중, AI 분야 최초"),
           ("ON-SITE", "출강 · 자문 · 협업", "중앙부처 · 지방자치단체 · 공공기관 · 대학"),
           ("2026", "소방청 AI 인력풀 개발팀 합류", "바이브 코딩 · AI API 연동 · 업무자동화 직접 구현"),
           ("2026", "충북도립대학교 평가위원장", "AI 융합 강의실 구축 사업 · 최연소 평가위원장")]
    tr = ''.join(f'<div class="trow"><span>{k}</span><b>{t}</b><i>{d}</i></div>' for k, t, d in tch)
    cert = [("DATA", "빅데이터분석기사 · 데이터분석준전문가(ADsP)"), ("COMPUTER", "컴퓨터활용능력 1급 · 워드프로세서 1급"),
            ("TEACHING", "교원자격증(수학) · 레크리에이션 강사 · 웃음치료사"), ("FIELD", "위험물 · 화학분석 · 드론 운용 · 1종 대형 · 지게차 · 한자 2급")]
    cr = ''.join(f'<div class="crow"><span>{k}</span><b>{t}</b></div>' for k, t in cert)
    press = [("press-active.jpg", "2026.10", "경남 적극행정 경진대회 우수상… 골든타임 앞당기다"),
             ("press-workshop.jpg", "2026.10", "경남소방 상황관리 공감 워크숍 AI 특강"),
             ("press-gwangju.jpg", "2026.10", "광주소방학교 'AI로 설계하는 직장훈련' 특강")]
    pc = ''.join(f'<div class="pcard"><img src="a/{f}"><div class="pm">FPN DAILY · {d}</div><div class="pt2">{t}</div></div>' for f, d, t in press)
    slides.append(f"""<section class="s prof2"><div class="ghost gs">Profile.</div><div class="tag"><b>NO.02 TEACHING · CERTIFICATES · PRESS</b></div>
<div class="sttl"><span class="sqt"></span>직접 만들고, 직접 가르칩니다</div><div class="hl"></div>
<div class="c1"><div class="ph2"><b>02</b>강의와 위원 활동<em>TEACHING</em></div>{tr}</div>
<div class="c2"><div class="ph2"><b>03</b>자격<em>CERTIFICATES</em></div>{cr}</div>
<div class="press">{pc}</div></section>""")

PARTS = [('01', '일하는 AI', '대답하는 AI에서,\n**일하는 AI**로', 'TREND', ['Muse', 'Dots']), ('02', '지금 뜨는 AI 비서, 피클', '지금 가장 뜨거운\n**AI 비서, 피클**', 'PICKLE', ['지금 뜨는 AI 비서', '설치·연결하기']), ('03', '피클, 이렇게 씁니다', '피클,\n**이렇게 씁니다**', 'HOW TO', ['식당 예약 전화', '통신비 줄이기', 'AI 영상 만들기'])]


def toc():
    cs = ''.join(f"""<div class="tcard"><div class="pill">PART {n}</div><div class="num">{n}</div><div class="tt">{html.escape(t)}</div>
<div class="ul">{''.join(f'<div><em>{int(n)}-{j+1}</em>{html.escape(x)}</div>' for j, x in enumerate(items))}</div><div class="min"><span>{en}</span></div></div>""" for n, t, _, en, items in PARTS)
    slides.append(f"""<section class="s toc"><div class="ghost ctg">Contents.</div><div class="tct"><span class="sqt"></span>Contents.</div>
<div class="tsub">오늘 강의는 이렇게 진행합니다</div><div class="hl tl"></div><div class="tcards">{cs}</div></section>""")


def part(i):
    n, t, big, en, items = PARTS[i]
    dots = ''.join(f'<i{" class=on" if j == i else ""}></i>' for j in range(len(PARTS)))
    ch = ''.join(f'<div class="chip"><b>{int(n)}-{j+1}</b><span>{html.escape(x)}</span></div>' for j, x in enumerate(items))
    slides.append(f"""<section class="s pin"><div class="brand">PART {n} · {en}</div><div class="hl pl"></div><div class="dots">{dots}</div>
<div class="ghost bigg">{n}</div><div class="plbl">PART {int(n)}</div><div class="pttl"><span class="sqt"></span>{rich(big)}</div>
<div class="chips">{ch}</div></section>""")


# ---------------- 슬라이드 순서 ----------------
slides.append('''<section class="s cover"><div class="ck">소방인재개발원 AI 특강</div><div class="cd">2026. 12.</div>
<div class="ct"><span class="sqc" data-dx=".14"></span>AI,<br>일을 맡기다</div><div class="cs">대답하는 AI에서, <b>일하는 AI</b>로</div>
<div class="cn"><em>AI 챔피언(BLACK)</em>김경훈</div></section>''')
news('2026. 8. 11 · 제35회 국무회의', '국무회의에서\n**나온 AI 이야기**', 'JBN뉴스 · 2026. 8. 11',
     ['**과기부총리** 범부처 국민 AI 서비스 혁신추진단', '**대통령** "공무원이 직접 만들어 낸 경우는?"', '**과기부총리** "행안부가 AI 챔피언을 키우고 있다"', '**행정안전부 장관** "최고급 개발 실력 · 블랙 등급 18명"'],
     '다음 화면에서 전체화면으로 재생됩니다', '출처 JBN뉴스', 'a/art_s2.png', 'JBN뉴스 · 제35회 국무회의', '뉴스 화면')
oldv(3, '국무회의 인트로 · 2:44'); prof1(); prof2()
toc(); part(0)
news('1-1 · Muse', '美가 열광한\n**\'뮤즈\'**', '뉴시스 · 2026. 10. 3',
     ['보험 해지까지 **5분**', '귀찮은 일을 **대신 처리**합니다'],
     '영상으로 살펴보겠습니다', 'Play with AI Lab · Meta Muse', 'a/art_s31.png', 'newsis.com/view/NISX20260930_0003809392')
oldv(32, '1-1 Muse · 4:24')
sx_poster('1-1 · Muse', 'Muse — **생활을 대신하는 AI**', '말하는 AI에서, **일하는 AI**로',
          [('출시 열흘 만에', '앱스토어 **1위**'), ('여행 부탁에', '예약까지 **직접**'), ('비행기가 늦으면', '일정도 **다시** 짭니다')])
news('1-2 · Dots', '알아서 하는 AI,\n**\'닷츠\'**', '세계일보 · 2026. 9. 30',
     ['오픈AI의 **알아서 하는 AI**', '노트북을 덮어도 **24시간** 일합니다'],
     '영상으로 살펴보겠습니다', '커리어해커 알렉스 · OpenAI dots', 'a/art_s34.png', 'segye.com/newsView/20260930510396')
oldv(35, '1-2 Dots 쇼츠 · 0:54')
sx_night('1-2 · Dots', 'Dots — **24시간 일하는 비서**',
         [(0, '밤', '노트북을 덮어도\n**계속 일합니다**'), (50, '새벽', '급한 연락만\n**골라 둡니다**'), (100, '아침', '**먼저** 알립니다')],
         '물으면 답하는 AI에서, **알아서 하는 비서**로')
part(1)
news('2-1 · 지금 뜨는 AI 비서', '플랫폼 판\n**흔드는 AI 비서**', '한국경제TV · 2026. 11. 24',
     ['한 달 만에 **앱스토어 1위**에 올랐습니다', '네이버·카카오·코레일은 **빗장**을 걸었습니다'],
     '뉴스로 살펴보겠습니다', '한국경제TV · 24시간 붙어 있는 AI 비서', 'a/art_wow1124.png', 'wowtv.co.kr/NewsCenter/News/Read?articleId=A202611240099')
yt('x3GgnZAHV68', "24시간 붙어 있는 'AI 비서'…플랫폼 판 흔든다", '한국경제TV', '')
sx_bands('2-1 · 지금 뜨는 AI 비서', '말 한마디면, **앱이 대신 일합니다**',
         ['한 달 만에 **앱스토어 1위**, 지금은 하루 120만 명', '예약·쇼핑을 **AI가 대신**합니다', '네이버·카카오·코레일은 **빗장**을 걸었습니다'])
slides.append('<section class="s kak">' + tg('특강 단톡방') + '''<div class="sttl kt">특강 단톡방에 <b>들어오세요</b></div>
<div class="kq"><img src="a/qr_kakao.png"></div><div class="kcap"><b>카메라로 QR을 찍으면</b> 바로 들어옵니다<em>open.kakao.com/o/g44VOk2i</em></div></section>''')
slides.append('<section class="s inst">' + tg('2-2 · 설치·연결하기') + '''<div class="ghost gs">Start.</div>
<div class="sttl">지금 바로 **설치해 보세요**</div><div class="hl"></div>
<div class="steps"><div class="st"><div class="num">01</div><div class="pt">QR 찍고<br><b>'피클' 설치·가입</b></div></div>
<div class="st"><div class="num">02</div><div class="pt"><b>나의 피클 → 연결</b><br>쓰던 앱 추가</div></div>
<div class="st"><div class="num">03</div><div class="pt">채팅창에<br><b>말로 시키기</b></div></div></div>
<div class="qr"><img src="a/qr_invite.svg"><span>초대 링크로 가입</span><em>pickle.com/i/NKYFBT2YNGR3</em></div></section>'''.replace('**설치해 보세요**', '<b>설치해 보세요</b>'))
news('2-2 · 설치·연결하기', '피클,\n**이렇게 시작합니다**', '유튜브 · 코코쥬안',
     ['**가입부터 실전 활용**까지', '10분 영상으로 **한 번에** 봅니다'],
     '영상으로 살펴보겠습니다', '코코쥬안 · 피클 AI 사용법 정리', 'a/store_connect.jpg', 'apps.apple.com · 피클: 나만의 AI 에이전트')
yt('vhqj2-Kk5Rs', '피클 AI 사용법 정리 | 무료 AI 에이전트 대기 없이 가입 & 실전 활용법', '코코쥬안', '10:00')
for i in range(1, 10):
    img(f'a/c{i:02d}.png')
sx_flow('2-2 · 설치·연결하기', '설치하고, 연결하고, **말로 시킵니다**',
        [('설치', '앱 설치 후 가입'), ('연결', '쓰던 앱을 연결'), ('말하기', '시키고 결과 확인')],
        '결제·예약 전에는 **반드시 나에게 묻습니다**')
part(2)
shots('3-1 · 식당 예약 전화', '식당 예약 전화, **대신 걸어 줍니다**',
      [('d1_1.png', '요청'), ('d1_2.png', '다시 전화'), ('d1_3.png', '예약 확정'), ('d1_4.png', '캘린더 제안')])
video('a/demo1.mp4', 'a/demo1.jpg', '3-1 식당 예약 전화', '3:25')
sx_pics('3-1 · 식당 예약 전화', '전화 한 통도 **AI가 대신합니다**',
        [('d1_1.png', '말로 **부탁**하면'), ('d1_3.png', '**직접 전화**해 예약'), ('d1_4.png', '**일정 등록**까지 제안')])
shots('3-2 · 통신비 줄이기', '요금제 찾기부터 **알림 등록까지**',
      [('d2_1.png', '명령'), ('d2_2.png', '순위표'), ('d2_4.png', '선택'), ('d2_5.png', '통신사 확인'), ('d2_8.png', '알림 등록')])
video('a/demo2.mp4', 'a/demo2.jpg', '3-2 통신비 줄이기', '3:06')
sx_split('3-2 · 통신비 줄이기', '찾고, 비교하고, **알려 줍니다**',
        ['요금제 **검색·비교**', '통신사 **확인**', '캘린더 **알림 등록**'], '피클이 합니다',
        '가입·개통', '마지막 결정은 **사람이** 합니다')
shots('3-3 · AI 영상 만들기', '말 한마디로, **15초 영상을 만듭니다**',
      [('d3_1.png', '시나리오 3개 제안'), ('d3_2.png', '고르면 1분 뒤 완성')])
video('a/demo3.mp4', 'a/demo3.jpg', '3-3 AI 영상 만들기', '0:15')
sx_film('3-3 · AI 영상 만들기', '부탁하면, **영상이 나옵니다**',
        [('d3_f2.jpg', '0~5초', '서류에 **파묻힌** 햄찌'), ('d3_f7.jpg', '5~10초', '"AI 시키면 **되지!**"'), ('d3_f13.jpg', '10~15초', '해바라기씨 먹으며 **여유**')],
        '말 한마디 → 시나리오 3개 → 고르면 **1분 만에 완성**')
import os
ALT = os.environ.get('ALT')
slides.append('''<section class="s vid" data-video="a/old/s50.mp4"><img class="vposter" src="a/old/s50p.jpg"><div class="vplay"></div><div class="vlabel">🎬 강사 홍보 영상 (원본 그대로)</div></section>''')
slides.append('''<section class="s qa"><span class="sqq"></span><div class="qt">Q&amp;A</div><div class="qg">Thank you.</div>
<div class="qs">궁금하신 점을 <b>편하게 물어봐 주세요</b></div></section>''')

CSS = '''
@font-face{font-family:P;src:url(a/Pretendard-Regular.otf);font-weight:400}
@font-face{font-family:P;src:url(a/Pretendard-SemiBold.otf);font-weight:600}
@font-face{font-family:P;src:url(a/Pretendard-Bold.otf);font-weight:700}
@font-face{font-family:P;src:url(a/Pretendard-ExtraBold.otf);font-weight:800}
@font-face{font-family:P;src:url(a/Pretendard-Black.otf);font-weight:900}
*{margin:0;padding:0;box-sizing:border-box;word-break:keep-all}
html,body{background:#000;font-family:P,sans-serif;color:#f4f4f2}
.s{width:1920px;height:1080px;position:relative;overflow:hidden;background:radial-gradient(ellipse 70% 80% at 42% 45%,#2a2725 0%,#151312 55%,#0c0b0b 100%)}
body.show .s{display:none;position:absolute;left:0;top:0;transform-origin:0 0}body.show .s.on{display:block}
.ghost{position:absolute;color:transparent;-webkit-text-stroke:1.5px rgba(255,255,255,.12);font-weight:900;letter-spacing:-.04em}
.gh{right:110px;bottom:30px;font-size:150px}.gs{right:100px;top:62px;font-size:110px}
.lbl{position:absolute;left:110px;top:120px;font-size:24px;font-weight:700;letter-spacing:.22em;color:#ff5a1f}
.ttl{position:absolute;left:110px;top:180px;width:780px;font-size:92px;font-weight:900;letter-spacing:-.035em;line-height:1.12}
.ttl b{color:#ff5a1f;font-weight:900}
.src{position:absolute;left:110px;top:430px;display:flex;gap:16px;align-items:center;font-size:28px;font-weight:700}
.src b{font-size:20px;letter-spacing:.2em;color:#111;background:#f4f4f2;padding:6px 14px;border-radius:999px}
.lines{position:absolute;left:110px;top:510px;width:760px;border-top:1px solid rgba(255,255,255,.28)}
.ln{display:flex;gap:18px;font-size:31px;font-weight:500;line-height:1.35;padding:20px 0;border-bottom:1px solid rgba(255,255,255,.12);color:#a59f98}
.ln b{color:#f4f4f2;font-weight:800}.ln i{flex:none;width:12px;height:12px;border-radius:50%;background:#ff5a1f;margin-top:15px}
.next{position:absolute;left:110px;top:860px;display:flex;gap:24px;align-items:center}
.next .pl{width:84px;height:84px;border-radius:50%;background:#ff5a1f;position:relative;flex:none}
.next .pl::before{content:"";position:absolute;left:33px;top:24px;border-left:26px solid #111;border-top:18px solid transparent;border-bottom:18px solid transparent}
.next b{display:block;font-size:36px;font-weight:800}.next em{display:block;font-style:normal;font-size:24px;color:#a59f98;margin-top:6px}
.win{position:absolute;left:930px;top:190px;width:880px;border-radius:18px;background:#fff;box-shadow:0 30px 80px rgba(0,0,0,.6)}
.bar{height:48px;background:#e9e6e3;border-radius:18px 18px 0 0;display:flex;align-items:center;gap:10px;padding:0 18px}
.bar i{width:14px;height:14px;border-radius:50%;background:#ff5f57}.bar i:nth-child(2){background:#febc2e}.bar i:nth-child(3){background:#28c840}
.url{margin-left:14px;flex:1;height:30px;border-radius:8px;background:#fff;color:#444;font-size:17px;display:flex;align-items:center;padding:0 14px;white-space:nowrap;overflow:hidden}
.view{width:880px;height:700px;overflow:hidden;border-radius:0 0 18px 18px;background:#fff}.shot{width:880px;display:block}
.badge{position:absolute;right:-18px;top:-22px;background:#ff5a1f;color:#111;font-size:24px;font-weight:900;padding:12px 22px;border-radius:999px}
.tag{position:absolute;left:110px;top:92px;font-size:22px;letter-spacing:.12em}.tag b{color:#ff5a1f}
.lbn{top:106px;display:flex;align-items:center;gap:18px;font-size:30px;letter-spacing:.02em}.lbn .no{background:#ff5a1f;color:#fff;font-weight:900;padding:6px 18px;border-radius:10px;letter-spacing:0}
.tgn{top:78px;display:flex;align-items:center;gap:18px;font-size:30px;letter-spacing:.02em}.tgn .no{background:#ff5a1f;color:#fff;font-weight:900;padding:6px 18px;border-radius:10px;letter-spacing:0}
.sttl{position:absolute;left:110px;top:130px;font-size:66px;font-weight:900;letter-spacing:-.03em;white-space:nowrap}.sttl b{color:#ff5a1f;font-weight:900}
.hl{position:absolute;left:110px;top:244px;width:1700px;height:1px;background:#55504c}
.cards{position:absolute;left:110px;top:300px;width:1700px;display:flex;gap:29px}
.card{flex:1;height:470px;background:#1d1a19;border:1.5px solid #3a3533;border-radius:29px;padding:34px 40px;position:relative}
.card.hi{background:#2a2523;border:4px solid #ff5a1f}
.num{font-size:100px;font-weight:900;line-height:1.1;letter-spacing:-.035em}.card.hi .num{color:#ff5a1f}
.cl{height:1px;background:#55504c;margin:30px 0 24px}
.pt{font-size:44px;font-weight:500;color:#a59f98;line-height:1.3}.pt b{color:#f4f4f2;font-weight:800}
.key{position:absolute;left:110px;top:810px;width:1700px;height:120px;border-radius:22px;background:#1d1a19;border:1.5px solid #3a3533;display:flex;align-items:center;gap:30px;padding:0 44px;font-size:44px;font-weight:600;color:#d6d2c9}
.key .kl{background:#ff5a1f;color:#111;font-size:24px;font-weight:900;letter-spacing:.15em;padding:10px 18px;border-radius:10px}.key b{color:#ff5a1f;font-weight:900}
.phones{position:absolute;left:110px;right:110px;top:270px;bottom:50px;display:flex;gap:28px;justify-content:center}
.phones figure{height:100%;display:flex;flex-direction:column;align-items:center;gap:14px}
.phones img{height:calc(100% - 56px);border-radius:26px;border:2px solid #3a3533}
.phones figcaption{font-size:32px;font-weight:800;color:#f4f4f2}
.full img{width:1920px;height:1080px;display:block}
.yt .poster,.yt iframe{position:absolute;inset:0;width:1920px;height:1080px;border:0}
.poster{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:26px;background:#0c0b0b}
.ytbig{width:220px;height:154px;border-radius:40px;background:#ff0000;position:relative}
.ytbig::before{content:"";position:absolute;left:86px;top:44px;border-left:60px solid #fff;border-top:34px solid transparent;border-bottom:34px solid transparent}
.ytt{font-size:50px;font-weight:800;max-width:1500px;text-align:center;line-height:1.3}.yts{font-size:30px;color:#ff5a1f;font-weight:700}.yturl{font-size:24px;color:#a59f98}
.vid video,.vposter{position:absolute;inset:0;width:1920px;height:1080px;object-fit:contain;background:#000}
.vlabel{position:absolute;left:40px;top:30px;background:rgba(0,0,0,.7);padding:12px 22px;border-radius:12px;font-size:28px;font-weight:700;color:#ff5a1f}
body.show .vlabel{display:none}
.vlabel.old{color:#d6d2c9;font-size:22px}
.cover .ck{position:absolute;left:110px;top:170px;font-size:34px;font-weight:800;color:#ff5a1f}
.cover .cd{position:absolute;right:110px;top:170px;font-size:34px;font-weight:800}
.cover .ct{position:absolute;left:110px;top:250px;font-size:190px;font-weight:900;letter-spacing:-.04em;line-height:1.05}
.cover .sqc{position:absolute;left:-40px;top:-14px;width:80px;height:80px;border-left:6px solid #f4f4f2;border-top:6px solid #f4f4f2}
.cover .cs{position:absolute;left:110px;top:720px;font-size:46px;font-weight:600;color:#a59f98}.cover .cs b{color:#f4f4f2;font-weight:800}
.cover .cn{position:absolute;right:110px;bottom:110px;font-size:54px;font-weight:900;text-align:right}.cover .cn em{display:block;font-style:normal;font-size:26px;color:#ff5a1f;font-weight:700}
.old{background:#141211}.oldbox{position:absolute;inset:120px;border:4px dashed #55504c;border-radius:40px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:28px}
.oldtag{font-size:30px;font-weight:800;color:#111;background:#a59f98;padding:10px 26px;border-radius:999px}
.oldt{font-size:80px;font-weight:900}.olds{font-size:40px;color:#a59f98;font-weight:600}
.steps{position:absolute;left:110px;top:330px;width:1200px;display:flex;flex-direction:column;gap:28px}
.st{display:flex;align-items:center;gap:40px;background:#1d1a19;border:1.5px solid #3a3533;border-radius:26px;padding:26px 44px}
.st .num{font-size:80px;color:#ff5a1f}.st .pt{font-size:46px}
.kak .kt{left:0;right:0;top:120px;text-align:center}.kq{position:absolute;left:50%;top:250px;margin-left:-330px;width:660px;height:660px;background:#fff;border-radius:40px;padding:30px;box-shadow:0 30px 80px rgba(0,0,0,.12)}.kq img{width:100%;height:100%;display:block}
.kcap{position:absolute;left:0;right:0;top:948px;text-align:center;font-size:38px;color:#d6d2c9}.kcap b{color:#f4f4f2}.kcap em{display:block;font-style:normal;font-size:24px;color:#a59f98;margin-top:10px;letter-spacing:.04em}
.qr{position:absolute;right:150px;top:360px;display:flex;flex-direction:column;align-items:center;gap:22px}
.qr img{width:420px;height:420px;background:#fff;padding:26px;border-radius:30px}.qr span{font-size:36px;font-weight:800}.qr em{font-style:normal;font-size:24px;color:#a59f98;margin-top:-10px}
.vplay{position:absolute;left:50%;top:50%;width:200px;height:200px;margin:-100px 0 0 -100px;border-radius:50%;background:rgba(255,90,31,.92)}
.vplay::before{content:"";position:absolute;left:78px;top:56px;border-left:64px solid #111;border-top:44px solid transparent;border-bottom:44px solid transparent}
body.show .vplay{display:none}
.pside{position:absolute;left:0;top:0;width:600px;height:1080px;background:#141211;border-right:1px solid #3a3533;overflow:hidden}
.pghost{position:absolute;left:40px;top:120px;font-size:200px;font-weight:900;color:transparent;-webkit-text-stroke:1.5px rgba(255,255,255,.10);transform:rotate(-90deg) translate(-560px,-130px);transform-origin:left top;white-space:nowrap}
.sqp{position:absolute;left:46px;top:670px;width:50px;height:50px;border-left:4px solid #f4f4f2;border-top:4px solid #f4f4f2}
.pnm{position:absolute;left:70px;top:690px;font-size:110px;font-weight:900;letter-spacing:.12em}
.pen{position:absolute;left:70px;top:836px;font-size:20px;letter-spacing:.6em;color:#a59f98}
.pr1{position:absolute;left:70px;top:898px;font-size:30px;font-weight:700}.pr1 b{color:#ff5a1f}
.pr2{position:absolute;left:70px;top:946px;font-size:22px;color:#a59f98}
.ptg{position:absolute;left:110px;top:80px;font-size:22px;letter-spacing:.2em;color:#8a847e}.ptg b{color:#ff5a1f}
.phd{position:absolute;left:110px;top:122px;font-size:46px;font-weight:700;line-height:1.3}.phd b{color:#ff5a1f}
.pstats{position:absolute;left:110px;top:270px;width:1700px;height:170px;display:flex;border-top:1px solid #55504c;border-bottom:1px solid #55504c}
.pst{flex:1;padding:16px 0 0 34px;border-left:1px solid #3a3533}.pst:first-child{padding-left:0;border-left:0}
.pn{font-size:64px;font-weight:900;line-height:1.1}.pn em{font-style:normal;font-size:28px;color:#ff5a1f;margin-left:6px}
.pl1{font-size:26px;font-weight:700;margin-top:12px}.pl2{font-size:20px;color:#a59f98;margin-top:6px}
.prof .ph2{position:absolute;left:110px;top:466px}
.ph2{font-size:34px;font-weight:800;white-space:nowrap}.ph2 b{color:#ff5a1f;font-size:24px;margin-right:16px}.ph2 em{font-style:normal;font-size:18px;color:#8a847e;letter-spacing:.3em;margin-left:16px;font-weight:400}
.awards{position:absolute;left:110px;top:524px;width:1700px;border-top:1px solid #55504c}
.arow{height:56px;display:flex;align-items:center;border-bottom:1px solid #3a3533;font-size:27px}
.prof .arow{height:47px;font-size:26px}.prof .arow .rk{height:30px}
.arow .rk{width:64px;height:32px;border:2px solid #8a847e;font-size:17px;font-weight:700;display:flex;align-items:center;justify-content:center;margin-right:22px;flex:none}
.arow .rk.g{border-color:#ff5a1f;color:#ff5a1f}.arow b{flex:1;font-weight:700;white-space:nowrap}
.arow i{font-style:normal;font-size:23px;color:#a59f98;margin-right:30px;white-space:nowrap}.arow u{text-decoration:none;font-size:23px;font-weight:700;color:#d6d2c9}
.sqt{position:absolute;left:-22px;top:4px;width:40px;height:40px;border-left:4px solid #f4f4f2;border-top:4px solid #f4f4f2}
.c1{position:absolute;left:110px;top:268px;width:900px}.c2{position:absolute;left:1080px;top:268px;width:730px}
.c1 .ph2,.c2 .ph2{margin-bottom:20px}
.trow{height:72px;border-top:1px solid #3a3533;position:relative}.trow:last-child{border-bottom:1px solid #3a3533}
.trow span{position:absolute;left:0;top:22px;font-size:22px;font-weight:700;color:#ff5a1f}
.trow b{position:absolute;left:130px;top:8px;font-size:25px;font-weight:700;white-space:nowrap}
.trow i{position:absolute;left:130px;top:42px;font-style:normal;font-size:19px;color:#a59f98;white-space:nowrap}
.crow{height:90px;border-top:1px solid #3a3533;position:relative}.crow:last-child{border-bottom:1px solid #3a3533}
.crow span{position:absolute;left:0;top:14px;font-size:16px;font-weight:700;letter-spacing:.4em;color:#8a847e}
.crow b{position:absolute;left:0;top:42px;font-size:24px;font-weight:700;white-space:nowrap}
.press{position:absolute;left:110px;top:720px;width:1700px;height:290px;display:flex;gap:28px}
.pcard{flex:1;background:#1d1a19;border:1.5px solid #3a3533;overflow:hidden}
.pcard img{width:100%;height:160px;object-fit:cover;display:block}
.pm{margin:16px 22px 0;font-size:15px;font-weight:700;letter-spacing:.2em;color:#ff5a1f}.pt2{margin:8px 22px 0;font-size:24px;font-weight:700;line-height:1.25}
.qa .qt{position:absolute;left:110px;top:300px;font-size:260px;font-weight:900;letter-spacing:-.04em;line-height:1}
.qa .sqq{position:absolute;left:70px;top:280px;width:80px;height:80px;border-left:6px solid #f4f4f2;border-top:6px solid #f4f4f2}
.qa .qg{position:absolute;left:110px;top:560px;font-size:150px;font-weight:900;color:transparent;-webkit-text-stroke:2px rgba(255,255,255,.16);letter-spacing:-.04em}
.qa .qs{position:absolute;left:110px;top:800px;font-size:50px;font-weight:600;color:#a59f98}.qa .qs b{color:#f4f4f2;font-weight:800}
.ytf{pointer-events:auto}
.ytguide{font-size:28px;color:#a59f98;margin-top:10px}.ytguide b{color:#f4f4f2;border:1.5px solid #55504c;border-radius:8px;padding:2px 10px}
.ytbtn{margin-top:14px;font-size:26px;font-weight:800;color:#111;background:#ff5a1f;padding:14px 30px;border-radius:999px;text-decoration:none}
@keyframes rise{from{opacity:0;transform:translateY(34px)}to{opacity:1;transform:none}}
@keyframes ghostin{from{opacity:0;transform:translateX(90px)}to{opacity:1;transform:none}}
@keyframes linein{from{transform:scaleX(0)}to{transform:scaleX(1)}}
@keyframes zoomin{from{opacity:0;transform:scale(1.04)}to{opacity:1;transform:none}}
@keyframes hipulse{0%,100%{box-shadow:0 0 0 0 rgba(255,90,31,0)}50%{box-shadow:0 0 0 14px rgba(255,90,31,.18)}}
.w{display:inline-block;white-space:nowrap}.ch{display:inline-block;white-space:pre}
.flash{position:absolute;inset:0;background:#fff;opacity:0;pointer-events:none;z-index:9}
.ctg{right:100px;bottom:20px;font-size:200px}
.tct{position:absolute;left:110px;top:110px;font-size:96px;font-weight:900;letter-spacing:-.035em}
.tsub{position:absolute;left:900px;top:150px;font-size:28px;color:#a59f98;font-weight:600}
.toc .tl{top:220px;left:900px;width:910px}
.tcards{position:absolute;left:110px;top:300px;width:1700px;height:660px;display:flex;gap:36px}
.tcard{flex:1;background:#1d1a19;border:1.5px solid #3a3533;border-radius:29px;padding:44px 48px;position:relative}
.tcard .pill{display:inline-block;font-size:20px;font-weight:800;letter-spacing:.15em;color:#ff5a1f;border:2px solid #ff5a1f;border-radius:999px;padding:6px 16px}
.tcard .num{margin-top:26px;font-size:120px}.tcard .tt{font-size:46px;font-weight:900;line-height:1.2;margin-top:8px;min-height:112px}
.tcard .ul{margin-top:20px;border-top:1px solid #55504c;padding-top:16px}.tcard .ul div{font-size:30px;color:#d6d2c9;padding:3px 0}
.tcard .ul em{font-style:normal;font-weight:800;color:#ff5a1f;margin-right:14px}
.tcard .min{position:absolute;left:48px;bottom:34px;font-size:18px;letter-spacing:.4em;color:#8a847e;font-weight:700}
.brand{position:absolute;left:150px;top:110px;font-size:24px;font-weight:800;letter-spacing:.22em;color:#ff5a1f}
.pin .pl{left:150px;top:170px;width:1660px}
.dots{position:absolute;right:110px;top:118px;display:flex;gap:12px}.dots i{width:14px;height:14px;border-radius:50%;background:#3a3533}.dots i.on{background:#ff5a1f;width:40px;border-radius:8px}
.bigg{right:60px;bottom:-60px;font-size:640px;line-height:1;-webkit-text-stroke:2px rgba(255,255,255,.09)}
.plbl{position:absolute;left:150px;top:268px;font-size:34px;font-weight:800;color:#a59f98;letter-spacing:.1em}
.pttl{position:absolute;left:150px;top:360px;font-size:120px;font-weight:900;letter-spacing:-.04em;line-height:1.1}.pttl b{color:#ff5a1f;font-weight:900}
.pttl .sqt{left:-40px;top:-14px;width:70px;height:70px;border-width:6px}
.chips{position:absolute;left:150px;top:720px;display:flex;gap:22px}
.chip{display:flex;align-items:center;gap:16px;background:#1d1a19;border:1.5px solid #3a3533;border-radius:999px;padding:18px 34px;font-size:34px;font-weight:700}.chip b{color:#ff5a1f;font-size:24px}
.pg{position:absolute;right:46px;bottom:30px;font-size:26px;font-weight:700;color:#8a847e;letter-spacing:.05em;z-index:8}.pg b{color:#ff5a1f;font-weight:900}
.vid .pg,.yt .pg{display:none}
/* 정리 장 변형 4종 (v.1.4.0) */
.v-flow .cards{top:280px;gap:80px}.v-flow .card{height:480px;padding:44px 50px}.v-flow .num{font-size:130px}
.v-flow .pt{font-size:64px;line-height:1.25}.v-flow .card:not(:last-child)::after{content:"";position:absolute;right:-58px;top:50%;margin-top:-22px;border-left:34px solid #ff5a1f;border-top:22px solid transparent;border-bottom:22px solid transparent}
.v-flow .key{top:800px;height:180px;background:#ff5a1f;border:0;color:#111;font-size:62px;font-weight:800}.v-flow .key b{color:#fff}.v-flow .key .kl{background:#111;color:#ff5a1f}
.v-rows .hl{display:none}.v-rows .sttl{top:200px;width:760px;white-space:normal;font-size:104px;line-height:1.15}
.v-rows .key{top:560px;left:110px;width:740px;height:auto;padding:44px 48px;flex-direction:column;align-items:flex-start;gap:24px;font-size:64px;line-height:1.25}
.v-rows .cards{left:900px;top:90px;width:910px;height:900px;flex-direction:column;gap:24px}
.v-rows .card{height:auto;display:flex;align-items:center;gap:40px;padding:20px 44px}.v-rows .num{font-size:120px;flex:none;width:170px}.v-rows .cl{display:none}.v-rows .pt{font-size:54px;line-height:1.25}
.v-spot .cards{top:280px;height:500px;display:grid;grid-template-columns:1.35fr 1fr;grid-template-rows:1fr 1fr;gap:28px}
.v-spot .card{height:auto;display:flex;align-items:center;gap:36px;padding:26px 44px}.v-spot .cl{display:none}.v-spot .num{font-size:96px}.v-spot .pt{font-size:52px;line-height:1.25}
.v-spot .card.hi{grid-column:1;grid-row:1/3;flex-direction:column;align-items:flex-start;justify-content:center}.v-spot .card.hi .num{font-size:170px}.v-spot .card.hi .pt{font-size:84px}
.v-spot .card:not(.hi){grid-column:2}.v-spot .key{top:820px;height:160px;font-size:58px}
.v-hero .key{top:280px;height:250px;background:none;border:0;border-left:10px solid #ff5a1f;border-radius:0;padding:0 0 0 54px;font-size:104px;font-weight:900;color:#f4f4f2;flex-direction:column;align-items:flex-start;justify-content:center;gap:16px}
.v-hero .cards{top:590px;height:400px}.v-hero .card{height:400px;padding:36px 44px}.v-hero .num{font-size:96px}.v-hero .cl{margin:20px 0}.v-hero .pt{font-size:58px;line-height:1.25}
/* 정리 장 새 디자인 (v.1.4.0): 번호·KEY 없음 */
.sx-film .frames{display:flex;gap:36px}.sx-film .it{flex:1;margin:0}
.sx-film .it img{width:100%;aspect-ratio:16/9;object-fit:cover;border-radius:22px;border:6px solid #2a2624;display:block}
.sx-film .tm{font-size:32px;font-weight:800;color:#ff5a1f;margin-top:24px}.sx-film .w1{font-size:46px;font-weight:700;margin-top:6px}
.sx-film .strip{position:absolute;left:0;bottom:0;width:fit-content;padding:34px 56px;background:#ff5a1f;color:#111;font-size:46px;font-weight:800;border-radius:18px}
.sx-film .strip b{color:#fff}
.sx .body{position:absolute;left:110px;right:110px;top:270px;bottom:90px}
.sx-figs .body{display:grid;grid-template-columns:1fr 1.15fr;gap:70px;align-items:stretch}
.sx-figs .figs{display:flex;flex-direction:column;justify-content:space-between}
.sx-figs .fig .n{font-size:200px;white-space:nowrap;font-weight:900;color:#ff5a1f;line-height:.95;letter-spacing:-.05em}
.sx-figs .fig .c{font-size:42px;color:#d6d2c9;margin-top:10px}
.sx-figs .xls{display:flex;flex-direction:column;justify-content:space-between}
.sx-figs .xls .it{font-size:62px;font-weight:700;line-height:1.25;padding:34px 0;border-top:1.5px solid #55504c}
.sx-figs .xls .it:last-child{border-bottom:1.5px solid #55504c}.sx b{color:#ff5a1f}
.sx-flow .line{position:absolute;left:0;right:0;top:46px;height:3px;background:#55504c}
.sx-flow .flw{display:flex;gap:40px}.sx-flow .it{flex:1;position:relative;padding-top:120px}
.sx-flow .it i{position:absolute;left:0;top:28px;width:40px;height:40px;border-radius:50%;background:#ff5a1f;box-shadow:0 0 0 12px rgba(255,90,31,.18)}
.sx-flow .w1{font-size:210px;font-weight:900;letter-spacing:-.05em;line-height:1}
.sx-flow .w2{font-size:56px;color:#d6d2c9;margin-top:34px}
.sx-flow .strip{position:absolute;left:0;bottom:0;width:fit-content;padding:34px 56px;background:#ff5a1f;color:#111;font-size:46px;font-weight:800;border-radius:18px}
.sx-flow .strip b{color:#fff}
.sx-chat .chat{position:absolute;left:0;top:30px;bottom:30px;width:1180px;display:flex;flex-direction:column;justify-content:space-between}
.sx-chat .bub{font-size:62px;font-weight:600;line-height:1.3;padding:34px 48px;border-radius:40px;max-width:1000px}
.sx-chat .me{align-self:flex-end;background:#3a3533;border-bottom-right-radius:8px}
.sx-chat .ai{align-self:flex-start;background:#1d1a19;border:2px solid #ff5a1f;border-bottom-left-radius:8px}
.sx-chat .ai em{display:block;font-style:normal;font-size:30px;color:#ff5a1f;font-weight:800;margin-bottom:8px}
.sx-chat .ph{position:absolute;right:60px;top:-20px;height:720px;border-radius:44px;border:10px solid #2a2624;transform:rotate(4deg)}
.sx-split .half{position:absolute;left:1000px;right:-110px;top:-270px;bottom:-90px;background:#ff5a1f}
.sx-split .lft{position:absolute;left:0;top:30px;width:820px}.sx-split .lb{font-size:38px;color:#a09a92;font-weight:700;margin-bottom:30px}
.sx-split .lft .it{font-size:72px;font-weight:700;padding:30px 0;border-top:1.5px solid #55504c;display:flex;gap:30px;align-items:center}
.sx-split .ck{color:#ff5a1f;font-size:60px}
.sx-split .rgt{position:absolute;left:1000px;padding-left:90px;top:30px;right:0;color:#111}.sx-split .rgt .lb{color:#4a1a08}
.sx-split .big{font-size:190px;font-weight:900;letter-spacing:-.05em;line-height:1;margin:40px 0 50px}
.sx-split .sb{font-size:52px;font-weight:700}.sx-split .rgt b{color:#fff}
.sx-type .body{display:flex;flex-direction:column;justify-content:space-between}
.sx-type .it{font-size:100px;font-weight:800;letter-spacing:-.03em;line-height:1.1;padding:28px 0;border-top:1.5px solid #55504c}
.sx-pics .body{display:flex;align-items:flex-start;justify-content:space-between;top:250px}
.sx-pics .it{margin:0;width:470px;text-align:center}.sx-pics img{height:560px;border-radius:30px;border:8px solid #2a2624}
.sx-split .pg{color:#111}.sx-split .pg b{color:#fff}
.sx-pics img{height:600px}.sx-pics figcaption{font-size:48px;font-weight:700;margin-top:24px}.sx-pics .ar{font-size:90px;color:#ff5a1f;margin-top:230px}
.sx .stm{font-weight:900;letter-spacing:-.03em}
.sx-poster .stm{font-size:130px;line-height:1.1;margin-top:60px}
.sx-poster .cols{position:absolute;left:0;right:0;bottom:0;display:flex}
.sx-poster .cols .it{flex:1;padding:10px 50px 10px 40px;border-left:3px solid #ff5a1f}
.sx-poster .w2{font-size:50px;color:#a09a92}.sx-poster .w1{font-size:80px;font-weight:800;margin-top:14px}
.sx-night .bar{position:absolute;left:0;right:0;top:40px;height:22px;border-radius:11px;background:linear-gradient(90deg,#1e2a4a,#4b3a5e 50%,#ff5a1f)}
.sx-night .it{position:absolute;top:0;width:520px;margin-left:-260px}.sx-night .it.p0{margin-left:0}.sx-night .it.p100{left:auto!important;right:0;margin-left:0;text-align:right}
.sx-night .it i{display:block;width:100px;height:100px;border-radius:50%;background:#111;border:6px solid #f4f4f2;margin-top:-1px}
.sx-night .it.p50 i{margin:0 auto}.sx-night .it.p100 i{margin-left:auto;background:#ff5a1f;border-color:#ff5a1f}
.sx-night .it.p50{text-align:center}
.sx-night .tm{font-size:40px;color:#a09a92;font-weight:700;margin-top:26px}.sx-night .w1{font-size:76px;font-weight:800;line-height:1.25;margin-top:10px}
.sx-night .stm{position:absolute;left:0;right:0;bottom:0;font-size:74px;padding:44px 0 0;border-top:1.5px solid #55504c}
.sx-browser .win2{position:absolute;left:0;top:0;bottom:0;width:1060px;background:#f4f4f2;border-radius:28px;overflow:hidden;color:#111}
.sx-browser .tb{height:80px;background:#ddd9d2;display:flex;align-items:center;gap:14px;padding:0 30px}.sx-browser .tb i{width:22px;height:22px;border-radius:50%;background:#b5afa6}
.sx-browser .tb span{margin-left:20px;flex:1;background:#fff;border-radius:22px;padding:8px 28px;font-size:28px;color:#6b655e}
.sx-browser .rows{padding:20px 50px}.sx-browser .rows .it{font-size:54px;font-weight:600;padding:30px 0;border-bottom:1.5px solid #d6d2c9;display:flex;gap:24px}
.sx-browser .rows .it:last-child{border:0}.sx-browser .ck{color:#ff5a1f}.sx-browser .rows b{color:#e04a10}
.sx-browser .stm{position:absolute;left:1130px;right:0;top:0;bottom:0;display:flex;align-items:center;font-size:92px;line-height:1.2}
.sx-bands .body{display:flex;flex-direction:column;gap:26px;left:0;right:0;top:290px;bottom:80px}
.sx-bands .it{flex:1;display:flex;align-items:center;padding:0 110px;font-size:72px;font-weight:800;letter-spacing:-.02em}
.sx-bands .bd0{background:#f4f4f2;color:#111}.sx-bands .bd0 b{color:#e04a10}
.sx-bands .bd1{background:#ff5a1f;color:#111}.sx-bands .bd1 b{color:#fff}
.sx-bands .bd2{background:#1d1a19;border-top:1.5px solid #3a3533;border-bottom:1.5px solid #3a3533}
.sqt,.sqc,.sqq{color:#f4f4f2;border:0!important;pointer-events:none;z-index:0}
'''
JS = '''
const TE=['mask','chars','blur'],CE=['rise','zoom','flip','split','stack','build','snap','wipe'],KE=['sweep','pop','underline','type'];
function split(el){const walk=n=>{[...n.childNodes].forEach(c=>{if(c.nodeType===3){const f=document.createDocumentFragment();c.textContent.split(/(\\s+)/).forEach(w=>{if(!w)return;if(/^\\s+$/.test(w)){f.appendChild(document.createTextNode(w));return;}const ws=document.createElement('span');ws.className='w';[...w].forEach(ch=>{const sp=document.createElement('span');sp.className='ch';sp.textContent=ch;ws.appendChild(sp);});f.appendChild(ws);});c.replaceWith(f);}else if(c.nodeType===1&&!c.classList.contains('sqt')&&!c.classList.contains('sqc'))walk(c);});};walk(el);}
document.querySelectorAll('.ttl,.sttl,.ct,.qt,.key,.tct,.pttl').forEach(split);
// 사각 장식: 제목 첫 글자 대각선 왼쪽 위, 크기=글자×0.45(40~90), 선=크기×0.06, 오른쪽 변 위 25%·아래 변 왼쪽 30%만
function sqPlace(){const st=document.createElement('style');st.textContent='.s *{transform:none!important;filter:none!important;clip-path:none!important;translate:none!important}';document.head.appendChild(st);
 const cv=document.createElement('canvas').getContext('2d');
 document.querySelectorAll('.sqt,.sqc,.sqq').forEach(m=>{const sec=m.closest('section');if(!m._t)m._t=m.classList.contains('sqq')?sec.querySelector('.qt'):m.parentElement;
  const ch=m._t.querySelector('.ch');if(!ch)return;const tn=ch.firstChild;const r=document.createRange();r.setStart(tn,0);r.setEnd(tn,1);const b=r.getBoundingClientRect(),R=sec.getBoundingClientRect(),z=R.width/1920;
  const cs=getComputedStyle(ch),f=parseFloat(cs.fontSize);cv.font=cs.fontWeight+' '+f+'px '+cs.fontFamily;const mt=cv.measureText(tn.nodeValue);
  const top=(b.top-R.top)/z,left=(b.left-R.left)/z,base=top+(mt.fontBoundingBoxAscent||.93*f),inkT=base-mt.actualBoundingBoxAscent,inkL=left-mt.actualBoundingBoxLeft;
  const S=Math.round(Math.max(40,Math.min(90,.45*f))),T=Math.max(3,Math.round(.06*S)),g='linear-gradient(currentColor,currentColor)',dx=parseFloat(m.dataset.dx||0)*f;
  if(m.parentElement!==sec)sec.insertBefore(m,sec.firstChild);
  Object.assign(m.style,{position:'absolute',left:(inkL-.55*S+dx)+'px',top:(inkT-.55*S)+'px',width:S+'px',height:S+'px',border:'none',
   background:g+' left top/100% '+T+'px no-repeat,'+g+' left top/'+T+'px 100% no-repeat,'+g+' right top/'+T+'px 25% no-repeat,'+g+' left bottom/30% '+T+'px no-repeat'});});
 st.remove();}
sqPlace();if(document.fonts)document.fonts.ready.then(sqPlace);

let TL=null;
function play(s,k){if(TL){TL.progress(1).kill();}
 const q=x=>[...s.querySelectorAll(x)];const tl=gsap.timeline();TL=tl;
 if(s.classList.contains('full')){tl.from(q('img'),{opacity:0,scale:1.05,duration:.8,ease:'power2.out'});return;}
 if(s.classList.contains('vid')||s.classList.contains('yt'))return;
 tl.from(q('.tag,.lbl,.ptg,.ck,.cd,.brand,.plbl,.tsub'),{opacity:0,x:-30,duration:.5},0);
 const T=q('.ttl,.sttl,.ct,.qt,.tct,.pttl'),te=TE[k%3];
 if(te==='chars')tl.from(T.flatMap(t=>[...t.querySelectorAll('.ch')]),{opacity:0,y:40,rotationX:-80,duration:.5,stagger:.025,ease:'back.out(1.6)'},.1);
 else if(te==='blur')tl.from(T,{opacity:0,filter:'blur(14px)',scale:1.06,transformOrigin:'left center',duration:.9,ease:'power2.out'},.1);
 else tl.from(T,{yPercent:40,opacity:0,clipPath:'inset(0 0 100% 0)',duration:.8,ease:'power3.out'},.1);
 tl.from(q('.phd'),{opacity:0,y:50,clipPath:'inset(0 0 100% 0)',duration:.8,ease:'power3.out'},.2);
 tl.from(q('.sqt,.sqc,.sqq'),{opacity:0,scale:.4,rotation:-45,duration:.7,ease:'back.out(1.8)'},.3);
 tl.from(q('.ghost,.qg'),{opacity:0,x:80,duration:1.2,ease:'power2.out'},.2);
 tl.from(q('.dots i'),{scale:0,duration:.4,stagger:.1,ease:'back.out(2.5)'},.5);
 tl.from(q('.tcard'),{opacity:0,y:120,rotationX:-25,transformPerspective:900,duration:.8,stagger:.2,ease:'power3.out'},.6).from(q('.tcard .ul div'),{opacity:0,x:-30,duration:.4,stagger:.06},1.2);
 tl.from(q('.bigg'),{opacity:0,scale:1.3,duration:1.4,ease:'power3.out'},0).from(q('.chip'),{opacity:0,y:40,scale:.8,duration:.5,stagger:.15,ease:'back.out(1.8)'},1.0);
 tl.from(q('.hl'),{scaleX:0,transformOrigin:'left center',duration:.9,ease:'power2.inOut'},.4);
 // 기사
 tl.from(q('.win'),{opacity:0,y:140,rotation:2.5,duration:1,ease:'power3.out'},.3).from(q('.badge'),{scale:0,duration:.5,ease:'back.out(2.5)'},1.1);
 tl.from(q('.src'),{opacity:0,y:20,duration:.5},.6).from(q('.ln'),{opacity:0,x:-40,duration:.5,stagger:.22,ease:'power3.out'},.8).from(q('.next'),{opacity:0,y:30,duration:.6},1.4);
 tl.from(q('.next .pl'),{scale:0,duration:.6,ease:'back.out(2)'},1.5);
 tl.from(q('.half'),{scaleX:0,transformOrigin:'right center',duration:.9,ease:'power3.inOut'},.2);
 tl.from(q('.fig'),{opacity:0,scale:.6,duration:.8,stagger:.25,ease:'back.out(1.6)'},.5);
 tl.from(q('.sx .it'),{opacity:0,y:70,duration:.6,stagger:.2,ease:'power3.out'},.7);
 tl.from(q('.sx-flow .line'),{scaleX:0,transformOrigin:'left center',duration:1.2,ease:'power2.inOut'},.4);
 tl.from(q('.strip'),{clipPath:'inset(0 100% 0 0)',duration:.8,ease:'power2.inOut'},1.8);
 // 정리 카드
 const C=q('.card'),ce=CE[k%CE.length],t0=.7;
 if(C.length){
  if(ce==='rise')tl.from(C,{opacity:0,y:90,duration:.7,stagger:.2,ease:'power3.out'},t0);
  if(ce==='zoom')tl.from(C,{opacity:0,scale:.6,duration:.6,stagger:.18,ease:'back.out(1.7)'},t0);
  if(ce==='flip')tl.from(C,{opacity:0,rotationY:90,transformPerspective:900,duration:.8,stagger:.2,ease:'power3.out'},t0);
  if(ce==='split')tl.from(C,{opacity:0,x:i=>(i<(C.length-1)/2?-400:i>(C.length-1)/2?400:0),y:i=>(i===(C.length-1)/2?120:0),duration:.8,ease:'power3.out'},t0);
  if(ce==='stack')tl.from(C,{opacity:0,y:-260,duration:.8,stagger:.2,ease:'bounce.out'},t0);
  if(ce==='build')tl.from(C,{scaleY:0,transformOrigin:'bottom center',duration:.7,stagger:.18,ease:'power3.out'},t0).from(q('.card .pt,.card .num'),{opacity:0,y:20,duration:.4,stagger:.08},t0+.5);
  if(ce==='snap'){const f=document.createElement('div');f.className='flash';s.appendChild(f);tl.from(C,{opacity:0,scale:1.25,duration:.25,stagger:.12,ease:'power4.out'},t0).to(f,{opacity:.5,duration:.06,yoyo:true,repeat:1,onComplete:()=>f.remove()},t0);}
  if(ce==='wipe')tl.from(C,{clipPath:'inset(0 100% 0 0)',duration:.7,stagger:.2,ease:'power2.inOut'},t0);
  tl.from(q('.card .cl'),{scaleX:0,transformOrigin:'left center',duration:.6,stagger:.15},t0+.5);
  tl.to(q('.card.hi'),{scale:1.04,duration:.35,yoyo:true,repeat:1,ease:'power2.inOut'},t0+1.3);
 }
 const K=q('.key'),ke=KE[k%KE.length],t1=C.length?2.1:1.2;
 if(K.length){
  if(ke==='sweep')tl.from(K,{clipPath:'inset(0 100% 0 0)',duration:.8,ease:'power2.inOut'},t1);
  if(ke==='pop')tl.from(K,{opacity:0,scale:.7,duration:.6,ease:'back.out(2)'},t1);
  if(ke==='underline')tl.from(K,{opacity:0,y:40,duration:.6,ease:'power3.out'},t1).from(q('.key b'),{color:'#d6d2c9',duration:.6},t1+.5);
  if(ke==='type')tl.from(K,{opacity:0,duration:.2},t1).from(q('.key .ch'),{opacity:0,duration:.01,stagger:.04},t1+.1);
  tl.from(q('.key .kl'),{scale:0,duration:.4,ease:'back.out(2.5)'},t1+.2);
 }
 // 캡처·설치·프로필·Q&A
 tl.from(q('.phones figure'),{opacity:0,y:120,duration:.7,stagger:.15,ease:'power3.out'},.5);
 tl.from(q('.kq'),{opacity:0,scale:.6,duration:.9,ease:'back.out(1.6)'},.5).from(q('.kcap'),{opacity:0,y:30,duration:.6},1.1);
 tl.from(q('.st'),{opacity:0,x:-80,duration:.6,stagger:.2,ease:'power3.out'},.6).from(q('.qr'),{opacity:0,scale:.7,rotation:-8,duration:.8,ease:'back.out(1.7)'},1.2);
 tl.from(q('.pstats'),{borderColor:'rgba(0,0,0,0)',duration:.6},.6).from(q('.pst'),{opacity:0,y:30,duration:.6,stagger:.15,ease:'power3.out'},.7);
 q('.cnt').forEach(e=>tl.fromTo(e,{innerText:0},{innerText:+e.dataset.to,snap:{innerText:1},duration:1.2,ease:'power2.out'},.8));
 tl.from(q('.ph2'),{opacity:0,y:20,duration:.5,stagger:.1},1.0);
 tl.from(q('.arow,.trow'),{opacity:0,x:60,duration:.45,stagger:.08,ease:'power3.out'},1.1).from(q('.arow .rk'),{scale:0,duration:.4,stagger:.08,ease:'back.out(2.5)'},1.2);
 tl.from(q('.crow'),{opacity:0,x:50,duration:.45,stagger:.12,ease:'power3.out'},1.2);
 tl.from(q('.pcard'),{opacity:0,y:90,duration:.7,stagger:.18,ease:'power3.out'},1.8).fromTo(q('.pcard img'),{scale:1.25},{scale:1,duration:2.5,ease:'power2.out'},1.8);
 tl.from(q('.cs'),{opacity:0,y:30,duration:.7},1.0).from(q('.cn'),{opacity:0,x:40,duration:.7},1.3);
 tl.from(q('.qs'),{opacity:0,y:30,duration:.7},.9);
}
const HTTP=location.protocol.startsWith('http');const S=[...document.querySelectorAll('.s')];S.forEach((s,i)=>{if(s.classList.contains('vid')||s.classList.contains('yt'))return;const d=document.createElement('div');d.className='pg';d.innerHTML=`<b>${i+1}</b> / ${S.length}`;s.appendChild(d);});let k=0;
if(!location.search.includes('preview')){document.body.classList.add('show');
 const fit=()=>{const z=Math.min(innerWidth/1920,innerHeight/1080);S.forEach(s=>s.style.transform=`translate(${(innerWidth-1920*z)/2}px,${(innerHeight-1080*z)/2}px) scale(${z})`)};
 const go=(n,fwd)=>{S.forEach(s=>{s.classList.remove('on');const f=s.querySelector('iframe,video');if(f){f.remove();if(s.dataset.yt)s.querySelector('.poster').style.display='';if(s.dataset.video)s.querySelector('.vposter').style.display='';}});
  k=Math.max(0,Math.min(S.length-1,n));const s=S[k];s.classList.add('on');
  if(s.dataset.yt){if(HTTP){const f=document.createElement('iframe');f.src=`https://www.youtube.com/embed/${s.dataset.yt}?autoplay=1&rel=0&playsinline=1&cc_load_policy=0&iv_load_policy=3&enablejsapi=1&origin=${location.origin}`;f.allow='autoplay; encrypted-media';f.tabIndex=-1;f.className='ytf';s.appendChild(f);const cc=()=>{try{['{"event":"command","func":"unloadModule","args":["captions"]}','{"event":"command","func":"unloadModule","args":["cc"]}','{"event":"command","func":"setOption","args":["captions","track",{}]}'].forEach(m=>f.contentWindow.postMessage(m,'*'))}catch(e){}};f.addEventListener('load',()=>[500,1500,3000,6000,10000].forEach(t=>setTimeout(cc,t)));s.querySelector('.poster').style.display='none';setTimeout(()=>window.focus(),300);}
   else if(fwd)window.open('https://www.youtube.com/watch?v='+s.dataset.yt,'_blank');}
  if(s.dataset.video){const v=document.createElement('video');v.src=s.dataset.video;v.autoplay=true;v.controls=true;s.appendChild(v);s.querySelector('.vposter').style.display='none';}
  play(s,k);
  location.hash=k+1;};
 addEventListener('resize',fit);fit();
 addEventListener('blur',()=>setTimeout(()=>window.focus(),50));
 let NOFS=false;document.addEventListener('fullscreenchange',()=>{if(!document.fullscreenElement)NOFS=true;});
 addEventListener('keydown',e=>{if(e.key==='Escape')NOFS=true;if(!NOFS&&!document.fullscreenElement&&e.key!=='f'&&e.key!=='Escape'){document.documentElement.requestFullscreen().catch(()=>{});}if(['ArrowRight','PageDown',' '].includes(e.key))go(k+1,true);if(['ArrowLeft','PageUp'].includes(e.key))go(k-1,false);if(e.key==='Enter'&&S[k].dataset.yt)window.open('https://www.youtube.com/watch?v='+S[k].dataset.yt,'_blank');if(e.key==='f')document.documentElement.requestFullscreen();if(e.key==='y'&&S[k].dataset.yt)window.open('https://www.youtube.com/watch?v='+S[k].dataset.yt,'_blank');});
 go((parseInt(location.hash.slice(1))||1)-1);}
'''
open(OUT, 'w', encoding='utf-8').write(f'''<!doctype html><html lang="ko"><head><meta charset="utf-8"><title>소방인재개발원 AI 특강 — AI, 일을 맡기다</title>\n<!-- 변경 이력: v.1.10.1 26.12.20 유튜브 장(16·21장)에서 마우스로 재생 막대 앞뒤 감기·일시정지 가능하게(화면 마우스 차단 해제), 마우스 조작 뒤에도 클리커 넘김 유지 / v.1.10.0 26.12.20 설치 QR 앞에 특강 단톡방 QR 장 추가(18장, 가운데 크게), 코코쥬안 유튜브를 기사 바로 뒤로(21장), 연결 서비스 9장을 그 뒤로(22~30장), 총 43장 / v.1.9.1 26.12.20 4장 프로필을 강사 웹사이트 최신본 기준으로: 수상 10건·1위 5건, '이 골목, 소방차가 들어갈 수 있습니까?(119 스마트 진입로 판정)' 1위 추가, 수상 줄 간격 축소 / v.1.9.0 26.12.20 연결 서비스 9장을 PART 2(코코쥬안 기사 뒤, 유튜브 앞)로 옮김, 2-2 이름 '설치·연결하기', PART 3 시연 순서 식당 예약→통신비→AI 영상(3-1~3-3 다시 매김) / v.1.8.2 26.12.20 PART 1~3 소제목에 번호 배지 통일(1-1 Muse·1-2 Dots·2-1 지금 뜨는 AI 비서·2-2 설치·시작하기·3-1~3-4), 목차·파트 표지 번호를 1-1 형식으로, PART 2 항목 2개로 정리 / v.1.8.1 26.12.20 PART 3 시연 장에 3-1·3-2·3-3 번호 배지 / v.1.8.0 26.12.20 PART 1 Aside 3장 삭제, PART 3 맨 앞에 시연 ① AI 영상 만들기 3장 추가(대화 캡처·15초 가로 영상·장면 정리, 캡처 속 계정명 지움), 기존 시연 번호 ②·③으로 / v.1.7.0 26.12.14 설치 안내(QR) 장을 PART 2 정리(20장) 바로 뒤로 옮김(21장), 제목 '지금 바로 설치해 보세요', 목차·PART 2 표지 세 번째 항목 '설치·시작하기' / v.1.6.0 26.12.14 속 빈 큰 글자(01·02·03, Contents., News., Start., Thank you., Profile., Summary.)를 파란 그라데이션으로 채움(위 진하게→아래 흐리게) / v.1.5.4 26.12.14 13장(Dots 정리) 발표 화면에서 밤·아침 문구가 화면 밖으로 밀리던 문제 수정(위치 규칙을 클래스로), 16장 문장 세로 가운데 정렬 방식 변경 / v.1.5.3 26.12.14 사각 장식(강사 고유 마크)을 디자인 시스템 규칙대로 수정: 첫 글자 대각선 왼쪽 위, 크기 글자×0.45, 오른쪽 변 위 25%·아래 변 왼쪽 30% / v.1.5.2 26.12.14 유튜브 자막 기본 끔, ESC 한 번으로 전체화면 완전히 나감(브라우저를 F11 모드 대신 일반 창으로 열고 첫 키에 전체화면, ESC 뒤에는 다시 자동 전체화면 안 함, F키로 다시 전체화면) / v.1.5.1 26.12.14 화이트·블루 밝은 화면으로 전환(연결 서비스 9장 흰 바탕 재제작), 정리 장 7장(10·13·16·20·23·27·30)을 장마다 다른 디자인으로 교체(번호·KEY 상자 제거), 예전 PPT 녹화 장 4장(2·8·11·14)을 HTML 슬라이드로 재제작 / v.1.3.0 26.12.14 PART 2 뉴스를 한국경제TV 「24시간 붙어 있는 AI 비서」 1개로 교체(42장), START.bat 로컬 실행 시 유튜브 슬라이드 안 재생·포인터(PageDown/PageUp)로 넘김, 첫 키 입력 시 전체화면 / v.1.2.1 26.12.10 유튜브 오류 153(파일로 열면 삽입 재생 차단) 대응: 유튜브 장에 들어가면 새 탭에서 자동 재생 / v.1.2.0 26.12.10 설치 안내 QR을 강사 초대 링크로 교체 / v.1.1.0 26.12.08 목차·PART 표지 3장 추가(43장), 쪽 번호(영상 장 제외) / v.1.0.0 26.12.08 최초 완성본 (39장, HyperFrames 방식 GSAP 모션: 제목 3종·카드 8종·KEY 4종·카운트업·사각 장식, 화면 시간 표기 삭제, 유튜브 열기 대체 버튼) --><style>{CSS}</style></head>
<body>{''.join(slides)}<script src="a/gsap.min.js"></script><script>{JS}</script></body></html>''')
print(len(slides), 'slides')
