# Copyright (c) 2026 Seif Hashish. MIT License.
"""Narration with word timings, so on-screen words land exactly when they are said.

    python3 scripts/voice_words.py voice.json landscape out/voice-landscape

voice.json, for this script:

    {"engine": "ming", "voice": "US_Emma", "seed": 7, "use": "the 2.0 launch film",
     "say_as": {"Qi": "chee"},
     "landscape": {"hook": "Ten AI apps. Ten tabs.", ...}, "vertical": {...}}

Engines ("engine"):
  ming        Ming 3.0 TTS 0.5B (Ant Group, MIT), 44.1 kHz. A built-in "voice" (US_Emma, US_James,
              US_Stella, UK_Charlotte, UK_George) or a voice from the bank ("ref"). Takes small human
              sounds in the text: [Breathing], [Sigh], [Laughter], [Uhm], [Surprise-oh]. English,
              German, French, Spanish, Chinese, Japanese and Korean. Write figures as words.
  voxcpm      VoxCPM2 (OpenBMB, Apache 2.0), 48 kHz, thirty languages with Arabic among them. A
              voice from the bank ("ref"); "direction" may steer it ("quicker, smiling");
              "steps" (10) may go up to 20 for a cleaner line that takes longer.
  kokoro      Kokoro-82M (Apache 2.0) through kokoro-onnx, with "voice" (af_heart, af_bella,
              am_michael...) and "speed". Set KOKORO_DIR to the folder holding .venv/ and the
              model files. Quick (seconds a line); one reading per text.
  chatterbox  (the default, for the films made with it) Chatterbox (MIT). Its makers retired it in
              2026; use one of the first two for a new film. Set CHATTERBOX_DIR.

ming and voxcpm run on the graphics chip of an Apple computer through mlx-audio: set FILM_VOICES_DIR
to the folder holding venv/ (mlx-audio installed) and hf/ (the models). The person approves that
install first (about 6 GB). They need about 4 to 5 GB of free memory: never run one beside a render.

"ref" names a voice in the bank (scripts/voice_bank.py): a made-up one, the person's own, or someone's
who agreed. Nothing is copied without the permission on record; for someone else's voice "use" must be
the use they agreed to. A voice whose read was chosen (voice_bank.py choose) needs only "ref".

Each sentence is generated on its own, so its intonation is whole, and the sentences are joined with
short pauses ("pauses": [after a full stop, after anything else], in seconds). "whole": true reads
each line in one breath instead, as a person talks: the better choice for a narrator telling
something, with one thought to a line. Within a sentence, words are timed by
their syllables between the pauses actually heard in the audio, then snapped to
the nearest quiet dip. Writes <key>.wav (48 kHz mono), <key>.words.json
([[word, start, end], ...] in seconds from the clip start, written as the text
shows them, not as respelled for the voice) and lengths.json.

On macOS 26 or later the clip is then listened to with the computer's own speech recognition
(scripts/hear.swift): words get the times they are really said at, and a line whose words came out
wrong is named, so it can be read again with another "seed" or respelled in "say_as".

A line that sounds flat or robotic beside the others: write it many times under names like "end@11",
"end@12" (the number is that reading's own seed), and let scripts/voice_tone.py say which reading has
the melody, the height and the speed of the rest of the film.
"""
import difflib, json, os, re, subprocess, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import voice_bank

CHATTERBOX = r'''
import json, sys, re, wave, os, numpy as np, torch, torchaudio
from chatterbox.tts import ChatterboxTTS
spec = json.loads(sys.stdin.read())
dev = os.environ.get("CHATTERBOX_DEVICE", "cpu")   # on an 8 GB M2 the processor ran 2 to 4 times faster than the GPU
m = ChatterboxTTS.from_pretrained(device=dev)
SR = 48000
TAKES = spec.get("takes", 2)
def say(text, take, k):
    torch.manual_seed(spec.get("seed", 7) + 101 * take + k)
    w = m.generate(text, exaggeration=spec.get("exaggeration", 0.45), cfg_weight=spec.get("cfg", 0.4),
                   **({"audio_prompt_path": spec["ref"]} if spec.get("ref") else {}))
    return torchaudio.functional.resample(w, m.sr, SR)[0].cpu().numpy().astype(np.float64)
'''

MLX = r'''
import json, sys, re, wave, os, numpy as np, mlx.core as mx
from mlx_audio.tts.utils import load_model
from scipy.signal import resample_poly
from math import gcd
spec = json.loads(sys.stdin.read())
MING = spec["engine"] == "ming"
m = load_model("mlx-community/Ming-3.0-tts-0.5B-bf16" if MING else "mlx-community/VoxCPM2-4bit")
SR = 48000
TAKES = spec.get("takes", 3)
def say(text, take, k):
    mx.random.seed(spec.get("seed", 7) + 101 * take + k)
    kw = {}
    if spec.get("clip"):
        kw = dict(ref_audio=spec["clip"], ref_text=spec["clip_text"]) if MING else dict(prompt_audio=spec["clip"], prompt_text=spec["clip_text"], ref_audio=spec["clip"])
        if not MING and spec.get("direction"): kw = dict(ref_audio=spec["clip"], instruct=spec["direction"])
        if not MING: kw["inference_timesteps"] = spec.get("steps", 10)
    elif MING: kw = dict(voice=spec.get("voice", "US_Emma"))
    r = list(m.generate(text=text, **kw)); x = np.concatenate([np.array(q.audio, dtype=np.float64).reshape(-1) for q in r]); sr = r[0].sample_rate; mx.clear_cache()
    g = gcd(SR, sr); return resample_poly(x, SR // g, sr // g) if sr != SR else x
'''

KOKORO = r'''
import json, sys, re, wave, os, numpy as np
from kokoro_onnx import Kokoro
spec = json.loads(sys.stdin.read())
home = os.environ["KOKORO_DIR"]
kk = Kokoro(f"{home}/kokoro-v1.0.onnx", f"{home}/voices-v1.0.bin")
SR = 48000
TAKES = 1   # the same text always reads the same way
def say(text, take, k):
    s, sr = kk.create(text, voice=spec.get("voice", "af_heart"), speed=spec.get("speed", 1.0), lang=spec.get("lang", "en-us"))
    # twice the model's rate, by padding the spectrum: no aliasing, no softening
    X = np.fft.rfft(s.astype(np.float64)); n = len(s) * 2
    return np.fft.irfft(np.concatenate([X, np.zeros(n // 2 + 1 - len(X))]), n) * 2
'''

BODY = r'''

def syl(w):
    w = re.sub(r"[^a-z]", "", w.lower())
    if not w: return 1
    n = len(re.findall(r"[aeiouy]+", w)) - (1 if w.endswith("e") and not w.endswith("le") and len(w) > 2 else 0)
    return max(1, n) + (len(re.sub(r"[^0-9]", "", w)))

def env(x, hop):
    k = len(x) // hop
    return np.sqrt(np.mean(x[: k * hop].reshape(k, hop) ** 2, axis=1) + 1e-12)

def trim(x):
    e = env(x, 240); thr = e.max() * 0.03; on = np.where(e > thr)[0]
    if not len(on): return x
    a = max(0, on[0] * 240 - 960); b = min(len(x), (on[-1] + 1) * 240 + 2400)
    return x[a:b]

def gaps(x, min_len=0.09):
    """Pauses inside a sentence: stretches quieter than 4% of the peak for at least min_len."""
    hop = 480; e = env(x, hop); q = e < e.max() * 0.04
    out, i = [], 0
    while i < len(q):
        if q[i]:
            j = i
            while j < len(q) and q[j]: j += 1
            if (j - i) * hop / SR >= min_len and i > 0 and j < len(q): out.append(((i * hop) / SR, (j * hop) / SR))
            i = j
        else: i += 1
    return out

def dips(x):
    hop = 240; e = env(x, hop); s = np.convolve(e, np.ones(5) / 5, mode="same")
    return [(k * hop) / SR for k in range(2, len(s) - 2) if s[k] <= s[k - 1] and s[k] <= s[k + 1] and s[k] < s.max() * 0.25]

def time_words(x, shown, said):
    """shown: the words as written; said: the same sentence as respelled for the voice."""
    dur = len(x) / SR
    parts = [p for p in re.split(r"(?<=[,;:—-])\s+", shown) if p.strip()]
    ps = gaps(x)
    if len(ps) >= len(parts) - 1 and len(parts) > 1:
        ps = sorted(sorted(ps, key=lambda g: g[0] - g[1])[: len(parts) - 1])
        spans, a = [], 0.0
        for g in ps: spans.append((a, g[0])); a = g[1]
        spans.append((a, dur))
    else:
        parts, spans = [shown], [(0.0, dur)]
    D = dips(x); out = []
    for part, (a, b) in zip(parts, spans):
        ws = part.split(); wt = [0.5 + syl(w) for w in ws]; tot = sum(wt); t = a
        bounds = [a]
        for w in wt[:-1]:
            t += (b - a) * w / tot
            near = [d for d in D if abs(d - t) < 0.12 and bounds[-1] + 0.08 < d < b - 0.08]
            bounds.append(min(near, key=lambda d: abs(d - t)) if near else t)
        bounds.append(b)
        for k, w in enumerate(ws): out.append([w, round(bounds[k], 3), round(bounds[k + 1], 3)])
    return out

SEED = spec.get("seed", 7)
for job in spec["jobs"]:
    spec["seed"] = job.get("seed", SEED)
    clips, words, t = [], [], 0.0
    for k, (shown, said) in enumerate(job["sentences"]):
        best = None
        for take in range(TAKES):
            y = trim(say(said, take, k))
            # a take far longer than the words need has stalled or hummed; keep the most natural length
            want = spec.get("pace", 0.27) * sum(syl(v) for v in shown.split()) + 0.2   # seconds a calm narrator takes
            score = abs(len(y) / SR - want) / want
            if best is None or score < best[0]: best = (score, y)
            if score < 0.18: break   # a calm, natural length: keep it
        y = best[1]
        P = spec.get("pauses", [0.34, 0.18])   # after a full stop, after anything else
        if k: pad = P[0] if job["sentences"][k - 1][0].rstrip()[-1:] in ".?!" else P[1]; clips.append(np.zeros(int(pad * SR))); t += pad
        for wd in time_words(y, shown, said): words.append([wd[0], round(wd[1] + t, 3), round(wd[2] + t, 3)])
        clips.append(y); t += len(y) / SR
    x = np.concatenate(clips); x = x / max(1e-6, np.abs(x).max()) * 0.89
    with wave.open(job["path"] + ".wav", "wb") as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((x * 32767).astype("<i2").tobytes())
    json.dump(words, open(job["path"] + ".words.json", "w"))
    print(job["path"].split("/")[-1], round(len(x) / SR, 2), flush=True)
'''


def spoken(text, say_as):
    for word, said in sorted(say_as.items(), key=lambda kv: -len(kv[0])):
        text = re.sub(r'(?<![\w.])' + re.escape(word) + r'(?![\w])', said, text)
    return text


def sentences(text):
    return [s for s in re.split(r'(?<=[.?!])\s+', text.strip()) if s]


SOUND = re.compile(r'\s*\[[A-Za-z-]+\]\s*')   # [Sigh] and the like: performed, never shown


def plain(w): return re.sub(r"[^a-z0-9]", "", w.lower())


def listen(out, lines, say_as):
    """Hears each clip, takes the real time of every word it can match, and names lines said wrongly."""
    for key, text in lines.items():
        h = voice_bank.hear(os.path.join(out, key + '.wav'))
        if not h: print('the words were not checked: this computer cannot listen (needs macOS 26 or later)'); return
        p = os.path.join(out, key + '.words.json'); shown = json.load(open(p)); want = [plain(spoken(w[0], say_as)) for w in shown]; got = [plain(w[0]) for w in h['words']]
        for a, b, n in difflib.SequenceMatcher(None, want, got, autojunk=False).get_matching_blocks():
            for i in range(n): shown[a + i][1:] = h['words'][b + i][1:]
        for i in range(1, len(shown)): shown[i][1] = max(shown[i][1], shown[i - 1][1]); shown[i][2] = max(shown[i][2], shown[i][1])
        json.dump(shown, open(p, 'w')); a, b = ''.join(want), ''.join(got); like = difflib.SequenceMatcher(None, a, b, autojunk=False).ratio()
        print(f'{key}: ' + ('said as written' if like > 0.93 else f'CHECK THIS ONE, heard: {h["text"]}'))


def main():
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    spec_path, fmt, out = sys.argv[1:]
    spec = json.load(open(spec_path))
    if spec.get('ref'):
        folder, who = voice_bank.allowed(spec['ref'], spec.get('use')); read = who.get('read', {})
        if spec.get('engine', read.get('engine')) == read.get('engine'): spec = {**read, **spec}      # the read chosen for this voice, unless the film says otherwise
    engine = spec.get('engine', 'chatterbox')
    extra = {}
    if engine in ('ming', 'voxcpm'):
        home = os.environ.get('FILM_VOICES_DIR', '')
        python = os.path.join(home, 'venv', 'bin', 'python'); code = MLX + BODY
        if not os.path.exists(python): sys.exit('Set FILM_VOICES_DIR to the folder holding venv/ (mlx-audio) and hf/ (the models).')
        if engine == 'voxcpm' and not spec.get('ref'): sys.exit('voxcpm needs a voice from the bank ("ref"), or every line would come from a different person.')
    elif engine == 'kokoro':
        home = os.environ.get('KOKORO_DIR', '')
        python = os.path.join(home, '.venv', 'bin', 'python'); code = KOKORO + BODY
        if not os.path.exists(python): sys.exit('Set KOKORO_DIR to the folder holding .venv/ (kokoro-onnx) and the Kokoro model files.')
    else:
        home = os.environ.get('CHATTERBOX_DIR', '')
        python = os.path.join(home, 'venv', 'bin', 'python'); code = CHATTERBOX + BODY
        if not os.path.exists(python): sys.exit('Set CHATTERBOX_DIR to the folder holding venv/ with chatterbox-tts installed.')
    if spec.get('ref'):
        extra = {'clip': os.path.abspath(os.path.join(folder, 'clip.wav')), 'clip_text': who['text']}; extra['ref'] = extra['clip']
    say_as = spec.get('say_as', {})
    os.makedirs(out, exist_ok=True)
    only = set(os.environ.get('ONLY', '').split(',')) - {''}
    lines = {k: v for k, v in spec[fmt].items() if not only or k in only}
    jobs = [{'path': os.path.join(out, key), **({'seed': int(key.split('@')[1])} if '@' in key else {}), 'sentences': [[SOUND.sub(' ', s).strip(), spoken(s, say_as)] for s in ([text] if spec.get('whole') else sentences(text))]} for key, text in lines.items()]
    payload = json.dumps({'jobs': jobs, 'engine': engine, **{k: spec[k] for k in ('exaggeration', 'cfg', 'seed', 'takes', 'pace', 'voice', 'speed', 'lang', 'pauses', 'direction', 'steps') if k in spec}, **extra})
    envv = dict(os.environ, HF_HOME=os.path.join(home, 'hf'), PYTORCH_ENABLE_MPS_FALLBACK='1', TOKENIZERS_PARALLELISM='false', **({'HF_HUB_OFFLINE': '1'} if engine in ('ming', 'voxcpm') else {}))
    subprocess.run([python, '-c', code], input=payload, text=True, check=True, env=envv)
    listen(out, lines, say_as)
    lengths = {}
    lp = os.path.join(out, 'lengths.json')
    if os.path.exists(lp): lengths = json.load(open(lp))
    import wave
    for key in spec[fmt]:
        p = os.path.join(out, f'{key}.wav')
        if os.path.exists(p):
            with wave.open(p) as w: lengths[key] = round(w.getnframes() / w.getframerate(), 3)
    json.dump(lengths, open(lp, 'w'), indent=1)


if __name__ == '__main__':
    main()
