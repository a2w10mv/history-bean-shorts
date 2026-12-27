"""python levels.py <story_folder>
Runs the sound half of <story>/edit.py without writing files and prints voice vs music vs SFX levels.
You cannot hear the mix, so this is the check: voice should sit about 11-16 dB above music and SFX (the approved Ice King mix); under 10 dB gets flagged."""
import sys, os, numpy as np
P = sys.argv[1]; ep = os.path.join(P, 'edit.py')
src = open(ep, encoding='utf-8').read().split('mix = np.tanh')[0]
g = {'__file__': ep, '__name__': 'levels'}; sys.argv = ['edit.py', '--audio']
exec(compile(src, ep, 'exec'), g)
vv, mus, sfx, duck, R = g['vv'], g['mus'], g['sfx'], g['duck'], g['R']
m = mus*duck; s = sfx*np.maximum(duck, .6)
db = lambda x: 20*np.log10(np.sqrt(np.mean(x**2))+1e-12)
print('overall  voice %.1f  music %.1f  sfx %.1f dB' % (db(vv[np.abs(vv) > .01]), db(m), db(s[np.abs(s) > 1e-4])))
L = len(vv)//R
for a in range(0, L-5, 6):
    i, j = a*R, (a+6)*R; dv = db(vv[i:j])
    flag = '  <-- voice too close' if dv-max(db(m[i:j]), db(s[i:j])) < 10 else ''
    print(f'{a:3d}-{a+6:<3d}s voice {dv:6.1f}  music {db(m[i:j]):6.1f}  sfx {db(s[i:j]):6.1f}{flag}')
