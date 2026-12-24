#!/bin/bash
# kordoc(npm, v4.26.10)으로 보도자료 hwpx 생성
# 준비: npm i kordoc@4.26.10
#       사진 3장을 p1.jpg·p2.jpg·p3.jpg로 한 폴더에 둔다 (data/out/언론보도의 사진1~3)
# 사용: bash 이스크립트.sh <입력.md> <사진폴더> <출력.hwpx>
set -e
npx kordoc generate "$1" -o "$3" --preset press --image-dir "$2" --font gothic
npx kordoc validate "$3"
python3 "$(dirname "$0")/hwpx그림잘림수정_v.1.0.0(26.12.24).py" "$3" "${3%.hwpx}_fixed.hwpx"
