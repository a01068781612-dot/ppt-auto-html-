# hwpx 그림 잘림 수정: imgClip·imgDim을 원본 픽셀 크기(1px=75 HWPUNIT)로 맞춘다
import sys, zipfile, re, io
from PIL import Image
src, dst = sys.argv[1], sys.argv[2]
zin = zipfile.ZipFile(src)
man = zin.read('Contents/content.hpf').decode()
href = dict(re.findall(r'<opf:item id="([^"]+)" href="(BinData/[^"]+)"', man))
sec = zin.read('Contents/section0.xml').decode()
def fix(m):
    x = m.group(0)
    ref = re.search(r'binaryItemIDRef="([^"]+)"', x).group(1)
    w, h = Image.open(io.BytesIO(zin.read(href[ref]))).size
    W, H = w*75, h*75
    x = re.sub(r'<hp:imgClip [^>]*/>', f'<hp:imgClip left="0" right="{W}" top="0" bottom="{H}"/>', x)
    x = re.sub(r'<hp:imgDim [^>]*/>', f'<hp:imgDim dimwidth="{W}" dimheight="{H}"/>', x)
    print(ref, w, h)
    return x
sec = re.sub(r'<hp:pic .*?</hp:pic>', fix, sec, flags=re.S)
zout = zipfile.ZipFile(dst, 'w')
for it in zin.infolist():
    data = sec.encode() if it.filename == 'Contents/section0.xml' else zin.read(it.filename)
    zout.writestr(it, data, compress_type=zipfile.ZIP_STORED if it.filename == 'mimetype' else zipfile.ZIP_DEFLATED)
zout.close()
