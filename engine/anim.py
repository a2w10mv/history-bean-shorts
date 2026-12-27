"""10 s animated test. blender -b -P anim.py -- SHOT(1-4) pct step
Figures are redrawn every frame from pose numbers, so any pose is possible."""
import sys, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
a_ = sys.argv[sys.argv.index('--')+1:]
NUM, PCT_, STEP = int(a_[0]), int(a_[1]), int(a_[2])
src = open(os.path.join(HERE, 'frames.py'), encoding='utf-8').read()
setname = 'C' if NUM == 4 else 'A'
sys.argv = ['x', '--', setname, '100']
headsrc = src[:src.index("if SHOT in 'AB':")]
exec(compile(headsrc, os.path.join(HERE, 'frames.py'), 'exec'))
WINS = []; _w = window
def window(x, y, z, side, lit, w=.95, h=1.45):
    WINS.append((x, y, z, side)); _w(x, y, z, side, lit, w, h)
shared = src[src.index("if SHOT in 'AB':"):src.index("if SHOT == 'A':")]
roomsrc = src[src.index("if SHOT == 'C':"):src.index("S.render.engine")]
i0, i1 = roomsrc.index("    cam = ("), roomsrc.index("    light('SUN'")
exec(compile(shared+"\n"+roomsrc[:i0]+roomsrc[i1:], 'set', 'exec'))

# ---------- helpers ----------
def ss(f, a, b):
    t = max(0, min(1, (f-a)/(b-a))); return t*t*t*(t*(6*t-15)+10)
def lerp(a, b, t): return a+(b-a)*t
def lv(a, b, t): return Vector(a).lerp(Vector(b), t)
def spring(f, a, n=10., k=1.1):
    """0 -> 1 with overshoot."""
    t = (f-a)
    return 0 if t <= 0 else 1-math.exp(-t/(n*.35))*math.cos(k*t/ (n*.18)*.5)
def pulse(f, a, n): return math.exp(-(f-a)/n) if f >= a else 0

_bm = {}
def ball(c, r, mat, ink=0):
    k = (round(r, 3), mat.name, round(ink, 4))
    if k not in _bm:
        A, B = 18, 11; v = [(0, 0, r)]; fs = []
        for j in range(1, B):
            for i in range(A): th, ph = math.pi*j/B, math.tau*i/A; v.append((r*math.sin(th)*math.cos(ph), r*math.sin(th)*math.sin(ph), r*math.cos(th)))
        v.append((0, 0, -r)); n = len(v)-1
        fs += [(0, 1+i, 1+(i+1) % A) for i in range(A)]
        for j in range(B-2): fs += [(1+j*A+i, 1+(j+1)*A+i, 1+(j+1)*A+(i+1) % A, 1+j*A+(i+1) % A) for i in range(A)]
        b = 1+(B-2)*A; fs += [(n, b+(i+1) % A, b+i) for i in range(A)]
        m0 = len(fs)
        if ink:   # flipped outer shell = outline
            q = (r+ink)/r; o = len(v); v += [(x*q, y*q, z*q) for x, y, z in v[:o]]; fs += [tuple(o+i for i in f[::-1]) for f in fs[:m0]]
        me = bpy.data.meshes.new('ball'); me.from_pydata(v, [], fs); me.materials.append(mat); me.materials.append(emit(INK, 1, True)); me.use_fake_user = True
        for i, p in enumerate(me.polygons): p.use_smooth = True; p.material_index = 1 if i >= m0 else 0
        me.update(); _bm[k] = me
    ob = bpy.data.objects.new('ball', _bm[k]); ob.location = c; S.collection.objects.link(ob); return ob

class Fig2(Fig):
    xf = None
    def line(s, pts, w, *a, **k):
        x = s.xf
        if x: pts = [x(Vector(p)) for p in pts]
        s.xf = None; super().line(pts, w, *a, **k); s.xf = x
    def shape(s, pts, col, ink=.026, *a, **k):
        x = s.xf; ink *= {1: .85, 2: .62, 3: 1, 4: .72}[NUM]
        if x: pts = [x(Vector(p)) for p in pts]
        s.xf = None; super().shape(pts, col, ink, *a, **k); s.xf = x

HCOL = (1., .984, .961); CACHE[('c', HCOL, .3)] = headmat()
def head(f, x, z, r=.30):
    p = []
    for i in range(64):
        a = i*math.tau/64; s_ = math.sin(a); p.append((x+r*math.cos(a)*(1+.045*s_), z+r*1.06*s_))
    f.shape(p, HCOL, .027, False)
    g = -1 if f.e.scale.x < 0 else 1          # warm rim on the sun side
    f.line([(x+g*r*.90*math.cos(a), z+r*.955*math.sin(a)) for a in [math.radians(d) for d in range(-38, 40, 6)]], .030, lin('#FFD58A'), glow=.75, taper=True)

def groups(f, sq=1., lean=0., hrot=0., hoff=(0, 0), neck=.92):
    B = lambda p: Vector((p.x/math.sqrt(sq)+lean*p.y, p.y*sq))
    c, s = math.cos(hrot), math.sin(hrot)
    def H(p):
        d = Vector((p.x, p.y-neck)); q = Vector((c*d.x-s*d.y, s*d.x+c*d.y+neck)); q += Vector(hoff)
        n = B(Vector((0, neck))); return Vector((q.x+n.x, q.y-neck+n.y))
    return B, H

def eyeset(f, x, z, kind, look=0, s=1, blink=False):
    if blink and kind != 'sleep': kind = 'sleep'
    face(f, x, z, kind, look, s)

def mary2(f, up=1, puff=0, sq=1, lean=0, hrot=0, hoff=(0, 0), kind='aim', look=1, blink=False, step=0, recoil=0, lh=None, smirk=0, mopen=0):
    B, H = groups(f, sq, lean, hrot, hoff)
    for x, d, ph in ((-.075, -1, 0), (.075, 1, math.pi)):
        l = max(0, math.sin(step+ph))*.09 if step else 0; k = .07*math.cos(step+ph) if step else 0
        f.line([B(Vector((x, .35))), (x+d*.012+k*.5, .17+l*.6), (x+d*.004+k, .02+l)], .034); f.line([(x+k, .02+l), (x+k+d*.085, .012+l)], .038, sm=False)
    f.xf = B
    if lh is None: stick(f, [(-.15, .82), (-.31, .68), (-.18, .5)]); hand(f, (-.18, .5))
    capsule(f, .2+.025*puff, .27, .93, lin('#2A9D8F'))
    f.shape([(-.11, .66), (.12, .66), (.165, .42), (.14, .33), (-.13, .33), (-.155, .42)], lin('#F6ECD6'), .016)
    f.line([(-.1, .66), (-.1, .88)], .024, lin('#F6ECD6')); f.line([(.11, .66), (.1, .88)], .024, lin('#F6ECD6'))
    f.shape([(.0, .53), (.12, .54), (.115, .41), (.01, .41)], lin('#E3CFA2'), .012)
    for q in ((.03, .55), (.065, .56), (.095, .548)): f.disc(q, .019, lin('#B9D64C'), .008)
    f.line([(.01, .5), (.115, .505)], .008)
    f.shape([(-.17, .9), (0, .82), (.17, .9), (.19, .82), (.04, .72), (0, .74), (-.04, .72), (-.19, .82)], lin('#D9483B'), .018)
    for q in ((-.11, .835), (-.05, .785), (.06, .785), (.12, .835)): f.disc(q, .013, WHITE, 0)
    f.line([(.1, .34), (.02, .33), (-.06, .335)], .008); f.line([(-.1, .6), (-.115, .48)], .008); f.disc((-.04, .6), .012, lin('#D9483B'), .006)
    f.xf = H; z = 1.2; hair = lin('#B4AFBF')
    f.disc((-.25, z+.15), .1, hair, .024); f.line([(-.31, z+.16), (-.25, z+.2), (-.2, z+.17)], .01, taper=True)
    head(f, 0, z)
    f.shape([(-.305, z-.02), (-.29, z+.14), (-.2, z+.26), (0, z+.32), (.2, z+.25), (.275, z+.13), (.16, z+.17), (.0, z+.155), (-.13, z+.14), (-.22, z+.06)], hair, .02)
    for k in range(4): f.line([(-.25+k*.02, z+.02+k*.05), (-.16+k*.05, z+.13+k*.018), (-.02+k*.06, z+.175+k*.016)], .009, lin('#77718A'), taper=True)
    b = .05*recoil   # hat hops
    f.shape([(-.34, z+.245+b), (-.15, z+.2+b), (.12, z+.195+b), (.34, z+.225+b), (.33, z+.26+b), (.1, z+.27+b), (-.15, z+.275+b)], lin('#4A2E6E'), .02)
    f.shape([(-.215, z+.26+b), (-.205, z+.43+b), (-.1, z+.475+b), (.02, z+.45+b), (.12, z+.475+b), (.205, z+.42+b), (.215, z+.25+b), (0, z+.235+b)], lin('#62408E'), .022)
    f.shape([(-.217, z+.265+b), (-.212, z+.325+b), (0, z+.305+b), (.212, z+.315+b), (.217, z+.255+b), (0, z+.24+b)], lin('#E8B23C'), .014)
    f.line([(-.16, z+.35+b), (-.15, z+.41+b), (-.12, z+.435+b)], .02, lin('#A98AD0'), glow=.4, taper=True)
    eyeset(f, 0, z+.03, kind, look, 1, blink)
    f.disc((.155+.02*puff, z-.11), 0.05+.028*puff, lin('#F8C3B2'), .010*puff if puff > .25 else 0, .5)
    f.line([(.13, z-.065+.03*puff), (.18+.03*puff, z-.06+.04*puff), (.205+.05*puff, z-.1)], .011, taper=True)
    m0, a0 = H(Vector((.10, z-.135))), H(Vector((.68, z+.28)))
    d0 = (a0-m0).normalized(); m0 -= d0*recoil*.05; a0 -= d0*recoil*.05
    m, a = B(Vector((.20, .38))).lerp(m0, up), B(Vector((.52, .92))).lerp(a0, up)
    f.xf = None
    if up > .8: f.disc(m, .027, INK, 0)
    elif mopen: f.xf = H; f.disc((.06*look, z-.15), .02+.045*mopen, lin('#4A1622'), .018); f.xf = None
    else: f.xf = H; f.line([(.05*look-.05, z-.15), (.05*look, z-.162-.004*smirk), (.05*look+.07, z-.14+.012*smirk)], .016); f.xf = None
    f.line([m, a], .056, sm=False); f.line([m, a], .033, lin('#E8AC40'), False)
    d = a-m; h = m+d*.52
    for q in (.26, .78): f.disc(m+d*q, .028, lin('#A5652A'), .011)
    s0 = B(Vector((.15, .83))); e = (s0+h)/2+Vector((.15, -.13)); stick(f, [s0, e, (h.x+.015, h.y-.02)]); hand(f, h, .04)
    if lh is not None:
        l0 = B(Vector((-.15, .82))); l1 = Vector(lh); mid = (l0+l1)/2+Vector((-.13, -.09)); stick(f, [l0, mid, l1]); hand(f, l1, .04)
    return a

def bobby2(f, t):
    br = math.sin(t*.11); B, H = groups(f, 1+.015*br, .0, .10*math.sin(t*.11-.6)+.06, (0, 0))
    for x, d in ((-.075, -1), (.075, 1)): stick(f, [(x, .35), (x+d*.012, .17), (x, .02)]); f.line([(x, .02), (x+d*.085, .012)], .04, sm=False)
    f.xf = B; capsule(f, .2, .27, .93, lin('#2F5FB8'))
    f.line([(-.2, .5), (.2, .5)], .04, INK, False); f.disc((0, .5), .034, lin('#F3C858'), .012)
    for zz in (.82, .72, .61): f.disc((0, zz), .017, lin('#F3C858'), .009)
    stick(f, [(-.15, .82), (-.33, .62), (-.17, .5)]); stick(f, [(.15, .82), (.33, .62), (.17, .5)])
    f.xf = H; z = 1.2; head(f, 0, z)
    f.shape([(-.32, z+.12), (-.24, z+.2), (-.215, z+.42), (-.1, z+.53), (0, z+.55), (.1, z+.53), (.215, z+.42), (.24, z+.2), (.32, z+.12), (0, z+.16)], lin('#274F9E'), .026)
    f.line([(-.23, z+.2), (0, z+.235), (.23, z+.2)], .014); f.disc((0, z+.35), .058, lin('#F3C858'), .016)
    face(f, 0, z+.03, 'sleep')
    f.shape([(-.14, z-.1), (-.06, z-.055), (0, z-.07), (.06, z-.055), (.14, z-.1), (.05, z-.11), (0, z-.095), (-.05, z-.11)], lin('#8A552F'), .012)
    f.disc((.015, z-.155), .026+.012*max(0, br), INK, 0)
    f.xf = None
    for i in range(3):
        u = ((t/40+i/3) % 1); k = .03+.055*u
        q = (.26+.10*math.sin(u*6), 1.75+.6*u)
        if .06 < u < .94: f.line([(q[0]-k, q[1]+k), (q[0]+k, q[1]+k), (q[0]-k, q[1]-k), (q[0]+k, q[1]-k)], .018+.016*u, WHITE, False, 1.0)

def sleeper2(f, up=0, sq=1, hrot=0, hoff=(0, 0), kind='sleep', mouth=0, t=0, cap=0, wave=0, peas=()):
    B, H = groups(f, sq, 0, hrot, hoff, .70); f.xf = B
    capsule(f, .22, -.1, .68, lin('#F3E9D4'))
    for x in (-.11, 0, .11): f.line([(x, .6), (x*1.08, .0)], .024, lin('#6FA2D8'), False)
    f.shape([(-.15, .66), (0, .6), (.15, .66), (.12, .56), (0, .52), (-.12, .56)], lin('#FFF8E6'), .014); f.disc((.0, .43), .015, lin('#D9483B'), .007)
    f.xf = None
    for g in (-1, 1):
        sh = B(Vector((g*.18, .55))); w = wave*.07*math.sin(t*1.1+g)
        el = lv((g*.34, .34), (g*.44, .57), up); ha = lv((g*.2, .16), (g*.5+w, .93+w), up)
        stick(f, [sh, el, ha], .036); hand(f, ha, .042)
        if up > .5:
            for a in (-.75, -.1, .5): f.line([ha, (ha.x+.095*math.sin(a), ha.y+.095*math.cos(a))], .022, sm=False)
    f.xf = H; z = 1.0; hr = lin('#A4552C'); head(f, 0, z, .33)
    f.shape([(-.335, z+.03), (-.4, z+.14), (-.34, z+.16), (-.42, z+.3), (-.3, z+.28), (-.3, z+.42), (-.17, z+.34), (-.06, z+.42), (.02, z+.34), (.06, z+.27), (-.04, z+.2), (-.08, z+.25), (-.15, z+.16), (-.2, z+.2), (-.25, z+.1)], hr, .022, False)
    for k in range(4): f.line([(-.28+k*.06, z+.14+k*.03), (-.31+k*.07, z+.25+k*.02), (-.28+k*.07, z+.32+k*.01)], .01, lin('#6E3217'), taper=True)
    c = cap; tx, tz = .645+.05*abs(c), z+.03+.55*c
    f.shape([(-.12, z+.33), (.12, z+.27), (.29, z+.16), (.4, z+.22+.15*c), (.5, z+.28+.3*c), (.6, z+.2+.45*c), (tx-.015, tz+.03), (tx+.045, tz+.17), (.62, z+.38+.45*c), (.4, z+.5+.2*c), (.15, z+.53), (-.06, z+.47)], lin('#D9483B'), .024)
    f.shape([(-.14, z+.36), (.12, z+.3), (.31, z+.17), (.28, z+.1), (.1, z+.235), (-.15, z+.285)], lin('#FFF3DC'), .02)
    f.line([(.02, z+.43), (.15, z+.48), (.28, z+.48)], .022, lin('#FF9480'), glow=.4, taper=True)
    f.disc((tx, tz), .062, HEAD, .022)
    eyeset(f, .03, z, kind, 0, 1.1)
    if mouth > .15:
        k = mouth
        f.shape([(-.07, z-.13), (.13, z-.13), (.12, z-.13-.09*k), (.03, z-.13-.135*k), (-.06, z-.13-.09*k)], lin('#4A1622'), .02)
        if k > .6:
            f.shape([(-.055, z-.135), (.115, z-.135), (.105, z-.165), (-.045, z-.165)], HEAD, .008, False, .5)
            f.disc((.03, z-.13-.102*k), .04, lin('#E8756A'), 0, .4, None, .02); f.shape([(-.27, z+.1), (-.305, z+.01), (-.27, z-.03), (-.235, z+.01)], lin('#7CC4F2'), .012)
    elif kind == 'sleep': f.disc((.03, z-.15), .022+.016*(.5+.5*math.sin(t*.16)), INK, 0)
    else: f.line([(-.06, z-.155), (.03, z-.16), (.12, z-.155)], .018)
    for q in peas: f.disc(q, .045, lin('#B9D64C'), .016, .5)
    if kind == 'sleep':
        k = .5+.5*math.sin(t*.16); f.disc((.12+.05*k, z-.08-.02*k), .02+.065*k, lin('#BFE6FA'), .012, .6); f.disc((.10+.04*k, z-.06), .008+.012*k, WHITE, 0, 1)
    f.xf = None

# ---------- camera ----------
camd = bpy.data.cameras.new('c'); camo = bpy.data.objects.new('c', camd); S.collection.objects.link(camo); S.camera = camo
camd.sensor_fit = 'VERTICAL'; camd.sensor_height = 36
def setcam(loc, look, lens, roll=0, focus=None, fstop=2):
    camd.lens = lens; camo.location = loc
    camo.rotation_euler = (Vector(look)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); camo.rotation_euler.rotate_axis('Z', roll)
    camd.dof.use_dof = focus is not None
    if focus: camd.dof.focus_distance = focus; camd.dof.aperture_fstop = fstop
def shake(f, a, amp, n=7):
    k = amp*max(0, 1-(f-a)/n) if f >= a else 0
    return Vector(((-1)**int(f)*k, 0, (-1)**int(f//2)*k*.7))

def cardlines(p, cam, r0, r1, n=9, col='#FFF2B8'):
    h = Fig2(p, cam, 1)
    for k in range(n):
        a = k*math.tau/n+.2; h.line([(r0*math.cos(a), r0*math.sin(a)), (r1*math.cos(a), r1*math.sin(a))], .03, lin(col), False, 1.0)

PLACE = Vector((-.12, -4.5, .02))
_sm = []
def longshadow(x, y):
    if not _sm:
        m, n, l, o = base('blob'); e = n.new('ShaderNodeEmission'); e.inputs[0].default_value = (.02, .01, .09, 1)
        tr = n.new('ShaderNodeBsdfTransparent'); mx = n.new('ShaderNodeMixShader'); mx.inputs[0].default_value = .5
        l.new(tr.outputs[0], mx.inputs[1]); l.new(e.outputs[0], mx.inputs[2]); l.new(mx.outputs[0], o.inputs[0]); m.surface_render_method = 'BLENDED'; _sm.append(m)
    def piece(c, w, l_):
        mesh('ls', [(x+c*-.2+w*math.cos(a)-.2*l_*math.sin(a)*-1*-1, y-c+l_*math.sin(a), .052) for a in [i*math.tau/28 for i in range(28)]], [tuple(range(28))], _sm[0]).visible_shadow = False
    piece(.95, .30, .52); piece(1.72, .40, .30)
    for d in (-.09, .09): mesh('ls', [(x+d-.03, y, .052), (x+d+.03, y, .052), (x+d-.07, y-.48, .052), (x+d-.15, y-.48, .052)], [(0, 1, 2, 3)], _sm[0]).visible_shadow = False

def shot1(f):
    u = ss(f, 0, 30); loc = lv((1.7, -11.5, 7.2), (-.45, -7.5, 1.2), u); look = lv((.6, 12, 11.5), (-.38, -2, 1.72), ss(f, 2, 32))
    loc = lv(loc, (-.34, -6.75, 1.22), max(0, f-30)/78*.95); look = lv(look, (-.30, -3, 1.45), ss(f, 30, 108))
    cam = Vector(loc); setcam(cam, look, 26, lerp(-.10, .05, u)+.01*max(0, f-30)/78)
    walking = f < 36; px = lerp(1.5, 0, ss(f, 2, 36)) if walking else 0
    stop = pulse(f, 36, 4)*math.sin((f-36)*.8) if f >= 36 else 0
    inh = ss(f, 92, 106); ant = math.sin(math.pi*ss(f, 78, 86)); up = min(1.07, spring(f, 85, 10)) if f > 85 else 0
    glance = ss(f, 41, 45)*(1-ss(f, 51, 55)); track = ss(f, 62, 66)*(1-ss(f, 74, 77)); gulp = math.sin(math.pi*ss(f, 75, 82))
    lo = 1-2*glance-.6*track
    hip, pocket, flick = Vector((-.18, .5)), Vector((.06, .52)), Vector((-.12, 1.02))
    lh = hip.lerp(pocket, ss(f, 53, 58)).lerp(flick, ss(f, 60, 65)).lerp(hip, ss(f, 70, 78)) if f >= 53 else None
    if f > 58 and f <= 60: lh = pocket+Vector((0, -.02))
    y = Fig2(PLACE+Vector((px, 0, 0)), cam, 1.2, True)
    bob = .04*abs(math.sin(f*.42)) if walking else 0
    mary2(y, up=up, puff=inh*.8, sq=1-.07*ant+.05*inh+bob-.08*gulp-.05*max(0, stop)+.03*track+(.01*math.sin(f*.17) if not walking else 0),
          lean=(.07 if walking else 0)+.06*stop-.05*inh-.05*glance-.06*ant, hrot=(.06*math.sin(f*.42) if walking else 0)+.08*inh-.12*ant+.10*glance-.05*stop-.30*track+.12*gulp,
          hoff=(0, .03*track-.02*gulp), kind='aim', look=lo, blink=f in (39, 40, 41, 53, 54) or 76 <= f <= 80, step=f*.42+.01 if walking else 0, lh=lh, smirk=1 if 44 < f < 62 else 0, mopen=track if 66 < f < 76 else 0)
    if 65 <= f < 76:    # tossed pea
        k = (f-65)/11; p = flick.lerp(Vector((-.03, 1.1)), k)+Vector((0, .95*4*k*(1-k)*.55)); y.disc(p, .03, lin('#B9D64C'), .014, .6)
    bobby2(Fig2((1.45, -1.2, .05), cam, 1.0, False, .05), f)
    longshadow(PLACE.x+px, PLACE.y); longshadow(1.45, -1.2)
    life(f, cam)
FIRE = 36
def shot2(f):
    push = 1-.0026*f
    loc = Vector((-.62, -4.5-1.86*push, 1.42))
    rec = pulse(f, FIRE, 4.5); pan = ss(f, FIRE+3, 57)
    setcam(loc+shake(f, FIRE, .016), (-.47-1.25*pan, -4.1, 1.50+.75*pan), 26, .05-.10*pan, 1.65, 1.0)
    puff = .5+.5*ss(f, 0, 24); tremble = .006*math.sin(f*2.4)*ss(f, 14, 34) if f < FIRE else 0
    puff *= 0.0 if f > FIRE+1 else 1
    if f > FIRE+1: puff = -.0
    y = Fig2(PLACE, loc, 1.2, True)
    tip = mary2(y, 1, puff, 1+.02*ss(f, 0, 30)*(f < FIRE)-.09*rec+.03*ss(f, 26, 36)*(f < FIRE), -.05*ss(f, 0, 30)+.12*rec*0+(.10*pulse(f, FIRE, 6)), hrot=.10+tremble-.16*rec, hoff=(tremble-.05*rec, 0), kind='aim', blink=f in (8, 9, 10, 11) or 0 < f-FIRE < 5 or f in (62, 63, 64), recoil=rec)
    bpy.context.view_layer.update(); w = y.e.matrix_world @ Vector((tip.x, -.2, tip.y))
    if f >= FIRE:
        k = f-FIRE; dr = Vector((-.83, .1, .56))
        if k < 14: pea(w+dr*(.05+.033*k), .034)
        if k < 5: cardlines(w, loc, .05+.03*k, .12+.045*k)
        for j in range(5):   # puff of breath
            r = .03+.007*k
            if k < 12: pf = Fig2(w+dr*(.02+.012*k*(1+j*.35))+Vector((0, 0, .02*math.sin(j*2.1)*k*.3)), loc, 1); pf.disc((0, 0), max(.004, r*(1-k/12)*1.2), lin('#FFF8EC'), .006, .6)
TW = min([w for w in WINS if w[3] < 0 and 3.9 < w[2] < 4.1 and w[1] > -1], key=lambda w: abs(w[1]-2.2)) if WINS else (0, 0, 0, 0)
def curve(u):
    P = [Vector((-.9, -4.4, 1.9)), Vector((-.9, -1.0, 3.4)), Vector((.6, TW[1]-.3, 4.15)), Vector((-3.28, TW[1], TW[2]))]
    v = 1-u; return P[0]*v**3+P[1]*3*v*v*u+P[2]*3*v*u*u+P[3]*u**3
def shot3(f):
    u = (f/36)**1.25; p = curve(min(1, u*.92+.10)); back = curve(max(0, u*.93)) ; back.z += .10*(1-u)
    look = curve(min(1, u*.92+.16)) if u < .8 else Vector((-3.6, TW[1], TW[2]))
    if (look-back).length < .05: look = back+Vector((-1, 0, 0))
    setcam(back, look, 20, .25*math.sin(u*math.pi))
    if u < .93: pea(p, .055)
    if u < .86:
        for k in range(8):      # speed lines at the frame edge
            ang = k*math.tau/8+.3; d = (look-back).normalized(); rt = d.cross(Vector((0, 0, 1))).normalized(); upv = rt.cross(d)
            c0 = back+d*1.4+(rt*math.cos(ang)*.62+upv*math.sin(ang)*1.0); c1 = back+d*(1.9+.5*((k*.37+f*.21) % 1))+(rt*math.cos(ang)*.62+upv*math.sin(ang)*1.0)
            n_ = (rt*-math.sin(ang)+upv*math.cos(ang))*.008
            if (k+int(f)) % 3: mesh('sl', [c0-n_, c0+n_, c1], [(0, 1, 2)], emit(lin('#FFF6DC'), .9)).visible_shadow = False
_pm = paint(lin('#A9CF3C'), rough=.45)
def pea(p, r=.035): ball(p, r, _pm, r*.2)
random.seed(3)
RAIN = [(44+random.uniform(0, 34), random.uniform(.45, 1.15), random.uniform(1.8, 2.9), random.uniform(-1.3, .55), random.uniform(0, 1.9)) for _ in range(46)]
RAIN = [(a0, a1, a2, a3, max(1.45, a4) if a3 < .25 else a4) for a0, a1, a2, a3, a4 in RAIN]
RAIN += [(48+random.uniform(0, 28), random.uniform(.9, 1.2), random.uniform(1.9, 2.8), random.uniform(.3, .6), random.uniform(0, 1.2)) for _ in range(14)]
_rest = []
_rr = []
for r in sorted(RAIN):
    ex, ey = r[3], r[4]
    for _ in range(300):
        if all((ex-a)**2+(ey-b)**2 > .0150 for a, b in _rest): break
        ex, ey = (random.uniform(.28, .74), random.uniform(-.05, 1.9)) if random.random() < .65 else (random.uniform(-1.3, .2), random.uniform(1.5, 1.95))
    else: continue
    _rest.append((ex, ey)); _rr.append((r[0], r[1], r[2], ex, ey))
RAIN = _rr
def rainpos(r, f):
    """window -> ballistic hop -> rest on the quilt."""
    t0, wx, wz, ex, ey = r; k = f-t0
    if k < 0: return None
    if k < 12: u = k/12; return Vector((lerp(wx, ex, u), lerp(2.8, ey, u), lerp(wz, .90, u)+.5*math.sin(math.pi*u)))
    k -= 12
    if k < 9: u = k/9; return Vector((ex-.14*u, ey-.22*u, .90+.26*math.sin(math.pi*u)))
    return Vector((ex-.14, ey-.22, .90))
HIT = 27
def shot4(f):
    z0 = ss(f, HIT+4, HIT+12); settle = max(0, f-HIT-12)/65
    loc = lv((.05, -.95, 1.95), (.35, -2.5, 1.92), z0); loc = lv(loc, (.08, -1.15, 1.9), ss(settle, .25, 1.0))
    if f < HIT: loc = loc+Vector((0, .006*f, 0))
    look = lv((-.12, 2, 1.62), (-.02, 2, 1.55), z0)
    setcam(Vector(loc)+shake(f, HIT, .02)+shake(f, HIT+6, .03), look, 27, lerp(.03, -.045, z0))
    cam = Vector(loc); j = spring(f, HIT+5, 12); bonk = pulse(f, HIT, 4); dead = f >= 66
    ant = math.sin(math.pi*ss(f, HIT+1, HIT+7)); n = 1.15
    hop = .30*math.sin(math.pi*max(0, min(1, (f-HIT-5)/11)))
    up = max(0, min(1.1, j))*(1-ss(f, 60, 68))
    body = Vector((-.3, 1.05, lerp(.66, .86, max(0, min(1.15, j)))+hop))
    g = Fig2(body, cam, n)
    for i in range(14):
        dd = Fig2((-.9+.16*i+.1*math.sin(f*.05+i), 1.6-.15*(i % 5), 1.1+((i*.37+f*.004) % 1.7)), cam, 1); dd.disc((0, 0), .008+.004*(i % 3), lin('#FFE9B0'), 0, 1.2)
    awake = f >= HIT+4
    on = [(-.04, 1.40), (.13, 1.36), (-.2, 1.36)][:max(0, int((f-58)//5))] if f >= 63 else []
    sleeper2(g, up, (1+.02*math.sin(f*.16) if not awake else 1)-.16*ant+.14*pulse(f, HIT+6, 4), (-.22+.02*math.sin(f*.16))*(1-max(0, min(1, j)))+.18*bonk-.09*math.sin(f*.9)*(awake and not dead)*.5,
             (0, -.05*(not awake)), 'sleep' if not awake else ('aim' if dead else 'shock'), 0 if not awake else (0 if dead else 1), f, (.75*pulse(f, HIT+5, 7))*math.cos((f-HIT)*.5) if awake else 0, 1 if awake and not dead else 0, on)
    s_, e_ = Vector((.95, 2.75, 2.35)), Vector((-.12, .9, 2.18))
    if 16 <= f < HIT: pea(lv(s_, e_, (f-16)/(HIT-16))+Vector((0, 0, .2*math.sin(math.pi*(f-16)/(HIT-16)))), .055)
    if HIT <= f < HIT+16: k = f-HIT; pea(e_+Vector((.07*k, -.02*k, .10*k-.013*k*k)), .055)
    if 14 <= f < 21: cardlines((.95, 2.6, 2.35), cam, .06+.03*(f-14), .16+.04*(f-14))
    if HIT <= f < HIT+6: cardlines(e_+Vector((0, -.15, .1)), cam, .10+.04*(f-HIT), .22+.06*(f-HIT), 10)
    for r in RAIN:
        p = rainpos(r, f)
        if p: pea(p, .052)
        if p and 0 <= f-r[0] < 4 and int(r[0]) % 2: cardlines((r[1], 2.6, r[2]), cam, .04+.03*(f-r[0]), .1+.05*(f-r[0]), 7)


def shaft(pts, col, s):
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
    l.new(tr.outputs[0], ad.inputs[0]); l.new(e.outputs[0], ad.inputs[1]); l.new(ad.outputs[0], o.inputs[0]); m.surface_render_method = 'BLENDED'
    ob = mesh('shaft', pts, [(0, 1, 2, 3)], m); uv = ob.data.uv_layers.new()
    for i, q in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): uv.data[i].uv = q
    ob.visible_shadow = False

def life(f, cam):
    for i, (x, y, z) in enumerate(((-4.4, 4.5, 10.2), (4.5, 1.5, 10.0), (-4.5, 13, 10.5))):   # chimney smoke
        s = Fig2((x, y, z), cam, 1)
        for j in range(5):
            u = ((f/70+j/5+i*.3) % 1); s.disc((.9*u+.12*math.sin(u*9), 2.4*u), (.16+.38*u)*(1 if u < .8 else (1-u)*5), lin('#B9AEC4'), 0, .22)
    for i, (x, y, fl) in enumerate(((-1.75, -2.2, 0), (-2.1, -1.0, 1), (-1.3, -.6, 0))):      # pigeons
        hop = .06*abs(math.sin(f*.23+i*2)); g = Fig2((x, y, .05+hop), cam, .62, bool(fl)); pk = .10*max(0, math.sin(f*.19+i*1.7))
        for q in (-.03, .06): g.line([(q, .1), (q+.02, 0)], .02, lin('#E0833E'), False)
        g.shape([(-.3, .2), (-.1, .3), (.12, .34), (.2, .22), (.1, .1), (-.1, .1)], lin('#8D93B8'), .03)
        g.disc((.19, .4-pk), .09, lin('#6C74A6'), .026); g.shape([(.26, .42-pk), (.36, .38-pk), (.26, .36-pk)], lin('#F0B93B'), .014, False); g.disc((.21, .42-pk), .02, INK, 0)
        g.line([(-.18, .22), (-.02, .26), (.06, .2)], .018)
    c = Fig2((-2.72, -.2, .86), cam, 1.0); w = .12*math.sin(f*.14)     # cat on a barrel
    c.line([(-.16, .06), (-.36, .1), (-.4+w, .32)], .075); c.line([(-.16, .06), (-.36, .1), (-.4+w, .32)], .045, lin('#E58A3C'))
    c.shape([(-.18, 0), (-.2, .22), (-.04, .38), (.14, .22), (.14, 0)], lin('#E58A3C'), .03); c.shape([(-.12, .42), (-.14, .58), (-.03, .52), (.08, .52), (.18, .58), (.17, .42), (.03, .31)], lin('#E58A3C'), .028)
    for q in (-.04, .09): c.disc((q, .44), .02, INK, 0)
    c.line([(.0, .385), (.025, .37), (.05, .385)], .012); c.line([(-.1, .26), (-.02, .22)], .016); c.line([(-.14, .16), (-.04, .14)], .016)

def dress_street():
    wood, dark, brass = paint(lin('#9A6136'), 'plank', axis='xz'), paint(lin('#2C3646'), rough=.5), paint(lin('#F0B93B'), rough=.3)
    for x, y, z in ((-2.75, -.2, .47), (-3.1, .5, .47), (3.0, 1.2, .47)):      # barrels
        cyl((x, y, z-.2), .3, .4, wood, r2=.36); cyl((x, y, z+.2), .36, .4, wood, r2=.3)
        for q in (-.28, .0, .28): cyl((x, y, z+q), .36-.16*abs(q), .05, dark, .008)
    for x, y, z, s in ((-3.0, -2.0, .36, .5), (-2.95, -1.45, .3, .4), (-3.0, -1.9, .8, .36), (2.95, -2.2, .36, .5), (3.1, -1.7, .34, .46)):   # crates
        box((x, y, z), (s, s, s), wood, .02, (0, 0, random.uniform(-.2, .2)), .02)
        for q in (-.4, .4): box((x, y-s*.52, z+q*s), (s*1.02, .03, s*.14), paint(lin('#C28A52')), .01)
    for k in range(9): ball((-3.0+random.uniform(-.16, .16), -1.9+random.uniform(-.14, .14), 1.02+.03*(k % 3)), .075, paint(lin('#D9382E' if k % 3 else '#8FBF3A'), rough=.4), .012)
    for s, y in ((-1, 2.0), (1, -1.4), (1, 7.5), (-1, 9.5)):     # striped awnings
        for k in range(7):
            m = paint(lin('#F3E6CC' if k % 2 else ('#D9483B' if s < 0 else '#2F8F86')))
            box((s*3.05, y+k*.3, 2.62), (1.0, .3, .05), m, .012, (0, s*.42, 0)); box((s*2.6, y+k*.3, 2.32), (.04, .29, .22), m, .01)
    for s, y, c in ((-1, .9, '#2F5FB8'), (1, -2.6, '#A3382E'), (-1, 6.5, '#2E7D6B'), (1, 4.2, '#62408E')):   # hanging signs
        box((s*3.15, y, 3.45), (.8, .05, .05), dark, .01); box((s*2.95, y, 3.08), (.62, .07, .55), paint(lin(c)), .02, bev=.05); box((s*2.95, y-.045, 3.08), (.46, .02, .4), paint(lin('#F3E6CC')), .01)
        cyl((s*2.95, y-.07, 3.08), .12, .05, brass, .012).rotation_euler = (math.pi/2, 0, 0)
        for q in (-.2, .2): box((s*2.95+q, y, 3.4), (.02, .02, .12), dark, .004)
    fl = [emit(lin(c), .75) for c in ('#E8506A', '#F5C542', '#F08CC0', '#FFF2E0')]; gr = paint(lin('#4F8F3A'))
    for x, y, z, sd in WINS:                                   # flower boxes
        if z > 3 and -7 < y < 14 and random.random() < .5:
            xx = x-sd*.34; box((xx, y, z-.78), (.28, 1.0, .22), paint(lin('#7A4B2E')), .014)
            for k in range(6): ball((xx+random.uniform(-.06, .06), y-.4+k*.16, z-.62+random.uniform(0, .08)), .1, gr, .012); ball((xx-sd*.08, y-.42+k*.165, z-.54+random.uniform(0, .08)), .05, random.choice(fl), .008)
    for s in (-1, 1):
        for y in (-5.2, -.1, 5.1, 10.2): cyl((s*3.4, y, 4), .07, 8, dark, .014); [box((s*3.4, y, q), (.2, .2, .07), dark, .008) for q in (1.5, 3.5, 5.5)]
        for y in (-3.6, -2.9, 3.2, 6.9):                        # posters
            c = random.choice(['#F3E6CC', '#F0B93B', '#E7A58C']); box((s*3.46, y, 1.75), (.03, .5, .7), paint(lin(c)), .01, (random.uniform(-.06, .06), 0, 0))
            for q in range(4): box((s*3.44, y, 1.98-q*.13), (.02, .36-.06*(q % 2), .045), paint(lin('#3A3050' if q else '#D9483B')), 0)
    pd = base('puddle'); q = pd[1].new('ShaderNodeBsdfPrincipled'); q.inputs['Base Color'].default_value = (.10, .13, .30, 1); q.inputs['Roughness'].default_value = .04; pd[2].new(q.outputs[0], pd[3].inputs[0])
    for x, y, r in ((1.0, -2.6, .5), (-.9, -1.8, .7), (.6, 1.5, .8)):
        mesh('puddle', [(x+r*(1+.22*math.sin(3*a+x))*math.cos(a), y+r*.6*(1+.2*math.cos(2*a))*math.sin(a), .030) for a in [i*math.tau/40 for i in range(40)]], [tuple(range(40))], pd[0])
    for k in range(26):                                         # litter, straw
        box((random.uniform(-2.2, 2.2), random.uniform(-6, 5), .035), (random.uniform(.05, .16), .02, .012), paint(lin(random.choice(['#E8D8A8', '#F3E6CC', '#C9A24A']))), .004, (0, 0, random.uniform(0, 3)))
    for x, y in ((2.2, 4), (1.2, 9), (2.6, 14)): shaft([(x+.9, y, 6.2), (x+2.4, y, 6.2), (x-2.6, y, 0), (x-5.2, y, 0)], '#FFD28A', .10)

def dress_room():
    wood, trim = paint(lin('#7A4327')), paint(lin('#E5D3AE')); pat = emit(lin('#5FA3A6'), .16)
    for i in range(12):                                         # wallpaper motif
        for j in range(8):
            x, z = -2.1+i*.38+(j % 2)*.19, 1.0+j*.4
            if not (-.35 < x < 1.9 and 1.1 < z < 3.4) and not (-2.0 < x < -1.0 and 2.1 < z < 3.4): cyl((x, 2.885, z), .055, .02, pat, 0, seg=4).rotation_euler = (math.pi/2, 0, 0)
    P = lambda x, z, w, h, c: box((x, 2.79, z), (w, .02, h), paint(lin(c)), .008)      # a little seascape
    P(-1.5, 2.95, .58, .38, '#9CCBEB'); P(-1.5, 2.56, .58, .4, '#2F7FA8'); P(-1.5, 2.72, .28, .07, '#7A3B22'); P(-1.47, 2.88, .16, .24, '#FFF3DC'); ball((-1.32, 2.78, 3.02), .05, emit(lin('#FFD25A'), 1), .008)
    box((-1.75, 2.72, 1.95), (.95, .36, .06), wood)                                    # shelf + books + jar
    for k, c in enumerate(('#A3382E', '#2F5FB8', '#E8B23C', '#2E7D6B', '#62408E', '#C98A52')): box((-2.1+k*.095, 2.7, 2.12+.02*(k % 3)), (.08, .24, .28+.04*(k % 3)), paint(lin(c)), .01, (0, .12 if k == 5 else 0, 0))
    cyl((-1.43, 2.68, 2.1), .09, .22, paint(lin('#8FC7C9'), rough=.2));
    cyl((1.68, 1.75, .98), .13, .05, paint(lin('#E8B23C'), rough=.3)); box((1.72, 1.8, .9), (.3, .22, .08), paint(lin('#2F5FB8')), .012, (0, 0, .3)); box((1.72, 1.8, .97), (.26, .2, .06), paint(lin('#D9483B')), .012, (0, 0, .1))
    for x in (1.12, 1.38):                                                              # boots
        cyl((x, .9, .22), .09, .4, paint(lin('#3A2D3F')), r2=.11); box((x, .78, .06), (.17, .36, .12), paint(lin('#3A2D3F')), .016, bev=.05)
    cyl((1.5, .1, .01), .8, .03, paint(lin('#2E8F8A')), .014, seg=40); cyl((1.5, .1, .03), .6, .03, paint(lin('#F0B93B')), .01, seg=40); cyl((1.5, .1, .05), .38, .03, paint(lin('#D8503A')), .01, seg=40)
    box((1.98, 2.8, 2.5), (.3, .05, .06), wood); box((2.0, 2.72, 2.1), (.36, .12, .75), paint(lin('#4B5E9A')), .02, (0, .06, 0), .05)    # coat on a hook
    th = emit(lin('#FFF3DC'), .7)                                                       # quilt stitches
    for i in range(6):
        for j in range(5):
            x, y = -1.2+i*.34, -.15+j*.34; z = .84+.05*math.sin(i*1.3+j)
            for q in (-.09, 0, .09): box((x+q, y-.125, z), (.045, .012, .008), th, 0); box((x-.125, y+q, z), (.012, .045, .008), th, 0)
    for k in range(3): shaft([(.1+k*.5, 2.6-.2*k, 3.0), (.5+k*.5, 2.6-.2*k, 3.0), (-.5+k*.42, 1.75, .7), (-1.3+k*.42, 1.75, .7)], '#FFDFA0', .17)

if NUM == 4: dress_room()
else: dress_street()
if NUM != 4:
    for o in S.collection.all_objects:
        if o.type == 'LIGHT' and o.data.type == 'SUN':
            if o.location.x > 0:
                o.location = (3.2, 20, 10.5); o.rotation_euler = (-Vector((3.2, 20, 10.5))).to_track_quat('-Z', 'Y').to_euler(); o.data.energy = 9; o.data.color = lin('#FFB868')
    fl = light('SUN', (14, 8, 13), (0, 0, 0), lin('#FFCB90'), 3.4); fl.data.use_shadow = False
else:
    for o in S.collection.all_objects:
        if o.type == 'LIGHT' and o.data.type == 'AREA': o.data.energy = 210
        if o.type == 'LIGHT' and o.data.type == 'SUN': o.data.energy = 17
if NUM in (1, 2):
    light('AREA', (-2, -8, 3), (.4, -4, 1.2), lin('#FFD9B0'), 120, 2); blob(PLACE.x, PLACE.y, .42); blob(1.45, -1.2, .45)
S.render.engine = 'BLENDER_EEVEE'
for k, v in dict(taa_render_samples=32, use_raytracing=True, use_shadows=True, volumetric_tile_size='4', use_volumetric_shadows=True, volumetric_end=60, shadow_pool_size='1024', shadow_resolution_scale=.75).items():
    try: setattr(S.eevee, k, v)
    except Exception as ex: print('skip', k)
S.view_settings.view_transform = 'Standard'; S.render.use_persistent_data = True
S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = 1080, 1920, PCT_
OD = os.path.join(HERE, 'anim' if STEP == 1 else 'prev'); os.makedirs(OD, exist_ok=True)
N = {1: 108, 2: 56, 3: 36, 4: 106}[NUM]
bpy.ops.object.select_all(action='DESELECT'); act = None
for o in list(S.collection.all_objects):
    if o.type == 'MESH' and o.visible_shadow and not (o.data.materials and o.data.materials[0].name.split('.')[0] in ('vol', 'puddle', 'shaft', 'blob')):
        if o.data.users > 1 or o.data.use_fake_user: o.data = o.data.copy(); o.data.use_fake_user = False
        o.select_set(True); act = o
bpy.context.view_layer.objects.active = act; bpy.ops.object.convert(target='MESH'); bpy.ops.object.join()
base_objs = set(S.collection.all_objects)
for fr in range(0, N, STEP):
    fp = os.path.join(OD, f's{NUM}_{fr:03d}.png')
    if STEP == 1 and os.path.exists(fp): continue
    fast = {1: fr < 32, 2: fr >= FIRE+3, 3: True, 4: HIT+3 <= fr <= HIT+14}[NUM] and STEP == 1
    subs = [-.2+.05*i_ for i_ in range(9)] if fast else [0]; S.eevee.taa_render_samples = 8 if fast else 32
    acc = None
    for sb in subs:
        for o in [o for o in S.collection.all_objects if o not in base_objs]:
            d = o.data if o.type != 'EMPTY' else None
            bpy.data.objects.remove(o)
            if d and d.users == 0 and isinstance(d, bpy.types.Mesh): bpy.data.meshes.remove(d)
        [shot1, shot2, shot3, shot4][NUM-1](max(0, fr+sb) if sb else fr)
        S.render.filepath = fp; bpy.ops.render.render(write_still=True)
        if fast:
            im = bpy.data.images.load(fp, check_existing=False); w_, h_ = im.size; px = np.empty(w_*h_*im.channels, np.float32); im.pixels.foreach_get(px)
            acc = px if acc is None else acc+px; bpy.data.images.remove(im)
    if fast:
        im = bpy.data.images.new('out', w_, h_, alpha=True); im.pixels.foreach_set(acc/len(subs)); im.filepath_raw = fp; im.file_format = 'PNG'; im.save(); bpy.data.images.remove(im)
