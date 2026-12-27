"""Story shots (template = the Ice King short; replace sets, characters and shots for a new story).
blender -b -P story.py -- GROUP pct step [shots|-] [pickframes]
  step 1 = final frames into FRAMES (skips existing files); step 0 = preview the pick frames into PROJ/prev
Ice King groups:
GROUP: harbor | sea | lake | tropic | india | hold | tavern | jail"""
import sys, os, math, random
PROJ = os.path.dirname(os.path.abspath(__file__))           # this story's folder
ENGINE = os.environ.get('BEAN_ENGINE') or next(
    (p for p in (
        os.path.join(os.path.expanduser('~'), '.gemini', 'config', 'skills', 'history-bean-shorts', 'engine'),
        os.path.join(os.path.expanduser('~'), '.claude', 'skills', 'history-bean-shorts', 'engine'),
    ) if os.path.isdir(p)),
    os.path.join(os.path.expanduser('~'), '.gemini', 'config', 'skills', 'history-bean-shorts', 'engine'),
)
FRAMES = os.environ.get('BEAN_FRAMES') or os.path.join(PROJ, 'frames')   # set BEAN_FRAMES to a roomy drive (D:)
_a = sys.argv[sys.argv.index('--')+1:]
IG, IPCT, ISTEP = _a[0], int(_a[1]), int(_a[2])
IONLY = set(_a[3].split(',')) if len(_a) > 3 and _a[3] != '-' else None
IPICK = [int(x) for x in _a[4].split(',')] if len(_a) > 4 else []
fsrc = open(os.path.join(ENGINE, 'full', 'full.py'), encoding='utf-8').read()
fsrc = fsrc[:fsrc.index('# ---------------- scenes ----------------')]
HATS = """    elif style == 'tophat':
        hc2 = lin(capcol)
        f.shape([(-.31, z+.14), (-.32, z-.06), (-.26, z-.1), (-.25, z+.12)], hc, .014)
        f.shape([(.31, z+.14), (.32, z-.06), (.26, z-.1), (.25, z+.12)], hc, .014)
        f.shape([(-.38, z+.21), (-.3, z+.26), (0, z+.27), (.3, z+.26), (.38, z+.21), (.3, z+.18), (0, z+.19), (-.3, z+.18)], hc2, .02)
        f.shape([(-.2, z+.23), (-.215, z+.7), (0, z+.72), (.215, z+.7), (.2, z+.23)], hc2, .024)
        f.shape([(-.205, z+.25), (-.207, z+.33), (.207, z+.33), (.205, z+.25)], lin('#B8243A'), .012)
        f.line([(-.14, z+.37), (-.15, z+.64)], .022, lin('#9A96C0'), glow=.45, taper=True)
    elif style == 'straw':
        f.shape([(-.46, z+.2), (-.3, z+.26), (0, z+.28), (.3, z+.26), (.46, z+.2), (.3, z+.15), (0, z+.17), (-.3, z+.15)], lin('#E8C66A'), .02)
        f.shape([(-.2, z+.24), (-.18, z+.42), (0, z+.45), (.18, z+.42), (.2, z+.24)], lin('#F0D27A'), .02)
        f.shape([(-.2, z+.25), (-.2, z+.31), (.2, z+.31), (.2, z+.25)], lin(hair), .01)
    elif style == 'bandana':
        f.shape([(-.31, z+.06), (-.28, z+.24), (-.1, z+.33), (.12, z+.33), (.28, z+.22), (.31, z+.06), (.1, z+.17), (-.12, z+.17)], lin(capcol), .02)
        f.shape([(.28, z+.16), (.42, z+.1), (.46, z-.04), (.36, z+.02), (.3, z+.08)], lin(capcol), .014)
        for k in range(4): f.disc((-.18+k*.12, z+.26), .018, WHITE, 0)
    elif style == 'turban':
        f.shape([(-.32, z+.08), (-.3, z+.28), (-.12, z+.4), (.12, z+.4), (.3, z+.28), (.32, z+.08), (.1, z+.16), (-.1, z+.16)], lin(capcol), .022)
        f.line([(-.28, z+.14), (0, z+.32), (.26, z+.24)], .014, taper=True); f.disc((0, z+.3), .045, lin('#F0B93B'), .012)
"""
fsrc = fsrc.replace("    face2(f, 0, z+.03, kind, look, mouth)\n    if stache:", HATS+"    face2(f, 0, z+.03, kind, look, mouth)\n    if stache:")
assert "elif style == 'tophat'" in fsrc
sys.argv = ['x', '--', 'room', str(IPCT), str(ISTEP)]
__file__ = os.path.join(ENGINE, 'full', 'full.py')
exec(compile(fsrc, os.path.join(ENGINE, 'full', 'full.py'), 'exec'))
for o in list(bpy.data.objects):
    if o is not camo: bpy.data.objects.remove(o)
INKS[0] = .8

# ---------------- materials ----------------
def ice_mat(glow=.12):
    k = ('ice', glow)
    if k in CACHE: return CACHE[k]
    m, n, l, o = base('ice'); b = n.new('ShaderNodeBsdfPrincipled')
    for nm, v in (('Base Color', (*lin('#BDEBFF'), 1)), ('Roughness', .08), ('Transmission Weight', .35), ('Coat Weight', .6), ('Emission Color', (*lin('#D8F6FF'), 1)), ('Emission Strength', glow)):
        try: b.inputs[nm].default_value = v
        except Exception: pass
    l.new(b.outputs[0], o.inputs[0]); CACHE[k] = m; return m
WATER = {}
def water_mat(col='#1F5E8C', rough=.06, scale=2.2):
    m, n, l, o = base('water'); b = n.new('ShaderNodeBsdfPrincipled')
    b.inputs['Base Color'].default_value = (*lin(col), 1); b.inputs['Roughness'].default_value = rough
    tc = n.new('ShaderNodeTexCoord'); mp = n.new('ShaderNodeMapping'); no = n.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = scale; no.inputs['Detail'].default_value = 3
    bp = n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .35
    l.new(tc.outputs['Object'], mp.inputs[0]); l.new(mp.outputs[0], no.inputs['Vector']); l.new(no.outputs[0], bp.inputs['Height']); l.new(bp.outputs[0], b.inputs['Normal'])
    l.new(b.outputs[0], o.inputs[0]); WATER['map'] = mp; return m
def water_tick(f):
    if 'map' in WATER: WATER['map'].inputs['Location'].default_value = (f*.012, f*.02, f*.01)

# ---------------- props ----------------
def flatpoly(pts, z, mat, ink=0):
    ob = mesh('poly', [(x, y, z) for x, y in pts], [tuple(range(len(pts)))], mat); return ob

def ship(name='ship', sails=True, cargo=0):
    root = bpy.data.objects.new(name, None); S.collection.objects.link(root)
    hullm = paint(lin('#5A3A2A'), 'plank', axis='xz'); deck = paint(lin('#B98A5C'), 'plank', axis='xy'); trim = paint(lin('#E5D3AE'))
    xs = [-3.2+6.4*i/16 for i in range(17)]; secs = []
    for x in xs:
        u = (x+.2)/3.4; w = 1.2*math.sqrt(max(.04, 1-u**2)) if x > -.2 else 1.2*math.sqrt(max(.3, 1-((x+.2)/3.6)**2))
        sh = .08*(x/3.2)**2
        secs.append([(x, -w, 1.0+sh), (x, -w*.96, .35), (x, -w*.55, -.25), (x, 0, -.42), (x, w*.55, -.25), (x, w*.96, .35), (x, w, 1.0+sh)])
    v = [p for s in secs for p in s]; fs = []
    for i in range(len(secs)-1):
        for j in range(6): fs.append((i*7+j, (i+1)*7+j, (i+1)*7+j+1, i*7+j+1))
    fs.append(tuple(range(7))[::-1]); fs.append(tuple(range(len(v)-7, len(v))))
    h = mesh('hull', v, fs, hullm, root); hull(h, .03)
    top = [(s[0][0], s[0][1]) for s in secs]+[(s[-1][0], s[-1][1]) for s in secs][::-1]
    d = mesh('deck', [(x, y, .98) for x, y in top], [tuple(range(len(top)))], deck, root)
    for g in (-1, 1):
        for i in range(len(secs)-1):
            a = Vector(secs[i][0 if g < 0 else 6]); b = Vector(secs[i+1][0 if g < 0 else 6]); c = (a+b)/2+Vector((0, 0, .12))
            r_ = box(c, ((b-a).length+.02, .07, .07), trim, .01, (0, 0, math.atan2(b.y-a.y, b.x-a.x))); r_.parent = root
        for x in xs[1:-1:2]:
            s_ = secs[xs.index(x)][0 if g < 0 else 6]; p_ = box((x, s_[1], 1.08), (.05, .05, .2), trim, .006); p_.parent = root
        st = box((0, g*1.0, .62), (5.0, .04, .12), paint(lin('#E5D3AE')), .01); st.parent = root
    cab = box((-2.45, 0, 1.35), (1.0, 1.3, .7), paint(lin('#7A4A2E'), 'plank', axis='xz'), .02); cab.parent = root
    box((-2.45, -.66, 1.38), (.3, .02, .25), emit(lin('#FFC868'), 1.2), 0).parent = root
    for mx, mh in ((-.9, 5.0), (1.3, 5.6)):
        c_ = cyl((mx, 0, 1.0+mh/2), .08, mh, paint(lin('#7A4A2E')), .015, .055); c_.parent = root
        if sails:
            for k, (sz, sw) in enumerate(((2.3, 1.9), (3.6, 1.55), (4.7, 1.1))):
                yd = cyl((mx, 0, 1.0+sz+.62), .04, sw*1.7, paint(lin('#7A4A2E')), .01); yd.rotation_euler = (math.pi/2, 0, 0); yd.parent = root
                N = 6; vv = []; ff = []
                for a in range(N+1):
                    for b_ in range(2):
                        yy = -sw*.82+sw*1.64*a/N; zz = 1.0+sz+.6-1.05*b_
                        vv.append((mx+.18*math.sin(math.pi*a/N)*(1 if b_ else .4), yy*(1 if b_ else .9), zz))
                for a in range(N): ff.append((a*2, a*2+1, a*2+3, a*2+2))
                sl = mesh('sail', vv, ff, paint(lin('#F3EAD6')), root); hull(sl, .02)
    bs = cyl((3.6, 0, 1.35), .05, 1.6, paint(lin('#7A4A2E')), .012); bs.rotation_euler = (0, math.radians(70), 0); bs.parent = root
    fl = box((1.3, .0, 6.85), (.02, .55, .35), paint(lin('#D9483B')), .01); fl.parent = root
    box((1.3, -.14, 6.95), (.03, .22, .16), paint(lin('#2F5FB8')), .006).parent = root
    rr = random.Random(1)
    for k in range(cargo):
        i, j, l_ = k % 4, (k//4) % 2, k//8
        b = box((-.2+.62*i-.5, -.33+.66*j, 1.25+.5*l_), (.56, .6, .48), ice_mat(), .016, (0, 0, rr.uniform(-.05, .05)), .03); b.parent = root
    return root

def house(x, y, w, h, col, roof='gable', shut='#2F8F86', rows=2, balcony=False, d=3.0, dome=False):
    box((x, y+d/2, h/2), (w, d, h), paint(lin(col), 'brick' if roof == 'warehouse' else 'plain', axis='xz'), .025)
    tr = paint(lin('#F3E6CC'))
    if roof in ('gable', 'warehouse'):
        for g in (-1, 1): box((x+g*w/4, y+d/2, h+w*.18), (w*.56, d+.2, .14), paint(lin('#8A3A2E' if roof == 'gable' else '#4A4A5A')), .02, (0, g*math.radians(-34), 0))
    else:
        box((x, y+d/2, h+.08), (w+.15, d+.15, .16), tr, .02)
    nwin = max(1, int(w/1.3))
    for r in range(rows):
        for i in range(nwin):
            wx = x-w/2+w*(i+.5)/nwin; wz = 1.25+r*1.6 if rows > 1 else 1.4
            if r == 0 and i == nwin//2 and roof != 'warehouse':
                box((wx, y-.04, 1.0), (.75, .1, 2.0), paint(lin('#5A3A2A')), .02); continue
            box((wx, y-.03, wz), (.72, .08, 1.0), tr, .015); box((wx, y-.08, wz), (.56, .03, .82), paint(lin('#2C4470'), rough=.2), 0)
            for g in (-1, 1): box((wx+g*.47, y-.09, wz), (.2, .04, .95), paint(lin(shut)), .012)
    if balcony:
        box((x, y-.4, 2.4), (w*.9, .8, .08), tr, .015)
        for i in range(9): box((x-w*.42+w*.84*i/8, y-.78, 2.62), (.04, .04, .42), tr, .006)
    if dome:
        ball((x, y+d/2, h+.55), w*.33, paint(lin('#F3E6CC')), .03); cyl((x, y+d/2, h+.55+w*.33+.2), .1, .5, paint(lin('#F0B93B')), .01, 0)

def palm(x, y, h=4.0, lean=.3, seed=0):
    rr = random.Random(seed); pts = []
    for i in range(7):
        u = i/6; pts.append(Vector((x+lean*h*u*u, y, h*u)))
    for a, b in zip(pts, pts[1:]):
        c = cyl((a+b)/2, .13*(1-.3*(a.z/h)), (b-a).length+.02, paint(lin('#8A6A4A')), .016, .11); c.rotation_euler = Vector((0, 0, 1)).rotation_difference(b-a).to_euler()
    top = pts[-1]
    for k in range(8):
        ang = k*math.tau/8+rr.uniform(-.2, .2)
        lf = box(top+Vector((math.cos(ang)*.85, math.sin(ang)*.85, -.18)), (1.7, .32, .04), paint(lin(rr.choice(['#3E9A4A', '#2E8A40', '#56B04E']))), .014, (0, math.radians(18), ang))
    for k in range(3): ball(top+Vector((.12*math.cos(k*2.1), .12*math.sin(k*2.1), -.2)), .11, paint(lin('#7A5A2A')), .01)

def pine(x, y, s=1.0, snow=True):
    cyl((x, y, .4*s), .12*s, .8*s, paint(lin('#5A3A2A')), .012)
    for k in range(3):
        cyl((x, y, (1.0+k*.75)*s), (.9-.22*k)*s, 1.1*s, paint(lin('#2E5A48')), .018, 0)
        if snow: cyl((x, y, (1.25+k*.75)*s), (.55-.15*k)*s, .5*s, paint(lin('#F2F6FF')), 0, 0)

def ground(c, d, col, kind='plain', ax='xy'): return box(c, d, paint(lin(col), kind, axis=ax), 0)

def snowfall(cam, f, n=70):
    rr = random.Random(9)
    for k in range(n):
        p = Vector((rr.uniform(-3, 3), rr.uniform(1, 9), (rr.uniform(0, 6)-f*.03*rr.uniform(.6, 1.2)) % 6))
        q = Vector(cam)+Vector((p.x+.3*math.sin(f*.05+k), p.y, p.z-2.5))
        ball(q, rr.uniform(.012, .03), emit(lin('#FFFFFF'), 1.4), 0)

def sun(p, r=3, col='#FFF3C8', s=8): ball(p, r, emit(lin(col), s), 0)

# ---------------- sets ----------------
def set_harbor():
    sky([(0, '#C9D3E8'), (.25, '#B8C6E0'), (.6, '#8FA3C8'), (.95, '#5D73A3')], 1.0)
    ground((0, -4, -.1), (14, 16, .2), '#E9EEF8')                 # snowy dock
    box((0, 4.2, -.62), (80, 16, .1), water_mat('#2E4A6A', .08), 0)
    for i in range(24): box((-6+i*.55, 2.85, .0), (.5, 1.6, .12), paint(lin('#8A6A4A'), 'plank', axis='yx'), .008)
    for i in range(8): cyl((-5.5+i*1.6, 3.6, -.3), .13, 1.2, paint(lin('#5A3A2A')), .012)
    box((0, 3.62, .12), (14, .25, .25), paint(lin('#6A4A3A')), .015)
    for i, (x, w, h, c) in enumerate(((-6.4, 3.2, 6.5, '#8E4A3A'), (-3.2, 3.0, 7.5, '#A8563F'), (0.0, 3.2, 6.0, '#7A4A4A'), (3.2, 3.0, 8.0, '#9A5A40'), (6.4, 3.2, 6.8, '#8A4A3A'))):
        house(x, -9.5, w, h, c, 'warehouse', '#3A4A6A', 3)
        box((x, -9.62, h+.05), (w+.1, .3, .12), paint(lin('#F6F8FF')), 0)
    for x in (-4.5, -1.5, 2.2, 4.6): cyl((x, -6.8, .35), .18, .7, paint(lin('#3A3A48')), .014); cyl((x, -6.8, .72), .2, .06, paint(lin('#F6F8FF')), 0)
    for x, y in ((-3.8, 1.6), (-3.2, 1.4), (4.2, 1.5)): box((x, y, .3), (.6, .6, .6), paint(lin('#9A6A3A')), .015, (0, 0, .2), .02)
    for k in range(14): box((random.uniform(-5, 5), random.uniform(-8, 1), .01), (random.uniform(.6, 1.6), random.uniform(.4, 1.0), .03), paint(lin('#D7DEEE')), 0, (0, 0, random.uniform(0, 3)))
    light('SUN', (6, -8, 9), (0, 0, 0), lin('#FFE6CC'), 2.6)
    light('AREA', (0, -14, 6), (0, -4, 1), lin('#C8D4FF'), 900, 8)
    haze((0, 0, 4), (40, 40, 10), .01, lin('#D8E2F5'))
    s = ship('ship', True, 12); s.location = (1.4, 4.6, -.35)
    house(-4.6, -2.2, 2.8, 3.4, '#6E7E9A', 'flat', '#2F4F8F', 1)            # TUDOR ICE house
    text('TUDOR ICE', (-4.6, -2.33, 3.0), .34, '#FFE9B0', (math.pi/2, 0, 0), 1.6)
    return s

def set_sea():
    sky([(0, '#FFE9C0'), (.12, '#CFE7FF'), (.45, '#7FB6EE'), (.9, '#2E6FD0')], 1.15)
    box((0, 0, -.5), (400, 400, .1), water_mat('#1E6FA8', .05, 1.4), 0)
    light('SUN', (20, 30, 34), (0, 0, 0), lin('#FFE0A8'), 8)
    light('AREA', (-20, -20, 20), (0, 0, 0), lin('#BCD4FF'), 4000, 20)
    haze((0, 40, 10), (300, 200, 40), .0025, lin('#E0F0FF'))
    s = ship('ship', True, 10); return s

def set_lake():
    sky([(0, '#E2E8F5'), (.3, '#C8D6EE'), (.7, '#9CB2DA'), (.95, '#6E86BE')], 1.0)
    ground((0, 0, -.1), (80, 80, .2), '#EEF3FB')
    box((0, 2, .005), (12, 10, .02), ice_mat(.05), 0)
    box((.2, 1.0, .02), (3.2, .5, .01), water_mat('#203A5A', .03, 3), 0)
    for k in range(9):
        x0 = -5+k*1.3; box((x0, 2, .022), (.02, 9, .005), emit(lin('#7FA8C8'), .6), 0)
    for k in range(6): box((0, -2+k*1.5, .022), (11, .02, .005), emit(lin('#7FA8C8'), .6), 0)
    rr = random.Random(3)
    for k in range(28):
        a = rr.uniform(0, math.tau); r = rr.uniform(8, 16); pine(math.cos(a)*r, 4+math.sin(a)*r*.8, rr.uniform(1.2, 2.2))
    for k in range(10): box((-3.2+.6*(k % 5), -2.4+.65*(k//5), .26), (.55, .6, .5), ice_mat(), .016, (0, 0, rr.uniform(-.06, .06)), .03)
    light('SUN', (-8, 10, 7), (0, 0, 0), lin('#FFE8D0'), 4)
    light('AREA', (0, -12, 6), (0, 0, 1), lin('#D0DCFF'), 900, 8)
    haze((0, 10, 5), (60, 60, 12), .006, lin('#E6EEFA'))

def set_tropic(india=False):
    if india: sky([(0, '#FFD9A0'), (.2, '#FFE8C0'), (.5, '#9ED0F0'), (.9, '#4A90D8')], 1.1)
    else: sky([(0, '#FFF0C8'), (.2, '#CFF0FF'), (.5, '#6EC8F0'), (.9, '#1E88E0')], 1.15)
    box((0, 6, -.55), (120, 60, .1), water_mat('#19B3B8' if not india else '#5A9AA0', .04, 1.6), 0)
    ground((0, -6, -.1), (40, 12, .2), '#F0D9A0' if not india else '#E0B888')
    for i in range(26): box((-7+i*.55, .9, .02), (.5, 3.2, .12), paint(lin('#A9824E'), 'plank', axis='yx'), .008)
    for i in range(8): cyl((-6.5+i*1.85, 2.4, -.25), .13, 1.2, paint(lin('#6A4A2A')), .012)
    cols = (['#F2A65A', '#5FC1B6', '#F07C8E', '#F6D86B', '#8FBF3A'] if not india else ['#F3E6CC', '#E8B23C', '#D9783A', '#F0D9B0', '#C9564A'])
    for i, x in enumerate((-8.5, -5.2, -2.0, 1.4, 4.6, 7.8)):
        house(x, -8.5, 3.0, 4.6+(i % 2)*1.1, cols[i % len(cols)], 'flat' if india else 'gable', '#2F8F86' if not india else '#2F5FB8', 2, balcony=not india and i % 2 == 0, dome=india and i % 2 == 1)
    if not india:
        for k, (x, y) in enumerate(((-6.2, -5.5), (-3.4, -6.4), (3.0, -5.8), (6.3, -6.2), (-7.5, -.8), (7.2, -1.2))): palm(x, y, 3.6+.5*(k % 3), .3*(-1)**k, k)
    else:
        for i in range(6): box((-6+2.3*i, -1.9, .12+.0), (2.0, .4, .25), paint(lin('#D9C6A0')), .012)
        for i, c in enumerate(('#D9483B', '#E8B23C', '#2F8F86', '#F08CC0')): box((-5+3.4*i, -7.2, 6.5), (.02, .8, .5), paint(lin(c)), .01, (0, 0, .2))
    for x, y in ((-3.5, -1.2), (3.6, -.8)): box((x, y, .32), (.6, .6, .6), paint(lin('#9A6A3A')), .015, (0, 0, .3), .02)
    light('SUN', (8, 12, 14) if not india else (10, 10, 9), (0, 0, 0), lin('#FFE0A0' if not india else '#FFC890'), 7.5)
    light('AREA', (0, -16, 8), (0, -2, 1), lin('#FFF0D8'), 1400, 10)
    haze((0, 0, 5), (60, 60, 12), .004, lin('#FFF0D0'))
    s = ship('ship', True, 0); s.location = (1.0, 4.8, -.35); s.rotation_euler = (0, 0, math.pi)
    return s

def set_hold():
    wood = paint(lin('#7A4E30'), 'plank', axis='yz'); floor = paint(lin('#9A6A40'), 'plank', axis='xy')
    sky([(0, '#2A1E18'), (1, '#1A120E')], .3)
    box((0, 0, -.05), (8, 6, .1), floor, 0)
    for g in (-1, 1):
        for k in range(6): box((g*(2.4-.05*k*k*.2), 0, .3+k*.55), (.18, 6, .5), wood, .012, (0, g*math.radians(8+k*4), 0))
    for k in range(5): box((0, -2.4+k*1.2, 3.35), (5.4, .22, .26), paint(lin('#5A3A24')), .015)
    box((0, 0, 3.6), (6, 6, .1), paint(lin('#5A3A24')), 0)
    box((0, 2.6, 1.7), (6, .2, 3.6), wood, 0)
    box((.6, .3, 3.62), (1.4, 1.4, .2), emit(lin('#FFE9B0'), 2.5), 0)
    shaft([(0, .0, 3.5), (1.2, .0, 3.5), (1.4, .6, 0), (-.2, .6, 0)], '#FFE6B0', .25)
    for x in (-1.6, 1.7): cyl((x, -1.0, 2.6), .1, .25, emit(lin('#FFC060'), 3), .01); light('POINT', (x, -1.1, 2.4), (0, 0, 0), lin('#FFB060'), 60)
    light('POINT', (.6, .3, 3.0), (0, 0, 0), lin('#FFE0B0'), 160)
    light('AREA', (0, -5, 2.5), (0, 0, 1), lin('#FFD0A0'), 140, 3)

def set_tavern():
    sky([(0, '#3A2A20'), (1, '#2A1A14')], .3)
    box((0, 0, -.05), (9, 8, .1), paint(lin('#8A5A34'), 'plank', axis='xy'), 0)
    wall = paint(lin('#2E5A4E')); wain = paint(lin('#7A4A2E'), 'plank', axis='xz')
    box((0, 3.2, 2), (9, .2, 4), wall, 0); box((0, 3.08, .6), (9, .06, 1.2), wain, 0)
    for g in (-1, 1): box((g*4.0, 0, 2), (.2, 8, 4), wall, 0)
    box((0, 0, 4.05), (9, 8, .1), paint(lin('#4A2E1E')), 0)
    for k in range(4): box((0, -2.5+k*1.9, 3.85), (9, .25, .3), paint(lin('#3A2418')), .015)
    box((0, 1.6, .55), (5.5, .8, 1.1), paint(lin('#6A3A22'), 'plank', axis='xz'), .02); box((0, 1.55, 1.13), (5.7, .95, .08), paint(lin('#8A5030')), .02)
    cyl((0, 1.08, .25), .03, 5.4, paint(lin('#F0B93B'), rough=.3), .006).rotation_euler = (0, math.pi/2, 0)
    for r, z in enumerate((1.9, 2.6)):
        box((0, 3.0, z-.05), (5, .4, .06), paint(lin('#6A3A22')), .012)
        for i in range(14):
            c = ['#3E8A4A', '#8A2E3A', '#C9A24A', '#2F5FB8', '#6A4A8A'][(i+r) % 5]; x = -2.3+i*.35
            cyl((x, 3.0, z+.17), .07, .34, paint(lin(c), rough=.15), .01); cyl((x, 3.0, z+.39), .025, .1, paint(lin(c), rough=.15), .006)
    for x in (-2.4, 0, 2.4): cyl((x, 2.0, 3.4), .14, .3, emit(lin('#FFC060'), 3.5), .012); light('POINT', (x, 1.6, 3.2), (0, 0, 0), lin('#FFB060'), 120)
    for x in (-1.8, -.6, .6, 1.8): cyl((x, .7, .4), .2, .08, paint(lin('#8A5030')), .012); cyl((x, .7, .2), .04, .4, paint(lin('#5A3A24')), .008)
    box((-3.88, -1.0, 2.0), (.1, 1.4, 1.6), emit(lin('#FFE6B0'), 1.6), 0)
    for x, y in ((3.2, -1.8), (3.4, -1.0)): cyl((x, y, .45), .35, .9, paint(lin('#7A4A2E'), 'plank', axis='xz'), .015, .3)
    light('AREA', (0, -6, 2.6), (0, 1, 1.4), lin('#FFD8A8'), 320, 4)

def set_jail():
    sky([(0, '#2A2A3A'), (1, '#1A1A28')], .3)
    st = paint(lin('#7A7A8A'), 'brick', 1.6, axis='xz')
    box((0, 0, -.05), (7, 7, .1), paint(lin('#6A6A78'), 'brick', 2.0, axis='xy'), 0)
    box((0, 2.4, 2), (7, .3, 4), st, 0)
    for g in (-1, 1): box((g*2.2, 0, 2), (.3, 7, 4), paint(lin('#7A7A8A'), 'brick', 1.6, axis='yz'), 0)
    box((0, 0, 4.0), (7, 7, .1), paint(lin('#4A4A58')), 0)
    box((.8, 2.22, 3.0), (.8, .1, .6), emit(lin('#FFF0C8'), 4), 0)
    for k in range(4): box((.5+k*.2, 2.15, 3.0), (.04, .06, .62), emit(INK), 0)
    shaft([(.4, 2.2, 3.3), (1.2, 2.2, 3.3), (1.3, -.2, .0), (.1, -.2, 0)], '#FFF0C8', .35)
    box((-1.3, 1.4, .35), (1.4, .6, .12), paint(lin('#7A4A2E'), 'plank', axis='xy'), .015)
    for x in (-1.9, -.7): box((x, 1.4, .17), (.08, .5, .34), paint(lin('#5A3A24')), .01)
    cyl((1.5, 1.6, .2), .2, .4, paint(lin('#6A6A6A')), .014, .24)
    light('AREA', (1.0, 1.5, 3.4), (0, -.5, 0), lin('#FFE8C0'), 200, 1)
    light('AREA', (0, -5, 2.5), (0, 0, 1.2), lin('#9AA8FF'), 160, 4)
def jail_bars(open_=0, rattle=0):
    for k in range(13):
        x = -2.0+k*.33+(open_*2.0 if k > 6 else 0)
        cyl((x+rattle*(-1)**k, -1.6, 1.8), .035, 3.6, paint(lin('#2A2A33'), rough=.4), .01)
    for z in (.4, 3.4): box((open_*1.0, -1.6, z), (4.4, .06, .08), paint(lin('#2A2A33'), rough=.4), .01)

# ---------------- characters ----------------
TUD = dict(body='#2F5E4E', hair='#7A3B22', style='tophat', capcol='#24202C')
def bowtie(f_, B, H):
    p = B(Vector((0, .9))); f_.shape([(p.x-.1, p.y+.04), (p.x, p.y), (p.x-.1, p.y-.04)], lin('#B8243A'), .01, False); f_.shape([(p.x+.1, p.y+.04), (p.x, p.y), (p.x+.1, p.y-.04)], lin('#B8243A'), .01, False)
    for zz in (.7, .55, .4): f_.disc(B(Vector((0, zz))), .016, lin('#F0B93B'), .008)
def tudor(g, t, extra=None, **kw):
    k = dict(TUD); k.update(kw)
    def ex(f_, B, H):
        bowtie(f_, B, H)
        if extra: extra(f_, B, H)
    npc(g, t, extra=ex, **k)
def cube2d(f, p, s=.1, glow=.6):
    f.shape(sq(p[0], p[1], s, s, 5), lin('#BDEBFF'), .016, False, glow); f.line([(p[0]-s*.6, p[1]+s*.5), (p[0]-s*.1, p[1]+s*.7)], .014, WHITE, False, 1.0)
def sweat(f, p, t):
    u = (t/14) % 1; f.shape([(p[0], p[1]-.06*u+.05), (p[0]-.03, p[1]-.06*u), (p[0], p[1]-.06*u-.04), (p[0]+.03, p[1]-.06*u)], lin('#7CC4F2'), .01)
def crowdguy(g, t, i, kind='happy', mouth='grin', **kw):
    rr = random.Random(i)
    npc(g, t, body=rr.choice(['#8A5A3B', '#5E6A7A', '#3E5A8A', '#7A4A6A', '#4E7A5A']), hair=rr.choice(['#3A2A22', '#B4AFBF', '#7A3B22']),
        style=rr.choice(['flat', 'tophat', 'bald', 'flat']), capcol=rr.choice(['#4C5A6A', '#2A2A33', '#6A4A3A']), kind=kind, mouth=mouth, stache=rr.random() < .4, **kw)
def islander(g, t, i, kind='dot', mouth='flat', **kw):
    rr = random.Random(i+50)
    npc(g, t, body=rr.choice(['#F2A65A', '#F07C8E', '#5FC1B6', '#F6D86B', '#FFFFFF']), hair=rr.choice(['#2A1E1A', '#3A2A22']), style=rr.choice(['straw', 'curly', 'straw', 'bun']),
        capcol='#E8C66A', kind=kind, mouth=mouth, **kw)
def sailor(g, t, i, kind='dot', mouth='flat', **kw):
    npc(g, t, body=['#2F4F8F', '#F3EAD6', '#2F4F8F'][i % 3], hair='#3A2A22', style='bandana', capcol=['#D9483B', '#2F8F86', '#E8B23C'][i % 3], kind=kind, mouth=mouth, stache=i % 2 == 0, **kw)
def indian(g, t, i, kind='shock', mouth='open', **kw):
    rr = random.Random(i+90)
    npc(g, t, body=rr.choice(['#F3E6CC', '#E8B23C', '#D9783A', '#FFFFFF']), hair='#2A1E1A', style=rr.choice(['turban', 'turban', 'bun']), capcol=rr.choice(['#D9483B', '#F0B93B', '#F3E6CC']), kind=kind, mouth=mouth, stache=rr.random() < .5, **kw)

# ---------------- shots ----------------
SH = {}
def shot(name, a, b, group, fast=None):
    def deco(fn): SH[name] = (a, b, group, fn, fast or (lambda f: False)); return fn
    return deco
SHIP = [None]

@shot('01', 0, 138, 'harbor', lambda f: f <= 34)
def s01(f):
    cam = ck(f, [(0, (2.0, -6.0, 9.0), (1.5, 3.5, 2.5), 22, -.25), (34, (-.4, -3.2, 1.55), (.6, 3.6, 2.8), 24, .04), (100, (-.2, -3.6, 1.45), (1.2, 4.0, 2.6), 24, .0), (138, (-.1, -3.9, 1.4), (2.4, 4.3, 2.4), 24, -.02)])
    sail = ss(f, 104, 138); SHIP[0].location = (1.4+3.5*sail, 4.6, -.35+.04*math.sin(f*.1)); SHIP[0].rotation_euler = (.015*math.sin(f*.08), 0, 0)
    bpy.context.view_layer.update()
    deck = SHIP[0].matrix_world @ Vector((.9, .0, 1.0))
    g = Fig2(deck, cam, 1.0); point = ss(f, 66, 76)
    tudor(g, f, kind='smug' if f > 76 else 'dot', mouth='smile', ra=(.25+.25*point, .5+.62*point), la=(-.2, .5), hrot=.06*point)
    for i, (x, y) in enumerate(((-2.4, -.6), (2.8, -.4))):
        h = Fig2((x, y, 0), cam, 1.0); crowdguy(h, f, i, 'dot', 'flat', la=(-.25, .9) if i == 0 else None, ra=(.3, .95) if i == 1 else None)
    snowfall(cam, f)

@shot('02', 138, 190, 'harbor')
def s02(f):
    t = f-138
    cam = orbit(t, 0, 52, (-.5, -2.0), 3.7, 3.0, -140, -55, 1.1, 1.7, Vector((-.5, -2.0, 1.25)), 23, 24, .08, -.06)
    for i, (x, y) in enumerate(((-1.6, -1.6), (-.6, -2.3), (.5, -1.8), (-1.1, -3.0), (.3, -2.9))):
        g = Fig2((x, y, 0), cam, .95+.1*(i % 2)); bob = abs(math.sin(t*.5+i))
        crowdguy(g, t, i+10, 'happy', 'grin', squ=1-.06*bob, hrot=.12*math.sin(t*.45+i), la=(-.2, .6+.2*bob), ra=(.45, 1.0) if i % 2 == 0 else (.28, .6+.25*bob))
    snowfall(cam, f)

@shot('03', 190, 312, 'harbor')
def s03(f):
    t = f-190; low = ss(t, 70, 84)
    cam = ck(t, [(0, (-1.3, -4.4, 1.0), (-.25, -2.6, 1.45), 28, -.08), (70, (-.25, -3.85, 1.5), (-.25, -2.6, 1.45), 30, .02), (122, (.7, -4.6, 1.7), (-.25, -2.6, 1.35), 28, .06)])
    g = Fig2((-.25, -2.6, 0), cam, 1.0)
    crowdguy(g, t, 3, 'smug' if t > 84 else 'dot', 'smile' if t > 90 else 'flat', la=(-.25, .95-.35*low), ra=(.25, .95-.35*low))
    pz = 1.38-.55*low
    pp = box((-.25, -2.75, pz), (.95, .02, .7), paint(lin('#EFE6D2')), .012, (0, 0, 0))
    text('BOSTON GAZETTE', (-.25, -2.78, pz+.25), .085, '#2A2A33', glow=.6)
    text('A SLIPPERY', (-.25, -2.78, pz+.08), .11, '#B8243A', glow=.7); text('IDEA?', (-.25, -2.78, pz-.06), .11, '#B8243A', glow=.7)
    for k in range(4): box((-.45+.1*(k % 2), -2.78, pz-.2-.06*(k//2)), (.35, .005, .025), emit(lin('#6A6A72'), .6), 0)
    snowfall(cam, f, 40)

@shot('04', 312, 378, 'harbor')
def s04(f):
    t = f-312
    cam = orbit(t, 0, 66, (-.2, -1.5), 2.6, 2.2, -60, -110, .45, .7, Vector((-.2, -1.5, 1.75)), 24, 26, -.1, .08)
    g = Fig2((-.2, -1.5, 0), cam, 1.1); tap = ss(t, 20, 28)*(1-ss(t, 34, 42))
    tudor(g, t, kind='smug', mouth='smile', la=(-.2, .5), ra=(.2+.12*tap, .5+.85*tap), squ=1+.02*tap, hrot=-.05)
    if 26 <= t < 34: burst(Vector((-.05, -1.55, 2.45)), cam, t, 26, 8, .08, .2, '#FFE9B0', 6)
    snowfall(cam, f, 40)

@shot('05', 378, 444, 'lake', lambda f: f <= 408)
def s05(f):
    t = f-378
    cam = ck(t, [(0, (1.2, -1.0, 6.5), (.2, 1.0, .2), 22, -.2), (30, (2.6, -3.0, 2.2), (.2, 1.0, .4), 25, .06), (66, (1.4, -2.3, 1.4), (.2, 1.0, .55), 26, -.03)])
    for i, (x, y) in enumerate(((-.8, .55), (1.2, .55))):
        g = Fig2((x, y, 0), cam, .95); saw = math.sin(t*.6+i*1.5)
        def sawx(f_, B, H, s=saw): f_.line([B(Vector((-.1+.1*s, .55))), B(Vector((.5+.1*s, .05)))], .05, lin('#B8BEC8'), False, .4); [f_.line([B(Vector((-.0+.1*s+.08*k, .48-.075*k))), B(Vector((.03+.1*s+.08*k, .43-.075*k)))], .012) for k in range(6)]
        sailor(g, t, i, 'angry' if i else 'dot', 'flat', la=(.0+.1*saw, .6), ra=(.2+.1*saw, .55), squ=1-.03*abs(saw), extra=sawx)
    rise = ss(t, 36, 52); bb = box((.2, 1.0, -.4+.75*rise), (.6, .45, .5), ice_mat(.2), .016, (0, 0, 0), .03)
    if t >= 38:
        for k in range(10): ball((.2+.4*math.cos(k*.63), 1.0-.25*math.sin(k*.9), -.1+.75*rise+(t-38)*.01-.02*((t-38)*.15+k*.1)**2), .02, water_mat('#5A9AD0'), 0) if False else ball((.2+.35*math.cos(k*.63), 1.0-.2*math.sin(k*.9), .3+.5*rise-.004*((t-38)+k*3)**1.5 % .6), .022, emit(lin('#CDEFFF'), 1.5), 0)
    burst(Vector((.2, .95, .55)), cam, t, 50, 8, .1, .24, '#FFFFFF', 6)

@shot('05b', 444, 486, 'tropic', lambda f: f < 452)
def s05b(f):
    t = f-444
    cam = ck(t, [(0, (-1.5, -4.0, 2.6), (2.5, 3.0, 4.5), 22, .2), (10, (-.4, -3.6, 1.45), (.1, -1.0, 1.0), 26, .02), (42, (-.25, -3.2, 1.4), (.1, -1.0, .9), 27, -.02)])
    box((.1, -1.0, .35), (1.0, .7, .7), paint(lin('#9A6A3A'), 'plank', axis='xz'), .018)
    drop = ss(t, 8, 16); bb = box((.1, -1.0, 1.35-.62*drop), (.52, .42, .44), ice_mat(.25), .016, (0, 0, .2*(1-drop)), .03)
    burst(Vector((.1, -1.05, .9)), cam, t, 16, 8, .1, .22, '#FFFFFF', 6)
    sun(Vector((12, 40, 22)), 3, '#FFF6D0', 12)
    for k in range(5):
        u = ((t/20+k/5) % 1); h_ = Fig2(Vector((.1+.25*(k-2), -1.0, 1.0+.5*u)), cam, 1); h_.line([(0, 0), (.03, .05), (-.02, .1), (.02, .15)], .012, lin('#FFFFFF'), True, .6, taper=True) if t > 18 else None

@shot('06', 486, 576, 'sea')
def s06(f):
    t = f-486
    SHIP[0].location = (t*.03, 0, -.35+.08*math.sin(t*.12)); SHIP[0].rotation_euler = (.04*math.sin(t*.1), .02*math.sin(t*.13+1), 0)
    c = SHIP[0].location
    cam = orbit(t, 0, 90, (c.x, c.y), 9.0, 6.5, -60, -110, 3.5, 2.2, c+Vector((0, 0, 3.0)), 22, 24, -.06, .05)
    sun(Vector((40, 60, 40)), 5, '#FFF3C8', 14)
    bpy.context.view_layer.update(); deck = SHIP[0].matrix_world @ Vector((-.5, .0, 1.0))
    g = Fig2(deck, cam, 1.0); sailor(g, t, 0, 'tired', 'open', la=(-.3, 1.15), squ=1-.02*math.sin(t*.3)); sweat(g, (.28, 1.15), t); sweat(g, (-.22, 1.25), t+7)
    g2 = Fig2(SHIP[0].matrix_world @ Vector((1.8, -.2, 1.0)), cam, 1.0); tudor(g2, t, kind='tired', mouth='flat', extra=lambda f_, B, H: sweat(f_, H(Vector((.25, 1.25))), t+3))
    for k in range(6):
        u = ((t/30+k/6) % 1); h_ = Fig2(SHIP[0].matrix_world @ Vector((-1.0+.5*k, 0, 1.6+1.2*u)), cam, 1); h_.line([(0, 0), (.06, .12), (-.04, .24), (.04, .36)], .02, lin('#FFFFFF'), True, .5, taper=True)
    water_tick(f)

@shot('07', 576, 654, 'hold', lambda f: f <= 612)
def s07(f):
    t = f-576
    cam = ck(t, [(0, (.5, .3, 3.2), (.1, .6, .2), 22, .0), (36, (-1.4, -2.4, 2.2), (.2, .6, .6), 24, -.08), (78, (-.4, -2.0, 1.4), (.2, .6, .7), 26, .05)])
    mlt = ss(t, 0, 78)
    rr = random.Random(2)
    for k in range(9):
        i, j = k % 3, k//3; s_ = .5*(1-.35*mlt*rr.uniform(.6, 1.2)); x, y = -.7+.75*i, .2+.65*j
        box((x, y, s_/2), (s_*1.1, s_, s_), ice_mat(.55), .016, (0, 0, rr.uniform(-.1, .1)), .03)
        for d in range(2):
            u = ((t/12+d*.5+k*.13) % 1); ball((x+.2*math.cos(k), y-s_/2, s_*(1-u)), .02, emit(lin('#BDEBFF'), 1.4), 0)
    box((.2, .5, .012), (2.8*(.4+.6*mlt), 2.2*(.4+.6*mlt), .008), water_mat('#5A8AA8', .02, 4), 0)
    g = Fig2((1.5, -.8, 0), cam, .95); mop = math.sin(t*.5)
    sailor(g, t, 1, 'tired', 'frown', la=(-.15+.1*mop, .55), ra=(.0+.1*mop, .7), extra=lambda f_, B, H: f_.line([B(Vector((-.1+.1*mop, .7))), B(Vector((-.45+.18*mop, .02)))], .04, lin('#8A6A4A'), False))
    g.disc((-.5+.18*mop, .02), .09, lin('#E5D3AE'), .02)

@shot('08', 654, 720, 'tropic', lambda f: f <= 680)
def s08(f):
    t = f-654
    cam = ck(t, [(0, (-3.6, -2.5, 4.2), (6.0, 5.0, 2.0), 24, .1), (50, (-2.2, -2.9, 2.2), (1.4, 4.4, 2.2), 24, -.02), (66, (-1.9, -2.5, 1.7), (1.0, 4.0, 2.0), 25, -.05)])
    arr = ss(t, 0, 50); SHIP[0].location = (1.0+12*(1-arr), 4.8, -.35+.05*math.sin(t*.1)); SHIP[0].rotation_euler = (0, 0, math.pi)
    sun(Vector((12, 40, 22)), 3, '#FFF6D0', 12)
    for i, (x, y) in enumerate(((-2.0, 1.4), (-1.2, 1.8), (2.6, 1.6))):
        g = Fig2((x, y, 0), cam, .95); islander(g, t, i, 'dot', 'flat', ra=(.3, 1.0) if i == 2 else None)
    water_tick(f)

@shot('09', 720, 822, 'tropic')
def s09(f):
    t = f-720
    cam = orbit(t, 0, 102, (0, .6), 3.6, 3.0, -100, -70, 1.4, 1.5, Vector((0, .7, 1.1)), 24, 26, .04, -.03)
    sun(Vector((12, 40, 22)), 3, '#FFF6D0', 12)
    box((.0, .8, .25), (.55, .45, .48), ice_mat(.25), .016, (0, 0, .1), .03)
    g = Fig2((-1.0, .9, 0), cam, 1.0); pres = ss(t, 0, 10)
    tudor(g, t, kind='happy' if t < 40 else 'shock', mouth='grin' if t < 40 else 'frown', ra=(.45*pres+.2, .5+.25*pres), la=(-.2, .5+.4*pres))
    for i, x in enumerate((.9, 1.6, 2.2)):
        h_ = Fig2((x, 1.1+.2*i, 0), cam, .95)
        if i == 0:
            poke = ss(t, 52, 60)*(1-ss(t, 64, 70)); jump = pulse(t, 64, 5)
            islander(h_, t, i, 'shock' if t > 64 else 'dot', 'open' if t > 64 else 'flat', la=(-.3-.25*poke, .7), squ=1+.1*jump, hoff=(0, .05*jump))
            if t > 64 and t < 80: burst(Vector((x, 1.05, 2.1)), cam, t, 64, 6, .05, .14, '#BDEBFF', 6)
        else: islander(h_, t, i, 'dot', 'flat', hrot=.03*math.sin(t*.2+i))
    if t > 30:
        for k in range(3):
            u = ((t/24+k/3) % 1); ball((1.8+.6*k, .0, 2.2+.3*math.sin(u*6)), .0001, emit(INK), 0)

@shot('10', 822, 900, 'tropic')
def s10(f):
    t = f-822
    cam = orbit(t, 0, 78, (.1, .9), 2.0, 1.4, -120, -75, 1.5, 1.4, Vector((.1, .9, 1.3)), 28, 32, .06, -.04)
    sun(Vector((12, 40, 22)), 3, '#FFF6D0', 12)
    g = Fig2((.1, .9, 0), cam, 1.0); m = ss(t, 6, 50)
    def held(f_, B, H):
        p = B(Vector((-.05, .95)))
        if m < .95: cube2d(f_, (p.x, p.y+.04), .11*(1-m)+.01)
        for k in range(int(6*m)): f_.disc((p.x+.05*math.sin(k*2.1), p.y-.05-.08*((t*.2+k*.3) % 1.6)), .018, lin('#7CC4F2'), .008)
    islander(g, t, 2, 'smug' if t > 56 else 'dot', 'flat', la=(-.05, .95), ra=(.05, .95), extra=held)
    box((.1, .98, .012), (.6*m+.05, .4*m+.05, .006), water_mat('#5A9AD0', .02, 4), 0)

@shot('11', 900, 1083, 'tropic')
def s11(f):
    t = f-900
    cam = ck(t, [(0, (-2.2, -2.2, 2.4), (.3, .8, .6), 24, -.06), (90, (-.6, -1.3, 1.3), (.3, .8, .6), 26, .03), (120, (.25, -.15, .5), (.3, .8, .35), 40, .0), (183, (.28, .05, .45), (.3, .8, .32), 46, .0)])
    sun(Vector((12, 40, 22)), 3, '#FFF6D0', 12)
    m = ss(t, 0, 180); rr = random.Random(4)
    for k in range(8):
        i, j = k % 4, k//4; s_ = .5*(1-.55*m*rr.uniform(.7, 1.1)); x, y = -.6+.6*i, .7+.62*j
        box((x, y, s_/2), (s_*1.1, s_, s_), ice_mat(.18), .016, (0, 0, rr.uniform(-.1, .1)), .03)
    box((.3, 1.0, .012), (2.6, 1.6, .006), water_mat('#5A9AD0', .02, 4), 0)
    for k in range(5):                    # slow drip at the end
        u = ((t-120)/22-k*.2)
        if t > 120 and 0 < u < 1: ball((.3, .82, .32-.31*u*u), .022, ice_mat(.3), 0)
    if t < 118:
        g = Fig2((1.9, .4, 0), cam, 1.0); tudor(g, t, kind='tired', mouth='frown', extra=lambda f_, B, H: (sweat(f_, H(Vector((.25, 1.25))), t), sweat(f_, H(Vector((-.25, 1.3))), t+7)))

@shot('12a', 1083, 1125, 'tropic')
def s12a(f):
    t = f-1083
    cam = ck(t, [(0, (.2, -2.6, 2.4), (.1, .8, 1.6), 26, .08), (14, (.15, -1.8, 1.4), (.1, .8, .9), 28, -.02), (42, (.12, -1.3, 1.0), (.1, .8, .55), 30, .03)])
    sun(Vector((12, 40, 22)), 3, '#FFF6D0', 12)
    g = Fig2((.1, .8, 0), cam, 1.05); po = ss(t, 4, 10)
    def pockets(f_, B, H):
        for s_ in (-1, 1):
            p = B(Vector((s_*.15, .42))); f_.shape([(p.x-.08, p.y), (p.x+.08, p.y), (p.x+.06, p.y-.16*po), (p.x-.06, p.y-.16*po)], lin('#F3EAD6'), .014)
        if t > 10:
            u = (t-10)/30; q = B(Vector((.15, .3)))+Vector((.3*u, .9*u))
            f_.shape([(q.x-.06, q.y), (q.x, q.y+.04+.03*math.sin(t*1.5)), (q.x+.06, q.y), (q.x, q.y-.02)], lin('#C8B8A0'), .01)
    tudor(g, t, kind='tired', mouth='frown', la=(-.22, .38), ra=(.22, .38), extra=pockets)

@shot('12b', 1125, 1167, 'jail', lambda f: 1137 <= f <= 1145)
def s12b(f):
    t = f-1125
    cam = ck(t, [(0, (.9, -3.6, 1.4), (-.2, 1.0, 1.4), 26, .05), (14, (.6, -3.3, 1.4), (-.2, 1.0, 1.4), 26, -.02), (42, (.55, -3.4, 1.4), (-.2, 1.0, 1.4), 26, .0)])
    cl = ss(t, 6, 13); jail_bars(1-cl, .02*pulse(t, 13, 3))
    camo.location = camo.location+shake(t, 13, .03)
    g = Fig2((-.3, .4, 0), cam, 1.05); tudor(g, t, kind='shock' if t > 13 else 'tired', mouth='open' if t > 13 else 'frown', squ=1-.06*pulse(t, 13, 4))
    burst(Vector((.5, -1.65, 1.6)), cam, t, 13, 9, .1, .3, '#FFFFFF', 6)

@shot('13', 1167, 1365, 'jail')
def s13(f):
    t = f-1167
    cam = orbit(t, 0, 198, (-.3, .4), 3.3, 3.05, -96, -80, 1.6, 1.7, Vector((-.4, .45, 1.75)), 26, 27, .03, -.03)
    jail_bars(0)
    idea = t >= 44
    g = Fig2((-.3, .5, 0), cam, 1.05)
    tudor(g, t, kind='shock' if 44 <= t < 70 else ('smug' if idea else 'tired'), mouth='grin' if idea else 'frown', la=(-.3, 1.0) if not idea else (-.2, .5), ra=(.35, 1.25) if idea else (.2, .5), squ=1+.06*pulse(t, 44, 6))
    burst(Vector((-.3, .45, 2.6)), cam, t, 44, 12, .12, .4, '#FFE14A', 10)
    if t >= 62:                            # thought bubble: a happy face with a cold drink
        k = min(1, spring(t, 62, 10)); b_ = Fig2(Vector((-.45, .55, 2.55)), cam, max(.01, .7*k))
        b_.shape(sq(0, 0, .55, .42, 2.2), WHITE, .03, False, .9)
        for q, r in (((-.42, -.5), .07), ((-.55, -.68), .045)): b_.disc(q, r, WHITE, .02, .9)
        b_.shape(sq(-.12, .02, .2, .21, 2.06), HEAD, .02, False, .6); b_.line([(-.2, .06), (-.16, .09), (-.12, .06)], .015); b_.line([(-.08, .06), (-.04, .09), (0, .06)], .015)
        b_.line([(-.2, -.06), (-.12, -.11), (-.04, -.06)], .015)
        b_.shape([(.14, .15), (.32, .15), (.3, -.2), (.16, -.2)], lin('#F6D86B'), .015, False, .6); cube2d(b_, (.2, .08), .045); cube2d(b_, (.27, -.04), .04)
        for kk in range(3): b_.line([(.36+.04*kk, .2), (.4+.04*kk, .26)], .012, lin('#7CC4F2'), False, 1.0)

@shot('14', 1365, 1530, 'tavern', lambda f: f < 1375)
def s14(f):
    t = f-1365
    cam = ck(t, [(0, (-2.6, -2.6, 2.6), (-2.6, .5, 1.3), 22, -.08), (40, (-1.0, -2.6, 1.7), (-.4, 1.2, 1.3), 24, .03), (165, (.4, -2.3, 1.6), (.2, 1.3, 1.3), 26, -.03)])
    walk = ss(t, 0, 40); px = lerp(-3.2, -.9, walk)
    g = Fig2((px, .3, 0), cam, 1.05)
    hand_out = ss(t, 70, 80)*(1-ss(t, 130, 140))
    tudor(g, t, kind='happy' if t > 60 else 'smug', mouth='grin', step=t*.45+.01 if t < 40 else 0, la=(-.3, .9), ra=(.45*hand_out+.2, .5+.6*hand_out),
          extra=lambda f_, B, H: cube2d(f_, B(Vector((-.32, 1.0))), .14, .7))
    for k in range(4):
        x = -.2+.4*k; cyl((x, 1.45, 1.27), .07, .2, paint(lin('#F6D86B'), rough=.1), .01)
        if t > 80+k*8:
            d = ss(t, 80+k*8, 88+k*8); box((x, 1.45, 1.6-.3*d), (.07, .07, .07), ice_mat(.3), .008, (0, 0, k));
            if 0 <= t-(88+k*8) < 5: burst(Vector((x, 1.4, 1.42)), cam, t, 88+k*8, 6, .03, .08, '#BDEBFF', 5)
    b = Fig2((.6, 2.1, .0), cam, 1.0)
    npc(b, t, body='#F3EAD6', hair='#3A2A22', style='bald', stache=True, kind='angry' if t < 110 else 'smug', mouth='frown' if t < 110 else 'smile', la=(-.3, .9) if t > 110 else None, ra=(.35, 1.1) if t > 120 else None)

@shot('15', 1530, 1644, 'tavern')
def s15(f):
    t = f-1530
    cam = orbit(t, 0, 114, (.2, .9), 2.6, 2.0, -125, -60, 1.6, 1.5, Vector((.2, .9, 1.5)), 27, 30, .06, -.05)
    sip1 = ss(t, 6, 14)*(1-ss(t, 22, 28)); wow = t >= 18; sip2 = ss(t, 70, 76)*(1-ss(t, 84, 90)); yuck = t >= 80
    def glasses(f_, B, H):
        p1 = B(Vector((-.25, .8)))+Vector((0, 0)); p1 = p1.lerp(H(Vector((.0, 1.05))), sip1)
        f_.shape([(p1.x-.08, p1.y+.12), (p1.x+.08, p1.y+.12), (p1.x+.06, p1.y-.1), (p1.x-.06, p1.y-.1)], lin('#F6D86B'), .014, False, .6); cube2d(f_, (p1.x-.02, p1.y+.06), .035); cube2d(f_, (p1.x+.03, p1.y-.0), .03)
        p2 = B(Vector((.3, .8))).lerp(H(Vector((.05, 1.05))), sip2)
        f_.shape([(p2.x-.08, p2.y+.12), (p2.x+.08, p2.y+.12), (p2.x+.06, p2.y-.1), (p2.x-.06, p2.y-.1)], lin('#C9A24A'), .014, False, .5)
        if t > 60:
            for k in range(2): f_.line([(p2.x-.03+.06*k, p2.y+.16), (p2.x+.06*k, p2.y+.24), (p2.x-.03+.06*k, p2.y+.32)], .012, lin('#FFFFFF'), True, .6, taper=True)
    g = Fig2((.2, .9, 0), cam, 1.0)
    kind, mouth = ('happy', 'grin') if wow and t < 70 else (('angry', 'open') if yuck else ('dot', 'flat'))
    npc(g, t, body='#7A4A6A', hair='#3A2A22', style='flat', capcol='#4C5A6A', stache=True, kind=kind, mouth=mouth, la=(-.25, .8), ra=(.3, .8), extra=glasses,
        squ=1+.06*pulse(t, 18, 6), hrot=.15*pulse(t, 80, 6)*math.sin(t*2))
    if wow and t < 66:
        for k in range(8):
            a = k*math.tau/8+t*.05; p = Vector((.2+.55*math.cos(a), .85, 2.35+.4*math.sin(a))); ball(p, .025, emit(lin('#DFF6FF'), 3), 0)
    if 80 <= t < 92:
        for k in range(8): u = (t-80)/12; ball((.2+.6*u*math.cos(k), .7, 2.05-.1*k*u+.3*u), .025, emit(lin('#C9A24A'), 1.2), 0)

@shot('16', 1644, 1782, 'harbor')
def s16(f):
    t = f-1644
    cam = ck(t, [(0, (-2.0, -4.4, 1.0), (-3.6, -2.4, 1.4), 22, .08), (70, (-.9, -6.4, 2.3), (-3.6, -2.4, 1.5), 24, -.02), (138, (.2, -6.0, 5.0), (-3.2, -2.4, 1.3), 24, -.06)])
    for i in range(6):
        g = Fig2((-2.8+.55*i, -3.0-.3*i, 0), cam, .95); beg = abs(math.sin(t*.3+i))
        npc(g, t, body=['#F3EAD6', '#7A4A6A', '#3E5A8A', '#8A5A3B', '#4E7A5A', '#F3EAD6'][i], hair='#3A2A22', style=['bald', 'flat', 'tophat', 'flat', 'bald', 'flat'][i], stache=i % 2 == 0,
            kind='shock', mouth='open', la=(-.25, .9+.15*beg), ra=(.3, .9+.15*beg), squ=1+.03*beg)
    g = Fig2((-4.0, -2.6, 0), cam, 1.05)
    cnt = (t//6) % 2
    tudor(g, t, kind='smug', mouth='smile', la=(-.25, .8), ra=(.15+.1*cnt, .85), extra=lambda f_, B, H: [f_.disc(B(Vector((-.25+.02*k, .85+.03*k))), .05, lin('#D9DCE6'), .012) for k in range(4)])
    snowfall(cam, f, 50)

@shot('17', 1782, 1890, 'hold')
def s17(f):
    t = f-1782
    cam = orbit(t, 0, 108, (0, .6), 2.8, 2.4, -120, -75, 2.2, 1.7, Vector((0, .6, .6)), 24, 26, -.05, .04)
    rr = random.Random(2)
    for k in range(9):
        i, j = k % 3, k//3; x, y = -.7+.75*i, .2+.65*j
        box((x, y, .25), (.55, .5, .5), ice_mat(.55), .016, (0, 0, rr.uniform(-.1, .1)), .03)
    cover = ss(t, 20, 90)
    for k in range(int(120*cover)):
        q = random.Random(k); x, y = q.uniform(-1.1, 1.1), q.uniform(-.1, 1.7); ball((x, y, .02+q.uniform(0, .55)*min(1, cover*1.3)), .05+q.uniform(0, .04), paint(lin(q.choice(['#E8C890', '#D9B478', '#F0D8A8']))), 0)
    g = Fig2((1.6, -.6, 0), cam, .95); sh_ = math.sin(t*.4)
    sailor(g, t, 2, 'happy' if t > 70 else 'dot', 'grin' if t > 70 else 'flat', la=(-.35+.15*sh_, .6+.2*sh_), ra=(-.15+.15*sh_, .45+.2*sh_), extra=lambda f_, B, H: f_.line([B(Vector((-.1+.15*sh_, .5+.2*sh_))), B(Vector((-.6+.2*sh_, .2+.3*sh_)))], .04, lin('#8A6A4A'), False))
    if (t % 18) < 8 and t > 10:
        u = (t % 18)/8
        for k in range(10): ball((1.0-1.0*u+.1*math.cos(k), -.3+.4*u, .9-.6*u*u+.06*math.sin(k*2)), .04, paint(lin('#E8C890')), 0)
    if t > 80: burst(Vector((0, .5, 1.1)), cam, t, 80, 10, .1, .3, '#FFFFFF', 8)

@shot('18a', 1890, 1968, 'sea')
def s18a(f):
    t = f-1890
    SHIP[0].location = (t*.05, 0, -.35+.08*math.sin(t*.2)); SHIP[0].rotation_euler = (.05*math.sin(t*.15), .03*math.sin(t*.2), 0)
    c = SHIP[0].location
    cam = orbit(t, 0, 78, (c.x, c.y), 10, 8.5, -150, -60, 4.5, 3.2, c+Vector((0, 0, 2.6)), 22, 22, .0, .0)
    ph = t/78*math.tau*2
    day = .5+.5*math.cos(ph)
    sun(Vector((c.x+60*math.sin(ph), 80, 50*math.cos(ph))), 5, '#FFF3C8', 14*day)
    ball(Vector((c.x-60*math.sin(ph), 80, -50*math.cos(ph))), 3.5, emit(lin('#E6ECFF'), 6*(1-day)), 0)
    for o in S.collection.all_objects:
        if o.type == 'LIGHT' and o.data.type == 'SUN': o.data.energy = .4+7.6*day
    S.world.node_tree.nodes['Background'].inputs[1].default_value = .12+1.03*day
    water_tick(f*3)

@shot('18b', 1968, 2028, 'india', lambda f: f <= 1992)
def s18b(f):
    t = f-1968
    cam = ck(t, [(0, (-1.2, -1.0, 4.4), (.2, 1.0, .3), 22, -.12), (24, (-1.6, -1.8, 2.0), (.2, 1.0, .5), 26, .04), (60, (-.4, -1.2, 1.2), (.2, 1.0, .6), 27, -.03)])
    sun(Vector((20, 40, 18)), 3, '#FFE0B0', 10)
    rev = ss(t, 6, 30)
    for k in range(6):
        i, j = k % 3, k//3; x, y = -.5+.65*i, .9+.62*j
        box((x, y, .25), (.55, .5, .5), ice_mat(.22+.2*rev), .016, (0, 0, .05*k), .03)
        if rev < 1: box((x, y, .25+.02), (.6, .55, .55*(1-rev)+.02), paint(lin('#E0C08A')), 0)
    if t > 28: burst(Vector((.15, 1.0, .8)), cam, t, 28, 12, .12, .4, '#FFFFFF', 10)
    for i, (x, y) in enumerate(((-1.6, .6), (1.7, .7), (2.3, 1.4), (-2.2, 1.3))):
        g = Fig2((x, y, 0), cam, .95); indian(g, t, i, 'shock' if t > 28 else 'dot', 'open' if t > 28 else 'flat', la=(-.3, 1.0) if t > 30 and i % 2 else None, ra=(.3, 1.05) if t > 30 else None)

@shot('19', 2028, 2130, 'harbor')
def s19(f):
    t = f-2028
    cam = ck(t, [(0, (.5, -3.3, .9), (-.3, -1.4, 1.9), 24, .08), (60, (.3, -3.6, 1.6), (-.3, -1.4, 1.8), 24, -.03), (102, (.4, -5.8, 4.2), (-.3, -1.4, 1.5), 24, -.05)])
    g = Fig2((-.3, -1.3, 0), cam, 1.1)
    def crown(f_, B, H):
        k = min(1, spring(t, 20, 9))
        if t >= 20:
            for i in range(5): f_.shape([H(Vector((-.2+.1*i-.05, 1.92))), H(Vector((-.2+.1*i, 1.92+.16*k))), H(Vector((-.2+.1*i+.05, 1.92)))], lin('#BDEBFF'), .012, False, .9)
            f_.shape([H(Vector((-.23, 1.92))), H(Vector((.23, 1.92))), H(Vector((.23, 1.86))), H(Vector((-.23, 1.86)))], lin('#BDEBFF'), .012, False, .9)
    tudor(g, t, kind='smug', mouth='smile', la=(-.2, .5), ra=(.25, .55), extra=crown)
    burst(Vector((-.3, -1.35, 3.05)), cam, t, 20, 10, .1, .3, '#DFF6FF', 8)
    for i, (x, y) in enumerate(((-2.3, -2.2), (1.3, -2.0), (1.9, -2.6), (-1.8, -3.0))):
        h_ = Fig2((x, y, 0), cam, .95); drop = ss(t, 26, 32)
        crowdguy(h_, t, i+10, 'shock' if drop > .5 else 'happy', 'yawn' if drop > .5 else 'grin', squ=1-.05*drop, hoff=(0, -.04*drop))
    snowfall(cam, f, 50)

@shot('20a', 2130, 2205, 'tavern')
def s20a(f):
    t = f-2130
    cam = orbit(t, 0, 75, (0, 1.45), 1.25, .95, -150, -60, 1.55, 1.42, Vector((0, 1.45, 1.32)), 38, 44, .1, -.06)
    camd.dof.use_dof = True; camd.dof.focus_distance = (cam-Vector((0, 1.45, 1.3))).length; camd.dof.aperture_fstop = 1.2
    cyl((0, 1.45, 1.3), .1, .3, paint(lin('#F6D86B'), rough=.05), .012)
    for k in range(3):
        d = ss(t, 8+k*10, 16+k*10); box((.02*k-.02, 1.45+.02*(k % 2), 1.75-.3*d), (.08, .08, .08), ice_mat(.35), .008, (k, k*.5, k*.3))
        burst(Vector((0, 1.4, 1.48)), cam, t, 16+k*10, 6, .03, .08, '#DFF6FF', 4)

@shot('20b1', 2205, 2250, 'tropic', lambda f: f < 2210)
def s20b1(f): s12a(1083+(f-2205)*1.0)
@shot('20b2', 2250, 2283, 'jail', lambda f: f < 2255)
def s20b2(f): s12b(1125+6+(f-2250)*1.1)
@shot('20b3', 2283, 2325, 'tavern', lambda f: f < 2288)
def s20b3(f): s14(1365+66+(f-2283)*1.2)

@shot('20c', 2325, 2400, 'tavern')
def s20c(f):
    t = f-2325
    cam = orbit(t, 0, 75, (-.2, .9), 2.6, 1.9, -112, -78, 1.7, 1.6, Vector((-.2, .9, 1.55)), 27, 30, .05, -.03)
    g = Fig2((-.2, .9, 0), cam, 1.05); raise_ = ss(t, 4, 14); wink = 44 <= t <= 52
    def glass(f_, B, H):
        p = B(Vector((.3, .7+.5*raise_)))
        f_.shape([(p.x-.08, p.y+.12), (p.x+.08, p.y+.12), (p.x+.06, p.y-.1), (p.x-.06, p.y-.1)], lin('#F6D86B'), .014, False, .6); cube2d(f_, (p.x-.02, p.y+.06), .035); cube2d(f_, (p.x+.03, p.y), .03)
    tudor(g, t, kind='smug' if not wink else 'happy', mouth='smile', ra=(.3, .7+.5*raise_), extra=glass)
    if t > 14: burst(Vector((.15, .85, 1.95)), cam, t, 15, 8, .05, .14, '#FFFFFF', 6)

# ---------------- build + render ----------------
import numpy as np
SETS = dict(harbor=set_harbor, sea=set_sea, lake=set_lake, tropic=set_tropic, india=lambda: set_tropic(True), hold=set_hold, tavern=set_tavern, jail=set_jail)
SHIP[0] = SETS[IG]()
S.render.engine = 'BLENDER_EEVEE'
for k, v in dict(taa_render_samples=32, use_raytracing=True, use_shadows=True, volumetric_tile_size='4', use_volumetric_shadows=True, volumetric_end=120, shadow_pool_size='1024', shadow_resolution_scale=.75).items():
    try: setattr(S.eevee, k, v)
    except Exception: pass
S.view_settings.view_transform = 'Standard'; S.render.use_persistent_data = True
S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = 1080, 1920, IPCT
OD = FRAMES if ISTEP == 1 else os.path.join(PROJ, 'prev'); os.makedirs(OD, exist_ok=True)
bpy.ops.object.select_all(action='DESELECT'); act = None
for o in list(S.collection.all_objects):
    if o.type == 'MESH' and o.parent is None and o.visible_shadow and not (o.data.materials and o.data.materials[0].name.split('.')[0] in ('vol', 'shaft', 'water', 'ice')):
        if o.data.users > 1 or o.data.use_fake_user: o.data = o.data.copy(); o.data.use_fake_user = False
        o.select_set(True); act = o
if act:
    bpy.context.view_layer.objects.active = act; bpy.ops.object.convert(target='MESH'); bpy.ops.object.join()
base_objs = set(S.collection.all_objects)
base_lights = {o.name: o.data.energy for o in S.collection.all_objects if o.type == 'LIGHT'}
wbg = S.world.node_tree.nodes['Background'].inputs[1].default_value
order = [k for k, v in SH.items() if v[2] == IG and (IONLY is None or k in IONLY)]
for name in order:
    a, b, grp, fn, fast = SH[name]
    rng = list(range(a, b, ISTEP)) if ISTEP > 0 else ([x for x in IPICK if a <= x < b] or [a+(b-a)//2])
    for fr in rng:
        fp = os.path.join(OD, f'{fr:05d}.png')
        if ISTEP == 1 and os.path.exists(fp): continue
        isfast = fast(fr) and ISTEP == 1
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
                if o.type == 'LIGHT' and o.name in base_lights: o.data.energy = base_lights[o.name]
            S.world.node_tree.nodes['Background'].inputs[1].default_value = wbg
            camd.dof.use_dof = False; INKS[0] = .8; random.seed(fr); water_tick(fr)
            fn(fr+sb if sb else fr)
            S.render.filepath = fp; bpy.ops.render.render(write_still=True)
            if isfast:
                im = bpy.data.images.load(fp, check_existing=False); w_, h_ = im.size; px = np.empty(w_*h_*im.channels, np.float32); im.pixels.foreach_get(px)
                acc = px if acc is None else acc+px; bpy.data.images.remove(im)
        if isfast:
            im = bpy.data.images.new('out', w_, h_, alpha=True); im.pixels.foreach_set(acc/len(subs)); im.filepath_raw = fp; im.file_format = 'PNG'; im.save(); bpy.data.images.remove(im)
