# 보도자료 md(송고본 부분) → hwpx (사진 포함)
# 사용: python3 이스크립트.py <보도자료.md> <사진폴더> <출력.hwpx>
import sys, re
from hwpx import HwpxDocument
md, photo_dir, out = sys.argv[1:4]
s = open(md, encoding='utf-8').read()
title = re.search(r'## 제목 후보\n1\. (.+?)(?: \(추천\))?\n', s).group(1)
body = s.split('## 송고본', 1)[1].split('\n## ', 1)[0].strip()
photos = {'1': '사진1_강의현장.jpg', '2': '사진2_피클소개.jpg', '3': '사진3_교육생AI영상.jpg'}
FONT = '맑은 고딕'
doc = HwpxDocument.new()
def para(runs, align=None, after=8):
    p = doc.add_paragraph('', include_run=False)
    for text, kw in runs:
        p.add_run(text, font=FONT, **kw)
    if align: p.alignment = align
    p.spacing_after_pt = after
    p.line_spacing = 160
    return p
para([(title, dict(bold=True, size=16))], after=6)
for block in body.split('\n\n'):
    b = block.strip()
    if not b: continue
    m = re.match(r'^\*\[사진 (\d) — (.+)\]\*$', b)
    if m:
        img = open(f'{photo_dir}/{photos[m.group(1)]}', 'rb').read()
        doc.add_picture(img, 'jpg', width_mm=150, height_mm=84.4, alignment='CENTER')
        para([(f'▲ {m.group(2)}', dict(size=9, color='#555555'))], align='CENTER', after=12)
        continue
    if b.startswith('> '):
        para([(b[2:], dict(size=11, color='#333333'))], after=12)
        continue
    runs = []
    for i, part in enumerate(re.split(r'\*\*(.+?)\*\*', b)):
        if part: runs.append((part, dict(bold=(i % 2 == 1), size=11)))
    para(runs)
doc.save(out)
print('saved', out)
