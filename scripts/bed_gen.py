"""Code-synth music bed (no generative models): slow drone, sparse music-box motif, optional clock ticks.
usage: bed_gen.py out.wav DUR ROOT_HZ SEED [--ticks] [--swell T]"""
import sys, numpy as np, soundfile as sf
out_path, T, f0, seed = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4])
ticks = '--ticks' in sys.argv; swell = float(sys.argv[sys.argv.index('--swell') + 1]) if '--swell' in sys.argv else T * 0.7
SR = 48000; n = int(SR * T); t = np.arange(n) / SR; rng = np.random.default_rng(seed); out = np.zeros(n)
drone = np.sin(2*np.pi*f0*t) + 0.55*np.sin(2*np.pi*f0*1.5*t + .3) + 0.25*np.sin(2*np.pi*f0*2.004*t)
shape = np.interp(t, [0, 3, swell - 2, swell, swell + 4, T - 2.5, T], [0, .45, .45, .85, .6, .6, 0])
out += 0.1 * drone * (0.75 + 0.25*np.sin(2*np.pi*0.11*t)) * shape
def note(fr, ln=1.6):
    x = np.arange(int(SR*ln))/SR
    return (np.sin(2*np.pi*fr*x) + 0.3*np.sin(2*np.pi*fr*2*x) + 0.12*np.sin(2*np.pi*fr*3.01*x)) * np.exp(-x/0.45) * np.minimum(1, x/0.004)
scale = [0, 3, 5, 7, 10, 12, 15]
tt = 1.5
while tt < T - 2.5:
    fr = f0 * 4 * 2 ** (rng.choice(scale) / 12); i = int(tt*SR); sig = note(fr); j = min(n, i+len(sig)); out[i:j] += 0.06*sig[:j-i]
    tt += rng.choice([0.5, 0.75, 1.0, 1.5])
if ticks:
    for k, tt in enumerate(np.arange(0.5, T - 1, 0.5)):
        x = np.arange(int(SR*0.03))/SR; c = (np.sin(2*np.pi*(2400 if k % 2 else 1800)*x)*.6 + rng.normal(0, .4, len(x)))*np.exp(-x/0.006)
        i = int(tt*SR); out[i:i+len(c)] += 0.05*c[:max(0, min(len(c), n-i))]
out /= max(1e-6, np.abs(out).max()) / 0.6
sf.write(out_path, np.stack([out, out], 1).astype(np.float32), SR); print(out_path)
