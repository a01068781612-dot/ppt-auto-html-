#!/usr/bin/env python3
"""드라이브 음성_bgm 플레이리스트에서 곡을 잘라 브이로그 BGM 한 줄로 이어 붙인다 (08 VLOG 확정 조합).
훅·타이틀 = Party in the U.S.A. 후렴 / 출발~피클 = Price Tag(인트로부터) / 실습~끝 = Party in the U.S.A. 후렴 드롭
사용: python3 이스크립트.py <플레이리스트.mp3> <출력.wav> <본편길이초> <타이틀끝초> <드롭초>"""
import sys, subprocess, numpy as np, soundfile as sf
SRC, OUT = sys.argv[1:3]; END, T1, DROP = map(float, sys.argv[3:6]); SR = 48000
PRICE, PARTY_CH = 1132.0, 5215.9          # 플레이리스트 위치(초) — 가사로 확인
def cut(ss, dur):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{ss:.3f}", "-t", f"{dur:.3f}", "-i", SRC, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64)
mix = np.zeros((int((END + 1) * SR), 2))
def put(at, y, fin=.05, fout=.5):
    y = y.copy(); a, b = int(fin * SR), int(fout * SR); y[:a] *= np.linspace(0, 1, a)[:, None]; y[-b:] *= np.linspace(1, 0, b)[:, None]
    i = int(at * SR); n = min(len(y), len(mix) - i); mix[i:i + n] += y[:n]
put(0, cut(PARTY_CH - 2.0, T1 + .4), .3, .4)
put(T1, cut(PRICE, DROP - T1 + .3), .3, .3)
put(DROP, cut(PARTY_CH, END - DROP + 1), .05, 1.5)
sf.write(OUT, mix, SR); print(OUT)
