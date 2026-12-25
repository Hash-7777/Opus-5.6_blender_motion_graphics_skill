# Copyright (c) 2026 Seif Hashish. MIT License.
"""Which reading of a line sounds like the rest of the film. In numbers: pitch, how far the melody moves, speed,
brightness, evenness. A line far from the others sounds flat, robotic, or like another speaker.

    python3 scripts/voice_tone.py voice.json landscape voice/raw                 every line against all the others
    python3 scripts/voice_tone.py voice.json landscape voice/raw voice/try       and the readings in a second folder
                                                                                 ("end@11.wav", "end@12.wav"), best first

Write many readings of one line with scripts/voice_words.py (names with @ and a seed). Needs numpy and scipy. The
numbers find the flat ones; the choice between the best two or three is for ears, if there are any at hand.
"""
import json, os, re, sys, wave, numpy as np
from scipy.signal import get_window, medfilt
def load(p):
    w = wave.open(p); x = np.frombuffer(w.readframes(w.getnframes()), '<i2').reshape(-1, w.getnchannels()).mean(1) / 32768; return x, w.getframerate()
def f0(x, sr):
    n = int(.040 * sr); h = int(.010 * sr); win = get_window('hann', n); out, en = [], []
    for i in range(0, len(x) - n, h):
        s = x[i:i + n] * win; e = np.sqrt((s ** 2).mean()); en.append(e); S = np.fft.rfft(s, 2 * n); a = np.fft.irfft(np.abs(S) ** 2)[:n]; a /= a[0] + 1e-12; lo, hi = int(sr / 260), int(sr / 60); k = lo + int(np.argmax(a[lo:hi])); out.append(sr / k if a[k] > .45 else 0)
    en = np.array(en); f = np.array(out); f[en < en.max() * .05] = 0; return medfilt(f, 5), en
def row(p, text):
    x, sr = load(p); f, en = f0(x, sr); v = f[f > 0]; st = 12 * np.log2(v / 100); loud = en > en.max() * .05; talk = loud.sum() * .010; syl = max(1, sum(max(1, len(__import__('re').findall('[aeiouy]+', w.lower().rstrip('e') or w))) for w in text.split())); X = np.abs(np.fft.rfft(x)) ** 2; q = np.fft.rfftfreq(len(x), 1 / sr); hi = 10 * np.log10(X[(q > 3500) & (q < 9000)].sum() / X[(q > 150) & (q < 1200)].sum()); top = 10 * np.log10(X[q > 9000].sum() / X[(q > 150) & (q < 1200)].sum()); step = np.abs(np.diff(st)); le = 20 * np.log10(en[loud] / en.max())
    return dict(mid=np.median(st), span=np.percentile(st, 95) - np.percentile(st, 5), std=st.std(), rate=syl / talk, bright=hi, air=top, even=le.std(), move=step[step < 3].mean(), end=np.median(st[-12:]) - np.median(st))

SAY = ('mid', 'span', 'std', 'rate', 'bright', 'even', 'move')          # what an ear takes for the same person in the same mood
def main():
    if len(sys.argv) < 4: sys.exit(__doc__)
    text = json.load(open(sys.argv[1]))[sys.argv[2]]; d = sys.argv[3]; R = {k: row(f'{d}/{k}.wav', t) for k, t in text.items() if os.path.exists(f'{d}/{k}.wav')}
    K = list(next(iter(R.values()))); mid = {q: np.median([r[q] for r in R.values()]) for q in K}; wide = {q: 1.4826 * np.median([abs(r[q] - mid[q]) for r in R.values()]) + 1e-6 for q in K}          # medians: one bad line may not shift the measure
    far = lambda r: float(np.sqrt(np.mean([min(16, ((r[q] - mid[q]) / wide[q]) ** 2) for q in SAY]))); lively = lambda r: min((r[q] - mid[q]) / wide[q] for q in ('span', 'std', 'move'))
    show = lambda k, r: print(f'{k:8}' + ' '.join(f'{r[q]:7.2f}' for q in K) + f'   far {far(r):4.1f}   ' + ('FLAT ' if lively(r) < -1.5 else '') + ' '.join(f'{q}{(r[q] - mid[q]) / wide[q]:+.1f}' for q in SAY if abs(r[q] - mid[q]) > 1.7 * wide[q]))
    print('line    ' + ' '.join(f'{q:>7}' for q in K)); print('film    ' + ' '.join(f'{mid[q]:7.2f}' for q in K))
    if len(sys.argv) < 5: [show(k, r) for k, r in R.items()]; return
    C = {}; J = json.load(open(sys.argv[5]))[sys.argv[2]] if len(sys.argv) > 5 else {}
    for f in sorted(os.listdir(sys.argv[4])):
        if f.endswith('.wav'): k = f[:-4]; C[k] = row(f'{sys.argv[4]}/{f}', J.get(k) or ' '.join(w[0] for w in json.load(open(f'{sys.argv[4]}/{k}.words.json'))))
    for g in sorted({k.split('@')[0] for k in C}): print(f'-- {g}'); [show(k, C[k]) for k in sorted((k for k in C if k.split('@')[0] == g), key=lambda k: far(C[k]))]
if __name__ == '__main__': main()
