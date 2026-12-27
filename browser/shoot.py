#!/usr/bin/env python3
# Copyright (c) 2026 Seif Hashish. MIT License.
"""Opens a scene that Blender handed over in a hidden browser of its own, keeps the pictures it draws, and closes it again.

  python3 browser/shoot.py <folder of the hand-over> <folder for the pictures> [w=1920&h=1080&look=draft&frames=1,2,3]

look: draft (light, shadow, color), lines, print or clay. ss=2 draws twice as large and shrinks it; sub=4 pictures are mixed for the blur of movement.
It needs a browser of the Chromium family on this computer (BROWSER=/path/to/it if it is not found). It listens on this computer only, uses an empty profile,
and touches nothing of the browser you use yourself. LIMIT=900: seconds until it gives up.
"""
import glob, http.server, os, shutil, subprocess, sys, tempfile, threading, time, urllib.parse
HERE = os.path.dirname(os.path.abspath(__file__))
def find():
    """The browser, or None."""
    mac = [f'{r}/Applications/{a}.app/Contents/MacOS/{a}' for a in ('Google Chrome', 'Chromium', 'Microsoft Edge') for r in ('', os.path.expanduser('~'))]
    win = [os.path.join(os.environ.get(v, 'C:/'), p) for v in ('ProgramFiles', 'ProgramFiles(x86)', 'LOCALAPPDATA') for p in ('Google/Chrome/Application/chrome.exe', 'Chromium/Application/chrome.exe', 'Microsoft/Edge/Application/msedge.exe')]
    spots = [os.environ.get('BROWSER')] + [shutil.which(n) for n in ('google-chrome', 'google-chrome-stable', 'chromium', 'chromium-browser', 'microsoft-edge')] + mac + win; return next((p for p in spots if p and os.path.exists(p)), None)

def shoot(scene, out, query='', limit=None, say=print):
    """Gives how many pictures came. say gets a line for each and whatever the page reports."""
    b = find()
    if not b: raise SystemExit('no browser of the Chromium family was found: install one, or set BROWSER to the program')
    os.makedirs(out, exist_ok=True); end = threading.Event(); got = []
    class S(http.server.SimpleHTTPRequestHandler):
        def __init__(s, *a, **k): super().__init__(*a, directory=HERE, **k)
        def translate_path(s, p): p = urllib.parse.urlparse(p).path; return os.path.join(scene, os.path.basename(p)) if p.startswith('/scene/') else super().translate_path(p)
        def log_message(s, *a): pass
        def ok(s): s.send_response(200); s.send_header('Content-Length', '0'); s.end_headers()
        def do_GET(s):
            if s.path.startswith('/say'): say(urllib.parse.unquote(s.path[5:])); return s.ok()
            if s.path.startswith('/end'): s.ok(); return end.set()
            try: super().do_GET()
            except ConnectionError: pass
        def do_POST(s):
            d = s.rfile.read(int(s.headers['Content-Length'])); p = os.path.join(out, os.path.basename(s.path.split('?')[1])); open(p + '.part', 'wb').write(d); os.replace(p + '.part', p); got.append(p); s.ok()
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), S); threading.Thread(target=srv.serve_forever, daemon=True).start(); prof = tempfile.mkdtemp(prefix='shoot-'); mac = ['--use-angle=metal', '--use-mock-keychain'] if sys.platform == 'darwin' else []
    p = subprocess.Popen([b, '--headless=new', '--no-first-run', '--disable-sync', '--disable-extensions', '--enable-gpu', '--ignore-gpu-blocklist', *mac, f'--user-data-dir={prof}', '--window-size=1920,1080', '--enable-logging=stderr', f'http://127.0.0.1:{srv.server_port}/draw.html?{query}'], stderr=subprocess.PIPE, text=True, errors='replace')
    def tail():
        for l in p.stderr:
            if 'CONSOLE' in l and ('rror' in l or 'WARN' not in l): say('page: ' + l.strip()[-400:])
    threading.Thread(target=tail, daemon=True).start(); t = time.time(); limit = float(limit or os.environ.get('LIMIT', 900))
    try:
        while not end.wait(.5):
            if p.poll() is not None or time.time() - t > limit: say('the browser stopped' if p.poll() is not None else 'time is over'); break
    finally:
        p.terminate()
        try: p.wait(8)
        except subprocess.TimeoutExpired: p.kill()
        srv.shutdown(); shutil.rmtree(prof, ignore_errors=True)
    return len(got)

if __name__ == '__main__':
    if len(sys.argv) < 3: sys.exit(__doc__)
    n = shoot(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else ''); print(n, 'pictures'); sys.exit(0 if n else 1)
