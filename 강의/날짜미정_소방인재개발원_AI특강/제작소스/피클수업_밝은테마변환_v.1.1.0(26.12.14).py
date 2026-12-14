import re,sys
src,dst,name=sys.argv[1:4]
T={'green':('#12a150','18,161,80','#0b7a3b','#063d1d'),'orange':('#ff5a1f','255,90,31','#e04a10','#4a1a08'),'blue':('#2f6bff','47,107,255','#1f4fd1','#0b2160')}
A,AR,AD,AX=T[name]
M={'#000':'#ffffff','#0c0b0b':'#e9efeb' if name=='green' else '#eceef2','#151312':'#f6f8f7','#2a2725':'#ffffff',
'#141211':'#ffffff','#2a2523':'#eef1ef','#2a2624':'#d9dfdb','#1d1a19':'#ffffff','#3a3533':'#d9dfdb','#55504c':'#c3ccc7',
'#f4f4f2':'#15201a','#d6d2c9':'#3b4a42','#a59f98':'#6b7a72','#a09a92':'#6b7a72','#8a847e':'#7d8a83','#111':'#ffffff',
'#2a2725':'#ffffff','#444':'#c3ccc7','#e9e6e3':'#15201a','#ff5a1f':A,'#e04a10':AD,'#4a1a08':AX,'#1e2a4a':'#9db0d6','#4b3a5e':'#b9a7d6'}
s=open(src,encoding='utf-8').read()
s=re.sub(r'#[0-9a-fA-F]{3,6}\b',lambda m:M.get(m.group(0).lower(),m.group(0)),s)
s=s.replace('255,90,31',AR).replace('src="a/c0','src="a/L_c0')
s=re.sub(r'rgba\(255,255,255,(\.\d+)\)',lambda m:f'rgba(20,40,30,{float(m.group(1))*0.6:.2f})',s)
extra=f'''<style>
.ghost,.qg,.bigg{{background:linear-gradient(180deg,rgba({AR},.45),rgba({AR},.02));-webkit-background-clip:text;background-clip:text;color:transparent!important;-webkit-text-stroke:0!important}}
.sx-split .rgt b,.sx-bands .bd1 b{{color:#fff;text-decoration:underline;text-underline-offset:10px}}
.sx-flow .strip b{{text-decoration:underline;text-underline-offset:8px}}
.sx-browser .win2{{background:#fff;color:#15201a;border:1.5px solid #d9dfdb;box-shadow:0 30px 60px rgba(20,40,30,.08)}}
.sx-browser .tb{{background:#eef1ef}}.sx-browser .tb span{{background:#fff;color:#7d8a83}}.sx-browser .rows .it{{border-color:#e3e8e5}}
</style></head>'''
s=s.replace('</head>',extra,1)
open(dst,'w',encoding='utf-8').write(s)
