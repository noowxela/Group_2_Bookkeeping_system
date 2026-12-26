#!/usr/bin/env python3
"""verify-doc: verification helper for Markdown/document repos and CLI programs (see ../SKILL.md).
Settings: ../verify.config.json

  verify-doc launch [--evidence DIR]   prepare: run the build/compile command (if any), record state
  verify-doc doctor                    read-only check: tools available, launch done, HEAD unchanged
  verify-doc check                     run the repo checks (links, structure) and save the transcript
  verify-doc render FILE [NAME]        render a Markdown file to HTML with a small built-in renderer -> evidence PNG + HTML
  verify-doc run NAME -- CMD...        run a command, save stdout/stderr/exit code to evidence/NAME.txt
  verify-doc evidence NAME [TEXT]      write TEXT (or stdin) into the evidence dir
  verify-doc cleanup                   remove scratch state; evidence is kept
  verify-doc status                    print the state file
"""
import json, os, re, shutil, subprocess, sys, html, time
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
ROOT = SKILL.parent.parent.parent
CFG = json.loads((SKILL / 'verify.config.json').read_text())
APP = CFG['app']
STATE = Path(os.environ.get('VERIFY_STATE', f'/tmp/verify-{APP}-state.json'))

def die(msg, code=1):
    print(f'verify-doc({APP}): {msg}', file=sys.stderr); sys.exit(code)

def state():
    try: return json.loads(STATE.read_text())
    except Exception: return None

def head():
    try: return subprocess.run(['git', 'rev-parse', '--short', 'HEAD'], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    except Exception: return 'unknown'

def evidence_dir(s=None, override=None):
    if override: return Path(override).resolve()
    if s and s.get('evidence'): return Path(s['evidence'])
    return Path(f'/tmp/verify-{APP}-evidence')

def run(cmd, cwd=ROOT, timeout=600, stdin=None):
    p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout, input=stdin, shell=isinstance(cmd, str))
    return p.returncode, p.stdout, p.stderr

def save(ev, name, text):
    ev.mkdir(parents=True, exist_ok=True)
    f = ev / name
    f.write_text(text if text.endswith('\n') else text + '\n')
    return f

def launch(args):
    ev = evidence_dir(override=args.get('evidence'))
    ev.mkdir(parents=True, exist_ok=True)
    scratch = Path(f'/tmp/verify-{APP}-scratch'); scratch.mkdir(exist_ok=True)
    logs = []
    ok = True
    for cmd in CFG.get('prepare', []):
        code, out, err = run(cmd, timeout=900)
        logs.append(f'$ {cmd}\n{out}{err}\nexit {code}')
        if code != 0: ok = False
    save(ev, 'launch.log', '\n'.join(logs) if logs else 'no prepare step')
    STATE.write_text(json.dumps({'app': APP, 'evidence': str(ev), 'scratch': str(scratch), 'head': head(), 'preparedOk': ok, 'startedAt': time.strftime('%Y-%m-%dT%H:%M:%S%z')}, indent=2) + '\n')
    print(json.dumps({'ok': ok, 'evidence': str(ev), 'scratch': str(scratch), 'state': str(STATE)}, indent=2))
    sys.exit(0 if ok else 1)

def doctor():
    s = state(); out = {'ok': True, 'checks': {}}
    if not s: out['ok'] = False; out['checks']['launch'] = 'not launched'
    else:
        out['evidence'] = s['evidence']; out['checks']['preparedOk'] = s.get('preparedOk')
        if not s.get('preparedOk'): out['ok'] = False
        out['checks']['headNow'] = head(); out['checks']['launchHead'] = s.get('head')
    for tool in CFG.get('tools', []):
        found = shutil.which(tool) is not None
        out['checks'][f'tool:{tool}'] = found
        if not found: out['ok'] = False
    for f in CFG.get('requiredFiles', []):
        exists = (ROOT / f).exists()
        out['checks'][f'file:{f}'] = exists
        if not exists: out['ok'] = False
    print(json.dumps(out, indent=2)); sys.exit(0 if out['ok'] else 1)

def check():
    s = state() or {}
    ev = evidence_dir(s)
    cmd = CFG.get('check') or die('no check command configured')
    code, out, err = run(cmd)
    f = save(ev, 'check.txt', f'$ {cmd}\n{out}{err}\nexit {code}')
    print(out + err); print(f'exit {code}; saved {f}')
    sys.exit(code)

def md_to_html(md):
    lines = md.split('\n'); out = []; in_list = False; in_code = False
    def inline(t):
        t = html.escape(t)
        t = re.sub(r'!\[([^\]]*)\]\(([^)]+)\)', lambda m: f'<img alt="{m.group(1)}" src="{m.group(2)}" style="max-width:100%">', t)
        t = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', r'<a href="\2">\1</a>', t)
        t = re.sub(r'\*\*([^*]+)\*\*', r'<strong>\1</strong>', t)
        t = re.sub(r'`([^`]+)`', r'<code>\1</code>', t)
        return t
    for line in lines:
        if line.startswith('```'):
            in_code = not in_code; out.append('<pre>' if in_code else '</pre>'); continue
        if in_code: out.append(html.escape(line)); continue
        if in_list and not re.match(r'^\s*[-*] ', line): out.append('</ul>'); in_list = False
        m = re.match(r'^(#{1,6})\s+(.*)$', line)
        if m: n = len(m.group(1)); out.append(f'<h{n}>{inline(m.group(2))}</h{n}>'); continue
        if re.match(r'^\s*[-*] ', line):
            if not in_list: out.append('<ul>'); in_list = True
            out.append('<li>' + inline(re.sub(r'^\s*[-*] ', '', line)) + '</li>'); continue
        # raw HTML lines (profile READMEs use <img>, <a>, <b>) are passed through
        if re.match(r'^\s*<', line): out.append(line); continue
        if line.strip() == '': out.append(''); continue
        out.append('<p>' + inline(line) + '</p>')
    if in_list: out.append('</ul>')
    return '\n'.join(out)

def render(args):
    s = state() or {}
    ev = evidence_dir(s, args.get('evidence'))
    src = args['_'][0] if args['_'] else die('usage: render FILE [NAME]')
    name = args['_'][1] if len(args['_']) > 1 else Path(src).stem
    body = md_to_html((ROOT / src).read_text())
    # make relative asset paths absolute so the screenshot shows images
    base = (ROOT / src).resolve().parent
    body = re.sub(r'(src|href)="(?!https?:|//|#|mailto:)([^"]+)"', lambda m: f'{m.group(1)}="{(base / m.group(2)).as_uri()}"', body)
    doc = f'<!doctype html><meta charset="utf-8"><title>{html.escape(src)} — {APP}</title><style>body{{font-family:-apple-system,"Noto Sans CJK SC",sans-serif;max-width:900px;margin:24px auto;line-height:1.55;padding:0 16px}} img{{max-width:100%}} pre{{background:#f4f4f4;padding:8px;overflow:auto}}</style>\n' + body
    ev.mkdir(parents=True, exist_ok=True)
    htmlf = ev / f'{name}.html'; htmlf.write_text(doc)
    png = ev / f'{name}.png'
    chrome = next((c for c in [os.environ.get('CHROME'), 'google-chrome', 'chromium', 'chromium-browser'] if c and shutil.which(c)), None)
    if chrome:
        subprocess.run([chrome, '--headless=new', '--disable-gpu', '--no-sandbox', '--hide-scrollbars', '--window-size=1000,2400', f'--screenshot={png}', htmlf.as_uri()], capture_output=True, timeout=120)
    print(json.dumps({'html': str(htmlf), 'png': str(png) if png.exists() else None}, indent=2))

def run_cmd(args):
    s = state() or {}
    ev = evidence_dir(s)
    if '--' not in sys.argv: die('usage: run NAME -- CMD...')
    i = sys.argv.index('--'); name = args['_'][0]; cmd = sys.argv[i+1:]
    stdin = sys.stdin.read() if not sys.stdin.isatty() else None
    try:
        code, out, err = run(cmd, timeout=int(args.get('timeout', 120)), stdin=stdin)
    except subprocess.TimeoutExpired as e:
        code, out, err = 124, (e.stdout or b'').decode() if isinstance(e.stdout, bytes) else (e.stdout or ''), 'TIMEOUT'
    def cap(t, limit=200_000):
        if len(t) <= limit: return t
        # Looping programs (e.g. a menu that reprints forever on EOF) repeat the same lines millions of times.
        # Keep each distinct line at most 3 times so the meaningful middle of the transcript survives.
        seen = {}; kept = []
        for line in t.split('\n'):
            seen[line] = seen.get(line, 0) + 1
            if seen[line] <= 3: kept.append(line)
        t2 = '\n'.join(kept)
        note = f'[long output: {len(t)} chars; lines repeated more than 3 times were dropped]\n'
        if len(t2) <= limit: return note + t2
        return note + t2[:limit // 2] + f'\n... [truncated {len(t2) - limit} chars] ...\n' + t2[-limit // 2:]
        return t[:limit // 2] + f'\n... [truncated {len(t) - limit} chars of a long/looping output] ...\n' + t[-limit // 2:]
    f = save(ev, f'{name}.txt', f'$ {" ".join(cmd)}\n--- stdout ---\n{cap(out)}\n--- stderr ---\n{cap(err)}\nexit {code}')
    print(out); print(err, file=sys.stderr); print(f'exit {code}; saved {f}')
    sys.exit(code)

def evidence(args):
    s = state()
    ev = evidence_dir(s, args.get('evidence'))
    if not args['_']: die('usage: evidence NAME [TEXT]')
    text = args['_'][1] if len(args['_']) > 1 else sys.stdin.read()
    print(save(ev, args['_'][0], text))

def cleanup():
    s = state()
    scratch = Path(s['scratch']) if s else Path(f'/tmp/verify-{APP}-scratch')
    for extra in CFG.get('cleanupPaths', []):
        p = (ROOT / extra).resolve()
        if str(p).startswith(str(ROOT)) and p.exists():
            shutil.rmtree(p) if p.is_dir() else p.unlink()
    if scratch.exists(): shutil.rmtree(scratch)
    if STATE.exists(): STATE.unlink()
    ev = evidence_dir(s)
    print(json.dumps({'scratchRemoved': not scratch.exists(), 'evidence': str(ev), 'evidenceFiles': sorted(p.name for p in ev.iterdir()) if ev.exists() else []}, indent=2))

def parse(argv):
    o = {'_': []}; i = 0
    while i < len(argv):
        a = argv[i]
        if a == '--': o['_'].extend(argv[i+1:]); break
        if a.startswith('--'): o[a[2:]] = argv[i+1]; i += 2
        else: o['_'].append(a); i += 1
    return o

def main():
    if len(sys.argv) < 2: print(__doc__); return
    cmd = sys.argv[1]; args = parse(sys.argv[2:])
    {'launch': lambda: launch(args), 'doctor': doctor, 'check': check, 'render': lambda: render(args), 'run': lambda: run_cmd(args), 'evidence': lambda: evidence(args), 'cleanup': cleanup,
     'status': lambda: print(STATE.read_text() if STATE.exists() else 'no state')}.get(cmd, lambda: die(f'unknown command {cmd}'))()

if __name__ == '__main__':
    main()
