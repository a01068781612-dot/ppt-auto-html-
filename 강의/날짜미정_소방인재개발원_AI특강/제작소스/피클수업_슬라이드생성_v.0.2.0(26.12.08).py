# 피클 수업 HTML 슬라이드 생성기 (미리보기용 정적 버전)
# 사용: python3 -I deck.py <출력 index.html 경로>
import sys, html

OUT = sys.argv[1]
B = lambda s: s.replace('**', '\x00').split('\x00')


def rich(s):
    parts = s.split('**')
    return ''.join(f'<b>{html.escape(p)}</b>' if i % 2 else html.escape(p) for i, p in enumerate(parts)).replace('\n', '<br>')


slides = []


def old(title, sub):
    slides.append(f'''<section class="s old"><div class="oldbox"><div class="oldtag">예전 PPT 그대로</div>
<div class="oldt">{html.escape(title)}</div><div class="olds">{html.escape(sub)}</div></div></section>''')


def news(lbl, ttl, src, lines, nxt, nsub, img, url):
    ln = ''.join(f'<div class="ln"><i></i><span>{rich(l)}</span></div>' for l in lines)
    slides.append(f'''<section class="s news"><div class="ghost gh">News.</div><div class="lbl">{html.escape(lbl)}</div>
<div class="ttl">{rich(ttl)}</div><div class="src"><b>출처</b>{html.escape(src)}</div><div class="lines">{ln}</div>
<div class="next"><span class="pl"></span><div><b>{html.escape(nxt)}</b><em>{html.escape(nsub)}</em></div></div>
<div class="win"><div class="bar"><i></i><i></i><i></i><div class="url">🔒 {html.escape(url)}</div></div>
<div class="view"><img class="shot" src="{img}"></div><div class="badge">실제 기사</div></div></section>''')


def yt(vid, title, ch, length):
    slides.append(f'''<section class="s yt" data-yt="{vid}"><div class="poster">
<div class="ytbig"></div><div class="ytt">{html.escape(title)}</div><div class="yts">{html.escape(ch)} · {length} · 인터넷 연결 재생</div>
<div class="yturl">youtube.com/watch?v={vid}</div></div></section>''')


def video(src, poster, title, length):
    slides.append(f'''<section class="s vid" data-video="{src}"><img class="vposter" src="{poster}">
<div class="vlabel">🎬 {html.escape(title)} · {length} · 전체화면 재생</div></section>''')


def oldv(n, label=''):
    lb = f'<div class="vlabel">🎬 {html.escape(label)}</div>' if label else '<div class="vlabel old">예전 PPT {n}장</div>'
    slides.append(f'''<section class="s vid" data-video="a/old/s{n}.mp4"><img class="vposter" src="a/old/s{n}.jpg">{lb}</section>''')


def summ(tag, ttl, cards, key, hi=1):
    cs = ''.join(f'''<div class="card{' hi' if i == hi else ''}"><div class="num">{i+1:02d}</div><div class="cl"></div>
<div class="pt">{rich(c)}</div></div>''' for i, c in enumerate(cards))
    slides.append(f'''<section class="s sum"><div class="tag"><b>{html.escape(tag)} · 정리</b></div><div class="ghost gs">Summary.</div>
<div class="sttl">{rich(ttl)}</div><div class="hl"></div><div class="cards">{cs}</div>
<div class="key"><span>KEY</span>{rich(key)}</div></section>''')


def shots(tag, ttl, imgs):
    ph = ''.join(f'<figure><img src="a/{f}"><figcaption>{html.escape(c)}</figcaption></figure>' for f, c in imgs)
    slides.append(f'''<section class="s shots"><div class="tag"><b>{html.escape(tag)}</b></div>
<div class="sttl">{rich(ttl)}</div><div class="phones n{len(imgs)}">{ph}</div></section>''')


def img(src):
    slides.append(f'<section class="s full"><img src="{src}"></section>')


# ---------------- 슬라이드 순서 ----------------
slides.append('''<section class="s cover"><div class="ck">소방인재개발원 AI 특강</div><div class="cd">2026. 12.</div>
<div class="ct"><span class="sqc"></span>AI,<br>일을 맡기다</div><div class="cs">대답하는 AI에서, <b>일하는 AI</b>로</div>
<div class="cn"><em>AI 챔피언(BLACK)</em>김경훈</div></section>''')
oldv(2); oldv(3, '국무회의 인트로 · 2:44'); oldv(4); oldv(5)
oldv(31); oldv(32, 'Muse · 4:24'); oldv(33)
oldv(34); oldv(35, 'Dots 쇼츠 · 0:54'); oldv(36)
oldv(25); oldv(26, 'Aside · 4:13'); oldv(27)
news('PICKLE · 지금 가장 뜨거운 AI 비서', '한 달 만에\n**57만 명**', '한국경제 · 2026. 12. 4',
     ['최저가 검색·맛집 예약·민원까지 **말로 시킵니다**', '네이버·쿠팡은 **차단**에 나섰습니다'],
     '뉴스로 살펴보겠습니다', '한국경제TV · AI 비서 전쟁 ① ②', 'a/art_hk.png', 'hankyung.com/article/2026120406361')
yt('VyXEMgayLWc', '57만명 몰리자 통신공룡 출격…피클 빈틈 공략한다 [AI 비서 전쟁①]', '한국경제TV', '2:55')
yt('uMz3qEbd-P0', '피클 막더니 직접 한다…네카오, 180배 비용에도 참전 [AI 비서 전쟁②]', '한국경제TV', '2:13')
summ('PICKLE', '말 한마디면, **앱이 대신 일합니다**',
     ['한 달 새 **17배**\n57만 명이 씁니다', '통신사 **SKT**도\n뛰어들었습니다', '네이버·카카오도\n**직접 만듭니다**'],
     'AI 비서 **전쟁**이 시작됐습니다')
news('PICKLE · 사용 가이드', '피클,\n**이렇게 시작합니다**', '유튜브 · 코코쥬안',
     ['**가입부터 실전 활용**까지', '10분 영상으로 **한 번에** 봅니다'],
     '영상으로 살펴보겠습니다', '코코쥬안 · 피클 AI 사용법 정리', 'a/store_connect.jpg', 'apps.apple.com · 피클: 나만의 AI 에이전트')
yt('vhqj2-Kk5Rs', '피클 AI 사용법 정리 | 무료 AI 에이전트 대기 없이 가입 & 실전 활용법', '코코쥬안', '10:00')
summ('PICKLE', '설치하고, 연결하고, **말로 시킵니다**',
     ['앱 설치 후\n**가입**', '쓰던 앱을\n**연결**', '말로 **시키고**\n**확인**'],
     '결제·예약 전에는 **반드시 나에게 묻습니다**')
shots('내가 쓰는 피클 ①', '식당 예약 전화, **대신 걸어 줍니다**',
      [('①-1_요청.png', '요청'), ('①-2_재발신.png', '다시 전화'), ('①-3_예약확정.png', '예약 확정'), ('①-4_캘린더제안.png', '캘린더 제안')])
video('a/demo1.mp4', 'a/demo1.jpg', '시연 ① 식당 예약 전화', '3:25')
summ('내가 쓰는 피클 ①', '전화 한 통도 **AI가 대신합니다**',
     ['말로\n**예약을 부탁**', 'AI가\n**직접 통화**', '**일정 등록**까지\n제안'],
     '시키면, **끝까지 챙깁니다**')
shots('내가 쓰는 피클 ②', '요금제 찾기부터 **알림 등록까지**',
      [('②-1_명령.png', '명령'), ('②-2_순위표.png', '순위표'), ('②-4_선택.png', '선택'), ('②-5_통신사확인.png', '통신사 확인'), ('②-8_자동등록.png', '알림 등록')])
video('a/demo2.mp4', 'a/demo2.jpg', '시연 ② 통신비', '3:06')
summ('내가 쓰는 피클 ②', '찾고, 비교하고, **알려 줍니다**',
     ['요금제\n**검색·비교**', '통신사\n**확인**', '**캘린더 알림**\n등록'],
     '가입·개통은 **내가 직접** 합니다')
for i in range(1, 10):
    img(f'a/c{i:02d}.png')
slides.append('''<section class="s inst"><div class="tag"><b>PICKLE · 시작하기</b></div><div class="ghost gs">Start.</div>
<div class="sttl">지금 바로 **시작해 보세요**</div><div class="hl"></div>
<div class="steps"><div class="st"><div class="num">01</div><div class="pt">앱스토어에서<br><b>'피클' 설치</b></div></div>
<div class="st"><div class="num">02</div><div class="pt"><b>나의 피클 → 연결</b><br>쓰던 앱 추가</div></div>
<div class="st"><div class="num">03</div><div class="pt">채팅창에<br><b>말로 시키기</b></div></div></div>
<div class="qr"><img src="a/qr.svg"><span>앱 다운로드</span></div></section>'''.replace('**시작해 보세요**', '<b>시작해 보세요</b>'))
oldv(50, '강사 홍보 영상 · 1:22'); oldv(51)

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
.sttl{position:absolute;left:110px;top:130px;font-size:66px;font-weight:900;letter-spacing:-.03em;white-space:nowrap}.sttl b{color:#ff5a1f;font-weight:900}
.hl{position:absolute;left:110px;top:244px;width:1700px;height:1px;background:#55504c}
.cards{position:absolute;left:110px;top:300px;width:1700px;display:flex;gap:29px}
.card{flex:1;height:470px;background:#1d1a19;border:1.5px solid #3a3533;border-radius:29px;padding:34px 40px;position:relative}
.card.hi{background:#2a2523;border:4px solid #ff5a1f}
.num{font-size:100px;font-weight:900;line-height:1.1;letter-spacing:-.035em}.card.hi .num{color:#ff5a1f}
.cl{height:1px;background:#55504c;margin:30px 0 24px}
.pt{font-size:44px;font-weight:500;color:#a59f98;line-height:1.3}.pt b{color:#f4f4f2;font-weight:800}
.key{position:absolute;left:110px;top:810px;width:1700px;height:120px;border-radius:22px;background:#1d1a19;border:1.5px solid #3a3533;display:flex;align-items:center;gap:30px;padding:0 44px;font-size:44px;font-weight:600;color:#d6d2c9}
.key span{background:#ff5a1f;color:#111;font-size:24px;font-weight:900;letter-spacing:.15em;padding:10px 18px;border-radius:10px}.key b{color:#ff5a1f;font-weight:900}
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
.qr{position:absolute;right:150px;top:360px;display:flex;flex-direction:column;align-items:center;gap:22px}
.qr img{width:420px;height:420px;background:#fff;padding:26px;border-radius:30px}.qr span{font-size:36px;font-weight:800}
'''
JS = '''
const S=[...document.querySelectorAll('.s')];let k=0;
if(!location.search.includes('preview')){document.body.classList.add('show');
 const fit=()=>{const z=Math.min(innerWidth/1920,innerHeight/1080);S.forEach(s=>s.style.transform=`translate(${(innerWidth-1920*z)/2}px,${(innerHeight-1080*z)/2}px) scale(${z})`)};
 const go=n=>{S.forEach(s=>{s.classList.remove('on');const f=s.querySelector('iframe,video');if(f){f.remove();if(s.dataset.yt)s.querySelector('.poster').style.display='';if(s.dataset.video)s.querySelector('.vposter').style.display='';}});
  k=Math.max(0,Math.min(S.length-1,n));const s=S[k];s.classList.add('on');
  if(s.dataset.yt){const f=document.createElement('iframe');f.src=`https://www.youtube.com/embed/${s.dataset.yt}?autoplay=1&rel=0`;f.allow='autoplay; fullscreen';s.appendChild(f);s.querySelector('.poster').style.display='none';}
  if(s.dataset.video){const v=document.createElement('video');v.src=s.dataset.video;v.autoplay=true;v.controls=true;s.appendChild(v);s.querySelector('.vposter').style.display='none';}
  location.hash=k+1;};
 addEventListener('resize',fit);fit();
 addEventListener('keydown',e=>{if(['ArrowRight','PageDown',' '].includes(e.key))go(k+1);if(['ArrowLeft','PageUp'].includes(e.key))go(k-1);if(e.key==='f')document.documentElement.requestFullscreen();});
 go((parseInt(location.hash.slice(1))||1)-1);}
'''
open(OUT, 'w', encoding='utf-8').write(f'''<!doctype html><html lang="ko"><head><meta charset="utf-8"><title>피클 수업</title><style>{CSS}</style></head>
<body>{''.join(slides)}<script>{JS}</script></body></html>''')
print(len(slides), 'slides')
