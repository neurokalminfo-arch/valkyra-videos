"""Banda sonora del estilo cine mudo: piano de salón algo desafinado + ruido de proyector, sintetizados por código, con la voz encima.
Uso: python3 audio.py episodes/<id> <LEAD>  -> mix_tmp.wav en la carpeta del episodio. Sin samples externos.
"""
import json, os, subprocess, sys
import numpy as np
from scipy.signal import butter, sosfilt

SR = 44100
ep, LEAD = sys.argv[1], float(sys.argv[2])
timing = json.load(open(os.path.join(ep, "timing.json")))
DUR = timing["duration"] + LEAD + 0.3
N = int(DUR * SR)
t = np.arange(N) / SR

def lp(x, f): return sosfilt(butter(2, f, "lowpass", fs=SR, output="sos"), x)
def hz(m): return 440 * 2 ** ((m - 69) / 12)

# acordes (Fmaj7 – Am7 – Dm9 – Bbmaj7), 4 s cada uno
CH = [[45, 52, 57, 60], [41, 48, 57, 60], [43, 50, 55, 59], [40, 47, 56, 59]]
pad = np.zeros(N)
for k in range(int(DUR / 4) + 1):
    st = k * 4.0; ch = CH[k % 4]
    i0, i1 = int(st * SR), min(N, int((st + 4.6) * SR))
    if i0 >= N: break
    tt = np.arange(i1 - i0) / SR
    e = np.minimum(tt / 1.2, 1) * np.minimum(1, np.maximum(0, (4.6 - tt) / 1.0))
    for m in ch:
        f = hz(m)
        pad[i0:i1] += e * np.sin(2 * np.pi * f * tt) * .012
pad = lp(pad, 1800)

# piano: arpegio lento en corcheas de 0,5 s
pia = np.zeros(N)
ARP = [0, 2, 1, 3, 2, 1, 3, 2]
for n in range(int(DUR / .5)):
    st = n * .5; ch = CH[int(st // 4) % 4]; m = ch[ARP[n % 8]] + 12
    i0 = int(st * SR); L = min(N - i0, int(2.2 * SR))
    if L <= 0: break
    tt = np.arange(L) / SR; f = hz(m)
    env = np.minimum(tt / .005, 1) * np.exp(-tt / .7)
    pia[i0:i0 + L] += env * (np.sin(2 * np.pi * f * tt) + np.sin(2 * np.pi * f * 1.004 * tt) * .6 + .3 * np.sin(2 * np.pi * 2 * f * tt) + .12 * np.sin(2 * np.pi * 3 * f * tt)) * .045
pia = lp(pia, 3500)

rngp = np.random.default_rng(3)
proj = lp(rngp.standard_normal(N), 900) * (0.6 + 0.4 * np.sin(2 * np.pi * 24 * t)) * .02
click = np.zeros(N); click[::int(SR / 24)] = .03
music = pad + pia + proj + lp(click, 2000)
fade = np.minimum(1, t / 1.0) * np.minimum(1, (DUR - t) / 1.5)
music *= fade

# voz
vw = os.path.join(ep, "voice_tmp.wav")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", os.path.join(ep, "voice.mp3"), "-ac", "1", "-ar", str(SR), "-f", "f32le", vw], check=True)
v = np.fromfile(vw, dtype=np.float32).astype(np.float64); os.remove(vw)
voice = np.zeros(N); i0 = int(LEAD * SR); m = min(len(v), N - i0); voice[i0:i0 + m] = v[:m]
# la música baja cuando habla la voz
envv = np.convolve(np.abs(voice), np.ones(int(.3 * SR)) / int(.3 * SR), mode="same")
duck = 1 - .45 * np.clip(envv / (envv.max() * .25 + 1e-9), 0, 1)
mix = voice + music * duck * .9
mix /= max(1e-9, np.abs(mix).max()) / .9
out = os.path.join(ep, "mix_tmp.wav")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f64le", "-ar", str(SR), "-ac", "1", "-i", "-", out], input=mix.astype(np.float64).tobytes(), check=True)
print("audio ok", f"{DUR:.1f}s")
