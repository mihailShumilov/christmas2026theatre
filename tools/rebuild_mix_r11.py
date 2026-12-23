"""Rebuild dialogue_key, 29 music, 30 SFX and СЦЕНА.wav from timeline/fx (voice stems untouched)."""
import sys, os, json, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R, voice as V, numpy as np
ROOT = R.ROOT; d = os.path.join(ROOT, 'stems', os.environ.get('STEMDIR','v2'))
first = {}
for r in R.ROWS: first.setdefault(r['scene'], float(r['start']))
ss = [v - 1.05 for v in first.values()]
end = float(R.ROWS[-1]['start']) + 5.45; t0 = 4.0; sr = 48000
x = np.zeros(int((end - t0) * sr) + 1, np.int16); rng = np.random.default_rng(1)
for i, s in enumerate(ss):
    e = (ss[i + 1] - 0.5) if i + 1 < len(ss) else end - 0.5
    a, b = int((s - t0) * sr), int((e - t0) * sr); x[a:b] = rng.normal(0, 300, b - a).clip(-1000, 1000).astype(np.int16)
x.tofile('/tmp/scena.raw')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 's16le', '-ar', '48000', '-ac', '1', '-i', '/tmp/scena.raw', '-c:a', 'pcm_s16le',
                '-write_bext', '1', '-metadata', f'time_reference={int((3600 + t0) * sr)}', os.path.join(d, 'СЦЕНА.wav')], check=True)
print('scenes', [round(s, 2) for s in ss], flush=True)
lines = []
for v in R.CAST:
    lines += [(R.START[k] - 0.05, os.path.join(ROOT, 'roles2', v['key'], f'{int(k):03d}.wav')) for k in v['lines']]
dlg = os.path.join(d, 'dialogue_key.wav'); R.place(lines, dlg, 2, t0=0.0); print('dlg', flush=True)
fx = json.load(open(os.path.join(ROOT, 'fx.json'))); fx2 = json.load(open(os.path.join(ROOT, 'fx2.json')))
pad = os.path.join(d, 'dialogue_key_pad.wav')  # хвіст тиші, щоб sidechain не обрізав фінальну музику
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', dlg, '-af', 'apad=pad_dur=20', '-c:a', 'pcm_s16le', pad], check=True)
music = []
for c in fx['music']:
    src = os.path.join(ROOT, 'fx', 'music', f"{c['id']}.wav"); dst = os.path.join(ROOT, 'fx', 'music2', f"{c['id']}.wav")
    g = fx2['music_lufs'].get(c['id'], c['lufs']) - c['lufs']
    af = f'volume={g}dB,alimiter=limit=0.9'
    if 'until' in c:
        cut = R.resolve(c['until']) - R.resolve(c['t'])
        af = f'atrim=0:{cut:.3f},afade=t=out:st={max(0, cut - 2.5):.3f}:d=2.5,' + af
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-af', af, '-c:a', 'pcm_s16le', dst], check=True)
    music.append((R.resolve(c['t']), dst))
R.place(music, os.path.join(d, '29 Музика (ШІ).wav'), 2, t0=0.0, sidechain=pad); print('music', flush=True)
s = [(R.resolve(c['t']), os.path.join(ROOT, 'fx', 'sfx2', f"{c['id']}.wav")) for c in fx2['sfx'] if os.path.exists(os.path.join(ROOT, 'fx', 'sfx2', f"{c['id']}.wav"))]
print('sfx', R.place(s, os.path.join(d, '30 Спецефекти (ШІ).wav'), 2), len(s))

sub = [(R.resolve(c['t']), os.path.join(ROOT, 'fx', 'sub', c['file'] + '.wav')) for c in fx2.get('sub', [])]
if sub: print('sub', R.place(sub, os.path.join(d, '31 Саб (ШІ).wav'), 1), len(sub))
