import json,subprocess as sp,numpy as np,cv2,sys
from PIL import Image,ImageDraw,ImageFont
SCR='/home/user/ppt-auto-html-/data/in_1221/녹화_2026_12_21_09_05_52_941.mp4'
DJI='/home/user/ppt-auto-html-/data/in_1221/DJI_20261221090544_0006_D.MP4'
K='/home/user/ppt-auto-html-/data/in_1221/'
KC=[K+'KakaoTalk_20261221_100614454.mp4',K+'KakaoTalk_20261221_100703985.mp4',K+'KakaoTalk_20261221_100708428.mp4',K+'KakaoTalk_20261221_100840488.mp4']
FB='/home/user/ppt-auto-html-/data/out/html/a/Pretendard-Black.otf'
W,H,FPS=1920,1080,30;DJOFF=19.73;BGLEN=300.0
TEST=len(sys.argv)>1
clips=json.load(open('clips.json'))
def F(s):return ImageFont.truetype(FB,s)
def frames(path,ss,n,vf,w,h):
  p=sp.Popen(['ffmpeg','-v','error','-ss',f'{max(ss,0):.3f}','-i',path,'-map','0:v:0','-vf',vf,'-frames:v',str(n),'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=sp.PIPE);last=None
  for _ in range(n):
    b=p.stdout.read(w*h*3)
    if len(b)==w*h*3:last=np.frombuffer(b,np.uint8).reshape(h,w,3).copy()
    yield last
  p.stdout.close();p.wait()
PW,PH=352,264
m=Image.new('L',(PW,PH),0);ImageDraw.Draw(m).rounded_rectangle((0,0,PW-1,PH-1),18,fill=255);PM=np.array(m)[...,None]/255.
m2=Image.new('L',(PW+8,PH+8),0);ImageDraw.Draw(m2).rounded_rectangle((0,0,PW+7,PH+7),22,fill=255);PM2=np.array(m2)[...,None]/255.
PX,PY=1540,788
def pip(f,j):
  r=f[PY-4:PY+PH+4,PX-4:PX+PW+4].astype(float);f[PY-4:PY+PH+4,PX-4:PX+PW+4]=(r*(1-PM2)+255*PM2).astype(np.uint8)
  r=f[PY:PY+PH,PX:PX+PW].astype(float);f[PY:PY+PH,PX:PX+PW]=(r*(1-PM)+j*PM).astype(np.uint8)
INK=(20,24,36);BLUE=(47,107,255);GREEN=(46,204,64)
def card(lines):
  im=Image.new('RGB',(W,H),(246,248,252));d=ImageDraw.Draw(im);y=380
  for t,sz,col in lines:
    f=F(sz);w=d.textlength(t,font=f);d.text(((W-w)/2,y),t,font=f,fill=col);y+=sz+30
  return np.array(im)
def overlay(lines,tag):
  im=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(im)
  d.rounded_rectangle((60,56,60+d.textlength(tag,font=F(36))+48,56+64),16,fill=BLUE+(255,));d.text((84,88),tag,font=F(36),fill='white',anchor='lm')
  y=H/2-len(lines)*70
  for t,col in lines:
    f=F(104);w=d.textlength(t,font=f);d.text(((W-w)/2,y),t,font=f,fill=col,stroke_width=8,stroke_fill=(0,0,0));y+=140
  a=np.array(im).astype(float);return a[...,:3],a[...,3:]/255.
OV={'t1':(['말 한마디로',('시나리오 3개 → 골라서 완성',GREEN)],'AI 영상 만들기'),
    't2':(['15초 영상을',('무료로 한 번에',GREEN)],'예전엔 8초가 최대'),
    't3':(['프롬프트 붙여넣고',('주제만 바꾸면 끝',GREEN)],'따라 해 보기'),
    't5':(['유료 AI 영상은',('30초에 2~3천 원',GREEN)],'비용 비교'),
    'c':(['"오늘 뭐하지?"',('주제 하나로 15초',GREEN)],'수강생 작품'),
    't6':(['하루 사용량은',('새벽 4시에 초기화',GREEN)],'알아 두기'),
    't7':(['실사 영상·홍보 영상도',('말 한마디로',GREEN)],'정리')}
OVC={k:overlay([(x,'white') if isinstance(x,str) else x for x in v[0]],v[1]) for k,v in OV.items()}
def apply(f,k):
  rgb,a=OVC[k];return (f*(1-a)+rgb*a).astype(np.uint8)
def cap(f,t):
  im=Image.fromarray(f);d=ImageDraw.Draw(im);fo=F(64);w=d.textlength(t,font=fo)
  d.rounded_rectangle(((W-w)/2-40,880,(W+w)/2+40,990),24,fill=BLUE);d.text(((W-w)/2,895),t,font=fo,fill='white');return np.array(im)
TITLE=card([('피클로 AI 영상 만들기',120,INK),('말 한마디로 15초 영상',76,BLUE),('소방인재개발원 AI 특강 · 3/3',40,(120,128,140))])
END=card([('피클 AI 강의',56,(120,128,140)),('1편 설치·전화 예약  ·  2편 통신비 줄이기',72,INK),('채널에서 이어 보기',56,BLUE)])
# plan
G=[('gal',KC[0])]
talk=[('talk',a,b,k) for a,b,k in clips]
ci=[i for i,c in enumerate(talk) if c[3]=='c'][0]
plan=[('card',TITLE,3.0),('hook',)]+talk[:ci]+[('gal',KC[0])]+[talk[ci]]+[('gal',KC[1]),('gal',KC[2]),('gal',KC[3])]+talk[ci+1:]+[('card',END,5.0)]
if TEST:plan=plan[:4]+[('gal',KC[0])]
enc=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','medium','-crf','19','-pix_fmt','yuv420p','v.mp4'],stdin=sp.PIPE)
SV=f'fps={FPS},scale={W}:{H}';JV=f'fps={FPS},crop=960:720:560:40,scale={PW}:{PH}'
aud=[];bgpos=0.0
for it in plan:
  if it[0]=='card':
    for _ in range(round(it[2]*FPS)):enc.stdin.write(it[1].tobytes())
    aud.append(['sil',it[2]]);continue
  if it[0]=='hook':
    for idx,pth in enumerate(KC):
      n=round(2.0*FPS)
      for f in frames(pth,4.0,n,SV,W,H):
        enc.stdin.write(cap(f,'이 영상들, 말 한마디로 만들었습니다').tobytes())
      aud.append(['clip',pth,4.0,n/FPS])
    continue
  if it[0]=='gal':
    pth=it[1];d=float(sp.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',pth],capture_output=True,text=True).stdout)
    n=int(d*FPS)-1
    for f in frames(pth,0,n,SV,W,H):enc.stdin.write(f.tobytes())
    aud.append(['clip',pth,0,n/FPS]);continue
  a,b,k=it[1],it[2],it[3];n=round((b-a)*FPS);aud.append(['scr',a,n/FPS])
  bg=frames('bgl.mp4',bgpos%BGLEN,n,f'fps={FPS}',W,H);bgpos+=n/FPS
  dj=frames(DJI,a+DJOFF,n,JV,PW,PH);last=None
  for i in range(n):
    f=next(bg)
    if f is None:f=last if last is not None else np.zeros((H,W,3),np.uint8)
    last=f;f=apply(f.astype(float),k);j=next(dj)
    if j is not None:pip(f,j)
    enc.stdin.write(f.tobytes())
  print('done',a,k,flush=True)
enc.stdin.close();enc.wait();json.dump(aud,open('aud.json','w'))
