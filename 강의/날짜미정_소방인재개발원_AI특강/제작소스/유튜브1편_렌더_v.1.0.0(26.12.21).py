import json,subprocess as sp,numpy as np,cv2,sys
from PIL import Image,ImageDraw,ImageFont
SCR='/home/user/ppt-auto-html-/data/in_1221/녹화_2026_12_21_09_05_52_941.mp4'
DJI='/home/user/ppt-auto-html-/data/in_1221/DJI_20261221090544_0006_D.MP4'
DEMO='/home/user/ppt-auto-html-/data/out/html/a/demo1.mp4'
FB='/home/user/ppt-auto-html-/data/out/html/a/Pretendard-Black.otf'
W,H,FPS=1920,1080,30
DJOFF=19.73;DOFF=2739.2;DEMO_END=204.4
QR=[(1380,390,1740,750),(1390,852,1730,892)]
TEST=len(sys.argv)>1
clips=json.load(open('clips.json'))
ocr={float(k):v for k,v in json.load(open('ocr.json')).items()}
okeys=np.array(sorted(ocr))
def demo_boxes(lt):
  i=np.searchsorted(okeys,lt);bs=[]
  for j in (i-2,i-1,i,i+1):
    if 0<=j<len(okeys):
      for h in ocr[okeys[j]]:
        if h[4].startswith('2026'):continue
        bs.append(h)
        if h[4].startswith('0507'):bs.append([h[0]+20,h[1]-88,h[0]+360,h[3]-76,'055'])
  if 121.0<=lt<=126.0: bs.append([270,860,720,985,'010'])
  return [(int(b[0])-14,int(b[1])-10,int(b[2])+14,int(b[3])+10) for b in bs]
TPL={k:cv2.imread(f'tpl_{k}.png',0) for k in ('055','055b','0507','050','010')}
def tpl_boxes(f):
  g=cv2.cvtColor(f[:,:1000],cv2.COLOR_RGB2GRAY);out=[]
  for k,v in TPL.items():
    r=cv2.matchTemplate(g,v,cv2.TM_CCOEFF_NORMED);ys,xs=np.where(r>0.75)
    for y,x in zip(ys,xs):out.append((int(x)-10,int(y)-8,int(x)+v.shape[1]+10,int(y)+v.shape[0]+8))
  return out
def F(s):return ImageFont.truetype(FB,s)
def reader(path,ss,n,vf):
  p=sp.Popen(['ffmpeg','-v','error','-ss',f'{max(ss,0):.3f}','-i',path,'-map','0:v:0','-vf',vf,'-frames:v',str(n),'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=sp.PIPE)
  return p
def frames(path,ss,n,vf,w,h):
  p=reader(path,ss,n,vf);last=None
  for _ in range(n):
    b=p.stdout.read(w*h*3)
    if len(b)==w*h*3:last=np.frombuffer(b,np.uint8).reshape(h,w,3).copy()
    yield last
  p.stdout.close();p.wait()
# PiP mask
PW,PH=352,264
m=Image.new('L',(PW,PH),0);ImageDraw.Draw(m).rounded_rectangle((0,0,PW-1,PH-1),18,fill=255);PM=np.array(m)[...,None]/255.
m2=Image.new('L',(PW+8,PH+8),0);ImageDraw.Draw(m2).rounded_rectangle((0,0,PW+7,PH+7),22,fill=255);PM2=np.array(m2)[...,None]/255.
PX,PY=1540,788
def pip(f,j):
  r=f[PY-4:PY+PH+4,PX-4:PX+PW+4].astype(float);r=r*(1-PM2)+255*PM2;f[PY-4:PY+PH+4,PX-4:PX+PW+4]=r.astype(np.uint8)
  r=f[PY:PY+PH,PX:PX+PW].astype(float);f[PY:PY+PH,PX:PX+PW]=(r*(1-PM)+j*PM).astype(np.uint8)
def blur(f,rects):
  for x0,y0,x1,y1 in rects:
    x0,y0=max(x0,0),max(y0,0);x1,y1=min(x1,W),min(y1,H)
    if x1>x0 and y1>y0:f[y0:y1,x0:x1]=cv2.GaussianBlur(f[y0:y1,x0:x1],(0,0),14)
def card(lines):
  im=Image.new('RGB',(W,H),(246,248,252));d=ImageDraw.Draw(im);y=380
  for t,sz,col in lines:
    f=F(sz);w=d.textlength(t,font=f);d.text(((W-w)/2,y),t,font=f,fill=col);y+=sz+30
  return np.array(im)
def cap(f,t):
  im=Image.fromarray(f);d=ImageDraw.Draw(im);fo=F(64);w=d.textlength(t,font=fo)
  d.rounded_rectangle(((W-w)/2-40,880,(W+w)/2+40,990),24,fill=(47,107,255));d.text(((W-w)/2,895),t,font=fo,fill='white');return np.array(im)
INK=(20,24,36);BLUE=(47,107,255)
TITLE=card([('피클 AI 사용법',120,INK),('설치부터 식당 예약 전화까지',76,BLUE),('소방인재개발원 AI 특강 · 1/3',40,(120,128,140))])
END=card([('다음 편',56,(120,128,140)),('피클로 통신비 줄이기',100,INK),('요금제 검색·비교·알림 등록',60,BLUE)])
HOOK=(2821.7,2832.0)
plan=[('card',TITLE,3.0),('hook',HOOK[0],HOOK[1])]+[('clip',a,b,k) for a,b,k in clips]+[('card',END,5.0)]
if TEST: plan=[plan[0],plan[1],plan[2]]+[p for p in plan if p[0]=='clip' and p[3]=='demo'][:1]
enc=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','medium','-crf','19','-pix_fmt','yuv420p','v.mp4'],stdin=sp.PIPE)
aud=[]
SV=f'fps={FPS},scale={W}:{H}';JV=f'fps={FPS},crop=960:720:560:40,scale={PW}:{PH}'
for it in plan:
  if it[0]=='card':
    n=round(it[2]*FPS)
    for _ in range(n):enc.stdin.write(it[1].tobytes())
    aud.append(('sil',it[2]));continue
  a,b=it[1],it[2];k=it[3] if it[0]=='clip' else 'hook'
  n=round((b-a)*FPS);aud.append(('a',a,n/FPS))
  usedemo=k in('demo','hook')
  src=frames(DEMO,a-DOFF,n,SV,W,H) if usedemo else frames(SCR,a,n,SV,W,H)
  dj=frames(DJI,a+DJOFF,n,JV,PW,PH) if k in('inst','p3','demo','sum') else None
  for i in range(n):
    t=a+i/FPS;f=next(src)
    if f is None:f=np.zeros((H,W,3),np.uint8)
    f=f.copy()
    if usedemo:blur(f,demo_boxes(min(t-DOFF,DEMO_END))+tpl_boxes(f))
    if k=='inst':blur(f,QR)
    if dj is not None:
      j=next(dj)
      if j is not None:pip(f,j)
    if k=='hook':f=cap(f,'AI가 식당에 전화를 대신 겁니다')
    enc.stdin.write(f.tobytes())
  for _ in (src,dj):
    if _ is not None:_.close()
  print('done',it[0],a,k,flush=True)
enc.stdin.close();enc.wait()
json.dump(aud,open('aud.json','w'))
