#!/usr/bin/env python3
# Copyright (c) 2026 Seif Hashish. MIT License.
"""A bank of voices a film may speak with: made-up ones, your own, or a person's who said yes.

  python3 scripts/voice_bank.py read                                    a passage to read aloud (about 20 s)
  python3 scripts/voice_bank.py record me                               records it from the microphone (run it in your
        own terminal window: the computer asks once whether that window may listen)
  python3 scripts/voice_bank.py add me voices/me/take.wav --own         your own voice
  python3 scripts/voice_bank.py add sara clip.wav --person "Sara N." --yes "Yes, use my voice for the
        launch film" --for "the 2.0 launch film" [--text "the exact words in the clip"]
        [--keep 1.8-9.4,23-28.1]                                        only these seconds: leaves a stumble out
  python3 scripts/voice_bank.py design host "a woman of about forty, low and warm, amused, unhurried"
  python3 scripts/voice_bank.py choose me film-voice.json               the person picked this read by ear: keep its
        engine and settings with the voice, for every later film that names it
  python3 scripts/voice_bank.py check me | list

A voice is a folder in voices/ (or VOICE_BANK) with clip.wav (48 kHz, trimmed) and voice.json: its
kind (own, agreed or made), the exact words of the clip, and for a person's voice who they are, what
they said, for which use and on which day. scripts/voice_words.py copies no voice without that file,
and refuses one agreed for another use. A public figure's voice, or a private person's without their
own words of permission, does not go in. Folders of voices are never committed.

A good clip is 10 to 25 seconds of one person talking the way the film should sound, in a quiet soft
room, a hand's width from the microphone. The copy keeps the mood of the clip: read it as you want
the film to be read. FILM_VOICES_DIR names the voice engines' folder (needed only by design).
"""
import argparse, datetime, json, os, re, subprocess, sys, wave
import numpy as np

SR = 48000; HERE = os.path.dirname(os.path.abspath(__file__)); BANK = os.environ.get('VOICE_BANK', 'voices')
PASSAGE = ("Okay, so here's what happened. I had one small idea, and I went to make coffee. When I came back, it wasn't small "
           "anymore. There was a whole world standing there, with light in its windows, and it was mine. Was I surprised? "
           "Honestly, I laughed. Then I pulled my chair closer, and watched it all again, from the very beginning.")

READ = ('engine', 'seed', 'takes', 'direction', 'steps', 'pauses', 'pace')      # what makes one read differ from another

def read_clip(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, '<f4').astype(float)
def write_clip(path, x):
    with wave.open(path, 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32767).astype('<i2').tobytes())
def loud(x, hop=960): k = len(x) // hop; return np.sqrt(np.mean(x[:k * hop].reshape(k, hop) ** 2, 1) + 1e-12)

def hear(path):
    """The words in a clip and when each is said, from the Mac's own speech recognition; None without it."""
    exe = os.path.join(HERE, 'hear')
    if not os.path.exists(exe) or os.path.getmtime(exe) < os.path.getmtime(exe + '.swift'):
        if subprocess.run(['swiftc', '-O', '-o', exe, exe + '.swift'], capture_output=True).returncode: return None
    r = subprocess.run([exe, path], capture_output=True, text=True); return json.loads(r.stdout) if r.returncode == 0 else None

def judge(x):
    """What would spoil a copy: length, noise under the voice, clipping, a muffled recording."""
    e = loud(x); T = len(x) / SR; bad = []; voice, floor = np.percentile(e, 80), np.percentile(e, 4); snr = 20 * np.log10(voice / max(floor, 1e-6))
    S = np.abs(np.fft.rfft(x * np.hanning(len(x)))) ** 2; f = np.fft.rfftfreq(len(x), 1 / SR); air = 10 * np.log10(S[(f > 5000) & (f < 9000)].sum() / S[(f > 200) & (f < 4000)].sum() + 1e-12)
    if not 6 <= T <= 32: bad.append(f'{T:.0f} s long: 10 to 25 is best')
    if snr < 28: bad.append(f'the room is only {snr:.0f} dB under the voice: quieter room, closer microphone')
    if (np.abs(x) > 0.995 * np.abs(x).max()).mean() > 2e-4: bad.append('it clips: turn the input down')
    if air < -28: bad.append('it sounds muffled: a phone call or a cheap microphone')
    return bad, dict(seconds=round(T, 1), quiet_under_voice_db=round(float(snr)), air_db=round(float(air)))

def microphone():
    """How ffmpeg is told to listen on this computer."""
    if sys.platform == 'darwin': return ['-f', 'avfoundation', '-i', ':default']
    if os.name != 'nt': return ['-f', 'pulse', '-i', 'default']
    said = subprocess.run(['ffmpeg', '-hide_banner', '-list_devices', 'true', '-f', 'dshow', '-i', 'dummy'], capture_output=True, text=True).stderr; mics = re.findall(r'"([^"@]+)" \(audio\)', said)
    return ['-f', 'dshow', '-i', 'audio=' + mics[0]] if mics else sys.exit('no microphone was found: record with any program and use: voice_bank.py add <name> <file> --own')

def keep(x, spans):
    """The good stretches of a recording, joined with a breath of its own room between them."""
    out = []; e = loud(x, 4800); q = int(np.argmin(np.convolve(e, np.ones(3) / 3, 'valid'))) * 4800; room = x[q:q + 14400]
    for k, sp in enumerate(spans.split(',')):
        a, b = (int(float(v) * SR) for v in sp.split('-')); y = x[a:b].copy(); n = 480; y[:n] *= np.linspace(0, 1, n); y[-n:] *= np.linspace(1, 0, n); out += ([room] if k else []) + [y]
    return np.concatenate(out)

def save(name, x, text, about):
    on = np.where(loud(x) > loud(x).max() * 0.03)[0] * 960; x = x[max(0, on[0] - 4800):on[-1] + 9600]
    x = x / np.abs(x).max() * 0.7; bad, facts = judge(x); d = os.path.join(BANK, name); os.makedirs(d, exist_ok=True); p = os.path.join(d, 'clip.wav'); write_clip(p, x)
    if not text:
        h = hear(p); text = h and h['text']
        if not text: sys.exit('the words could not be heard: pass them with --text')
        print('heard:', text)
    old = os.path.join(d, 'voice.json')
    if os.path.exists(old): about = {**about, **{k: v for k, v in json.load(open(old)).items() if k == 'read'}}      # a new clip keeps the chosen read
    json.dump({**about, 'text': text, 'added': str(datetime.date.today()), 'clip': facts}, open(os.path.join(d, 'voice.json'), 'w'), indent=1, ensure_ascii=False)
    print(f'{name}: {facts}'); [print('  better if:', b) for b in bad]; return bad

def allowed(name, use=None):
    """The folder of a voice a film may use, or a plain reason to stop."""
    d = name if os.path.isdir(name) else os.path.join(BANK, name); p = os.path.join(d, 'voice.json')
    if not os.path.exists(p): sys.exit(f'{name}: no voice.json, so no permission is on record. Add the voice with scripts/voice_bank.py first.')
    v = json.load(open(p)); kind = v.get('kind')
    if kind not in ('own', 'agreed', 'made'): sys.exit(f'{name}: voice.json does not say whose voice this is')
    if kind == 'agreed':
        gone = [k for k in ('person', 'yes', 'for') if not str(v.get(k, '')).strip()]
        if gone: sys.exit(f'{name}: the permission on record lacks {", ".join(gone)}')
        if not use: sys.exit(f'{name}: agreed for "{v["for"]}". Say what this film is ("use" in voice.json of the film) so it can be compared.')
        if v['for'].strip().lower() != use.strip().lower(): sys.exit(f'{name}: agreed for "{v["for"]}", not for "{use}". Ask {v["person"]} again.')
    return d, v

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('what', choices=['read', 'record', 'add', 'design', 'choose', 'check', 'list']); ap.add_argument('name', nargs='?'); ap.add_argument('arg', nargs='?')
    ap.add_argument('--own', action='store_true'); ap.add_argument('--person'); ap.add_argument('--yes'); ap.add_argument('--for', dest='use'); ap.add_argument('--text'); ap.add_argument('--keep'); ap.add_argument('--seconds', type=int, default=30); ap.add_argument('--seed', type=int, default=7)
    a = ap.parse_args()
    if a.what != 'read' and a.what != 'list' and not re.fullmatch(r'[a-z0-9-]+', a.name or ''): sys.exit('name the voice with small letters, digits and dashes')
    if a.what == 'read': print(PASSAGE)
    elif a.what == 'record':
        d = os.path.join(BANK, a.name); os.makedirs(d, exist_ok=True); p = os.path.join(d, 'take.wav'); print(f'\nRead this as you would tell a friend. {a.seconds} seconds, starting now.\n\n{PASSAGE}\n', flush=True)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', *microphone(), '-t', str(a.seconds), '-ac', '1', '-ar', str(SR), p], check=True); print(f'Done. Listen to {p}, then: python3 scripts/voice_bank.py add {a.name} {p} --own')
    elif a.what == 'add':
        if not a.arg: sys.exit('which clip?')
        if a.own: about = {'kind': 'own'}
        elif a.person and a.yes and a.use: about = {'kind': 'agreed', 'person': a.person, 'yes': a.yes, 'for': a.use}
        else: sys.exit('Whose voice is it? --own for your own, or --person, --yes (their words) and --for (the use they agreed to).')
        x = read_clip(a.arg); save(a.name, keep(x, a.keep) if a.keep else x, a.text, about)
    elif a.what == 'design':
        if not a.arg: sys.exit('describe the voice')
        home = os.environ.get('FILM_VOICES_DIR', ''); py = os.path.join(home, 'venv', 'bin', 'python')
        if not os.path.exists(py): sys.exit('Set FILM_VOICES_DIR to the folder holding venv/ and hf/')
        tmp = os.path.join(BANK, a.name + '.tmp.wav'); os.makedirs(BANK, exist_ok=True)
        code = ('import sys, numpy as np, mlx.core as mx\nfrom mlx_audio.tts.utils import load_model\nfrom mlx_audio.audio_io import write\nmx.random.seed(int(sys.argv[4]))\n'
                'm = load_model("mlx-community/VoxCPM2-4bit"); r = [x for x in m.generate(text=sys.argv[1], instruct=sys.argv[2])]\n'
                'write(sys.argv[3], np.concatenate([np.array(x.audio) for x in r]), r[0].sample_rate, format="wav")\n')
        subprocess.run([py, '-c', code, PASSAGE, a.arg, tmp, str(a.seed)], check=True, env=dict(os.environ, HF_HOME=os.path.join(home, 'hf'), HF_HUB_OFFLINE='1'))
        h = hear(tmp); save(a.name, read_clip(tmp), h['text'] if h else PASSAGE, {'kind': 'made', 'description': a.arg, 'seed': a.seed}); os.remove(tmp)
    elif a.what == 'choose':
        p = os.path.join(BANK, a.name, 'voice.json')
        if not a.arg or not os.path.exists(p): sys.exit('name a voice in the bank and the voice.json of the read that was picked')
        spec, v = json.load(open(a.arg)), json.load(open(p))
        if spec.get('ref') != a.name or not spec.get('engine'): sys.exit(f'{a.arg} was not read by {a.name}')
        v['read'] = {k: spec[k] for k in READ if k in spec}; json.dump(v, open(p, 'w'), indent=1, ensure_ascii=False); print(f'{a.name} now reads as', v['read'])
    elif a.what == 'check':
        d, v = allowed(a.name, a.use); bad, f = judge(read_clip(os.path.join(d, 'clip.wav'))); print(v['kind'], f); [print('  better if:', b) for b in bad]
    else:
        for n in sorted(os.listdir(BANK) if os.path.isdir(BANK) else []):
            p = os.path.join(BANK, n, 'voice.json')
            if os.path.exists(p): v = json.load(open(p)); print(f'{n:<16} {v["kind"]:<7} {v.get("person") or v.get("description") or ""}')

if __name__ == '__main__': main()
