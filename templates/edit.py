"""Grade + whips + flash-fades + black breath pauses + word captions + soft SFX + BGM/piano + voice -> final MP4.
python edit.py [--audio]   (--audio rebuilds only the mix, for quick level checks)"""
import cv2, numpy as np, os, subprocess, wave, json, re, sys
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__))
# ---------- CONFIG (edit per story) ----------
NAME = 'ice_king'                                   # final file: <NAME>.mp4 in this folder
FRAMES = os.environ.get('BEAN_FRAMES') or os.path.join(H, 'frames')
WORK = os.path.dirname(FRAMES)                      # v.mp4 + mix.wav go next to the frames (big drive)
NF = 2400; FPS = 30; w, h = 1080, 1920             # NF = voice length * 30, rounded to the shot list end
AUDIO_ONLY = '--audio' in sys.argv

# Visual & editorial polish (learned from reference_study.md)
CAPTION_STYLE = 'yellow'                            # 'yellow' (#FFE07A classic) or 'white_bold' (#FFFFFF dramatic/Filipino)
ACCENT_WORDS = set()                                # lowercase words/phrases highlighted in coral-gold (#FFA878)
BGM_FILE = None                                     # e.g. '/home/gyjungg/Downloads/[INSTRUMENTAL] nicole - Panaginip.mp3' (None = built-in piano+pad)
WHIPS = [  # STORY: frame numbers of whip cuts (shot starts that should whip)
    378, 444, 486, 576, 654, 1083, 1125, 1365, 1644, 1782, 1890, 2028, 2205, 2250, 2283, 2325]
FLASHES = []                                        # STORY: list of (frame, half_dur_frames) for warm white flashback dissolves, e.g. [(360, 6)]
BLACK_PAUSES = []                                   # STORY: list of (start_frame, end_frame) for dramatic breath dips to black before twists

# ---------- captions: 1-2 words (up to 3 for short connectors), break on punctuation ----------
W = json.load(open(H+'/words.json', encoding='utf-8'))
fix = {}
for x in W: x['w'] = fix.get(x['w'], x['w'])
SCR = open(os.path.join(H, 'VOICEOVER.txt'), encoding='utf-8').read().replace('"', '').split()
if len(SCR) == len(W):
    for x, s_ in zip(W, SCR): x['w'] = s_
else: print('script/transcript word count differ', len(SCR), len(W))
for i, x in enumerate(W):
    if x['w'] == 'a' and i+1 < len(W) and W[i+1]['w'].startswith('.m'): x['w'] = 'a.m.,'; W[i+1]['w'] = ''
W = [x for x in W if x['w']]
chunks = []; cur = []
for idx, x in enumerate(W):
    cur.append(x)
    gap = W[idx+1]['s']-x['e'] if idx+1 < len(W) else 9
    if len(cur) == 2 or re.search(r'[.,?!]$', x['w']) or len(x['w']) > 8 or gap > .22: chunks.append(cur); cur = []
if cur: chunks.append(cur)
CAPS = []
for i, c in enumerate(chunks):
    a = c[0]['s']; b = chunks[i+1][0]['s'] if i+1 < len(chunks) else c[-1]['e']+.6
    b = min(b, c[-1]['e']+.7)
    CAPS.append((int(round(a*FPS)), int(round(b*FPS)), ' '.join(y['w'] for y in c)))

if not AUDIO_ONLY:
    yy, xx = np.mgrid[0:h, 0:w]; vig = (1-.40*np.clip(np.hypot((xx/w-.5)*1.1, yy/h-.48)-.36, 0, 1))[..., None].astype(np.float32)
    FN = next((p for p in ('C:/Windows/Fonts/ariblk.ttf', '/usr/share/fonts/noto/NotoSans-Black.ttf', '/usr/share/fonts/liberation/LiberationSans-Bold.ttf', '/usr/share/fonts/TTF/DejaVuSans-Bold.ttf') if os.path.exists(p)), 'C:/Windows/Fonts/ariblk.ttf')
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{w}x{h}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p', os.path.join(WORK, 'v.mp4')], stdin=subprocess.PIPE)
    last = None
    for n in range(NF):
        fp = os.path.join(FRAMES, f'{n:05d}.png')
        x = cv2.imread(fp) if os.path.exists(fp) else last
        if x is None: x = np.zeros((h, w, 3), np.uint8)
        last = x; x = x[:, :, :3].astype(np.float32)/255
        for ci, cut in enumerate(WHIPS):
            if cut-3 <= n < cut+3:
                s_ = 1-abs(n-cut+.5)/3.5; L = int(9+200*s_); dr = 1 if ci % 2 else -1
                k_ = np.ones((1, L), np.float32)/L; x = cv2.filter2D(x, -1, k_, borderType=cv2.BORDER_REFLECT)
                x = np.roll(x, dr*int(300*s_)*(1 if n < cut else -1), axis=1)
        sm = cv2.resize(x, (270, 480), interpolation=cv2.INTER_AREA); br = np.clip(sm-.86, 0, 1)*2
        g = cv2.resize(cv2.GaussianBlur(br, (0, 0), 4.5)*.7+cv2.GaussianBlur(br, (0, 0), 16)*.6, (w, h))
        x = 1-(1-x)*(1-np.clip(g, 0, 1)); x = np.clip((x-.03)*1.1, 0, 1); x = x*.78+.22*(x*x*(3-2*x))
        m = x.mean(2, keepdims=True); x = np.clip(m+(x-m)*1.22, 0, 1)*vig
        # Warm white flashback bloom dissolves
        for fc, hd in FLASHES:
            if abs(n - fc) <= hd:
                amt = (1.0 - abs(n - fc)/float(hd + 1))**1.6
                warm = np.array([.86, .95, 1.0], np.float32)   # BGR warm cream-white
                x = x*(1.0 - amt*.92) + warm*(amt*.92)
        # Dramatic dip-to-black breath pauses
        for ba, bb in BLACK_PAUSES:
            if ba <= n < bb:
                fade_in = min(1.0, (n - ba)/5.0); fade_out = min(1.0, (bb - 1 - n)/5.0)
                x *= (1.0 - min(fade_in, fade_out))
        im = Image.fromarray((np.clip(x, 0, 1)[:, :, ::-1]*255).astype(np.uint8))
        for a, b, s in CAPS:
            if a <= n < b:
                k = 1+.16*max(0, 1-(n-a)/4); f = ImageFont.truetype(FN, int(74*k)); d = ImageDraw.Draw(im)
                stroke_c = (16, 16, 22) if CAPTION_STYLE == 'white_bold' else (24, 18, 44)
                q = dict(font=f, anchor='mm', stroke_width=11 if CAPTION_STYLE == 'white_bold' else 10, stroke_fill=stroke_c)
                sl = re.sub(r'[^a-z0-9\s]', '', s.lower())
                big = any(aw in sl.split() or aw == sl for aw in ACCENT_WORDS)
                base_col = (255, 255, 255) if CAPTION_STYLE == 'white_bold' else (255, 224, 122)
                col = (255, 168, 120) if big else base_col
                d.text((544, 1448), s, fill=stroke_c, **q); d.text((540, 1440), s, fill=col, **q)
        p.stdin.write(np.array(im)[:, :, ::-1].tobytes())
    p.stdin.close(); p.wait()

# ---------- sound ----------
R = 48000; N = int(NF/FPS*R); rng = np.random.default_rng(4)
sfx = np.zeros(N); mus = np.zeros(N)
def add(buf, t, s, g):
    i = int(t*R)
    if i >= N: return
    e = min(N, i+len(s)); buf[i:e] += s[:e-i]*g
def T(d): return np.arange(int(d*R))/R
def noise(d, lo, hi):
    n = rng.standard_normal(int(d*R)); X = np.fft.rfft(n); fr = np.fft.rfftfreq(len(n), 1/R); X[(fr < lo) | (fr > hi)] = 0
    n = np.fft.irfft(X, len(n)); return n/(np.abs(n).max()+1e-9)
def env(d, a=.01, r=None): t = T(d); return np.minimum(1, t/a)*(np.exp(-t*(r or 6)))
def whoosh(d, lo=250, hi=2500): return noise(d, lo, hi)*np.sin(np.pi*np.linspace(0, 1, int(d*R)))**2
def tone(f0, f1, d, k): t = T(d); return np.sin(2*np.pi*np.cumsum(np.geomspace(f0, f1, len(t)))/R)*np.exp(-t*k)
def pluck(f, d=.5, k=7): t = T(d); return sum(np.sin(2*np.pi*f*j*t)*np.exp(-t*(k+4*j))/j for j in range(1, 5))
def M(*xs):
    n = max(len(x) for x in xs); o = np.zeros(n)
    for x in xs: o[:len(x)] += x
    return o
f2s = lambda fr: fr/FPS
def lp(x, fc):
    X = np.fft.rfft(x); fr = np.fft.rfftfreq(len(x), 1/R); X *= 1/(1+(fr/fc)**4); return np.fft.irfft(X, len(x))
def softwhoosh(d=.55): return lp(noise(d, 150, 3000)*np.sin(np.pi*np.linspace(0, 1, int(d*R)))**3, 1800)
def softclink(f0=2400): return M(tone(f0, f0*.98, .35, 9), .35*tone(f0*1.5, f0*1.48, .25, 14))
def softwaves(d): t = T(d); return lp(noise(d, 60, 1200), 700)*(.5+.5*np.sin(2*np.pi*.12*t)**2)
def softwind(d): t = T(d); return lp(noise(d, 80, 900), 500)*(.6+.4*np.sin(2*np.pi*.07*t))
def softdrip(f0=1200): return tone(f0, f0*.7, .18, 22)
def thud(): return lp(M(tone(90, 50, .4, 9), noise(.15, 60, 600)*np.exp(-T(.15)*25)), 400)
# ================= STORY CUES (rewrite per story; keep them few and soft) =================
# light ambience beds
add(sfx, 0, softwind(12.6)*np.minimum(1, T(12.6)/1.5)*np.clip((12.6-T(12.6))/1.0, 0, 1), .5)
add(sfx, 16.2, softwaves(3.0), .5); add(sfx, 21.8, softwaves(14.2)*np.clip((14.2-T(14.2))/1.5, 0, 1), .4)
add(sfx, 54.8, softwind(4.6), .4); add(sfx, 63.0, softwaves(5.0), .45)
# a few soft accents
for c in WHIPS: add(sfx, f2s(c)-.28, softwhoosh(), .55)
add(sfx, 6.4, lp(noise(.3, 1500, 6000)*np.exp(-T(.3)*10), 4000), .25)
add(sfx, f2s(460), thud(), .6)
for t_ in (34.0, 34.8, 35.26): add(sfx, t_, softdrip(1100), .3)
add(sfx, f2s(1138), lp(M(tone(180, 170, 1.2, 3), noise(.2, 100, 1500)*np.exp(-T(.2)*18)), 900), .55)
add(sfx, f2s(1211), softclink(1568), .25)
for k in range(4): add(sfx, f2s(1365+88+k*8), softclink(2200+120*k), .3)
for k in range(3): add(sfx, f2s(2146+k*10), softclink(2300+150*k), .32)
add(sfx, f2s(2297), softclink(2400), .25); add(sfx, f2s(2340), softclink(2600), .3)
# ================= end of story cues =================
# ---------- music: external BGM (with smooth AGC) OR built-in soft piano + warm pad ----------
if BGM_FILE and os.path.exists(BGM_FILE):
    raw_bgm = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', BGM_FILE, '-ac', '1', '-ar', str(R), '-f', 's16le', '-'])
    bo = np.frombuffer(raw_bgm, np.int16).astype(np.float64)/32768
    if len(bo) < N:
        bo = np.tile(bo, int(np.ceil(N/max(1, len(bo)))))
    mus = bo[:N].copy()
    # Gentle slow AGC across quiet verse & loud chorus so voice lead stays consistent
    win_ = R*3; env_m = np.sqrt(np.convolve(mus**2, np.ones(win_)/win_, 'same') + 1e-8)
    mus *= np.clip(.08/(env_m + .015), .35, 2.2)
    # Soft fade-in / fade-out
    mus[:R] *= np.linspace(0, 1, R); mus[-R*2:] *= np.linspace(1, 0, R*2)
else:
    def piano(f, d=2.2, v=1.0):
        t = T(d); s = sum(np.sin(2*np.pi*f*j*t*(1+.0007*j))*np.exp(-t*(1.1+.9*j))/j**1.3 for j in range(1, 7))
        return s*np.minimum(1, t/.004)*v
    def pad(fs, d):
        t = T(d); s = sum(np.sin(2*np.pi*f*t+.3*np.sin(2*np.pi*.2*t))+.3*np.sin(2*np.pi*f*2.003*t) for f in fs)
        return lp(s, 1400)*np.minimum(1, t/.8)*np.clip((d-t)/.8, 0, 1)
    bar = 2.4
    MAJ = [(261.6, 329.6, 392.0), (220.0, 261.6, 329.6), (174.6, 220.0, 261.6), (196.0, 246.9, 293.7)]
    MIN = [(220.0, 261.6, 329.6), (174.6, 220.0, 261.6), (196.0, 246.9, 293.7), (164.8, 196.0, 246.9)]
    t = 0.0; i = 0
    while t < NF/FPS - 1.0:
        sad = 29.6 <= t < 40.2;  # STORY: seconds where things go wrong (minor chords)
        ch = (MIN if sad else MAJ)[i % 4]
        add(mus, t, pad([c/2 for c in ch], bar+.6), .16)
        add(mus, t, piano(ch[0]/2, 3.0), .35)
        for k, off in enumerate((0, .6, 1.2, 1.8)):
            add(mus, t+off, piano(ch[(k+i) % 3]*(2 if k == 2 else 1), 1.6, .8 if k else 1), .22)
        t += bar; i += 1
    add(mus, max(0.0, NF/FPS - 1.0), piano(261.6, 3.0)+piano(392.0, 3.0)+piano(523.2, 3.0), .3)
    ir_t = T(2.6); ir = noise(2.6, 200, 6000)*np.exp(-ir_t*2.2); ir[0] = 3.0
    n_ = len(mus)+len(ir); F = np.fft.rfft(mus, n_)*np.fft.rfft(ir, n_); mus = np.fft.irfft(F, n_)[:len(mus)]

v = wave.open(H+'/voice.wav'); vo = np.frombuffer(v.readframes(v.getnframes()), np.int16).astype(np.float64)/32768; vv = np.zeros(N); vv[:min(N, len(vo))] = vo[:N]
e = np.sqrt(np.convolve(vv**2, np.ones(4800)/4800, 'same')); duck = 1-.45*np.clip(e/(e.max()*.25+1e-9), 0, 1)
duck = np.convolve(duck, np.ones(9600)/9600, 'same')
rms = lambda x: np.sqrt(np.mean(x[np.abs(x) > 1e-4]**2)) if np.any(np.abs(x) > 1e-4) else 1.0
mus *= .030/rms(mus); sfx *= .035/rms(sfx); vv *= 1.25
mix = vv+mus*duck+sfx*np.maximum(duck, .6)
mix = np.tanh(mix*1.0)/np.tanh(1.0)
with wave.open(os.path.join(WORK, 'mix.wav'), 'wb') as o: o.setnchannels(1); o.setsampwidth(2); o.setframerate(R); o.writeframes((np.clip(mix, -1, 1)*32767).astype(np.int16).tobytes())
if not AUDIO_ONLY:
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', os.path.join(WORK, 'v.mp4'), '-i', os.path.join(WORK, 'mix.wav'), '-map', '0:v:0', '-map', '1:a:0', '-c:v', 'copy', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.84:level=false', '-ar', '48000', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', os.path.join(H, NAME+'.mp4')])
print('captions', len(CAPS))
