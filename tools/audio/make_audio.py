"""Syntéza hudby a zvuků (numpy) -> wav -> ogg přes ffmpeg. Výstup: audio/music/*.ogg, audio/sfx/*.ogg"""
import numpy as np, wave, subprocess, os, sys
SR = 32000
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'audio')
rng = np.random.default_rng(7)
def hz(m): return 440.0 * 2 ** ((m - 69) / 12)
def env(n, a=.005, d=.3, s=0.0):
    t = np.arange(n) / SR
    e = np.minimum(t / max(a, 1e-4), 1) * (s + (1 - s) * np.exp(-t / d))
    return e
def pluck(m, dur, vol=1.0):
    n = int(dur * SR); f = hz(m); N = int(SR / f)
    buf = rng.uniform(-1, 1, N) * 0.8; out = np.zeros(n)
    for i in range(n):
        out[i] = buf[i % N]; buf[i % N] = .5 * (buf[i % N] + buf[(i + 1) % N]) * .996
    return out * vol * env(n, .002, dur)
def pad(m, dur, vol=1.0, bright=.3):
    n = int(dur * SR); t = np.arange(n) / SR; f = hz(m)
    w = sum(np.sin(2 * np.pi * f * k * t + k) * (bright ** (k - 1)) / k for k in range(1, 5))
    vib = 1 + .003 * np.sin(2 * np.pi * 5 * t)
    w = sum(np.sin(2 * np.pi * f * k * t * vib) * (bright ** (k - 1)) for k in range(1, 5))
    a = min(.25, dur / 3); e = np.minimum(t / a, 1) * np.minimum((dur - t) / a, 1)
    return w * e * vol * .4
def bell(m, dur, vol=1.0):
    n = int(dur * SR); t = np.arange(n) / SR; f = hz(m)
    w = np.sin(2 * np.pi * f * t) + .4 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 6) + .2 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 12)
    return w * env(n, .002, dur / 3) * vol * .5
def bass(m, dur, vol=1.0):
    n = int(dur * SR); t = np.arange(n) / SR; f = hz(m)
    return (np.sin(2 * np.pi * f * t) + .3 * np.sin(2 * np.pi * 2 * f * t)) * env(n, .004, dur * .6) * vol * .6
def reed(m, dur, vol=1.0):   # harmonika / akordeon
    n = int(dur * SR); t = np.arange(n) / SR; f = hz(m)
    w = np.sign(np.sin(2 * np.pi * f * t)) * .25 + np.sin(2 * np.pi * f * 1.004 * t) * .5 + np.sin(2 * np.pi * 2 * f * t) * .3
    a = .04; e = np.minimum(t / a, 1) * np.minimum((dur - t) / .06, 1)
    return w * e * vol * .3
def mix(tr, length):
    out = np.zeros(int(length * SR) + SR * 4)
    for start, sig in tr:
        i = int(start * SR); out[i:i + len(sig)] += sig[:len(out) - i]
    return out
def reverb(x, wet=.25):
    out = x.copy()
    for d, g in ((.083, .35), (.137, .28), (.211, .2), (.317, .14)):
        k = int(d * SR); out[k:] += x[:-k] * g * wet * 4
    return out
def loop_fix(x, length):
    n = int(length * SR); body = x[:n].copy(); tail = x[n:n + SR * 3]
    body[:len(tail)] += tail[:len(body)]       # přetečení ocasu zpět na začátek -> bezešvá smyčka
    return body
def save(name, x, sub='music', fade=False):
    x = x / (np.abs(x).max() + 1e-9) * .85
    if fade:
        k = int(.01 * SR); x[:k] *= np.linspace(0, 1, k); x[-k:] *= np.linspace(1, 0, k)
    p = os.path.join(ROOT, sub); os.makedirs(p, exist_ok=True)
    wav = f'/tmp/{name}.wav'
    with wave.open(wav, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype('<i2').tobytes())
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', wav, '-c:a', 'libvorbis', '-q:a', '3', os.path.join(p, name + '.ogg')], check=True)

# ---------- farma: pomalý valčík v C dur
def farma():
    bpm = 84; beat = 60 / bpm; bars = 16; L = bars * 3 * beat
    ch = [(48, (60, 64, 67)), (53, (60, 65, 69)), (48, (60, 64, 67)), (55, (62, 67, 71))]  # C F C G
    ch2 = [(45, (60, 64, 69)), (50, (62, 65, 69)), (43, (59, 62, 67)), (48, (60, 64, 67))]  # Am Dm G C
    mel = [[72, 74, 76, 72, 71, 72, 69, 67], [72, 76, 79, 77, 76, 74, 72, 71]]
    tr = []
    for b in range(bars):
        bt = b * 3 * beat; r, tri = (ch if (b // 4) % 2 == 0 else ch2)[b % 4]
        tr.append((bt, bass(r, beat * .9, .9)))
        for k in (1, 2):
            for nt in tri: tr.append((bt + k * beat, pluck(nt - 12 + 12, beat * .9, .3)))
        tr.append((bt, pad(tri[0] - 12, 3 * beat, .4)))
        mp = mel[(b // 4) % 2] if b % 4 < 2 else None
        if (b // 4) % 2 == 1 or b % 8 < 4:
            seq = [72, 76, 74, 72, 79, 76] if b % 2 == 0 else [77, 74, 72, 71, 74, 67]
            for j, nt in enumerate(seq): tr.append((bt + j * beat * .5, bell(nt, beat * 1.2, .45)))
    return loop_fix(reverb(mix(tr, L)), L)
# ---------- interiér: pomalá hrací skříňka v a-moll
def interier():
    bpm = 66; beat = 60 / bpm; bars = 16; L = bars * 4 * beat
    prog = [(45, (57, 60, 64)), (41, (57, 60, 65)), (43, (55, 59, 62)), (40, (56, 59, 64))]
    arp = [0, 1, 2, 1, 2, 1, 2, 1]
    mel = {0: [76, 72, 74, 76], 1: [77, 76, 72, 69], 2: [79, 77, 76, 74], 3: [76, 75, 76, 71]}
    tr = []
    for b in range(bars):
        bt = b * 4 * beat; r, tri = prog[b % 4]
        tr.append((bt, bass(r, beat * 3, .8))); tr.append((bt, pad(tri[0] - 12, 4 * beat, .35, .2)))
        for j, a in enumerate(arp): tr.append((bt + j * beat * .5, bell(tri[a] + 12, beat * 1.5, .3)))
        if b % 8 >= 2:
            for j, nt in enumerate(mel[b % 4]): tr.append((bt + j * beat, pluck(nt, beat * 1.9, .5)))
    return loop_fix(reverb(mix(tr, L), .4), L)
# ---------- sněm: napjatý ostinát
def snem():
    bpm = 100; beat = 60 / bpm; bars = 16; L = bars * 4 * beat; tr = []
    roots = [38, 38, 41, 36]
    for b in range(bars):
        bt = b * 4 * beat; r = roots[b % 4]
        tr.append((bt, pad(r, 4 * beat, .7, .5)))
        for j in range(8): tr.append((bt + j * beat * .5, bass(r + (12 if j % 4 == 3 else 0), beat * .4, .8 if j % 2 == 0 else .45)))
        if b % 4 >= 2:
            for j, nt in enumerate([62, 65, 69, 68]): tr.append((bt + j * beat, reed(nt + 12 * (b % 2), beat * .9, .8)))
        tr.append((bt + 3.5 * beat, pluck(r + 24, beat * .5, .7)))
    return loop_fix(reverb(mix(tr, L), .2), L)
# ---------- honička: rychlá polka
def honicka():
    bpm = 150; beat = 60 / bpm; bars = 16; L = bars * 2 * beat; tr = []
    prog = [(45, (60, 64, 69)), (45, (60, 64, 69)), (40, (59, 64, 68)), (45, (60, 64, 69)), (50, (62, 65, 69)), (45, (60, 64, 69)), (40, (59, 64, 68)), (45, (60, 64, 69))]
    mel = [72, 71, 69, 71, 72, 76, 74, 72, 71, 69, 68, 71, 69, 0, 0, 0]
    for b in range(bars):
        bt = b * 2 * beat; r, tri = prog[b % 8]
        tr.append((bt, bass(r, beat * .8, 1)))
        tr.append((bt + beat, bass(r + 7, beat * .8, .8)))
        for nt in tri: tr.append((bt + beat * .5, pluck(nt, beat * .4, .35))); tr.append((bt + beat * 1.5, pluck(nt, beat * .4, .35)))
        m = mel[b % 16]
        if m: tr.append((bt, reed(m, beat * .9, .9))); tr.append((bt + beat, reed(m + (2 if b % 2 else -2), beat * .9, .8)))
    return loop_fix(reverb(mix(tr, L), .12), L)

# ---------- SFX
def noise(n): return rng.uniform(-1, 1, n)
def sfx_shot():
    n = int(.35 * SR); t = np.arange(n) / SR
    return (noise(n) * np.exp(-t * 28) * .9 + np.sin(2 * np.pi * (180 - 300 * t) * t) * np.exp(-t * 14))
def sfx_hit():
    n = int(.3 * SR); t = np.arange(n) / SR
    return noise(n) * np.exp(-t * 20) * .6 + np.sin(2 * np.pi * 520 * t) * np.exp(-t * 18) * .7
def sfx_metal():
    n = int(.5 * SR); t = np.arange(n) / SR
    return sum(np.sin(2 * np.pi * f * t) for f in (780, 1230, 1870)) * np.exp(-t * 12) * .4 + noise(n) * np.exp(-t * 40) * .3
def sfx_reload():
    n = int(.55 * SR); t = np.arange(n) / SR; x = np.zeros(n)
    for s in (0, .18, .4):
        i = int(s * SR); k = int(.04 * SR); x[i:i + k] += noise(k) * np.exp(-np.arange(k) / (SR * .008)) * .8
    return x + np.sin(2 * np.pi * 900 * t) * np.exp(-((t - .4) * 90) ** 2) * .3
def sfx_empty():
    n = int(.1 * SR); t = np.arange(n) / SR
    return noise(n) * np.exp(-t * 60) * .5
def sfx_crow():
    n = int(.5 * SR); t = np.arange(n) / SR
    f = 600 - 200 * t; w = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * .5 + noise(n) * .2
    return w * np.sin(np.pi * np.minimum(t / .5, 1)) * .8
def sfx_tractor():
    d = 1.0; n = int(d * SR); t = np.arange(n) / SR
    pulse = (np.sin(2 * np.pi * 14 * t) > .3).astype(float)
    return (np.sin(2 * np.pi * 55 * t) + .5 * np.sin(2 * np.pi * 110 * t + 1)) * (.55 + .45 * pulse) * .7 + noise(n) * .08
def sfx_win():
    tr = [(i * .13, bell(m, 1.2, .8)) for i, m in enumerate((72, 76, 79, 84))]
    return mix(tr, 1.6)[:int(2.2 * SR)]
def sfx_lose():
    tr = [(i * .25, reed(m, .5, .9)) for i, m in enumerate((67, 64, 60, 55))]
    return mix(tr, 1.2)[:int(1.8 * SR)]
def sfx_click():
    n = int(.05 * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * 1200 * t) * np.exp(-t * 90) * .6

if __name__ == '__main__':
    for f in (farma, interier, snem, honicka): save(f.__name__, f()); print(f.__name__)
    for f in (sfx_shot, sfx_hit, sfx_metal, sfx_reload, sfx_empty, sfx_crow, sfx_tractor, sfx_win, sfx_lose, sfx_click): save(f.__name__[4:], f(), 'sfx', True); print(f.__name__)
