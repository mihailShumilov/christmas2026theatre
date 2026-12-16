"""Per-segment median F0 of a WAV: python3 pitch.py file.wav -> lines 'start end f0 rms_db'"""
import sys, subprocess, numpy as np
def load(p, sr=16000):
    raw = subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar',str(sr),'-f','f32le','-'],capture_output=True).stdout
    return np.frombuffer(raw, np.float32), sr
def f0(frame, sr):
    frame = frame - frame.mean()
    if np.sqrt((frame**2).mean()) < 1e-4: return 0
    ac = np.correlate(frame, frame, 'full')[len(frame)-1:]
    lo, hi = int(sr/500), int(sr/70)
    if hi >= len(ac): return 0
    i = lo + np.argmax(ac[lo:hi])
    return sr/i if ac[i] > 0.35*ac[0] else 0
def segments(x, sr, win=0.03):
    n = int(sr*win); fr = x[:len(x)//n*n].reshape(-1, n)
    db = 20*np.log10(np.sqrt((fr**2).mean(1))+1e-9)
    thr = max(np.percentile(db, 90) - 25, -60)
    act = db > thr
    segs=[]; s=None; gap=0
    for i,a in enumerate(act):
        if a:
            if s is None: s=i
            gap=0
        elif s is not None:
            gap+=1
            if gap*win > 0.35: segs.append((s, i-gap+1)); s=None; gap=0
    if s is not None: segs.append((s, len(act)))
    return [(a*win, b*win) for a,b in segs if (b-a)*win > 0.5], thr
if __name__ == '__main__':
    x, sr = load(sys.argv[1]); segs, thr = segments(x, sr)
    for a,b in segs:
        seg = x[int(a*sr):int(b*sr)]; n=int(0.04*sr)
        fs=[f0(seg[i:i+n], sr) for i in range(0, len(seg)-n, n//2)]
        fs=[f for f in fs if f]
        rms=20*np.log10(np.sqrt((seg**2).mean())+1e-9)
        print(f"{a:7.2f} {b:7.2f} {np.median(fs) if fs else 0:6.0f} {rms:6.1f}")
