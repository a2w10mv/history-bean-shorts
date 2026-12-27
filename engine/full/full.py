"""Full knocker-upper short. blender -b -P full/full.py -- GROUP pct step [shots]
GROUP: dawn | night | room | roomnight"""
import sys, os, math, random
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
args = sys.argv[sys.argv.index('--')+1:]
GROUP, FPCT, FSTEP = args[0], int(args[1]), int(args[2])
ONLY = set(args[3].split(',')) if len(args) > 3 else None
PICK = [int(x) for x in args[4].split(',')] if len(args) > 4 else []
SETNUM = 4 if GROUP.startswith('room') else 1
src = open(os.path.join(ROOT, 'anim.py'), encoding='utf-8').read()
src = src[:src.index("S.render.engine = 'BLENDER_EEVEE'")]
src = src.replace("if NUM in (1, 2):\n    light", "if False:\n    light").replace("HERE = os.path.dirname(os.path.abspath(__file__))", "HERE = ROOT")
src = src.replace("((-1, .9, '#2F5FB8'), (1, -2.6", "((1, -2.6")
src = src.replace("ink *= {1: .85, 2: .62, 3: 1, 4: .72}[NUM]", "ink *= INKS[0]")
# --- make Mary's palette / hat / tube switchable ---
a = src.index("def mary2("); b = src.index("def bobby2(")
m = src[a:b]
m = m.replace("lin('#2A9D8F')", "MC['coat']").replace("hair = lin('#B4AFBF')", "hair = MC['hair']")
m = m.replace("lin('#62408E')", "MC['hat']").replace("lin('#4A2E6E')", "MC['brim']")
for pre in ("    f.shape([(-.34, z+.245+b)", "    f.shape([(-.215, z+.26+b)", "    f.shape([(-.217, z+.265+b)", "    f.line([(-.16, z+.35+b)"):
    assert pre in m, pre
    m = m.replace(pre, "    if not MC.get('helmet'): "+pre.strip())
m = m.replace("    eyeset(f, 0, z+.03, kind, look, 1, blink)", """    if MC.get('helmet'):
        f.shape([(-.37, z+.2), (-.3, z+.36), (-.12, z+.45), (.12, z+.45), (.3, z+.36), (.37, z+.2), (.44, z+.16), (-.44, z+.16)], lin('#7A8158'), .024); f.line([(-.28, z+.24), (.28, z+.24)], .012); f.line([(-.2, z+.4), (-.08, z+.43)], .02, lin('#B5BC90'), glow=.4, taper=True)
    eyeset(f, 0, z+.03, kind, look, 1, blink)
    if MC.get('bags'):
        for g_ in (-1, 1): f.line([(.065*look+g_*.082-.05, z-.04), (.065*look+g_*.082, z-.065), (.065*look+g_*.082+.05, z-.04)], .012, taper=True)""")
m = m.replace("    head(f, 0, z)\n    f.shape([(-.305", """    if MC.get('braids'):
        for g_ in (-1, 1):
            f.line([(g_*.25, z-.02), (g_*.33, z-.22), (g_*.30, z-.42)], .075, hair); f.disc((g_*.30, z-.30), .045, lin('#D9483B'), .014)
    head(f, 0, z)
    f.shape([(-.305""")
m = m.replace("    if up > .8: f.disc(m, .027, INK, 0)", """    if MC.get('mouth') == 'frown': f.xf = H; f.line([(-.05+.05*look, z-.175), (.05*look+.01, z-.15), (.05*look+.07, z-.175)], .016); f.xf = None
    elif MC.get('mouth') == 'smile': f.xf = H; f.line([(-.05+.05*look, z-.15), (.05*look+.01, z-.175), (.05*look+.07, z-.15)], .016); f.xf = None
    elif up > .8: f.disc(m, .027, INK, 0)""")
i0 = m.index("    f.line([m, a], .056, sm=False)"); i1 = m.index("    if lh is not None:")
blk = m[i0:i1]
m = m[:i0]+"    if MC.get('tube', True):\n"+"".join("    "+l+"\n" for l in blk.rstrip('\n').split('\n'))+"""    else:
        s0 = B(Vector((.15, .83))); rh = Vector(MC.get('rh', (.2, .5))); e = (s0+rh)/2+Vector((.13, -.08)); stick(f, [s0, e, rh]); hand(f, rh, .04)
        if MC.get('hold'): MC['hold'](f, rh)
"""+m[i1:]
src = src[:a]+m+src[b:]
sys.argv = ['x', '--', str(SETNUM), str(FPCT), '1']
INKS = [.85 if SETNUM == 1 else .72]
MARY = None
exec(compile(src, os.path.join(ROOT, 'anim.py'), 'exec'))
MARY = dict(coat=lin('#2A9D8F'), hair=lin('#B4AFBF'), hat=lin('#62408E'), brim=lin('#4A2E6E'))
GIRL = dict(coat=lin('#E8B23C'), hair=lin('#7A3B22'), hat=lin('#2F8F86'), brim=lin('#22706A'), braids=True)
MC = dict(MARY)
def setMC(**k): MC.clear(); MC.update(MARY); MC.update(k)

# ---------------- helpers ----------------
def ck(f, K):
    """camera keys: (frame, loc, look, lens, roll); smootherstep between keys."""
    if f <= K[0][0]: k = K[0]; setcam(Vector(k[1]), Vector(k[2]), k[3], k[4] if len(k) > 4 else 0); return Vector(k[1])
    for a_, b_ in zip(K, K[1:]):
        if a_[0] <= f <= b_[0]:
            t = ss(f, a_[0], b_[0])
            loc = lv(a_[1], b_[1], t); look = lv(a_[2], b_[2], t); lens = lerp(a_[3], b_[3], t); roll = lerp(a_[4] if len(a_) > 4 else 0, b_[4] if len(b_) > 4 else 0, t)
            setcam(loc, look, lens, roll); return loc
    k = K[-1]; setcam(Vector(k[1]), Vector(k[2]), k[3], k[4] if len(k) > 4 else 0); return Vector(k[1])
def jolt(cam, v):
    camo.location = Vector(cam)+v; return camo.location.copy()
_shm = {}
def shaft(pts, col, s):
    k = (col, s)
    if k not in _shm:
        m, n, l, o = base('shaft'); e = n.new('ShaderNodeEmission'); e.inputs[0].default_value = (*lin(col), 1)
        tr = n.new('ShaderNodeBsdfTransparent'); ad = n.new('ShaderNodeAddShader'); tc = n.new('ShaderNodeUVMap'); sp = n.new('ShaderNodeSeparateXYZ')
        l.new(tc.outputs[0], sp.inputs[0])
        def M(op, a, b):
            q = n.new('ShaderNodeMath'); q.operation = op
            for i, v in enumerate((a, b)):
                if isinstance(v, (int, float)): q.inputs[i].default_value = v
                else: l.new(v, q.inputs[i])
            return q.outputs[0]
        edge = M('MULTIPLY', M('MULTIPLY', sp.outputs[0], M('SUBTRACT', 1, sp.outputs[0])), 4)
        l.new(M('MULTIPLY', M('MULTIPLY', edge, M('SUBTRACT', 1, sp.outputs[1])), s), e.inputs[1])
        l.new(tr.outputs[0], ad.inputs[0]); l.new(e.outputs[0], ad.inputs[1]); l.new(ad.outputs[0], o.inputs[0]); m.surface_render_method = 'BLENDED'; _shm[k] = m
    ob = mesh('shaft', pts, [(0, 1, 2, 3)], _shm[k]); uv = ob.data.uv_layers.new()
    for i, q in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): uv.data[i].uv = q
    ob.visible_shadow = False; return ob

def orbit(f, f0, f1, c, r0, r1, a0, a1, h0, h1, look, L0, L1, ro0=0, ro1=0):
    u = ss(f, f0, f1); a = math.radians(lerp(a0, a1, u)); r = lerp(r0, r1, u)
    loc = Vector((c[0]+r*math.cos(a), c[1]+r*math.sin(a), lerp(h0, h1, u)))
    setcam(loc, Vector(look), lerp(L0, L1, u), lerp(ro0, ro1, u)); return loc
def cam14(t):
    return orbit(t, 0, 129, (PLACE.x, PLACE.y), 2.0, 1.55, -105, -82, 1.42, 1.47, Vector((-.47, -4.1, 1.5)), 26, 27, .05, .07)
def openwin(w, k=1.0, col='#FFC868', s=2.4):
    """window swung open: warm room behind, two sashes hinged outward, no glazing bars in front of a head."""
    x, y, z, sd = w; n = -sd; k = max(0, min(1, k))
    box((x+n*.17, y, z), (.01, .95, 1.45), emit(lin(col), s), 0)
    box((x+n*.05, y, z), (.01, .97, 1.47), emit(lin('#3A2418'), .4), 0) if False else None
    th = math.radians(6+154*k)
    for g in (-1, 1):
        hinge = Vector((x+n*.15, y+g*.62, z)); d = Vector((n*math.sin(th), -g*math.cos(th), 0))
        c = hinge+d*.235; ang = math.atan2(d.y, d.x)-math.pi/2
        box(c, (.035, .47, 1.42), paint(lin('#EADFC8')), .012, (0, 0, ang))
        box(c+Vector((n*.02, 0, 0))*0+Vector((0, 0, 0)), (.04, .36, 1.22), paint(lin('#2C4470'), rough=.15), 0, (0, 0, ang))
        box(c, (.045, .04, 1.3), paint(lin('#EADFC8')), .008, (0, 0, ang))
def push(c, look, amt):
    d = Vector(look)-Vector(c); return Vector(c)+d*amt

_FONT_PATH = next((p for p in ('C:/Windows/Fonts/ariblk.ttf', '/usr/share/fonts/noto/NotoSans-Black.ttf', '/usr/share/fonts/liberation/LiberationSans-Bold.ttf', '/usr/share/fonts/TTF/DejaVuSans-Bold.ttf') if os.path.exists(p)), None)
FONT = bpy.data.fonts.load(_FONT_PATH) if _FONT_PATH else bpy.data.fonts[0]
def text(s, loc, size, col, rot=(math.pi/2, 0, 0), glow=1.0):
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = s; cu.font = FONT; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.size = size; cu.extrude = .012
    o = bpy.data.objects.new('t', cu); S.collection.objects.link(o); o.location = loc; o.rotation_euler = rot; cu.materials.append(emit(lin(col), glow)); o.visible_shadow = False
    return o

_FACE_CTX = {}

def head(f, x, z, r=.30, skin=None):
    p = []
    for i in range(64):
        a = i*math.tau/64; s_ = math.sin(a); p.append((x+r*math.cos(a)*(1+.045*s_), z+r*1.06*s_))
    if skin is None:
        col = HCOL
    else:
        col = lin(skin) if isinstance(skin, str) else skin
        CACHE[('c', col, .3)] = headmat_col(col)
    f.shape(p, col, .027, False)
    g = -1 if f.e.scale.x < 0 else 1          # warm rim on the sun side
    f.line([(x+g*r*.90*math.cos(a), z+r*.955*math.sin(a)) for a in [math.radians(d) for d in range(-38, 40, 6)]], .030, lin('#FFD58A'), glow=.75, taper=True)

def _glossy_eye(f, ex, z, look=0, watery=0.0, lashes=False, side=1, s=1.0):
    """Reference-grade expressive glossy cartoon eye: espresso iris + warm amber lower crescent + double white catchlights."""
    f.disc((ex, z-.006), .041*s, lin('#170E0C'), 0, .2, None, .051*s)
    # warm lower iris crescent for soulfulness
    f.disc((ex+.004*look, z-.024*s), .024*s, lin('#6D3B1E'), 0, .35, None, .018*s)
    f.disc((ex+.003*look, z-.010*s), .019*s, INK, 0, .1, None, .023*s)
    # double catchlights: main upper-left gloss + secondary lower-right sparkle
    f.disc((ex-.015*s+.005*look, z+.017*s), .015*s, HEAD, 0, .95)
    f.disc((ex+.014*s+.004*look, z-.020*s), .007*s, HEAD, 0, .95)
    if watery > .1:
        f.line([(ex-.032*s, z-.042*s), (ex, z-.053*s), (ex+.032*s, z-.042*s)], .012*watery*s, lin('#A8E2FF'), glow=.85, taper=True)
    if lashes:
        lx = ex+side*.036*s
        f.line([(lx, z+.024*s), (lx+side*.028*s, z+.042*s)], .014*s, INK, sm=False)
        f.line([(lx+side*.002*s, z+.010*s), (lx+side*.026*s, z+.020*s)], .011*s, INK, sm=False)

def _draw_tears(f, cx, z, dx, tears, t=0):
    """Animated glossy teardrop beads pooling at eye corners and rolling down cheeks."""
    k = max(0.0, min(1.0, tears))
    if k <= .05: return
    tc = lin('#7CCBFF')
    for g in (-1, 1):
        ex = cx+g*dx
        # pooling water bead at outer-lower corner
        f.disc((ex+g*.028, z-.055), .022*k, tc, .008, .7, None, .028*k)
        f.disc((ex+g*.022, z-.047), .007*k, HEAD, 0, 1.0)
        # falling droplet cycling smoothly with frame t
        if k > .35:
            u = ((t*0.035 + (0.45 if g > 0 else 0.0)) % 1.0)
            dy = .05 + .14*u
            rr = (.024 + .010*k) * (1.0 - .25*u)
            tx, ty = ex+g*(.034+.012*u), z-.05-dy
            f.shape([(tx, ty+rr*1.35), (tx+rr*.85, ty), (tx, ty-rr), (tx-rr*.85, ty)], tc, .008, True, .75)
            f.disc((tx-rr*.25, ty+rr*.15), rr*.28, HEAD, 0, 1.0)

def face2(f, x, z, kind, look=0, mouth='flat', expressive=None, blink=None, tears=None, blush=None,
          lashes=None, sweat=None, bruise=None, glasses=None, stubble=None, elder=None, t=None):
    ctx = _FACE_CTX
    if ctx.get('back'): return
    if expressive is None: expressive = ctx.get('expressive', False)
    if blink is None: blink = ctx.get('blink', False)
    if tears is None: tears = ctx.get('tears', 0.0)
    if blush is None: blush = ctx.get('blush', .70 if expressive else 0.0)
    if lashes is None: lashes = ctx.get('lashes', False)
    if sweat is None: sweat = ctx.get('sweat', False)
    if bruise is None: bruise = ctx.get('bruise', False)
    if glasses is None: glasses = ctx.get('glasses', False)
    if stubble is None: stubble = ctx.get('stubble', False)
    if elder is None: elder = ctx.get('elder', False)
    if t is None: t = ctx.get('t', 0)

    if blink and kind != 'sleep': kind = 'sleep'
    cx = x+.065*look; dx = .086 if expressive else .082

    # soft cheek blush underneath eyes
    if blush and blush > .02:
        bcol = lin('#EE7D6E')
        for g in (-1, 1):
            f.disc((cx+g*(dx+.048), z-.085), .046*blush, bcol, 0, .48, None, .026*blush)

    # subtle bruise / scuff on cheek or forehead
    if bruise:
        f.disc((cx+.115, z-.078), .036, lin('#7A3658'), 0, .3, None, .024)
        f.disc((cx-.125, z+.095), .024, lin('#8E3B4A'), 0, .3, None, .016)

    # elder laugh/age lines
    if elder:
        for g in (-1, 1):
            f.line([(cx+g*(dx+.048), z-.01), (cx+g*(dx+.078), z-.025)], .009, lin('#7A563E'), taper=True)
            f.line([(cx+g*.075, z-.11), (cx+g*.098, z-.16)], .009, lin('#7A563E'), taper=True)

    # subtle beard stubble around lower chin
    if stubble:
        f.shape([(cx-.15, z-.14), (cx-.12, z-.22), (cx, z-.25), (cx+.12, z-.22), (cx+.15, z-.14), (cx+.11, z-.17), (cx, z-.195), (cx-.11, z-.17)], lin('#6A5344'), 0, True, .2)

    for g in (-1, 1):
        ex = cx+g*dx
        if kind in ('shock', 'sleep'):
            if expressive and kind == 'sleep':
                f.line([(ex-.055, z), (ex, z-.026), (ex+.055, z)], .022)
                brow(f, ex, z+.088, -g*.012, .058, .026)
                continue
            face(f, x, z, kind, look); break
        if kind == 'happy':
            f.line([(ex-.052, z-.01), (ex, z+.038), (ex+.052, z-.01)], .022)
            if expressive: brow(f, ex, z+.092, -g*.012, .055, .024)
            continue
        if kind == 'tired':
            f.disc((ex, z), .06, HEAD, .018, .5); f.disc((ex+.01*look, z), .016, INK, 0)
            f.line([(ex-.05, z-.075), (ex, z-.09), (ex+.05, z-.075)], .011, taper=True)
            if expressive: brow(f, ex, z+.086, -g*.022, .056, .025)
            continue
        if expressive or kind in ('warm', 'sad', 'cry', 'determined', 'hopeful'):
            wat = max(tears, .85 if kind == 'cry' else (.45 if kind == 'sad' else 0.0))
            _glossy_eye(f, ex, z, look, watery=wat, lashes=lashes, side=g, s=1.08 if kind == 'hopeful' else 1.0)
            if kind in ('angry', 'determined'):
                brow(f, ex, z+.078, g*.042, .060, .032)
            elif kind in ('sad', 'cry'):
                brow(f, ex, z+.090, -g*.040, .060, .028)
            elif kind == 'hopeful':
                brow(f, ex, z+.102, -g*.015, .058, .026)
            elif kind == 'smug':
                f.line([(ex-.05, z+.018), (ex+.05, z+.018)], .019, sm=False); brow(f, ex, z+.090, -g*.008, .058, .026)
            else:
                brow(f, ex, z+.090, -g*.010, .058, .026)
        else:
            f.disc((ex, z-.01), .026, INK, 0, ry=.034)
            if kind == 'angry': brow(f, ex, z+.075, g*.04, .055, .03)
            elif kind == 'smug': f.line([(ex-.05, z+.012), (ex+.05, z+.012)], .017, sm=False); brow(f, ex, z+.085, -g*.006)
            else: brow(f, ex, z+.085, -g*.01)

    if tears or kind == 'cry':
        _draw_tears(f, cx, z, dx, max(tears, .75 if kind == 'cry' else 0.0), t)

    if glasses:
        gc = lin('#2A2632')
        for g in (-1, 1):
            ex = cx+g*dx
            pts = [(ex+.064*math.cos(a), z-.004+.058*math.sin(a)) for a in [i*math.tau/24 for i in range(24)]]
            f.line(pts+[pts[0]], .012, gc, sm=False)
        f.line([(cx-dx+.062, z+.002), (cx+dx-.062, z+.002)], .012, gc, sm=False)

    if sweat:
        sx, sy = cx+.215, z+.085
        f.shape([(sx, sy+.055), (sx+.028, sy), (sx, sy-.032), (sx-.028, sy)], lin('#8FD8FF'), .010, True, .7)
        f.disc((sx-.008, sy+.005), .008, HEAD, 0, 1.0)

    mx, mz = x+.06*look, z-.16
    if mouth == 'flat': f.line([(mx-.05, mz), (mx+.05, mz)], .016, sm=False)
    elif mouth == 'smile': f.line([(mx-.065, mz+.014), (mx, mz-.026), (mx+.065, mz+.014)], .018)
    elif mouth == 'frown': f.line([(mx-.062, mz-.022), (mx, mz+.014), (mx+.062, mz-.022)], .018)
    elif mouth == 'sigh':
        f.disc((mx, mz-.012), .032, lin('#4A1622'), .014, .3, None, .024)
    elif mouth == 'quiver':
        f.line([(mx-.062, mz-.020), (mx-.022, mz+.010), (mx, mz-.004), (mx+.022, mz+.010), (mx+.062, mz-.020)], .017)
    elif mouth == 'open': f.disc((mx, mz-.02), .055, lin('#4A1622'), .018, .3, None, .065)
    elif mouth == 'yawn': f.disc((mx, mz-.03), .07, lin('#4A1622'), .018, .3, None, .09)
    elif mouth == 'shout':
        f.shape([(mx-.09, mz+.03), (mx+.09, mz+.03), (mx+.07, mz-.09), (mx-.07, mz-.09)], lin('#4A1622'), .018); f.shape([(mx-.07, mz+.025), (mx+.07, mz+.025), (mx+.065, mz), (mx-.065, mz)], HEAD, .006, False, .5)
    elif mouth == 'grin':
        f.shape([(mx-.1, mz+.03), (mx+.1, mz+.03), (mx+.06, mz-.06), (mx-.06, mz-.06)], lin('#4A1622'), .018); f.shape([(mx-.085, mz+.025), (mx+.085, mz+.025), (mx+.07, mz-.005), (mx-.07, mz-.005)], HEAD, .006, False, .5)
    elif mouth == 'big_grin':
        f.shape([(mx-.105, mz+.036), (mx+.105, mz+.036), (mx+.072, mz-.078), (mx, mz-.095), (mx-.072, mz-.078)], lin('#4A1622'), .018)
        f.shape([(mx-.090, mz+.030), (mx+.090, mz+.030), (mx+.080, mz-.004), (mx-.080, mz-.004)], HEAD, .006, False, .6)
        f.disc((mx, mz-.062), .042, lin('#E8736A'), 0, .4, None, .022)

def arm(f, sh, hd, bend=1):
    sh, hd = Vector(sh), Vector(hd); mid = (sh+hd)/2; d = hd-sh; n = Vector((-d.y, d.x)).normalized() if d.length > 1e-4 else Vector((1, 0))
    e = mid+n*.08*bend*(1 if sh.x < 0 else -1); stick(f, [sh, e, hd]); hand(f, hd, .04)

def _draw_outfit(f, w, body, outfit, outfit_col=None):
    """Culturally grounded capsule outfit motifs so characters never look like bare cylinders."""
    if not outfit:
        f.line([(-.08, .9), (0, .82), (.08, .9)], .012); return
    if outfit == 'barong':
        # Filipino barong tagalog: embroidered vertical front panels + golden buttons + collar
        emb = lin(outfit_col or '#DFC58A')
        f.shape([(-.12, .88), (.12, .88), (.12, .36), (-.12, .36)], lin('#FAF3E0'), .012)
        for gx in (-.075, .075):
            f.line([(gx, .86), (gx, .40)], .016, emb, sm=False)
            for zz in (.78, .66, .54, .44): f.disc((gx, zz), .012, emb, 0)
        for zz in (.80, .70, .60, .50): f.disc((0, zz), .011, lin('#E6B84C'), .005)
        f.shape([(-.10, .93), (0, .86), (.10, .93), (.08, .88), (0, .82), (-.08, .88)], lin('#F3E8CE'), .012)
    elif outfit == 'striped':
        sc = lin(outfit_col or '#E66B7A')
        for zz in (.78, .64, .50, .38):
            f.line([(-w*.88, zz), (w*.88, zz)], .036, sc, sm=False)
        f.line([(-.08, .9), (0, .83), (.08, .9)], .012)
    elif outfit == 'plaid':
        sc = lin(outfit_col or '#2E4C7A')
        for gx in (-.11, 0, .11): f.line([(gx, .88), (gx, .32)], .020, sc, sm=False)
        for zz in (.76, .60, .44): f.line([(-w*.86, zz), (w*.86, zz)], .020, sc, sm=False)
        f.shape([(-.11, .92), (0, .84), (.11, .92), (.08, .85), (0, .80), (-.08, .85)], lin('#F4EFE4'), .012)
    elif outfit == 'uniform':
        sc = lin(outfit_col or '#22457A')
        f.shape([(-.13, .92), (0, .82), (.13, .92), (.10, .84), (0, .77), (-.10, .84)], sc, .014)
        # ID lanyard + badge
        f.line([(-.07, .88), (0, .64), (.07, .88)], .014, lin('#D9483B'), sm=False)
        f.shape([(-.045, .64), (.045, .64), (.045, .52), (-.045, .52)], lin('#F6F8FC'), .010, False)
    elif outfit == 'apron':
        sc = lin(outfit_col or '#F3E8CE')
        f.shape([(-.12, .72), (.12, .72), (.16, .34), (-.16, .34)], sc, .016)
        for gx in (-.10, .10): f.line([(gx, .72), (gx, .90)], .018, sc, sm=False)
    elif outfit == 'dress':
        sc = lin(outfit_col or '#F6EBD8')
        f.shape([(-.12, .91), (0, .83), (.12, .91), (.09, .85), (0, .79), (-.09, .85)], sc, .012)
        f.line([(-w*.85, .56), (w*.85, .56)], .024, sc, sm=False)
    else:
        f.line([(-.08, .9), (0, .82), (.08, .9)], .012)

def npc(f, t=0, body='#C26B3A', hair='#5B3A29', style='flat', kind='dot', mouth='flat', la=None, ra=None, squ=1, lean=0, hrot=0, hoff=(0, 0),
        bust=False, look=0, stache=False, step=0, extra=None, capcol='#5E6A7A', w=.2,
        skin=None, expressive=False, blink=False, tears=0.0, blush=None, lashes=False, sweat=False,
        bruise=False, glasses=False, stubble=False, elder=False, grey=0.0, back=False, outfit=None, outfit_col=None):
    B, H = groups(f, squ, lean, hrot, hoff)
    if not bust:
        for x, d, ph in ((-.075, -1, 0), (.075, 1, math.pi)):
            l = max(0, math.sin(step+ph))*.09 if step else 0; k = .07*math.cos(step+ph) if step else 0
            f.line([B(Vector((x, .35))), (x+d*.012+k*.5, .17+l*.6), (x+d*.004+k, .02+l)], .034); f.line([(x+k, .02+l), (x+k+d*.085, .012+l)], .038, sm=False)
    # Back-layer bridal veil behind torso & arms so dress sits cleanly in front
    if style == 'bridal':
        f.xf = H; z_ = 1.2
        f.shape([(-.38, z_+.12), (-.46, z_-.74), (0, z_-.82), (.46, z_-.74), (.38, z_+.12), (.22, z_+.34), (-.22, z_+.34)], lin('#F7F5EE'), .020, True, .42)
    f.xf = B
    capsule(f, w, .27, .93, lin(body))
    if not back:
        _draw_outfit(f, w, body, outfit, outfit_col)
    else:
        f.line([(-.10, .89), (0, .86), (.10, .89)], .012)
    f.xf = None
    arm(f, B(Vector((-.15, .82))), B(Vector(la)) if la else B(Vector((-.21, .5))), 1)
    if extra: extra(f, B, H)
    f.xf = H; z = 1.2; hc = lin(hair)
    if grey > 0:
        gc_ = lin('#C9CDD8')
        hc = tuple(hc[i]*(1-grey)+gc_[i]*grey for i in range(3))
    hl_hair = tuple(min(1.0, c*1.8+.28) for c in hc)
    # back-hair layer behind head for long hairstyles or bridal veil
    if style == 'bun': f.disc((0, z+.33), .1, hc, .022)
    elif style == 'elder_bun': f.disc((0, z+.33), .11, hc, .022); f.line([(-.05, z+.36), (.05, z+.36)], .014, lin('#E8ECEF'), glow=.45, taper=True)
    elif style == 'long_straight' and not back:
        f.shape([(-.33, z+.16), (-.35, z-.34), (-.18, z-.40), (.18, z-.40), (.35, z-.34), (.33, z+.16), (.18, z+.32), (-.18, z+.32)], hc, .024)
    elif style == 'bob' and not back:
        f.shape([(-.33, z+.14), (-.35, z-.16), (-.24, z-.22), (.24, z-.22), (.35, z-.16), (.33, z+.14), (.16, z+.32), (-.16, z+.32)], hc, .024)
    elif style == 'bridal':
        if not back:
            f.shape([(-.33, z+.14), (-.35, z-.30), (-.18, z-.36), (.18, z-.36), (.35, z-.30), (.33, z+.14), (.18, z+.32), (-.18, z+.32)], hc, .022)

    _FACE_CTX.clear()
    _FACE_CTX.update(dict(back=back, expressive=expressive, blink=blink, tears=tears, blush=blush,
                          lashes=lashes, sweat=sweat, bruise=bruise, glasses=glasses, stubble=stubble, elder=elder, t=t))
    if back:
        # Back-view head: ear silhouettes + full hair dome + glossy curved specular highlight arc
        scol = lin(skin) if isinstance(skin, str) else (skin or HCOL)
        for g_ in (-1, 1): f.disc((g_*.295, z-.02), .052, scol, .022)
        head(f, 0, z, skin=skin)
        f.shape([(-.315, z-.10), (-.325, z+.08), (-.26, z+.24), (0, z+.34), (.26, z+.24), (.325, z+.08), (.315, z-.10), (.24, z-.22), (0, z-.25), (-.24, z-.22)], hc, .026)
        if style in ('long_straight', 'bridal'):
            f.shape([(-.33, z+.04), (-.35, z-.38), (0, z-.44), (.35, z-.38), (.33, z+.04)], hc, .024)
        f.line([(-.19, z+.16), (-.04, z+.24), (.15, z+.19)], .024, hl_hair, glow=.55, taper=True)
        stache = False
    else:
        head(f, 0, z, skin=skin)
    if back:
        pass
    elif style == 'flat':
        f.shape([(-.31, z+.13), (-.28, z+.27), (-.1, z+.35), (.2, z+.34), (.36, z+.27), (.42, z+.2), (.3, z+.17), (0, z+.19), (-.25, z+.11)], lin(capcol), .022)
        f.line([(-.14, z+.3), (.12, z+.31)], .014, lin('#FFFFFF'), glow=.35, taper=True)
    elif style == 'night':
        f.shape([(-.31, z+.12), (-.2, z+.3), (.0, z+.36), (.2, z+.34), (.36, z+.24), (.5, z+.1), (.55, z-.05), (.6, z+.05), (.48, z+.28), (.25, z+.44), (0, z+.42), (-.25, z+.3), (-.33, z+.18)], lin(capcol), .022)
        f.disc((.57, z-.06), .05, HEAD, .018)
    elif style == 'bald':
        for k in (-.04, .02, .08): f.line([(k, z+.3), (k-.02, z+.37), (k+.01, z+.4)], .01, taper=True)
    elif style == 'curly':
        for k in range(7): f.disc((-.26+k*.087, z+.25+.05*math.sin(k*2.1)), .085, hc, .02)
    elif style in ('bun', 'curlers', 'elder_bun'):
        f.shape([(-.3, z+.02), (-.26, z+.2), (-.1, z+.3), (.12, z+.3), (.27, z+.18), (.3, z+.02), (.18, z+.14), (-.16, z+.15)], hc, .02)
        f.line([(-.17, z+.21), (0, z+.25), (.16, z+.20)], .018, hl_hair, glow=.48, taper=True)
        if style == 'curlers':
            for k in range(4): f.shape(sq(-.2+k*.13, z+.3, .05, .035, 3), lin('#F08CC0'), .014, False)
    elif style == 'short_part':
        # Swept parted Filipino male hair with curved glossy highlight arc
        f.shape([(-.315, z+.02), (-.30, z+.20), (-.16, z+.33), (.06, z+.35), (.25, z+.26), (.315, z+.06), (.23, z+.15), (.08, z+.19), (-.04, z+.12), (-.16, z+.18), (-.25, z+.10)], hc, .022)
        f.line([(-.18, z+.22), (-.02, z+.28), (.16, z+.23)], .020, hl_hair, glow=.55, taper=True)
    elif style in ('long_straight', 'bob', 'bridal'):
        f.shape([(-.31, z+.04), (-.27, z+.22), (-.12, z+.33), (.12, z+.33), (.27, z+.22), (.31, z+.04), (.19, z+.16), (.02, z+.14), (-.06, z+.18), (-.20, z+.15)], hc, .022)
        f.line([(-.18, z+.22), (0, z+.27), (.18, z+.22)], .020, hl_hair, glow=.55, taper=True)
        if style == 'bridal':
            fcols = ('#FFF9E8', '#FFE07A', '#F7A9B8', '#FFF9E8', '#FFE07A')
            for k, fc_ in enumerate(fcols):
                fx = -.20 + k*.10; fz = z+.26 + .04*math.cos((k-2)*.7)
                f.disc((fx, fz), .046, lin(fc_), .012, .55)
                f.disc((fx, fz), .016, lin('#F3B43F'), 0, .6)
    face2(f, 0, z+.03, kind, look, mouth)
    if stache: f.shape([(-.13, z-.1), (-.05, z-.06), (0, z-.075), (.05, z-.06), (.13, z-.1), (.04, z-.115), (0, z-.1), (-.04, z-.115)], hc, .012)
    _FACE_CTX.clear()
    f.xf = None
    arm(f, B(Vector((.15, .82))), B(Vector(ra)) if ra else B(Vector((.21, .5))), 1)

# ---------------- reference-grade helpers: lip-sync, idle, atmosphere, camera, split lighting, phone prop ----------------
def load_words(path):
    """Load faster-whisper words.json safely for frame-accurate lip-sync."""
    import json
    if not os.path.exists(path): return []
    return json.load(open(path, encoding='utf-8'))

def speech_mouth(words, f, fps=30, base='flat', mood='neutral', speaking_window=None):
    """Return frame-accurate mouth shape driven strictly by words.json timestamps."""
    t_ = f/float(fps)
    if speaking_window and not (speaking_window[0] <= t_ <= speaking_window[1]):
        return base
    for w_ in words:
        s_, e_ = w_['s'], w_['e']
        if s_ <= t_ <= e_:
            dur = max(.06, e_-s_)
            u = (t_-s_)/dur
            # syllable pulse: open on vowel peaks, softer near edges
            peak = math.sin(math.pi*min(1.0, (u*max(1, len(w_['w'])//4)) % 1.0))
            if peak < .22: return 'sigh' if mood in ('sad', 'cry') else base
            if mood == 'shout': return 'shout' if peak > .55 else 'open'
            if mood in ('happy', 'warm'): return 'big_grin' if peak > .65 else 'smile'
            if mood in ('sad', 'cry'): return 'open' if peak > .60 else 'quiver'
            return 'open' if peak > .45 else 'sigh'
    return base

def idle_pose(f, seed=0, speaking=False):
    """Living idle micro-motion: subtle breathing, staggered 3-frame blink, weight shift, micro head tilt."""
    ph = seed * 2.37
    period = 86 + (seed * 19) % 41   # ~2.9 to 4.2 s between natural blinks
    bm = (int(f) + seed * 29) % period
    blink = bm in (0, 1, 2)
    squ = 1.0 + .012*math.sin(f*.11 + ph) + (.008*math.sin(f*.42 + ph) if speaking else 0.0)
    lean = .018*math.sin(f*.045 + ph*.7)
    hrot = .028*math.sin(f*.065 + ph*1.3) + (.032*math.sin(f*.38 + ph) if speaking else 0.0)
    return dict(squ=squ, blink=blink, lean=lean, hrot=hrot)

def cam_drift(f, amp=.018, speed=.06, seed=0):
    """Subtle organic handheld breathing drift vector so quiet emotional holds never feel dead."""
    p = seed * 1.7
    return Vector((amp*math.sin(f*speed+p), amp*.5*math.cos(f*speed*.7+p), amp*.85*math.sin(f*speed*1.3+p+1.1)))

def rack_focus(f, f0, f1, d0, d1, fstop0=1.8, fstop1=1.8):
    """Smoothly rack camera DoF focus distance & f-stop between foreground prop and character."""
    u = ss(f, f0, f1)
    camd.dof.use_dof = True
    camd.dof.focus_distance = lerp(d0, d1, u)
    camd.dof.aperture_fstop = lerp(fstop0, fstop1, u)

def wipe_pass(f, f0, f1, loc0, loc1, look0, look1, lens0=28, lens1=28, roll0=0, roll1=0):
    """Sweep camera smoothly behind a close foreground occluder (tree trunk/pillar/door) for seamless time-skip wipes."""
    u = ss(f, f0, f1)
    loc = lv(loc0, loc1, u); look = lv(look0, look1, u)
    setcam(loc, look, lerp(lens0, lens1, u), lerp(roll0, roll1, u))
    return loc

def split_lights(cool_loc, warm_loc, target, cool_col='#6C9CFF', warm_col='#FFB864', cool_e=180, warm_e=420, size=3.0):
    """Dual-temperature cinematic split lighting (cool moonlight/rain blue vs warm tungsten/golden doorway)."""
    l_cool = light('AREA', cool_loc, target, lin(cool_col), cool_e, size)
    l_warm = light('AREA', warm_loc, target, lin(warm_col), warm_e, size*.85)
    return l_cool, l_warm

def motes(center, size, cam, f, n=28, col='#FFF0C8', r0=.010, r1=.028, speed=.005, seed=11):
    """Drifting luminous dust motes / golden bokeh orbs in 3D space."""
    rr = random.Random(seed)
    cx, cy, cz = center; sx, sy, sz = size; mc = lin(col)
    for k in range(n):
        px = cx + rr.uniform(-.5, .5)*sx + .14*math.sin(f*.035 + k*1.9)
        py = cy + rr.uniform(-.5, .5)*sy + .10*math.cos(f*.028 + k*1.3)
        pz = cz - sz*.5 + ((rr.uniform(0, sz) + f*speed*rr.uniform(.6, 1.4)) % sz)
        r = rr.uniform(r0, r1) * (.82 + .18*math.sin(f*.09 + k))
        g = Fig2((px, py, pz), cam, 1.0)
        g.disc((0, 0), r, mc, 0, 1.35)

def rain_streaks(center, size, cam, f, n=55, col='#D8ECFF', slant=.12, speed=.38, seed=19):
    """Falling diagonal rain streaks catching scene light."""
    rr = random.Random(seed)
    cx, cy, cz = center; sx, sy, sz = size; rc = lin(col)
    for k in range(n):
        u = (rr.uniform(0, 1) + f*speed*rr.uniform(.015, .028)) % 1.0
        px = cx + rr.uniform(-.5, .5)*sx - u*slant*sz
        py = cy + rr.uniform(-.5, .5)*sy
        pz = cz + sz*.5 - u*sz
        ln = rr.uniform(.14, .28)
        g = Fig2((px, py, pz), cam, 1.0)
        g.line([(0, 0), (-slant*ln*1.5, -ln)], rr.uniform(.005, .010), rc, sm=False, glow=.95)

def prop_phone(loc, cam, title='Nanay', subtitle='312 voice messages', time_str='8:00 PM',
               body_col='#222633', band_col=None, scale=1.0, keypad=False):
    """Macro-ready 2.5D/3D smartphone or keypad phone with glowing readable screen (optional red rubber band)."""
    g = Fig2(loc, cam, scale)
    pw, ph = (.18, .36) if keypad else (.22, .42)
    g.shape(sq(0, 0, pw, ph, 6.0), lin(body_col), .022, False)
    # screen
    sy = .09 if keypad else .02; sh = .16 if keypad else .33
    g.shape(sq(0, sy, pw*.82, sh, 5.0), lin('#182438'), .012, False, .9)
    # glowing notification card inside screen
    g.shape(sq(0, sy+.01, pw*.70, sh*.48, 4.0), lin('#263B5E'), .008, False, 1.1)
    if keypad:
        for r in range(4):
            for c_ in range(3):
                g.disc((-.09+c_*.09, -.10-r*.058), .026, lin('#D8DCE6'), .008, .5)
    if band_col:
        bc = lin(band_col)
        g.line([(-pw*1.03, -.03), (pw*1.03, -.01)], .026, bc, sm=False, glow=.4)
        g.line([(-pw*1.03, -.06), (pw*1.03, -.05)], .018, bc, sm=False, glow=.35)
    # 3D text labels slightly in front of phone face
    bpy.context.view_layer.update()
    rot = g.e.rotation_euler.copy(); rot.rotate_axis('X', math.pi/2)
    def _pt(x_, y_): return g.e.matrix_world @ Vector((x_, -.035, y_))
    text(time_str, _pt(0, sy+sh*.68), .042*scale, '#D8E8FF', rot, 1.3)
    text(title, _pt(0, sy+.048), .052*scale, '#FFFFFF', rot, 1.5)
    text(subtitle, _pt(0, sy-.026), .029*scale, '#FFE07A', rot, 1.4)
    return g

def legs_under(g, n=1):
    for x, d in ((-.075, -1), (.075, 1)):
        g.line([(x, -.08), (x+d*.01, -.25), (x, -.40)], .034); g.line([(x, -.40), (x+d*.085, -.41)], .038, sm=False)

def coin(p, s=1, ang=0):
    c = cyl(p, .055*s, .012*s, paint(lin('#D9DCE6'), rough=.25), .006); c.rotation_euler = (math.pi/2, ang, 0); return c

def burst(p, cam, f, f0, n=9, r0=.06, r1=.18, col='#FFF2B8', life=6, sc=1):
    if 0 <= f-f0 < life: cardlines(p, cam, (r0+.03*(f-f0))*sc, (r1+.05*(f-f0))*sc, n, col)

def win(side, y_, z_=4.0, exclude=()):
    c = [w for w in WINS if w[3] == side and abs(w[2]-z_) < .2 and all(abs(w[1]-e) > .9 for e in exclude)]
    return min(c, key=lambda w: abs(w[1]-y_))
def pane(w, col='#FFC868', s=2.4):
    x, y, z, sd = w; n = -sd; box((x+n*.13, y, z), (.01, .95, 1.45), emit(lin(col), s), 0)
def bustpos(w, out=.30):
    x, y, z, sd = w; n = -sd; return Vector((x+n*out, y, z-.725-.105-.40))

def clockface(c, n, hh, mm, r=.5, face='#FFF3DC'):
    """flat clock facing direction n (unit Vector in xy)."""
    ang = math.atan2(n.y, n.x)+math.pi/2
    d = cyl(c, r, .05, emit(lin(face), 1.1), .02); d.rotation_euler = (math.pi/2, 0, ang)
    for h_, L, w_ in ((hh/12*math.tau, .55, .07), (mm/60*math.tau, .8, .05)):
        p = Vector(c)+n*.04+Vector((0, 0, 0)); u = Vector((math.cos(ang), math.sin(ang), 0))
        tip = p+(u*math.sin(h_)+Vector((0, 0, math.cos(h_))))*r*L
        mid = (p+tip)/2; bx = box(mid, (r*L, .02, w_*r), emit(INK), 0); bx.rotation_euler = (0, -(math.pi/2-h_), ang)
    ball(Vector(c)+n*.05, r*.08, emit(INK), 0)

def wallclock(p, t, speed):
    """a round wall clock on the bedroom back wall (faces -y)."""
    cyl(p, .26, .06, paint(lin('#C98A52')), .016).rotation_euler = (math.pi/2, 0, 0)
    q = Vector(p)+Vector((0, -.035, 0)); cyl(q, .21, .02, emit(lin('#FFF3DC'), .9), .01).rotation_euler = (math.pi/2, 0, 0)
    for k, (L, w_, a) in enumerate(((.12, .025, t*speed/12), (.18, .016, t*speed))):
        tip = q+Vector((math.sin(a)*L, -.02, math.cos(a)*L)); mid = (q+tip)/2; mid.y = q.y-.025-.005*k
        box(mid, (L, .01, w_), emit(INK), 0, (0, -(math.pi/2-a), 0))

SHOPY = -5.0
def shop(f, cheap=0, pile=0, sale_t=-1):
    x0 = 3.42; y0 = SHOPY
    box((x0, y0, 1.25), (.14, 1.6, 1.9), paint(lin('#2F4F8F')), .02)
    box((x0-.03, y0, 1.25), (.1, 1.3, 1.5), emit(lin('#FFE3B0'), .45), 0)
    box((x0-.25, y0, .55), (.5, 1.3, .1), paint(lin('#7A3B22'), 'plank', axis='yx'), .015)
    box((x0-.22, y0, .65), (.36, .5, .12), paint(lin('#B8243A')), .015, bev=.05)
    gold = paint(lin('#F0B93B'), rough=.25)
    c = Vector((x0-.23, y0, .98)); cyl(c, .2, .08, gold, .016).rotation_euler = (0, 0, 0)
    cyl(c, .2, .08, gold, .016).rotation_euler = (0, math.pi/2, 0)
    clockface(c+Vector((-.045, 0, 0)), Vector((-1, 0, 0)), 3+f*.0, 0+f*.3, .16)
    for s_ in (-1, 1): ball(c+Vector((0, s_*.12, .2)), .07, gold, .012); box(c+Vector((0, s_*.1, -.2)), (.04, .04, .08), gold, .01)
    for k in range(5): ball(c+Vector((-.1, math.cos(k*1.3+f*.2)*.35, .35+math.sin(k*2+f*.15)*.15)), .012, emit(lin('#FFF8D0'), 3), 0)
    box((x0-.33, y0-.38, .74), (.02, .26, .15), paint(lin('#F3E6CC')), .01, (0, 0, .2))
    tag = '6d' if cheap > .5 else 'Â£ Â£ Â£'
    text(tag, (x0-.35, y0-.38, .74), .075, '#B8243A', (math.pi/2, 0, -math.pi/2+.2), .9)
    text('CLOCKS', (x0-.12, y0, 2.08), .22, '#F3C858', (math.pi/2, 0, -math.pi/2), 1.2)
    if sale_t >= 0:
        k = spring(sale_t, 0, 8); s_ = text('SALE!', (x0-.3, y0+.05, 1.6-.5*(1-min(1, k))), .3*max(.01, min(1.2, k)), '#FFE14A', (math.pi/2, 0, -math.pi/2+.12), 2.2)
    for k in range(int(pile)):
        rr = random.Random(k); p = Vector((x0-.3-rr.uniform(0, .25), y0+rr.uniform(-.55, .55), .68+.13*(k//6)+rr.uniform(0, .05)))
        cl = cyl(p, .085, .05, paint(lin(rr.choice(['#E8B23C', '#D9483B', '#2F8F86', '#F3E6CC'])), rough=.3), .012); cl.rotation_euler = (0, math.pi/2, rr.uniform(-.4, .4))
        ball(p+Vector((-.03, 0, 0)), .06, emit(lin('#FFF3DC'), .8), 0)

def door(y_, shake=0, x0=3.30):
    j = shake
    box((3.36, y_, 1.35), (.08, 2.0, 2.7), paint(lin('#B5573F'), 'brick'), .02); box((3.05, y_, .07), (.5, 1.5, .14), paint(lin('#A79C9A')), .015)
    box((x0, y_, 1.2), (.12, 1.25, 2.4), paint(lin('#E5D3AE')), .02)
    box((x0-.07+abs(j), y_+j*.5, 1.12), (.1, .95, 2.1), paint(lin('#A3382E')), .02)
    for zz in (.7, 1.6): box((x0-.13+abs(j), y_+j*.5, zz), (.03, .62, .62), paint(lin('#7A2620')), .01)
    ball((x0-.16+abs(j), y_+.3+j*.5, 1.15), .05, paint(lin('#F0B93B'), rough=.3), .01)
    box((x0-.15, y_, 2.05), (.04, .3, .14), paint(lin('#F0B93B'), rough=.3), .01)

def bang_lines(p, cam, f, f0):
    if 0 <= f-f0 < 6:
        h = Fig2(p, cam, 1); k = f-f0
        for i in range(7):
            a = -1.2+i*.4; h.line([((.12+.04*k)*math.cos(a), (.12+.04*k)*math.sin(a)), ((.32+.06*k)*math.cos(a), (.32+.06*k)*math.sin(a))], .035, lin('#FFF6DC'), False, 1.0)

def fist(B, p): return B(Vector(p))
def bustset(f, cam, specs):
    """specs: list of (window, kwargs) -> neighbour heads leaning out."""
    for w, kw in specs:
        g = Fig2(bustpos(w), cam, 1.0); npc(g, f, bust=True, **kw)

def sleeper_stand(g, f, kind='sleep', mouth=0, up=0, wave=0):
    sleeper2(g, up, 1+.01*math.sin(f*.16), 0, (0, 0), kind, mouth, f, 0, wave)
    legs_under(g)

# ---------------- scenes ----------------
TWR = win(1, 1.0, exclude=(SHOPY,)) if SETNUM == 1 else None
TWL = win(-1, -1.2, exclude=(TW[1],)) if SETNUM == 1 else None
SH = {}
def shot(name, a, b, group, fast=None):
    def deco(fn): SH[name] = (a, b, group, fn, fast or (lambda f: False)); return fn
    return deco

@shot('01', 0, 90, 'dawn', lambda f: f <= 40)
def s01(f):
    c0, l0 = (-.62, -6.3, 1.42), (-.47, -4.1, 1.5); tw = Vector(TW[:3])
    cam = ck(f, [(0, (-1.9, -5.3, 3.3), (-.25, -4.5, 1.6), 22, -.15), (16, c0, l0, 26, .05), (38, (-.9, -6.6, 1.6), bustpos(TW)+Vector((0, 0, 1.15)), 95, -.04), (90, (-.95, -6.4, 1.62), bustpos(TW)+Vector((0, 0, 1.12)), 110, -.03)])
    cam = jolt(cam, shake(f, 18, .014))
    rec = pulse(f, 18, 4.5); puff = 0 if f >= 18 else .5+.5*ss(f, 0, 14)
    y = Fig2(PLACE, cam, 1.2, True)
    tip = mary2(y, 1, puff, 1-.06*rec, .04*pulse(f, 18, 6), hrot=.10-.16*rec, kind='aim', blink=19 <= f <= 22, recoil=rec)
    bpy.context.view_layer.update(); w0 = y.e.matrix_world @ Vector((tip.x, -.2, tip.y))
    if 18 <= f <= 40: u = (f-18)/22; pea(w0.lerp(tw+Vector((.05, 0, .1)), u)+Vector((0, 0, .5*math.sin(math.pi*u))), .045)
    burst(tw+Vector((.25, 0, .1)), cam, f, 40, 10, .1, .3)
    if f >= 46:
        k = spring(f, 46, 9); openwin(TW, ss(f, 44, 50))
        g = Fig2(bustpos(TW)+Vector((0, 0, -.5*(1-min(1, k)))), cam, 1.0)
        npc(g, f, body='#6FA2D8', hair='#7A3B22', style='night', capcol='#2F5FB8', kind='sleep' if f < 62 else 'angry', mouth='yawn' if f < 62 else 'shout',
            bust=True, ra=(.38, 1.3+.06*math.sin(f*.9)) if f >= 62 else None, hrot=.04*math.sin(f*.5))
    longshadow(PLACE.x, PLACE.y); life(f, cam)

@shot('02', 90, 168, 'dawn')
def s02(f):
    t = f-90; tw = Vector(TW[:3]); mp = Vector((-1.85, .4, 0))
    c0 = (-.1, -2.5, 1.0); l0 = (-2.5, 1.9, 3.25)
    cam = orbit(t, 0, 78, (mp.x, mp.y), 3.4, 3.15, -85, -50, .85, 1.15, Vector(l0), 21, 21, .06, -.02)
    openwin(TW); g = Fig2(bustpos(TW), cam, 1.0)
    throw = ss(t, 14, 22)
    npc(g, t, body='#6FA2D8', hair='#7A3B22', style='night', capcol='#2F5FB8', kind='dot' if t < 30 else 'smug', mouth='frown', bust=True,
        ra=(.15+.3*throw, 1.0+.45*throw) if t < 34 else None, hrot=-.08*throw)
    y = Fig2(mp, cam, 1.15, True)
    catch = ss(t, 40, 48); bite = ss(t, 52, 58)*(1-ss(t, 66, 72))
    lh = Vector((-.25, .55)).lerp(Vector((-.18, 1.45)), catch).lerp(Vector((.0, 1.06)), bite)
    setMC()
    mary2(y, 0, 0, 1-.05*pulse(t, 48, 4), 0, hrot=-.12*catch*(1-bite)+.05*bite, kind='aim', look=-1+1.6*ss(t, 50, 56), lh=lh, smirk=1 if t > 60 else 0, mopen=bite*.6)
    bpy.context.view_layer.update(); hw = y.e.matrix_world @ Vector((lh.x, -.25, lh.y))
    if 22 <= t < 48:
        u = (t-22)/26; s_ = bustpos(TW)+Vector((.2, -.1, 1.45)); p = s_.lerp(hw, u)+Vector((0, 0, .7*math.sin(math.pi*u))); coin(p, 1, t*.6)
    elif t >= 48: coin(hw+Vector((0, -.03, .02)), 1, 0)
    if 48 <= t < 54: burst(hw, cam, t, 48, 7, .05, .12, '#FFFFFF', 5)
    longshadow(mp.x, mp.y); life(f, cam)

@shot('03', 168, 282, 'night', lambda f: 196 <= f <= 236)
def s03(f):
    t = f-168
    clockface(Vector((1.0, 25.42, 14.8)), Vector((0, -1, 0)), 3, 0, .97)
    cam = ck(t, [(0, (.9, 19.5, 14.0), (1.0, 25.6, 14.7), 34, .0), (30, (.85, 18.6, 13.8), (1.0, 25.6, 14.6), 36, .02), (68, (.2, -7.0, 1.7), (.0, -1.5, 1.6), 24, -.03), (114, (.25, -6.6, 1.65), (.0, -1.5, 1.55), 25, -.02)])
    walk = ss(t, 50, 114); p = Vector((.4, lerp(3.5, -2.6, walk), 0))
    y = Fig2(p, cam, 1.15, True)
    setMC()
    mary2(y, 0, 0, 1+.04*abs(math.sin(t*.42)), .06, hrot=.06*math.sin(t*.42), kind='aim', look=0, step=t*.42+.01, smirk=1 if t > 84 else 0)
    if 84 <= t < 92: burst(p+Vector((0, -.1, 2.1)), cam, t, 84, 8, .1, .22, '#FFE9B0', 7)
    stars(cam)

def stars(cam):
    rr = random.Random(5)
    for k in range(40):
        p = Vector((rr.uniform(-25, 25), rr.uniform(30, 60), rr.uniform(14, 35))); ball(p, rr.uniform(.05, .12), emit(lin('#FFF6DA'), 3), 0)
    ball(Vector((-9, 45, 26)), 2.0, emit(lin('#FFF1C8'), 2.2), .1)

@shot('04', 282, 333, 'night')
def s04(f):
    t = f-282; mp = PLACE
    cam = orbit(t, 0, 51, (PLACE.x, PLACE.y), 1.5, 1.35, -108, -80, 1.08, .98, Vector((-.22, -4.5, .75)), 34, 35, .07, -.02)
    camd.dof.use_dof = True; camd.dof.focus_distance = 1.45; camd.dof.aperture_fstop = 1.4
    light('POINT', (-.5, -5.4, 1.4), (0, 0, 0), lin('#FFC890'), 60)
    y = Fig2(mp, cam, 1.2, True)
    scoop = ss(t, 4, 14); lift = ss(t, 16, 30)
    lh = Vector((-.2, .5)).lerp(Vector((.06, .5)), scoop).lerp(Vector((-.05, .78)), lift)
    setMC(tube=True)
    mary2(y, 0, 0, 1, 0, hrot=.0, kind='aim', look=0, lh=lh)
    for k in range(9):
        q = Vector((lh.x+.04*math.cos(k*2.3), lh.y+.03+.03*math.sin(k*1.7)))
        if t > 14: y.disc(q, .022, lin('#B9D64C'), .01, .6)
    for k in range(4):
        if t > 24:
            u = ((t-24)/12+k*.3) % 1; y.disc((lh.x+.06*(k-1.5), lh.y-.05-.5*u*u), .02, lin('#B9D64C'), .01, .6)

@shot('05', 333, 420, 'room', lambda f: 340 <= f <= 362)
def s05(f):
    t = f-333
    cam = ck(t, [(0, (-.3, .2, 3.7), (-.3, 1.05, .9), 20, .0), (36, (.05, -1.6, 1.9), (-.1, 2, 1.75), 27, .03), (87, (.05, -1.2, 1.9), (-.1, 2, 1.78), 27, .02)])
    wallclock(Vector((.75, 2.85, 3.62)), t, .55 if t < 54 else 1.4)
    g = Fig2((-.3, 1.05, .66), cam, 1.15)
    sleeper2(g, 0, 1+.02*math.sin(t*.16), -.22+.02*math.sin(t*.16), (0, -.05), 'sleep', 0, t)
    jar = Vector((1.55, 1.65, 1.02)); cyl(jar, .1, .22, paint(lin('#9CCBEB'), rough=.05), .01)
    for k in range(6):
        k0 = 52+k*4
        if t < k0: coin(jar+Vector((0, 0, -.02+.02*k)), .9, 0)
        elif t < k0+18:
            u = (t-k0)/18; coin(jar.lerp(Vector((.6+.1*k, 2.9, 2.4)), u)+Vector((0, 0, .5*math.sin(math.pi*u))), .9, t*.5)
    burst(jar+Vector((0, 0, .2)), cam, t, 52, 7, .04, .12, '#FFFFFF', 5)

@shot('06', 420, 474, 'dawn')
def s06(f):
    t = f-420
    cam = ck(t, [(0, (-.4, -6.1, 1.15), (2.9, -5.0, 1.2), 28, -.04), (54, (.95, -6.95, 1.28), (2.9, -5.0, 1.18), 31, .02)])
    shop(t)
    g = Fig2((2.05, -5.2, .40), cam, .85)
    sleeper_stand(g, t, 'shock', .4)
    for k in range(3):
        u = ((t/24+k/3) % 1); g.shape([(.45+.06*math.sin(u*9), 1.25+.4*u), (.5, 1.3+.4*u), (.55+.06*math.sin(u*9), 1.25+.4*u), (.5, 1.18+.4*u)], lin('#F06A8C'), .012) if 0 else None
    g.line([(.02, .85), (.03, .7+.04*math.sin(t*.4))], .02, lin('#BFE6FA'), False, .8)
    life(f, cam)

@shot('07', 474, 564, 'dawn')
def s07(f):
    t = f-474
    c0, l0 = (.2, -8.2, 1.35), (.2, -4.2, 1.2)
    cam = orbit(t, 0, 90, (.05, -4.3), 3.9, 3.6, -118, -72, 1.0, 1.5, Vector((.1, -4.3, 1.15)), 30, 30, .05, -.03)
    g = Fig2((-.75, -4.3, .42), cam, 1.05)
    give = ss(t, 4, 14)*(1-ss(t, 30, 36))
    sleeper2(g, 0, 1, 0, (0, 0), 'sleep' if t < 40 else 'shock', 0, t, 0, 0)
    legs_under(g)
    if give > .05: g.line([(.18, .55), (.38, .6), (.5+.08*give, .62)], .036); g.disc((.52+.08*give, .62), .042, INK, 0)
    ring = ss(t, 52, 56)*(1-ss(t, 84, 90)); jit = .022*ring*(1 if int(round(t)) % 2 else -1)
    y = Fig2(Vector((.85+jit, -4.3, 0)), cam, 1.15, False)
    setMC(tube=False, rh=(.25, .55), mouth='smile' if t > 22 else None)
    lh = Vector((-.2, .5)).lerp(Vector((-.32, .62)), ss(t, 10, 16)*(1-ss(t, 22, 28))).lerp(Vector((.06, .52)), ss(t, 24, 30)*(1-ss(t, 34, 40)))
    mary2(y, 0, 0, 1+.05*ring*math.sin(t*2.6), 0, hrot=.06*ring*math.sin(t*3.1), kind='shock' if ring > .3 else 'aim', look=-1 if t < 40 else 0, lh=lh)
    if 14 <= t < 34: bpy.context.view_layer.update(); coin(y.e.matrix_world @ Vector((lh.x, -.25, lh.y)), 1, 0)
    if ring > .2:
        h = Fig2(Vector((.85, -4.32, 1.42)), cam, 1.15)
        for s_ in (-1, 1):
            for k in range(3): h.line([(s_*(.42+.09*k), .15-.1*k), (s_*(.5+.09*k), .0), (s_*(.42+.09*k), -.15+.1*k)], .025, lin('#FFE14A'), True, 1.2)
    longshadow(-.75, -4.3); longshadow(.85, -4.3); life(f, cam)

@shot('08', 564, 690, 'dawn', lambda f: 570 <= f <= 590)
def s08(f):
    t = f-564; y_ = TWR[1]
    cam = ck(t, [(0, (2.0, y_-2.4, 4.3), (3.1, y_, 3.6), 30, .1), (28, (1.15, y_-3.3, 1.3), (3.0, y_-.3, 1.45), 28, -.04), (64, (1.25, y_-3.0, 1.4), (3.0, y_-.3, 1.65), 28, -.03), (84, (.6, y_-3.9, 1.8), (3.1, y_, 3.1), 30, -.02), (126, (.55, y_-4.05, 1.85), (3.1, y_, 3.2), 30, -.02)])
    bangs = [30, 38, 46, 56]; hit = max([pulse(t, b, 3) for b in bangs])
    door(y_, .02*hit*(1 if int(round(t)) % 2 else -1))
    cam = jolt(cam, shake(t, 30, .01)+shake(t, 46, .01))
    g = Fig2((2.55, y_-.55, 0), cam, 1.2)
    up_ = min(max(math.sin((t-24)*math.pi/8.0) if t >= 24 and t < 62 else 0, 0), 1)
    npc(g, t, body='#8A5A3B', hair='#3A2A22', style='flat', capcol='#4C5A6A', kind='angry', mouth='shout' if hit > .3 else 'flat', stache=True, w=.25,
        ra=(.52-.12*up_, .75+.25*up_), squ=1-.05*hit, lean=-.04*hit)
    for b in bangs: bang_lines(Vector((3.15, y_-.25, 1.25)), cam, t, b)
    if t >= 74:
        k = spring(t, 74, 9); openwin(TWR, ss(t, 72, 78))
        h = Fig2(bustpos(TWR)+Vector((0, 0, -.5*(1-min(1, k)))), cam, 1.0)
        happy = t > 96
        npc(h, t, body='#E9DCC3', hair='#B4AFBF', style='bald', kind='happy' if happy else 'sleep', mouth='smile' if happy else 'yawn', bust=True, stache=True,
            ra=(.36, 1.2) if happy else None, extra=(lambda f_, B, H: f_.line([B(Vector((.36, 1.2))), B(Vector((.36, 1.36)))], .05)) if happy else None)
    longshadow(2.55, y_-.55); life(f, cam)

def street_heads(f, t0, cam, mood='shock', frames=40, count=12):
    ws = sorted([w for w in WINS if abs(w[2]-4.0) < .2 and -6 < w[1] < 12], key=lambda w: w[1])[:count]
    for i, w in enumerate(ws):
        k0 = t0+i*frames/len(ws)
        if f >= k0:
            openwin(w, ss(f, k0-2, k0+4)); k = spring(f, k0, 8)
            g = Fig2(bustpos(w)+Vector((0, 0, -.5*(1-min(1, k)))), cam, 1.0)
            rr = random.Random(i)
            st = rr.choice(['night', 'bald', 'curlers', 'curly', 'night']); body = rr.choice(['#6FA2D8', '#E9DCC3', '#F08CC0', '#8FBF3A', '#E8B23C'])
            kind, mouth = (('angry', 'shout') if mood == 'angry' else ('shock', 'open'))
            npc(g, f, body=body, hair=rr.choice(['#7A3B22', '#3A2A22', '#B4AFBF', '#E8B23C']), style=st, capcol=rr.choice(['#D9483B', '#2F5FB8', '#E8B23C']), kind=kind, mouth=mouth, bust=True,
                ra=(.36, 1.3+.07*math.sin(f*.9+i)) if mood == 'angry' and i % 2 else None, hrot=.05*math.sin(f*.6+i))

@shot('09', 690, 762, 'dawn', lambda f: 690 <= f <= 730)
def s09(f):
    t = f-690
    cam = ck(t, [(0, (.2, -4.2, 1.3), (-.6, 4, 2.6), 24, .08), (72, (.5, -8.6, 5.8), (-.6, 6, 4.0), 24, -.03)])
    street_heads(t, 14, cam, 'shock', 34, 14)
    life(f, cam)

@shot('10', 762, 855, 'dawn')
def s10(f):
    t = f-762
    cam = ck(t, [(0, (-.2, -3.6, 1.9), (-3.4, 1.0, 4.0), 30, .08), (93, (-.7, 1.2, 2.4), (-3.4, 5.5, 4.1), 30, .0)])
    street_heads(t, -100, cam, 'angry', 1, 14)
    for i in range(3):
        u = ((t/20+i/3) % 1)
        h = Fig2(Vector((-3.0, 1.0+2.2*i, 5.0+.6*u)), cam, 1); h.disc((0, 0), .1+.15*u, lin('#F3F0FF'), 0, .7) if u < .8 else None

@shot('11', 855, 885, 'dawn')
def s11(f):
    t = f-855; w = win(-1, 6.2)
    cam = ck(t, [(0, (-.6, w[1]-3.6, 2.2), (w[0], w[1], 3.6), 34, .05), (30, (-1.05, w[1]-2.6, 2.7), (w[0], w[1], 3.65), 42, -.02)])
    openwin(w); g = Fig2(bustpos(w), cam, 1.0)
    def tea(f_, B, H):
        p = B(Vector((-.28, .95))); f_.shape(sq(p.x, p.y, .07, .08, 4), lin('#F3E6CC'), .016, False); f_.line([(p.x+.07, p.y+.03), (p.x+.11, p.y), (p.x+.07, p.y-.03)], .014)
        for k in range(2): f_.line([(p.x-.02+.04*k, p.y+.1), (p.x+.01+.04*k, p.y+.18), (p.x-.01+.04*k, p.y+.25)], .012, lin('#FFFFFF'), True, .7, taper=True)
    npc(g, t, body='#8FBF3A', hair='#E8B23C', style='curlers', kind='smug', mouth='smile', bust=True, la=(-.28, .9), ra=(.33, 1.18), extra=tea)
    g.line([(.33, 1.22), (.33, 1.38)], .05)
    for i, ww in enumerate([win(-1, w[1]-2.6), win(-1, w[1]+2.6)]):
        openwin(ww); h = Fig2(bustpos(ww), cam, 1.0); npc(h, t, body='#6FA2D8', style='night', capcol='#D9483B', kind='angry', mouth='shout', bust=True, ra=(.36, 1.3+.07*math.sin(f*.9+i)))

@shot('12', 885, 1026, 'dawn')
def s12(f):
    t = f-885; w = TWL; wy = w[1]; base = Vector((-2.05, wy-1.25, 0))
    tip = Vector((w[0]+.2, wy-.42, w[2]-.62))
    cam = ck(t, [(0, (-.6, wy-5.0, .45), (-1.9, wy-.8, 1.0), 22, .06), (52, (-.7, wy-4.6, .6), (-2.2, wy-.5, 1.6), 22, .05), (88, (-1.2, wy-3.7, 3.3), tip+Vector((.3, 0, -.15)), 30, -.03), (141, (-1.25, wy-3.55, 3.35), tip+Vector((.3, 0, -.1)), 31, -.03)])
    g = Fig2(base, cam, 1.1)
    tap = [95, 107, 119]; k = max([pulse(t, b, 3) for b in tap])
    hand_w = base+Vector((0, 0, 1.05))
    npc(g, t, body='#5E6A7A', hair='#B4AFBF', style='flat', capcol='#8A5A3B', kind='dot', mouth='flat', la=(-.12, 1.0), ra=(.12, 1.1), look=0, stache=True)
    p0 = base+Vector((-.05, -.1, .95)); p1 = tip+Vector((0, 0, .05*k))
    d = (p1-p0); L = d.length; mid = (p0+p1)/2
    pl = cyl(mid, .055, L, paint(lin('#C98A52')), .02); pl.rotation_euler = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_euler()
    for b in tap: burst(tip+Vector((.12, -.05, .1)), cam, t, b, 7, .06, .16, '#FFF6DC', 5)
    if t >= 124:
        openwin(w, ss(t, 122, 128)); kk = spring(t, 124, 9); h = Fig2(bustpos(w)+Vector((0, 0, -.5*(1-min(1, kk)))), cam, 1.0)
        npc(h, t, body='#F08CC0', hair='#3A2A22', style='bun', kind='sleep', mouth='yawn', bust=True)
    longshadow(base.x, base.y); life(f, cam)

@shot('13', 1026, 1080, 'dawn')
def s13(f):
    t = f-1026; wy = TWL[1]; base = Vector((-2.05, wy-1.25, 0))
    cam = ck(t, [(0, (1.0, wy-5.6, 1.3), (.0, wy-1.8, 1.2), 22, .04), (54, (-.9, wy-5.4, 1.3), (-1.4, wy-1.8, 1.2), 22, -.03)])
    g = Fig2(base, cam, 1.1)
    shock = ss(t, 22, 28)
    npc(g, t, body='#5E6A7A', hair='#B4AFBF', style='flat', capcol='#8A5A3B', kind='shock' if shock > .5 else 'dot', mouth='open' if shock > .5 else 'flat', la=(-.12, 1.0), ra=(.12, 1.1), stache=True)
    p0 = base+Vector((-.05, -.1, .95)); p1 = Vector(TWL[:3])+Vector((.2, -.42, -.62))
    pl = cyl((p0+p1)/2, .055, (p1-p0).length, paint(lin('#C98A52')), .02); pl.rotation_euler = Vector((0, 0, 1)).rotation_difference((p1-p0).normalized()).to_euler()
    walk = t/54; p = Vector((lerp(.9, -1.0, walk), wy-2.4, 0))
    y = Fig2(p, cam, 1.15, True)
    setMC()
    mary2(y, 0, 0, 1+.04*abs(math.sin(t*.42)), .05, hrot=.06*math.sin(t*.42), kind='aim', look=-1 if 8 < t < 34 else 1, step=t*.42+.01, smirk=1)
    longshadow(base.x, base.y); longshadow(p.x, p.y); life(f, cam)

@shot('14', 1080, 1209, 'dawn')
def s14(f):
    t = f-1080; INKS[0] = .62
    c0, l0 = (-.62, -6.35, 1.42), (-.47, -4.1, 1.5)
    cam = cam14(t)
    load = ss(t, 4, 14)*(1-ss(t, 22, 30)); lh = Vector((-.2, .5)).lerp(Vector((.06, .52)), ss(t, 2, 8)).lerp(Vector((.52, 1.38)), ss(t, 10, 18)) if t < 30 else None
    if lh is not None and t > 24: lh = Vector((.52, 1.38)).lerp(Vector((-.2, .5)), ss(t, 24, 30))
    inh = ss(t, 62, 92); trem = .007*math.sin(t*2.6)*ss(t, 92, 110)
    y = Fig2(PLACE, cam, 1.2, True)
    setMC()
    mary2(y, 1, .2+.8*inh, 1+.05*inh, -.05*inh, hrot=.10+trem, hoff=(trem, 0), kind='aim', look=1, blink=t in (40, 41, 42, 43), lh=lh)
    if 8 <= t < 22: y.disc((lh.x+.03, lh.y+.03) if t < 18 else (.56, 1.44-.02*(t-18)), .025, lin('#B9D64C'), .01, .6)
    if t >= 92: INKS[0] = .62
    longshadow(PLACE.x, PLACE.y); life(f, cam)
    INKS[0] = .85

@shot('15', 1209, 1257, 'dawn', lambda f: True)
def s15(f):
    t = f-1209
    if t < 6:
        e = cam14(129); cam = ck(t, [(0, e, (-.47, -4.1, 1.5), 27, .07), (6, e, (-1.3, -3.6, 1.9), 26, .0)])
        cam = jolt(cam, shake(t, 0, .018)); INKS[0] = .62
        y = Fig2(PLACE, cam, 1.2, True); rec = pulse(t, 0, 4); setMC()
        mary2(y, 1, 0, 1-.06*rec, .08*rec, hrot=.1-.16*rec, kind='aim', blink=True, recoil=rec); INKS[0] = .85
        burst(PLACE+Vector((-.75, 0, 1.95)), cam, t, 0, 9, .05, .15)
        return
    u = min(1, ((t-6)/32)**1.2); p = curve(min(1, u*.92+.10)); back = curve(max(0, u*.93)); back.z += .10*(1-u)
    look = curve(min(1, u*.92+.16)) if u < .8 else Vector((-3.6, TW[1], TW[2]))
    setcam(back, look, 20, .25*math.sin(u*math.pi))
    if u < .93: pea(p, .055)
    d = (look-back).normalized(); rt = d.cross(Vector((0, 0, 1))).normalized(); upv = rt.cross(d)
    for k in range(8):
        ang = k*math.tau/8+.3; c0 = back+d*1.4+(rt*math.cos(ang)*.62+upv*math.sin(ang)*1.0); c1 = back+d*(1.9+.5*((k*.37+t*.21) % 1))+(rt*math.cos(ang)*.62+upv*math.sin(ang)*1.0)
        n_ = (rt*-math.sin(ang)+upv*math.cos(ang))*.008
        if (k+t) % 3: mesh('sl', [c0-n_, c0+n_, c1], [(0, 1, 2)], emit(lin('#FFF6DC'), .9)).visible_shadow = False
    if t >= 38:
        pane(TW, '#FFE9B0', 3.5); burst(Vector(TW[:3])+Vector((.25, 0, .0)), back, t, 38, 12, .12, .38, '#FFF2B8', 10)

@shot('16a', 1257, 1311, 'room')
def s16a(f):
    t = f-1257
    cam = ck(t, [(0, (-.8, -1.4, 2.2), (-.2, 1.5, 1.6), 26, -.04), (54, (.5, -1.35, 1.85), (-.1, 2, 1.72), 27, .02)])
    g = Fig2((-.3, 1.05, .66), cam, 1.15)
    sleeper2(g, 0, 1, -.15+.03*math.sin(t*.3), (0, -.04), 'sleep', 0, t)
    sl = math.sin(t*.55)
    g.line([(.2, .55), (.45+.08*sl, .45), (.62+.12*sl, .2+.12*abs(sl))], .04); g.disc((.62+.12*sl, .2+.12*abs(sl)), .05, INK, 0)
    for b in (8, 26, 44): burst(Vector((.55, .9, .85)), cam, t, b, 6, .04, .1, '#FFFFFF', 4)

@shot('16b', 1311, 1371, 'dawn')
def s16b(f):
    t = f-1311; tw = Vector(TW[:3]); mp = Vector((-1.4, TW[1]+.4, 0))
    cam = orbit(t, 0, 60, (mp.x, mp.y), 1.5, 1.35, 30, 110, 3.4, 3.0, mp+Vector((0, 0, .8)), 30, 30, 0, 0)
    y = Fig2(mp, cam, 1.15, True); y.e.rotation_euler[0] = -.85
    tap = abs(math.sin(t*.5))
    setMC()
    mary2(y, 0, 0, 1-.02*tap, 0, hrot=.10*math.sin(t*.35) if t > 26 else .03, kind='aim', look=0, lh=(.1, .72))
    y.line([(.12, .72), (-.14, .7)], .04)
    y.line([(.075, .02), (.16, .02+.05*tap)], .04, sm=False)
    longshadow(mp.x, mp.y)

@shot('17', 1371, 1455, 'room')
def s17(f):
    t = f-1371
    cam = ck(t, [(0, (.6, -1.6, 2.1), (-.2, 1.6, 1.7), 26, .05), (84, (-.25, -1.2, 1.85), (-.15, 2, 1.78), 27, -.02)])
    g = Fig2((-.3, 1.05, .66), cam, 1.15)
    pil = ss(t, 6, 16); hit = 46; pop = ss(t, hit, hit+6)
    sleeper2(g, .75*pil*(1-pop), 1-.08*pulse(t, hit, 4), -.1, (0, -.05), 'sleep' if t < hit+4 else 'shock', 0 if t < hit+4 else 1, t, 0)
    pz = lerp(1.0, 1.42, pil)+.5*pop; px = .9*pop
    g.shape(sq(px, pz, .42, .2, 2.6), lin('#FFF8E6'), .03, False); g.line([(px-.3, pz-.02), (px+.3, pz-.03)], .012, taper=True)
    if 34 <= t < hit: u = (t-34)/(hit-34); pea(Vector((.95, 2.7, 2.35)).lerp(Vector((-.3, 1.0, 2.0)), u)+Vector((0, 0, .2*math.sin(math.pi*u))), .055)
    burst(Vector((-.3, .95, 2.05)), cam, t, hit, 10, .1, .26)

@shot('18', 1455, 1518, 'room')
def s18(f):
    t = f-1455
    cam = ck(t, [(0, (1.25, .25, .35), (-.6, 1.25, .17), 24, .0), (63, (.95, .62, .18), (-.6, 1.25, .17), 27, .03)])
    g = Fig2((.05, 1.2, .0), cam, .7)
    bonks = [11, 28, 46]; k = max([pulse(t, b, 3) for b in bonks])
    g.shape(sq(0, .25, .33, .26, 2.3), lin('#151227'), 0, False)
    for s_ in (-1, 1): g.disc((s_*.1, .27), .075, HEAD, .02, .9); g.disc((s_*.1+.015, .27), .025*(1-k*.6), INK, 0)
    g.shape([(-.3, .4), (0, .52), (.3, .42), (.62, .3), (.72, .2), (.3, .36)], lin('#D9483B'), .02)
    for b in bonks:
        if b-8 <= t < b: u = (t-b+8)/8; pea(Vector((1.0, .45, .12)).lerp(Vector((.05, 1.15, .16)), u)+Vector((0, 0, .06*math.sin(math.pi*u))), .04)
        if b <= t < b+12: u = (t-b)/12; pea(Vector((.05, 1.15, .16)).lerp(Vector((.55, .6, .04)), u)+Vector((0, 0, .08*math.sin(math.pi*u))), .04)
        burst(Vector((.05, 1.12, .2)), cam, t, b, 7, .05, .12, '#FFF2B8', 5, .6)
    light('POINT', (.8, .4, .4), (0, 0, 0), lin('#FFC890'), 8)

@shot('19', 1518, 1680, 'roomnight', lambda f: 1530 <= f <= 1575)
def s19(f):
    t = f-1518
    cam = ck(t, [(0, (-.3, .4, 3.7), (-.3, 1.05, .95), 22, .0), (70, (.1, -1.9, 1.9), (-.2, 2, 1.55), 27, .02), (162, (-.12, -1.0, 1.72), (-.25, 2, 1.55), 30, -.02)])
    y = Fig2((-.3, 1.05, .28), cam, 1.12)
    setMC(tube=False, rh=(.2, .5))
    sn = .5+.5*math.sin(t*.16)
    mary2(y, 0, 0, 1+.02*sn, 0, hrot=-.18, kind='sleep', look=0, mopen=.4+.4*sn)
    for i in range(3):
        u = ((t/40+i/3) % 1); k = .03+.05*u; q = (.4+.1*math.sin(u*6), 1.6+.6*u)
        if .06 < u < .94: y.line([(q[0]-k, q[1]+k), (q[0]+k, q[1]+k), (q[0]-k, q[1]-k), (q[0]+k, q[1]-k)], .02+.014*u, WHITE, False, 1.0)
    if t >= 128:
        k = spring(t, 128, 8); text('?', (-.3, .95, 2.65), .55*min(1.2, max(.01, k)), '#FFE14A', (math.pi/2, 0, 0), 2.5)

@shot('20', 1680, 1890, 'roomnight')
def s20(f):
    t = f-1680; dawn = ss(t, 104, 150)
    moodlight(dawn)
    cam = orbit(t, 0, 210, (-.3, 1.05), 2.75, 2.6, -112, -72, 1.85, 1.9, Vector((-.25, 1.5, 1.6)), 27, 27, .03, -.03)
    wallclock(Vector((.75, 2.85, 3.62)), t, .25 if t < 100 else 1.6)
    flop = ss(t, 150, 162)
    y = Fig2((-.3, 1.05, lerp(.45, .25, flop)), cam, 1.12)
    def mug(f_, rh):
        f_.shape(sq(rh.x, rh.y+.05, .07, .08, 4), lin('#D9483B'), .016, False); f_.line([(rh.x+.07, rh.y+.08), (rh.x+.11, rh.y+.05), (rh.x+.07, rh.y+.02)], .014)
        for k in range(2): f_.line([(rh.x-.02+.04*k, rh.y+.15), (rh.x+.01+.04*k, rh.y+.24+.02*math.sin(t*.3+k)), (rh.x-.01+.04*k, rh.y+.31)], .012, WHITE, True, .7, taper=True)
    setMC(tube=False, rh=(.22, .78) if flop < .5 else (.2, .5), hold=mug if flop < .5 else None, bags=flop < .5)
    mary2(y, 0, 0, 1, 0, hrot=lerp(0, -.5, flop)+.02*math.sin(t*.2), kind='shock' if flop < .5 else 'sleep', look=0, blink=t in (44, 45, 46, 47, 90, 91, 92, 93), mopen=.5 if flop > .5 else 0)

def moodlight(d):
    for o in S.collection.all_objects:
        if o.type == 'LIGHT' and o.data.type == 'SUN': o.data.energy = lerp(0, 17, d)
        if o.type == 'LIGHT' and o.data.type == 'AREA': o.data.energy = lerp(40, 210, d)
    S.world.node_tree.nodes['Background'].inputs[1].default_value = lerp(.08, .55, d)

@shot('21', 1890, 1974, 'dawn')
def s21(f):
    t = f-1890
    cam = ck(t, [(0, (1.9, -7.6, 2.3), (3.0, -5.0, 1.4), 30, .06), (84, (1.75, -6.5, 1.32), (3.0, -5.0, 1.15), 35, .0)])
    shop(t, cheap=1 if t > 12 else 0, pile=min(26, max(0, (t-30)*.9)), sale_t=t-8)
    burst(Vector((3.05, -5.0, 1.6)), cam, t, 10, 10, .1, .3, '#FFE14A', 7)
    life(f, cam)

@shot('22', 1974, 2019, 'dawn')
def s22(f):
    t = f-1974
    c0, l0 = (.1, -7.6, 1.25), (-1.4, 1.5, 2.7)
    cam = ck(t, [(0, (-.5, -6.0, 1.0), (-.3, -4.5, 1.4), 26, .05), (45, (-.2, -7.4, 2.6), (-1.6, 1.5, 3.2), 22, -.02)])
    ws = sorted([w for w in WINS if w[3] < 0 and abs(w[2]-4.0) < .2 and -4 < w[1] < 9], key=lambda w: -w[1])[:6]
    for i, w in enumerate(ws):
        if t < 4+i*5: pane(w)
        else:
            x, y_, z, sd = w; n = -sd
            for s_ in (-1, 1): box((x+n*.15, y_+s_*.24*min(1, (t-4-i*5)/4), z), (.03, .5, 1.45), paint(lin('#8A3B4A')), .01)
    low = ss(t, 22, 36)
    y = Fig2(PLACE, cam, 1.2, True)
    setMC(mouth='frown' if t > 30 else None)
    mary2(y, 1-low, 0, 1-.04*low, 0, hrot=.10-.2*low, kind='aim', look=-1 if t > 30 else 1)
    longshadow(PLACE.x, PLACE.y); life(f, cam)

@shot('23', 2019, 2082, 'dawn')
def s23(f):
    t = f-2019
    c0, l0 = (.1, -7.8, 1.25), (.1, -4.2, 1.05)
    cam = orbit(t, 0, 63, (.0, -4.3), 3.6, 3.3, -70, -108, 1.1, 1.3, Vector((0, -4.3, 1.0)), 30, 30, -.04, .03)
    hand_over = t >= 24
    y = Fig2(Vector((-.6, -4.3, 0)), cam, 1.15, False)
    setMC(tube=not hand_over, rh=(.26, .6), mouth='smile' if t > 30 else None)
    mary2(y, .0, 0, 1, 0, hrot=.08, kind='aim' if t < 30 else 'happy' if False else 'aim', look=1, lh=(.1+.1*ss(t, 34, 42), .9+.5*ss(t, 34, 42)) if t > 30 else None)
    g = Fig2(Vector((.65, -4.3, 0)), cam, .85, False)
    MC.clear(); MC.update(GIRL); MC['tube'] = hand_over
    if not hand_over: MC['rh'] = (.28, .75-.2*ss(t, 10, 20))
    mary2(g, ss(t, 30, 42) if hand_over else 0, 0, 1+.04*pulse(t, 24, 4), 0, hrot=-.05, kind='aim', look=-1 if t < 30 else 0, smirk=1)
    setMC()
    longshadow(-.6, -4.3); longshadow(.65, -4.3); life(f, cam)

@shot('24', 2082, 2235, 'night', lambda f: 2096 <= f <= 2136 or any(0 <= f-2082-b < 6 for b in (60, 92, 120)))
def s24(f):
    t = f-2082
    c0, l0 = (.35, -6.6, 1.25), (.0, 0, 1.9)
    cam = ck(t, [(0, (.3, -6, 6.8), (0, 12, 10), 24, -.05), (60, (.35, -6.6, 1.25), (.0, 0, 1.9), 24, .0), (153, push((.35, -6.6, 1.25), (.0, 0, 1.9), .2), (0, 0, 1.9), 24, -.04)])
    booms = [60, 92, 120]; bk = max([pulse(t, b, 6) for b in booms])
    cam = jolt(cam, sum((shake(t, b, .03) for b in booms), Vector()))
    for i in range(3):          # searchlights
        a = .5*math.sin(t*.025+i*2.1); x0 = -8+i*8
        shaft([(x0-.4, 40, 2), (x0+.4, 40, 2), (x0+30*math.sin(a)+1.6, 40-6, 40), (x0+30*math.sin(a)-1.6, 40-6, 40)], '#DDE6FF', .35)
    for b in booms:
        if b <= t < b+30:
            k = t-b; p = Vector((-4+6*(b % 3), 34, 6+k*.25))
            h = Fig2(p, cam, 1)
            h.disc((0, 0), (1.5+.25*k)*(1 if k < 20 else (30-k)/10), lin('#FFB347' if k < 8 else '#8A6A8A'), 0, 2.5 if k < 8 else .4)
            if k < 4: h.disc((0, 0), 1.2+.4*k, lin('#FFF6C8'), 0, 4)
    glow = light('POINT', (2, 30, 8), (0, 0, 0), lin('#FF7A30'), 4000+30000*bk)
    walk = t/153; p = Vector((lerp(.9, -.4, walk), lerp(-2.2, -3.6, walk), 0))
    light('POINT', p+Vector((-.6, -1.3, 1.9)), (0, 0, 0), lin('#FFB070'), 90)
    y = Fig2(p, cam, 1.0, True); MC.clear(); MC.update(GIRL); MC['helmet'] = True
    aim = ss(t, 96, 110)
    mary2(y, aim, .6*ss(t, 110, 124)*(1-ss(t, 130, 132)), 1+.04*abs(math.sin(t*.42))*(1-aim)-.08*bk, .05*(1-aim), hrot=.06*math.sin(t*.42)*(1-aim)+.08*aim, kind='shock' if bk > .4 else 'aim', look=-1, step=(t*.42+.01) if aim < .5 else 0)
    setMC()
    if t >= 131 and t < 150: u = (t-131)/19; pea(p+Vector((-.7, 0, 1.9)).lerp(Vector(TW[:3]), u)+Vector((0, 0, .4*math.sin(math.pi*u))), .045)
    stars(cam)

def skyline(t, fall=0):
    for k, (x, h, c) in enumerate(((-.7, 2.3, '#4A3A6A'), (2.4, 2.4, '#3E3460'))):
        box((x, 8.0, h/2), (1.0, .8, h), emit(lin(c), .7), .03)
    a = ss(fall, 0, 1); b = box((.85, 8.4-1.2*a, 1.6-1.4*a), (1.1, .8, 3.2), emit(lin('#7A64A8'), 1.5), .03, (math.radians(-24*a), math.radians(-10*a), 0))
    for k in range(6):
        if a < .9: box((.6+.18*(k % 3), 8.0-1.2*a, 1.0+.55*(k//3)+1.0-1.4*a), (.12, .1, .18), emit(lin('#FFC868'), 2.2), 0, b.rotation_euler)

@shot('25', 2235, 2460, 'roomnight', lambda f: any(0 <= f-2235-b < 8 for b in (50, 171)))
def s25(f):
    t = f-2235
    cam = orbit(t, 0, 225, (-.3, 1.05), 3.0, 2.3, -78, -96, 1.95, 1.85, Vector((-.15, 1.8, 1.65)), 27, 27, .02, -.02)
    sir = .5+.5*math.sin(t*.45) if 20 <= t < 92 else 0
    light('POINT', (1.0, 3.8, 2.4), (0, 0, 0), lin('#FF3B3B'), 900*sir)
    ex = [50, 66, 82]; bk = max([pulse(t, b, 5) for b in ex])
    light('POINT', (.8, 6, 3), (0, 0, 0), lin('#FFB060'), 6000*bk)
    cam = jolt(cam, sum((shake(t, b, .025) for b in ex), Vector()))
    S.world.node_tree.nodes['Background'].inputs[1].default_value = .08+.5*bk
    skyline(t, (t-95)/22)
    if 95 <= t < 140:
        for k in range(10):
            rr = random.Random(k); u = (t-95-k*2)/20
            if 0 < u < 1: ball(Vector((.4+rr.uniform(0, .9), 8.0-u, 3.0-2.8*u*u)), .06+.04*rr.random(), paint(lin('#5A4680')), .01)
    for k in range(18):                                # dust from the ceiling
        rr = random.Random(k); k0 = 52+rr.uniform(0, 70)
        if k0 <= t < k0+24: ball(Vector((rr.uniform(-1.6, 1.2), rr.uniform(.2, 2.4), 4.0-(t-k0)*.13)), .018, paint(lin('#CBB48C')), 0)
    hit = 171; awake = t >= hit+2
    j = spring(t, hit+3, 10)
    g = Fig2((-.3, 1.05, lerp(.66, .8, max(0, min(1.1, j)))), cam, 1.15)
    sleeper2(g, .9*max(0, min(1, j))*(1-ss(t, 200, 214)) if awake else 0, 1+.02*math.sin(t*.16) if not awake else 1, (-.22+.02*math.sin(t*.16)+.05*bk) if not awake else .0,
             (0, -.05*(not awake)), 'sleep' if not awake else ('aim' if t > 205 else 'shock'), 0 if not awake else (0 if t > 205 else 1), t, .6*pulse(t, hit+3, 7) if awake else 0)
    if 150 <= t < hit: u = (t-150)/(hit-150); pea(Vector((.95, 2.75, 2.35)).lerp(Vector((-.12, .9, 2.18)), u)+Vector((0, 0, .2*math.sin(math.pi*u))), .055)
    if hit <= t < hit+14: k = t-hit; pea(Vector((-.12, .9, 2.18))+Vector((.07*k, -.02*k, .1*k-.013*k*k)), .055)
    burst(Vector((-.12, .8, 2.25)), cam, t, hit, 10, .1, .26)

# ---------------- moods ----------------
def mood_night(war=False):
    for o in S.collection.all_objects:
        if o.type == 'LIGHT':
            if o.data.type == 'SUN': o.data.energy = 0
            if o.data.type == 'AREA': o.data.energy = 0
            if o.data.type == 'POINT': o.data.energy *= 3.2
    m = light('SUN', (-6, 10, 12), (0, 0, 0), lin('#7C8CFF'), .9)
    w = S.world; n = w.node_tree.nodes; ra = next(x for x in n if x.type == 'VALTORGB'); e = ra.color_ramp.elements
    for el, c in zip(e, ['#3A2A56', '#2A2A5A', '#151A40', '#0A0F2A'] if not war else ['#B8562E', '#5A2A40', '#1A1838', '#0A0C22']): el.color = (*lin(c), 1)
    n['Background'].inputs[1].default_value = .9
    rr = random.Random(2)
    for w_ in WINS:
        if w_[2] > 3 and rr.random() < .35: pane(w_, '#FFB860', 2.6)
    for o in S.collection.all_objects:
        if o.type == 'MESH' and o.data.materials and o.data.materials[0].name.startswith('shaft'): o.hide_render = True
    for o in S.collection.all_objects:
        if o.type == 'MESH' and o.data.materials and o.data.materials[0].name.startswith('vol'):
            nd = o.data.materials[0].node_tree.nodes['Principled Volume']; nd.inputs['Color'].default_value = (*lin('#5A6AB0'), 1) if not war else (*lin('#C07050'), 1); nd.inputs['Density'].default_value = .012

def mood_roomnight():
    for o in S.collection.all_objects:
        if o.type == 'LIGHT':
            if o.data.type == 'SUN': o.data.energy = 0
            if o.data.type == 'AREA': o.data.energy = 40; o.data.color = lin('#8A96FF')
            if o.data.type == 'POINT': o.data.energy *= 2.2
    S.world.node_tree.nodes['Background'].inputs[1].default_value = .08
    for o in S.collection.all_objects:
        if o.type == 'MESH' and o.data.materials and o.data.materials[0].name.startswith('shaft'): o.hide_render = True

if GROUP == 'night': mood_night()
if GROUP == 'roomnight': mood_roomnight()
if GROUP == 'night' and ONLY and ONLY <= {'24'}: mood_night(True)

# ---------------- render ----------------
import numpy as np
S.render.engine = 'BLENDER_EEVEE'
for k, v in dict(taa_render_samples=32, use_raytracing=True, use_shadows=True, volumetric_tile_size='4', use_volumetric_shadows=True, volumetric_end=60, shadow_pool_size='1024', shadow_resolution_scale=.75).items():
    try: setattr(S.eevee, k, v)
    except Exception: pass
S.view_settings.view_transform = 'Standard'; S.render.use_persistent_data = True
S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = 1080, 1920, FPCT
OD = os.path.join(ROOT, 'full', 'frames' if FSTEP == 1 else 'prev'); os.makedirs(OD, exist_ok=True)
bpy.ops.object.select_all(action='DESELECT'); act = None
for o in list(S.collection.all_objects):
    if o.type == 'MESH' and o.visible_shadow and not o.hide_render and not (o.data.materials and o.data.materials[0].name.split('.')[0] in ('vol', 'puddle', 'shaft', 'blob')):
        if o.data.users > 1 or o.data.use_fake_user: o.data = o.data.copy(); o.data.use_fake_user = False
        o.select_set(True); act = o
bpy.context.view_layer.objects.active = act; bpy.ops.object.convert(target='MESH'); bpy.ops.object.join()
base_objs = set(S.collection.all_objects)
base_lights = {o.name: o.data.energy for o in S.collection.all_objects if o.type == 'LIGHT'}
wbg = S.world.node_tree.nodes['Background'].inputs[1].default_value
order = [k for k, v in SH.items() if v[2] == GROUP and (ONLY is None or k in ONLY)]
for name in order:
    a, b, grp, fn, fast = SH[name]
    rng = list(range(a, b, FSTEP)) if FSTEP > 0 else ([x for x in PICK if a <= x < b] if PICK else [a+(b-a)//2])
    for fr in rng:
        fp = os.path.join(OD, f'{fr:05d}.png')
        if FSTEP == 1 and os.path.exists(fp): continue
        isfast = fast(fr) and FSTEP == 1
        subs = [-.2, -.1, 0, .1, .2] if isfast else [0]
        S.eevee.taa_render_samples = 12 if isfast else 32
        acc = None
        for sb in subs:
            for o in [o for o in S.collection.all_objects if o not in base_objs]:
                d = o.data if o.type != 'EMPTY' else None
                bpy.data.objects.remove(o)
                if d is not None and getattr(d, 'users', 1) == 0:
                    if isinstance(d, bpy.types.Mesh): bpy.data.meshes.remove(d)
                    elif isinstance(d, bpy.types.Curve): bpy.data.curves.remove(d)
                    elif isinstance(d, bpy.types.Light): bpy.data.lights.remove(d)
            for o in S.collection.all_objects:
                if o.type == 'LIGHT' and o.name in base_lights and GROUP != 'roomnight': o.data.energy = base_lights[o.name]
            S.world.node_tree.nodes['Background'].inputs[1].default_value = wbg
            camd.dof.use_dof = False; INKS[0] = .85 if SETNUM == 1 else .72; setMC(); random.seed(fr)
            if GROUP == 'roomnight' and name != '20': moodlight(0)
            fn(fr+sb if sb else fr)
            S.render.filepath = fp; bpy.ops.render.render(write_still=True)
            if isfast:
                im = bpy.data.images.load(fp, check_existing=False); w_, h_ = im.size; px = np.empty(w_*h_*im.channels, np.float32); im.pixels.foreach_get(px)
                acc = px if acc is None else acc+px; bpy.data.images.remove(im)
        if isfast:
            im = bpy.data.images.new('out', w_, h_, alpha=True); im.pixels.foreach_set(acc/len(subs)); im.filepath_raw = fp; im.file_format = 'PNG'; im.save(); bpy.data.images.remove(im)
