"""Look test: three original frames, flat characters in a 3D world.
blender -b -P frames.py -- A|B|C [scale]"""
import bpy, sys, math, random, os
from mathutils import Vector
args = sys.argv[sys.argv.index('--')+1:]
SHOT = args[0]; PCT = int(args[1]) if len(args) > 1 else 100
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'raw')
os.makedirs(OUT, exist_ok=True)
random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
INK = (.018, .02, .05)

def lin(h):
    h = h.lstrip('#')
    return tuple(((int(h[i:i+2], 16)/255+.055)/1.055)**2.4 if int(h[i:i+2], 16) > 10 else int(h[i:i+2], 16)/3294 for i in (0, 2, 4))

# ---------- materials ----------
CACHE = {}
def base(name):
    m = bpy.data.materials.new(name); m.use_nodes = True
    n = m.node_tree.nodes; n.clear()
    return m, n, m.node_tree.links, n.new('ShaderNodeOutputMaterial')

def emit(col, s=1.0, cull=False):
    k = ('e', col, s, cull)
    if k in CACHE: return CACHE[k]
    m, n, l, o = base('emit'); e = n.new('ShaderNodeEmission')
    e.inputs[0].default_value = (*col, 1); e.inputs[1].default_value = s
    l.new(e.outputs[0], o.inputs[0])
    if cull:
        m.use_backface_culling = True
        m.use_backface_culling_shadow = True
    CACHE[k] = m; return m

def paint(col, kind='plain', scale=1.0, rough=.85, axis='yz'):
    """Painted surface: colour + large brushy variation, optional brick/plank/cobble pattern."""
    k = (col, kind, scale, rough, axis)
    if k in CACHE: return CACHE[k]
    m, n, l, o = base(kind); b = n.new('ShaderNodeBsdfPrincipled')
    b.inputs['Roughness'].default_value = rough
    l.new(b.outputs[0], o.inputs[0])
    g = n.new('ShaderNodeNewGeometry'); sp = n.new('ShaderNodeSeparateXYZ'); l.new(g.outputs['Position'], sp.inputs[0])
    cb = n.new('ShaderNodeCombineXYZ')
    l.new(sp.outputs['XYZ'.index(axis[0].upper())], cb.inputs[0]); l.new(sp.outputs['XYZ'.index(axis[1].upper())], cb.inputs[1])
    no = n.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 1.6; no.inputs['Detail'].default_value = 5
    l.new(g.outputs['Position'], no.inputs['Vector'])
    ra = n.new('ShaderNodeValToRGB'); ra.color_ramp.elements[0].position = .35; ra.color_ramp.elements[1].position = .68
    ra.color_ramp.elements[0].color = (.62, .58, .74, 1); ra.color_ramp.elements[1].color = (1.12, 1.08, 1, 1)
    l.new(no.outputs['Fac'] if 'Fac' in no.outputs else no.outputs[0], ra.inputs[0])
    mx = n.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1
    l.new(ra.outputs[0], mx.inputs[7]); l.new(mx.outputs[2], b.inputs['Base Color'])
    if kind == 'plain':
        mx.inputs[6].default_value = (*col, 1)
    elif kind in ('brick', 'plank', 'tile'):
        t = n.new('ShaderNodeTexBrick'); l.new(cb.outputs[0], t.inputs['Vector'])
        t.inputs['Color1'].default_value = (*col, 1); t.inputs['Color2'].default_value = (*[c*(.92 if kind == 'tile' else .66) for c in col], 1)
        t.inputs['Mortar'].default_value = (*[c*(.45 if kind == 'tile' else .25) for c in col], 1)
        t.inputs['Scale'].default_value = 1
        t.inputs['Brick Width'].default_value = (.32 if kind == 'tile' else (.42 if kind == 'brick' else 2.4))*scale
        t.inputs['Row Height'].default_value = (.32 if kind == 'tile' else (.17 if kind == 'brick' else .24))*scale
        t.inputs['Mortar Size'].default_value = .010 if kind == 'tile' else .014
        if kind == 'tile':
            t.offset = 0.0
            b.inputs['Roughness'].default_value = min(rough, .28)
        l.new(t.outputs['Color'], mx.inputs[6])
        bp = n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .32 if kind == 'tile' else .5; bp.invert = True
        l.new(t.outputs['Fac'] if 'Fac' in t.outputs else t.outputs[1], bp.inputs['Height']); l.new(bp.outputs[0], b.inputs['Normal'])
    elif kind == 'yero':
        # Corrugated galvanized iron roof ridges + weathered brush variation
        w_ = n.new('ShaderNodeTexWave'); w_.wave_type = 'BANDS'; w_.bands_direction = 'X'
        w_.inputs['Scale'].default_value = 10.0*scale; w_.inputs['Distortion'].default_value = .25
        l.new(cb.outputs[0], w_.inputs['Vector'])
        c2 = n.new('ShaderNodeMix'); c2.data_type = 'RGBA'; c2.inputs[6].default_value = (*[c*.72 for c in col], 1); c2.inputs[7].default_value = (*[min(1.0, c*1.12) for c in col], 1)
        l.new(w_.outputs['Fac'], c2.inputs[0]); l.new(c2.outputs[2], mx.inputs[6])
        b.inputs['Metallic'].default_value = .35; b.inputs['Roughness'].default_value = min(rough, .42)
        bp = n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .65
        l.new(w_.outputs['Fac'], bp.inputs['Height']); l.new(bp.outputs[0], b.inputs['Normal'])
    elif kind == 'sawali':
        # Woven Filipino bamboo / banig crosshatch wall texture
        t = n.new('ShaderNodeTexBrick'); l.new(cb.outputs[0], t.inputs['Vector'])
        t.inputs['Color1'].default_value = (*col, 1); t.inputs['Color2'].default_value = (*[c*.74 for c in col], 1)
        t.inputs['Mortar'].default_value = (*[c*.38 for c in col], 1)
        t.inputs['Scale'].default_value = 1; t.inputs['Brick Width'].default_value = .14*scale; t.inputs['Row Height'].default_value = .07*scale; t.inputs['Mortar Size'].default_value = .008
        l.new(t.outputs['Color'], mx.inputs[6])
        bp = n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .45
        l.new(t.outputs['Fac'] if 'Fac' in t.outputs else t.outputs[1], bp.inputs['Height']); l.new(bp.outputs[0], b.inputs['Normal'])
    elif kind == 'plaster':
        # Weathered chipped painted plaster (two-tone patchiness + subtle grit bump)
        no2 = n.new('ShaderNodeTexNoise'); no2.inputs['Scale'].default_value = 4.2*scale; no2.inputs['Detail'].default_value = 8; no2.inputs['Roughness'].default_value = .65
        l.new(g.outputs['Position'], no2.inputs['Vector'])
        rp2 = n.new('ShaderNodeValToRGB'); rp2.color_ramp.elements[0].position = .32; rp2.color_ramp.elements[1].position = .68
        rp2.color_ramp.elements[0].color = (*[c*.64 for c in col], 1); rp2.color_ramp.elements[1].color = (*col, 1)
        l.new(no2.outputs['Fac'] if 'Fac' in no2.outputs else no2.outputs[0], rp2.inputs[0])
        l.new(rp2.outputs[0], mx.inputs[6])
        bp = n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .25
        l.new(no2.outputs['Fac'] if 'Fac' in no2.outputs else no2.outputs[0], bp.inputs['Height']); l.new(bp.outputs[0], b.inputs['Normal'])
    elif kind == 'wet':
        # Rain-slick wet concrete / asphalt / wood with glossy reflection + micro ripples
        mx.inputs[6].default_value = (*col, 1)
        b.inputs['Roughness'].default_value = min(rough, .10)
        try: b.inputs['Coat Weight'].default_value = .85; b.inputs['Coat Roughness'].default_value = .04
        except Exception: pass
        no2 = n.new('ShaderNodeTexNoise'); no2.inputs['Scale'].default_value = 5.5*scale; no2.inputs['Detail'].default_value = 4
        l.new(g.outputs['Position'], no2.inputs['Vector'])
        bp = n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .14
        l.new(no2.outputs['Fac'] if 'Fac' in no2.outputs else no2.outputs[0], bp.inputs['Height']); l.new(bp.outputs[0], b.inputs['Normal'])
    else:
        mx.inputs[6].default_value = (*col, 1)
    CACHE[k] = m; return m

def water_surface(col='#1E3A4C', rough=.05, scale=2.4, f=0):
    """Glossy reflective water / floodwater shader with animated ripple bump."""
    k = ('ws', col, rough, scale)
    if k not in CACHE:
        m, n, l, o = base('water'); b = n.new('ShaderNodeBsdfPrincipled')
        b.inputs['Base Color'].default_value = (*lin(col), 1); b.inputs['Roughness'].default_value = rough
        try: b.inputs['Coat Weight'].default_value = .9; b.inputs['Coat Roughness'].default_value = .03
        except Exception: pass
        tc = n.new('ShaderNodeTexCoord'); mp = n.new('ShaderNodeMapping'); no = n.new('ShaderNodeTexNoise')
        no.inputs['Scale'].default_value = scale; no.inputs['Detail'].default_value = 4
        bp = n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .32
        l.new(tc.outputs['Object'], mp.inputs[0]); l.new(mp.outputs[0], no.inputs['Vector'])
        l.new(no.outputs['Fac'] if 'Fac' in no.outputs else no.outputs[0], bp.inputs['Height'])
        l.new(bp.outputs[0], b.inputs['Normal']); l.new(b.outputs[0], o.inputs[0])
        CACHE[k] = (m, mp)
    m, mp = CACHE[k]
    mp.inputs['Location'].default_value = (f*.014, f*.022, f*.01)
    return m

def card(col, glow=.30):
    """Flat character paint: lit by the scene, plus side shade so it reads round."""
    k = ('c', col, glow)
    if k in CACHE: return CACHE[k]
    m, n, l, o = base('card'); tc = n.new('ShaderNodeTexCoord'); sp = n.new('ShaderNodeSeparateXYZ')
    l.new(tc.outputs['Generated'], sp.inputs[0])
    ma = n.new('ShaderNodeMath'); ma.operation = 'MULTIPLY_ADD'; l.new(sp.outputs[0], ma.inputs[0]); ma.inputs[1].default_value = -.75
    l.new(sp.outputs[2], ma.inputs[2])
    ra = n.new('ShaderNodeValToRGB'); e = ra.color_ramp.elements
    e[0].position = 0; e[1].position = .42
    e[0].color = (col[0]*.50, col[1]*.44, col[2]*.66, 1); e[1].color = (*col, 1)
    l.new(ma.outputs[0], ra.inputs[0])
    d = n.new('ShaderNodeBsdfDiffuse'); em = n.new('ShaderNodeEmission'); ad = n.new('ShaderNodeAddShader')
    l.new(ra.outputs[0], d.inputs[0]); l.new(ra.outputs[0], em.inputs[0]); em.inputs[1].default_value = glow
    l.new(d.outputs[0], ad.inputs[0]); l.new(em.outputs[0], ad.inputs[1]); l.new(ad.outputs[0], o.inputs[0])
    CACHE[k] = m; return m

# ---------- geometry ----------
def mesh(name, v, f, mat, parent=None):
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.update()
    ob = bpy.data.objects.new(name, me); S.collection.objects.link(ob)
    me.materials.append(mat)
    if parent: ob.parent = parent
    return ob

def hull(ob, w):
    ob.data.materials.append(emit(INK, 1, True))
    s = ob.modifiers.new('ink', 'SOLIDIFY'); s.thickness = w; s.offset = 1; s.use_flip_normals = True
    s.material_offset = 1; s.use_rim = False; s.use_even_offset = True

def box(c, d, mat, ink=.018, rot=(0, 0, 0), bev=0):
    x, y, z = [i/2 for i in d]
    v = [(a*x, b*y, e*z) for a in (-1, 1) for b in (-1, 1) for e in (-1, 1)]
    ob = mesh('box', v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], mat)
    ob.location = c; ob.rotation_euler = rot
    if bev:
        bm = ob.modifiers.new('b', 'BEVEL'); bm.width = bev; bm.segments = 3
    if ink: hull(ob, ink)
    return ob

def cyl(c, r, h, mat, ink=.018, r2=None, seg=20):
    r2 = r if r2 is None else r2
    v = [(r*math.cos(a), r*math.sin(a), -h/2) for a in [i*math.tau/seg for i in range(seg)]] + \
        [(r2*math.cos(a), r2*math.sin(a), h/2) for a in [i*math.tau/seg for i in range(seg)]]
    f = [(i, (i+1) % seg, seg+(i+1) % seg, seg+i) for i in range(seg)] + [tuple(range(seg))[::-1], tuple(range(seg, 2*seg))]
    ob = mesh('cyl', v, f, mat); ob.location = c
    if ink: hull(ob, ink)
    return ob

def ball(c, r, mat, ink=0):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=c, segments=20, ring_count=12)
    ob = bpy.context.object; ob.data.materials.append(mat); bpy.ops.object.shade_smooth()
    if ink: hull(ob, ink)
    return ob

def smooth(pts, n=10, closed=False):
    P = [Vector(p) for p in pts]; N = len(P); out = []
    for i in range(N if closed else N-1):
        g = (lambda j: P[j % N]) if closed else (lambda j: P[max(0, min(N-1, j))])
        a, b, c, d = g(i-1), g(i), g(i+1), g(i+2)
        for k in range(n):
            t = k/n
            out.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    if not closed: out.append(P[-1])
    return out

class Fig:
    """A cut-out drawn in local XZ, facing -Y, turned to the camera."""
    def __init__(s, loc, cam, scale=1, flip=False, lean=0, yaw=None):
        s.e = bpy.data.objects.new('fig', None); S.collection.objects.link(s.e)
        s.e.location = loc; d = Vector(cam)-Vector(loc)
        s.e.rotation_euler = (0, lean, math.atan2(d.y, d.x)+math.pi/2 if yaw is None else yaw)
        s.e.scale = (-scale if flip else scale, scale, scale); s.y = 0
    def layer(s): s.y -= .004; return s.y
    def line(s, pts, w, col=INK, sm=True, glow=.3, taper=False):
        p = smooth(pts) if sm and len(pts) > 2 else [Vector(q) for q in pts]
        y = s.layer(); v = []; f = []; N = len(p)
        for i, q in enumerate(p):
            t = (p[min(i+1, N-1)]-p[max(i-1, 0)]).normalized(); nn = Vector((-t.y, t.x))
            ww = w/2*(1 if not taper else .35+.65*math.sin(math.pi*i/(N-1)))
            a, b = q+nn*ww, q-nn*ww
            v += [(a.x, y, a.y), (b.x, y, b.y)]
        f = [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(N-1)]
        m = emit(INK) if col == INK else card(col, glow)
        ob = mesh('line', v, f, m, s.e); ob.visible_shadow = False
        if not taper:
            for q in (p[0], p[-1]): s.disc(q, w/2, col, 0, glow, y)
    def disc(s, c, r, col, ink=.02, glow=.3, y=None, ry=None):
        ry = ry or r
        s.shape([(c[0]+r*math.cos(a), c[1]+ry*math.sin(a)) for a in [i*math.tau/28 for i in range(28)]], col, ink, False, glow, y)
    def shape(s, pts, col, ink=.026, sm=True, glow=.3, y=None):
        p = smooth(pts, 8, True) if sm else [Vector(q) for q in pts]
        if ink:
            yy = s.layer(); N = len(p); v = []
            for i, q in enumerate(p):
                t = (p[(i+1) % N]-p[i-1]).normalized(); nn = Vector((-t.y, t.x))
                # heavier line on the lower right, like a brush
                w = ink*(1+.45*max(0, (nn.y - nn.x)*.7 if True else 0))
                a, b = q+nn*w*.5, q-nn*w*.5
                v += [(a.x, yy-.002, a.y), (b.x, yy-.002, b.y)]
            ob = mesh('ink', v, [(2*i, 2*i+1, (2*i+3) % (2*N), (2*i+2) % (2*N)) for i in range(N)], emit(INK), s.e); ob.visible_shadow = False
        yy = s.layer() if y is None else y
        if ink: yy = s.y+.004
        ob = mesh('fill', [(q.x, yy, q.y) for q in p], [tuple(range(len(p)))], emit(INK) if col == INK else card(col, glow), s.e)
        if max(q.x for q in p)-min(q.x for q in p) < .35: ob.visible_shadow = False
    def limb(s, pts, w, col):
        s.line(pts, w+.035); s.line(pts, w, col)

def sq(cx, cz, w, h, n=2.9, k=36):
    r = []
    for i in range(k):
        a = i*math.tau/k; c, d = math.cos(a), math.sin(a)
        r.append((cx+w*math.copysign(abs(c)**(2/n), c), cz+h*math.copysign(abs(d)**(2/n), d)))
    return r

SKIN, SKIN2, SKIN3 = lin('#F3C9A0'), lin('#D99A6C'), lin('#EFBBA0')
WHITE = lin('#FFF6E4')

def eyes(f, x, z, kind, dx=.115, s=1):
    for sgn in (-1, 1):
        ex = x+sgn*dx
        if kind == 'shut':
            f.line([(ex-.06*s, z), (ex, z-.025*s), (ex+.06*s, z)], .024*s)
        else:
            rx, rz = ((.075, .098) if kind == 'shock' else (.062, .072))
            f.disc((ex, z), rx*s, WHITE, .018, .45, None, rz*s)
            px = .018 if kind == 'right' else (-.018 if kind == 'left' else 0)
            r = .024 if kind == 'shock' else .036
            f.disc((ex+px*s*1.2, z+(.012 if kind in ('left', 'right') else 0)), r*s, INK, 0)
            if False:
                f.line([(ex-.075*s, z+.045*s+sgn*.012), (ex+.075*s, z+.045*s+sgn*.012+0)], .03*s, sm=False)

def mary(f, aim):
    """Aims right in local space. aim = end point of the tube."""
    coat, skirt, apron = lin('#1F8A86'), lin('#3B3566'), lin('#E9DCC3')
    for x in (-.1, .12):
        f.limb([(x, .5), (x, .1)], .07, lin('#3A2D3F')); f.shape([(x-.07, .02), (x-.06, .11), (x+.06, .11), (x+.16, .05), (x+.16, .0), (x-.06, 0)], lin('#2A1F2C'), .022)
    f.limb([(-.2, 1.02), (-.36, .86), (-.16, .74)], .1, coat)
    f.shape([(-.17, 1.1), (.17, 1.1), (.25, .7), (.36, .22), (0, .17), (-.36, .22), (-.25, .7)], skirt, .03)
    f.shape([(-.1, .72), (.16, .72), (.23, .3), (.05, .25), (-.14, .3)], apron, .022)
    f.shape([(-.18, 1.12), (.18, 1.12), (.24, .9), (.23, .68), (-.23, .68), (-.24, .9)], coat, .03)
    for z in (.98, .86, .75): f.disc((.03, z), .022, lin('#F0B93B'), .012)
    f.shape([(-.2, 1.13), (0, 1.07), (.2, 1.13), (.23, 1.03), (0, .96), (-.23, 1.03)], lin('#D8503A'), .024)
    hx, hz = .02, 1.43
    f.disc((hx-.25, hz+.12), .13, lin('#8B8794'), .026)
    f.shape(sq(hx, hz, .30, .31), SKIN, .03, False)
    f.shape([(hx-.31, hz+.02), (hx-.30, hz+.24), (hx-.1, hz+.36), (hx+.16, hz+.34), (hx+.30, hz+.18), (hx+.12, hz+.17), (hx-.1, hz+.2), (hx-.22, hz+.12)], lin('#9A96A3'), .026)
    f.shape([(hx-.4, hz+.27), (hx-.1, hz+.33), (hx+.2, hz+.32), (hx+.42, hz+.23), (hx+.4, hz+.2), (hx+.05, hz+.25), (hx-.38, hz+.21)], lin('#3C2A52'), .024)
    f.shape([(hx-.24, hz+.29), (hx-.22, hz+.5), (hx, hz+.55), (hx+.2, hz+.49), (hx+.24, hz+.29)], lin('#4B3567'), .026)
    f.shape([(hx-.245, hz+.3), (hx-.24, hz+.36), (hx, hz+.385), (hx+.235, hz+.355), (hx+.24, hz+.29), (hx, hz+.32)], lin('#D8503A'), .016)
    f.disc((hx+.2, hz+.39), .055, lin('#F0B93B'), .018)
    eyes(f, hx+.09, hz+.06, 'right', .11)
    f.disc((hx+.2, hz-.1), .085, lin('#EE9F85'), 0, .3); f.disc((hx-.13, hz-.1), .065, lin('#EE9F85'), 0, .3)
    f.disc((hx+.09, hz-.02), .045, lin('#E8A582'), .016)
    f.line([(hx-.1, hz+.17), (hx-.01, hz+.155), (hx+.06, hz+.115)], .034); f.line([(hx+.125, hz+.115), (hx+.2, hz+.155), (hx+.28, hz+.165)], .034)
    m = (hx+.2, hz-.2); f.disc(m, .05, lin('#7A2E34'), .018)
    f.line([m, aim], .085, sm=False); f.line([m, aim], .052, lin('#E0A33A'), False)
    t = Vector(aim)-Vector(m)
    for q in (.3, .7): f.disc(Vector(m)+t*q, .045, lin('#9C5F22'), .014)
    h = Vector(m)+t*.48
    f.limb([(.17, 1.02), (.38, .98), (h.x, h.y-.06)], .1, coat); f.disc((h.x, h.y-.02), .07, SKIN, .022)
    return Vector(aim)

def bobby(f):
    navy = lin('#2B4C8C')
    for x in (-.1, .1):
        f.limb([(x, .55), (x+.02, .1)], .08, lin('#1C2B52')); f.shape([(x-.07, 0), (x-.05, .1), (x+.08, .1), (x+.16, .04), (x+.15, 0)], lin('#1a1622'), .02)
    f.shape([(-.2, 1.1), (.2, 1.1), (.26, .85), (.24, .5), (-.24, .5), (-.26, .85)], navy, .03)
    f.limb([(-.22, 1.02), (-.33, .8), (-.24, .62)], .1, navy); f.limb([(.22, 1.02), (.33, .8), (.22, .64)], .1, navy)
    for z in (1, .88, .76, .64): f.disc((0, z), .024, lin('#F0C75A'), .012)
    f.shape(sq(0, 1.42, .28, .29), SKIN3, .03, False)
    f.shape([(-.31, 1.53), (-.25, 1.62), (-.22, 1.85), (0, 1.97), (.22, 1.85), (.25, 1.62), (.31, 1.53), (0, 1.57)], lin('#23407A'), .028)
    f.disc((0, 1.73), .07, lin('#F0C75A'), .02)
    eyes(f, 0, 1.43, 'shut'); f.disc((0, 1.36), .05, lin('#E59A80'), .016)
    f.shape([(-.17, 1.27), (0, 1.33), (.17, 1.27), (.08, 1.25), (0, 1.27), (-.08, 1.25)], lin('#7B4A2C'), .016)
    f.disc((.02, 1.2), .05, lin('#6B2530'), .014)

def sleeper(f):
    f.shape([(-.2, .72), (.2, .72), (.3, .3), (.3, 0), (-.3, 0), (-.3, .3)], lin('#F1E4C8'), .03)
    for x in (-.14, 0, .14): f.line([(x, .66), (x*1.3, .05)], .026, lin('#6F9FD0'), False)
    f.limb([(-.22, .62), (-.5, .72), (-.52, 1.05)], .1, lin('#F1E4C8')); f.limb([(.22, .62), (.5, .72), (.55, 1.0)], .1, lin('#F1E4C8'))
    for x, z in ((-.52, 1.1), (.55, 1.05)):
        f.disc((x, z), .075, SKIN2, .024)
        for a in (-.5, 0, .5): f.line([(x+.05*math.sin(a), z+.05), (x+.13*math.sin(a), z+.13)], .05); f.line([(x+.05*math.sin(a), z+.05), (x+.13*math.sin(a), z+.13)], .03, SKIN2)
    f.shape(sq(0, 1.05, .32, .33), SKIN2, .032, False)
    for i, x in enumerate((-.27, -.2, -.1, 0, .1)):
        f.shape([(x-.04, 1.28), (x-.1+i*.03, 1.5+.04*(i % 2)), (x+.12, 1.33)], lin('#7A3B22'), .02, False)
    f.shape([(-.33, 1.2), (-.2, 1.38), (.1, 1.4), (.33, 1.2), (.1, 1.28), (-.1, 1.27)], lin('#7A3B22'), .026)
    f.shape([(-.05, 1.36), (.3, 1.28), (.42, 1.4), (.6, 1.3), (.66, 1.2), (.62, 1.45), (.4, 1.62), (.1, 1.55)], lin('#D8503A'), .028)
    f.disc((.65, 1.17), .07, WHITE, .024)
    eyes(f, 0, 1.1, 'shock', .13, 1.15)
    f.line([(-.22, 1.25), (-.12, 1.27)], .03); f.line([(.12, 1.27), (.22, 1.25)], .03)
    f.disc((0, 1.0), .05, lin('#C47C50'), .016)
    f.disc((0, .865), .085, lin('#6B2530'), .026, .2, None, .075); f.shape([(-.06, .905), (.06, .905), (.05, .88), (-.05, .88)], WHITE, 0, False)
    f.disc((0, .825), .045, lin('#E0736B'), 0, .3, None, .025)


# ---------- cast v2: round white heads, stick limbs, capsule bodies ----------
HEAD = lin('#FFFDF6')
def stick(f, pts, w=.042): f.line(pts, w)
def hand(f, p, r=.045): f.disc(p, r, INK, 0)
def foot(f, x, z=.02, d=1): f.line([(x, z+.02), (x+d*.11, z)], .05, sm=False)
def legs(f, top):
    for x, d in ((-.09, -1), (.09, 1)): stick(f, [(x, top), (x*1.25, top*.5), (x*1.1, .03)]); foot(f, x*1.1, .02, d)
def capsule(f, w, lo, hi, col):
    f.shape(sq(0, (lo+hi)/2, w, (hi-lo)/2, 3.2), col, .034, False)
def head(f, x, z, r=.31): f.shape(sq(x, z, r, r*1.0, 2.06, 48), HEAD, .036, False, .42)
def face(f, x, z, kind, look=0, s=1):
    dx = .098*s; x += look*.075
    for g in (-1, 1):
        ex = x+g*dx
        if kind == 'shock':
            f.disc((ex, z), .07*s, HEAD, .022, .42, None, .08*s); f.disc((ex, z), .02*s, INK, 0)
        elif kind == 'sleep':
            f.line([(ex-.055*s, z), (ex, z-.028*s), (ex+.055*s, z)], .024*s)
        else:
            f.disc((ex, z), .031*s, INK, 0, ry=.046*s)
            f.line([(ex-.055*s, z+.04*s), (ex+.055*s, z+.04*s)], .026*s, sm=False)
            f.line([(ex-.06*s, z+.115*s+g*.035*s), (ex+.06*s, z+.115*s-g*-.035*s-g*0+(g*.0))], .028*s, sm=False) if False else \
            f.line([(ex-.06*s, z+.105*s+(.035*s if g < 0 else -.015*s)), (ex+.06*s, z+.105*s+(-.015*s if g < 0 else .035*s))], .028*s, sm=False)

def mary(f, aim):
    legs(f, .42)
    stick(f, [(-.17, .88), (-.36, .76), (-.2, .6)]); hand(f, (-.2, .6))
    capsule(f, .215, .36, 1.02, lin('#22948C'))
    f.shape([(-.12, .78), (.12, .78), (.16, .44), (0, .41), (-.16, .44)], lin('#F3E8CF'), .022)
    f.line([(-.1, .78), (-.12, .95)], .026, lin('#F3E8CF')); f.line([(.1, .78), (.12, .95)], .026, lin('#F3E8CF'))
    f.shape([(.02, .6), (.13, .6), (.12, .48), (.03, .48)], lin('#E2D0A8'), .016)
    for q in ((.05, .615), (.09, .625), (.075, .6)): f.disc(q, .02, lin('#BFD85A'), .01)
    x, z = 0, 1.30
    f.disc((x-.27, z+.12), .12, lin('#A9A5B5'), .03)
    head(f, x, z)
    f.shape([(x-.31, z+.02), (x-.28, z+.2), (x-.12, z+.31), (x+.14, z+.31), (x+.28, z+.16), (x+.1, z+.2), (x-.1, z+.21), (x-.23, z+.13)], lin('#A9A5B5'), .026)
    f.shape([(x-.42, z+.22), (x-.1, z+.27), (x+.2, z+.27), (x+.42, z+.2), (x+.4, z+.16), (x+.05, z+.2), (x-.4, z+.17)], lin('#4A2E66'), .026)
    f.shape([(x-.25, z+.25), (x-.22, z+.43), (x, z+.48), (x+.22, z+.43), (x+.25, z+.25)], lin('#573779'), .03)
    f.shape([(x-.25, z+.25), (x-.24, z+.315), (x, z+.335), (x+.24, z+.315), (x+.25, z+.25), (x, z+.265)], lin('#E2533B'), .018)
    f.disc((x+.18, z+.33), .05, lin('#F3BE40'), .02)
    face(f, x, z+.02, 'aim', 1)
    m = (x+.16, z-.15)
    f.disc((x+.2, z-.1), .075, lin('#F7B5A0'), 0, .4)
    f.disc(m, .04, INK, 0)
    f.line([m, aim], .075, sm=False); f.line([m, aim], .045, lin('#E8AC40'), False)
    d = Vector(aim)-Vector(m); h = Vector(m)+d*.5
    for q in (.28, .75): f.disc(Vector(m)+d*q, .036, lin('#A5652A'), .014)
    stick(f, [(.18, .88), (.4, .8), (h.x, h.y-.02)]); hand(f, h, .05)

def mary_tip(f, aim):
    mary(f, aim); return Vector(aim)

def bobby(f):
    legs(f, .44)
    capsule(f, .21, .38, 1.02, lin('#2F58A8'))
    f.line([(-.2, .6), (.2, .6)], .05, INK, False); f.disc((0, .6), .042, lin('#F3C858'), .016)
    for z in (.92, .8, .7): f.disc((0, z), .022, lin('#F3C858'), .012)
    stick(f, [(-.18, .9), (-.36, .7), (-.2, .58)]); stick(f, [(.18, .9), (.36, .7), (.2, .58)]); hand(f, (-.2, .58)); hand(f, (.2, .58))
    head(f, 0, 1.3)
    f.shape([(-.34, 1.40), (-.26, 1.5), (-.22, 1.72), (0, 1.82), (.22, 1.72), (.26, 1.5), (.34, 1.40), (0, 1.44)], lin('#264A90'), .032)
    f.disc((0, 1.6), .07, lin('#F3C858'), .022)
    face(f, 0, 1.31, 'sleep')
    f.shape([(-.15, 1.19), (0, 1.24), (.15, 1.19), (.07, 1.17), (0, 1.19), (-.07, 1.17)], lin('#8A552F'), .016)
    f.disc((.02, 1.12), .04, INK, 0)
    for i, q in enumerate(((.3, 1.8), (.36, 1.98), (.3, 2.2))):
        k = .05+.022*i; f.line([(q[0]-k, q[1]+k), (q[0]+k, q[1]+k), (q[0]-k, q[1]-k), (q[0]+k, q[1]-k)], .026+.006*i, WHITE, False, 1.0)

def sleeper(f):
    capsule(f, .235, -.05, .72, lin('#F6EBD2'))
    for x in (-.12, 0, .12): f.line([(x, .66), (x*1.05, .02)], .03, lin('#6FA2D8'), False)
    f.shape([(-.17, .69), (0, .62), (.17, .69), (.12, .59), (0, .54), (-.12, .59)], lin('#FFF8E6'), .018)
    stick(f, [(-.2, .58), (-.48, .62), (-.5, .95)], .05); stick(f, [(.2, .58), (.5, .6), (.52, .9)], .05)
    for x, z in ((-.5, .97), (.52, .92)):
        hand(f, (x, z), .055)
        for a in (-.7, -.1, .5): f.line([(x, z), (x+.12*math.sin(a), z+.12*math.cos(a))], .03, sm=False)
    z = 1.03; head(f, 0, z, .34)
    f.shape([(-.335, z+.1), (-.3, z+.24), (-.16, z+.335), (.06, z+.36), (.02, z+.24), (-.1, z+.17), (-.2, z+.2)], lin('#8A4526'), .028)
    for x, h in ((-.33, .42), (-.23, .5)): f.shape([(x-.04, z+.2), (x-.06, z+h), (x+.1, z+.3)], lin('#8A4526'), .022, False)
    f.shape([(-.14, z+.31), (.14, z+.25), (.34, z+.1), (.5, z+.26), (.62, z+.17), (.66, z+.06), (.69, z+.26), (.5, z+.46), (.2, z+.52), (-.06, z+.46)], lin('#E2533B'), .032)
    f.disc((.66, z+.03), .075, HEAD, .028)
    face(f, -.03, z-.01, 'shock', 0, 1.15)
    for g in (-1, 1): f.line([(-.03+g*.07, z+.135), (-.03+g*.17, z+.115)], .028, sm=False)
    f.shape(sq(-.03, z-.185, .095, .07, 2.4), lin('#4A1622'), .026, False)
    f.shape([(-.1, z-.145), (.04, z-.145), (.03, z-.17), (-.09, z-.17)], HEAD, 0, False, .5)
    f.shape([(-.32, z+.12), (-.36, z+.02), (-.32, z-.02), (-.28, z+.02)], lin('#7CC4F2'), .016)


# ---------- cast v3: measured proportions ----------
def headmat():
    if 'hm' in CACHE: return CACHE['hm']
    m, n, l, o = base('head'); tc = n.new('ShaderNodeTexCoord'); vm = n.new('ShaderNodeVectorMath'); vm.operation = 'DISTANCE'
    l.new(tc.outputs['Generated'], vm.inputs[0]); vm.inputs[1].default_value = (.40, 0, .60)
    ra = n.new('ShaderNodeValToRGB'); e = ra.color_ramp.elements
    e[0].position, e[0].color = .47, (1, .985, .96, 1); e[1].position, e[1].color = .70, (.60, .57, .80, 1)
    l.new(vm.outputs['Value'], ra.inputs[0])
    d = n.new('ShaderNodeBsdfDiffuse'); em = n.new('ShaderNodeEmission'); ad = n.new('ShaderNodeAddShader')
    mx = n.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1
    l.new(ra.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (.2, .2, .2, 1)
    l.new(mx.outputs[2], d.inputs[0]); l.new(ra.outputs[0], em.inputs[0]); em.inputs[1].default_value = .74
    l.new(d.outputs[0], ad.inputs[0]); l.new(em.outputs[0], ad.inputs[1]); l.new(ad.outputs[0], o.inputs[0])
    CACHE['hm'] = m; return m

def headmat_col(col):
    """Radial-shaded head shader for any skin color (classic white or warm Filipino tones)."""
    k = ('hmc', col)
    if k in CACHE: return CACHE[k]
    m, n, l, o = base('headcol'); tc = n.new('ShaderNodeTexCoord'); vm = n.new('ShaderNodeVectorMath'); vm.operation = 'DISTANCE'
    l.new(tc.outputs['Generated'], vm.inputs[0]); vm.inputs[1].default_value = (.40, 0, .60)
    ra = n.new('ShaderNodeValToRGB'); e = ra.color_ramp.elements
    hi = (min(1.0, col[0]*1.04+.01), min(1.0, col[1]*1.03+.008), min(1.0, col[2]*1.01+.005), 1)
    lo = (col[0]*.58, col[1]*.52, min(1.0, col[2]*.72+.04), 1)
    e[0].position, e[0].color = .46, hi; e[1].position, e[1].color = .72, lo
    l.new(vm.outputs['Value'], ra.inputs[0])
    d = n.new('ShaderNodeBsdfDiffuse'); em = n.new('ShaderNodeEmission'); ad = n.new('ShaderNodeAddShader')
    mx = n.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1
    l.new(ra.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (.25, .25, .25, 1)
    l.new(mx.outputs[2], d.inputs[0]); l.new(ra.outputs[0], em.inputs[0]); em.inputs[1].default_value = .70
    l.new(d.outputs[0], ad.inputs[0]); l.new(em.outputs[0], ad.inputs[1]); l.new(ad.outputs[0], o.inputs[0])
    CACHE[k] = m; return m

def head(f, x, z, r=.30):
    p = []
    for i in range(64):
        a = i*math.tau/64; s_ = math.sin(a)
        p.append((x+r*math.cos(a)*(1+.045*s_), z+r*1.06*s_))
    n0 = len(S.collection.objects); f.shape(p, HEAD, .03, False)
    ob = [o for o in f.e.children if o.name.startswith('fill')][-1]
    ob = max((o for o in f.e.children if o.name.startswith('fill')), key=lambda o: int(o.name.split('.')[1]) if '.' in o.name else 0)
    ob.data.materials[0] = headmat()

def brow(f, x, z, tilt, w=.058, th=.026):
    f.line([(x-w, z-tilt-.006), (x, z+.012), (x+w, z+tilt-.006)], th, taper=True)

def face(f, x, z, kind, look=0, s=1):
    cx = x+.05*(look or 0)*1.3; dx = .082*s
    for g in (-1, 1):
        ex = cx+g*dx
        if kind == 'shock':
            f.disc((ex, z), .068*s, HEAD, .02, .5); f.disc((ex+.006, z+.004), .021*s, INK, 0); brow(f, ex, z+.125*s, -g*.022, .05*s, .03*s)
        elif kind == 'sleep':
            f.line([(ex-.05, z), (ex, z-.024), (ex+.05, z)], .019); brow(f, ex, z+.085, -g*.012)
        else:
            f.disc((ex, z-.014), .025*s, INK, 0, ry=.032*s); f.line([(ex-.05*s, z+.012), (ex+.05*s, z+.012)], .017*s, sm=False)
            brow(f, ex, z+.088*s, g*.018 if kind == 'aim' else -g*.006)

def stick(f, pts, w=.036): f.line(pts, w)
def hand(f, p, r=.036): f.disc(p, r, INK, 0)
def legs(f, top):
    for x, d in ((-.075, -1), (.075, 1)):
        stick(f, [(x, top+.05), (x+d*.012, top*.55), (x+d*.004, .02)], .036); f.line([(x, .02), (x+d*.085, .012)], .04, sm=False)

def capsule(f, w, lo, hi, col):
    p = []
    for i in range(48):
        a = i*math.tau/48; c, d = math.cos(a), math.sin(a)
        k = 1.05-.10*d
        p.append((w*k*math.copysign(abs(c)**.62, c), (lo+hi)/2+(hi-lo)/2*math.copysign(abs(d)**.62, d)))
    f.shape(p, col, .03, False)
    hl = tuple(min(1, c*1.5+.1) for c in col)       # painted shine + crease
    f.line([(-w*.80, hi-.1), (-w*.88, (lo+hi)/2), (-w*.84, lo+.13)], .026, hl, glow=.35, taper=True)
    f.line([(-.03, lo+.14), (w*.62, lo+.1)], .011, taper=True)

def mary(f, aim):
    legs(f, .3)
    stick(f, [(-.15, .82), (-.31, .68), (-.18, .5)]); hand(f, (-.18, .5))
    capsule(f, .2, .27, .93, lin('#2A9D8F'))
    f.shape([(-.11, .66), (.12, .66), (.165, .42), (.14, .33), (-.13, .33), (-.155, .42)], lin('#F6ECD6'), .016)
    f.line([(-.1, .66), (-.1, .88)], .024, lin('#F6ECD6')); f.line([(.11, .66), (.1, .88)], .024, lin('#F6ECD6'))
    f.shape([(.0, .53), (.12, .54), (.115, .41), (.01, .41)], lin('#E3CFA2'), .012)
    for q in ((.03, .55), (.065, .56), (.095, .548)): f.disc(q, .019, lin('#B9D64C'), .008)
    f.line([(.01, .5), (.115, .505)], .008)
    # shawl collar
    f.shape([(-.17, .9), (0, .82), (.17, .9), (.19, .82), (.04, .72), (0, .74), (-.04, .72), (-.19, .82)], lin('#D9483B'), .018)
    for q in ((-.11, .835), (-.05, .785), (.06, .785), (.12, .835)): f.disc(q, .013, WHITE, 0)
    z = 1.2
    f.disc((-.25, z+.15), .1, lin('#B4AFBF'), .024); f.line([(-.31, z+.16), (-.25, z+.2), (-.2, z+.17)], .01, taper=True)
    head(f, 0, z)
    hair = lin('#B4AFBF')
    f.shape([(-.305, z-.02), (-.29, z+.14), (-.2, z+.26), (0, z+.32), (.2, z+.25), (.275, z+.13), (.16, z+.17), (.0, z+.155), (-.13, z+.14), (-.22, z+.06)], hair, .022)
    for k in range(4): f.line([(-.25+k*.02, z+.02+k*.05), (-.16+k*.05, z+.13+k*.018), (-.02+k*.06, z+.175+k*.016)], .009, lin('#77718A'), taper=True)
    # hat with brim, crown, band, crease, shine
    f.shape([(-.34, z+.245), (-.15, z+.2), (.12, z+.195), (.34, z+.225), (.33, z+.26), (.1, z+.27), (-.15, z+.275)], lin('#4A2E6E'), .02)
    f.shape([(-.215, z+.26), (-.205, z+.43), (-.1, z+.475), (.02, z+.45), (.12, z+.475), (.205, z+.42), (.215, z+.25), (0, z+.235)], lin('#62408E'), .024)
    f.shape([(-.217, z+.265), (-.212, z+.325), (0, z+.305), (.212, z+.315), (.217, z+.255), (0, z+.24)], lin('#E8B23C'), .014)
    f.line([(-.16, z+.35), (-.15, z+.41), (-.12, z+.435)], .02, lin('#A98AD0'), glow=.4, taper=True)
    f.line([(.02, z+.45), (.04, z+.40)], .01, taper=True)
    face(f, 0, z+.03, 'aim', 1)
    m = (.10, z-.135); f.disc((.155, z-.11), .05, lin('#F8C3B2'), 0, .5)
    f.line([(.13, z-.065), (.18, z-.06), (.205, z-.1)], .011, taper=True)
    f.disc(m, .028, INK, 0)
    f.line([m, aim], .058, sm=False); f.line([m, aim], .034, lin('#E8AC40'), False)
    d = Vector(aim)-Vector(m); h = Vector(m)+d*.52
    for q in (.26, .78): f.disc(Vector(m)+d*q, .028, lin('#A5652A'), .011)
    stick(f, [(.15, .83), (.36, .78), (h.x+.02, h.y-.02)]); hand(f, h, .04)

def bobby(f):
    legs(f, .3); capsule(f, .2, .27, .93, lin('#2F5FB8'))
    f.line([(-.2, .5), (.2, .5)], .04, INK, False); f.disc((0, .5), .034, lin('#F3C858'), .012)
    for zz in (.82, .72, .61): f.disc((0, zz), .017, lin('#F3C858'), .009)
    f.shape([(-.1, .92), (0, .87), (.1, .92), (.09, .86), (0, .82), (-.09, .86)], lin('#1F3F85'), .014)
    stick(f, [(-.15, .82), (-.33, .62), (-.17, .5)]); stick(f, [(.15, .82), (.33, .62), (.17, .5)]); hand(f, (-.17, .5)); hand(f, (.17, .5))
    z = 1.2; head(f, 0, z)
    f.shape([(-.32, z+.12), (-.24, z+.2), (-.215, z+.42), (-.1, z+.53), (0, z+.55), (.1, z+.53), (.215, z+.42), (.24, z+.2), (.32, z+.12), (0, z+.16)], lin('#274F9E'), .026)
    f.line([(-.23, z+.2), (0, z+.235), (.23, z+.2)], .014); f.line([(-.15, z+.3), (-.13, z+.4), (-.08, z+.46)], .022, lin('#7FA2E0'), glow=.4, taper=True)
    f.disc((0, z+.35), .058, lin('#F3C858'), .016)
    face(f, 0, z+.03, 'sleep')
    f.shape([(-.14, z-.1), (-.06, z-.055), (0, z-.07), (.06, z-.055), (.14, z-.1), (.05, z-.11), (0, z-.095), (-.05, z-.11)], lin('#8A552F'), .012)
    f.disc((.015, z-.155), .026, INK, 0)
    for i, q in enumerate(((.3, z+.62), (.2, z+.83), (.34, z+1.08))):
        k = .04+.018*i; f.line([(q[0]-k, q[1]+k), (q[0]+k, q[1]+k), (q[0]-k, q[1]-k), (q[0]+k, q[1]-k)], .022+.005*i, WHITE, False, 1.0)

def sleeper(f):
    capsule(f, .22, -.1, .68, lin('#F3E9D4'))
    for x in (-.11, 0, .11): f.line([(x, .6), (x*1.08, .0)], .024, lin('#6FA2D8'), False)
    f.shape([(-.15, .66), (0, .6), (.15, .66), (.12, .56), (0, .52), (-.12, .56)], lin('#FFF8E6'), .014)
    f.disc((.0, .43), .015, lin('#D9483B'), .007)
    stick(f, [(-.18, .55), (-.42, .56), (-.46, .9)], .038); stick(f, [(.18, .55), (.46, .55), (.5, .86)], .038)
    for x, zz in ((-.46, .92), (.5, .88)):
        hand(f, (x, zz), .042)
        for a in (-.75, -.1, .5): f.line([(x, zz), (x+.095*math.sin(a), zz+.095*math.cos(a))], .022, sm=False)
    z = 1.0; head(f, 0, z, .33); hr = lin('#A4552C')
    f.shape([(-.335, z+.03), (-.4, z+.14), (-.34, z+.16), (-.42, z+.3), (-.3, z+.28), (-.3, z+.42), (-.17, z+.34), (-.06, z+.42), (.02, z+.34), (.06, z+.27), (-.04, z+.2), (-.08, z+.25), (-.15, z+.16), (-.2, z+.2), (-.25, z+.1)], hr, .022, False)
    for k in range(4): f.line([(-.28+k*.06, z+.14+k*.03), (-.31+k*.07, z+.25+k*.02), (-.28+k*.07, z+.32+k*.01)], .01, lin('#6E3217'), taper=True)
    f.shape([(-.12, z+.33), (.12, z+.27), (.29, z+.16), (.4, z+.22), (.5, z+.28), (.6, z+.2), (.63, z+.06), (.69, z+.2), (.62, z+.38), (.4, z+.5), (.15, z+.53), (-.06, z+.47)], lin('#D9483B'), .026)
    f.shape([(-.14, z+.36), (.12, z+.3), (.31, z+.17), (.28, z+.1), (.1, z+.235), (-.15, z+.285)], lin('#FFF3DC'), .02)
    f.line([(.42, z+.45), (.5, z+.36), (.5, z+.3)], .011, taper=True); f.line([(.02, z+.43), (.15, z+.48), (.28, z+.48)], .022, lin('#FF9480'), glow=.4, taper=True)
    f.disc((.645, z+.03), .062, HEAD, .022)
    face(f, .03, z+.0, 'shock', 0, 1.1)
    f.shape([(-.07, z-.13), (.13, z-.13), (.12, z-.22), (.03, z-.265), (-.06, z-.22)], lin('#4A1622'), .02)
    f.shape([(-.055, z-.135), (.115, z-.135), (.105, z-.165), (-.045, z-.165)], HEAD, .008, False, .5)
    f.disc((.03, z-.232), .04, lin('#E8756A'), 0, .4, None, .02)
    f.shape([(-.27, z+.1), (-.305, z+.01), (-.27, z-.03), (-.235, z+.01)], lin('#7CC4F2'), .012)

# ---------- shared ----------
def camera(loc, look, lens, focus=None, fstop=2, roll=0):
    c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); S.collection.objects.link(o)
    c.sensor_fit = 'VERTICAL'; c.sensor_height = 36; c.lens = lens; o.location = loc
    q = (Vector(look)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); o.rotation_euler = q
    o.rotation_euler.rotate_axis('Z', roll); S.camera = o
    if focus:
        c.dof.use_dof = True; c.dof.focus_distance = focus; c.dof.aperture_fstop = fstop

def light(kind, loc, look, col, e, size=1, **kw):
    d = bpy.data.lights.new(kind, kind); d.color = col; d.energy = e
    if kind == 'AREA': d.size = size
    if kind == 'SUN': d.angle = math.radians(1.2)
    if kind == 'SPOT': d.spot_size = size; d.spot_blend = .5
    o = bpy.data.objects.new(kind, d); S.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(look)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o

def sky(stops, s=1.0):
    w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; n = w.node_tree.nodes; l = w.node_tree.links
    bg = next(x for x in n if x.type == 'BACKGROUND'); bg.inputs[1].default_value = s
    tc = n.new('ShaderNodeTexCoord'); sp = n.new('ShaderNodeSeparateXYZ'); ra = n.new('ShaderNodeValToRGB')
    l.new(tc.outputs['Generated'], sp.inputs[0]); l.new(sp.outputs[2], ra.inputs[0]); l.new(ra.outputs[0], bg.inputs[0])
    e = ra.color_ramp.elements
    e[0].position, e[0].color = stops[0][0], (*lin(stops[0][1]), 1); e[1].position, e[1].color = stops[-1][0], (*lin(stops[-1][1]), 1)
    for p, c in stops[1:-1]: e.new(p).color = (*lin(c), 1)

def haze(c, d, dens, col):
    m, n, l, o = base('vol'); v = n.new('ShaderNodeVolumePrincipled')
    v.inputs['Density'].default_value = dens; v.inputs['Color'].default_value = (*col, 1)
    l.new(v.outputs[0], o.inputs['Volume']); box(c, d, m, 0)

def window(x, y, z, side, lit, w=.95, h=1.45):
    """Window on a street wall. side: -1 left wall (faces +x), +1 right wall."""
    n = -side; fr = paint(lin('#EADFC8')); st = paint(lin('#B9A88F'))
    box((x+n*.04, y, z), (.12, w+.26, h+.26), fr)
    box((x+n*.10, y, z), (.02, w, h), emit(lin('#FFC868'), 2.4) if lit else paint(lin('#2C4470'), rough=.15), 0)
    if lit: box((x+n*.115, y-w*.36, z), (.02, w*.22, h), emit(lin('#E8823E'), 1.3), 0); box((x+n*.115, y+w*.36, z), (.02, w*.22, h), emit(lin('#E8823E'), 1.3), 0)
    box((x+n*.13, y, z), (.05, w, .06), fr, .01); box((x+n*.13, y, z), (.05, .05, h), fr, .01)
    box((x+n*.14, y, z-h/2-.16), (.36, w+.4, .11), st); box((x+n*.10, y, z+h/2+.2), (.26, w+.4, .16), st)

def building(side, y0, wid, ht, col, X, lit=()):
    x = side*(X+2); box((x, y0+wid/2, ht/2), (4, wid, ht), paint(col, 'brick'), .03)
    fx = side*X; n = -side; st = paint(lin('#C9B48F'))
    box((fx+n*.06, y0+wid/2, .3), (.2, wid, .6), paint(lin('#6B6478')), .02)
    box((fx+n*.1, y0+wid/2, ht-.1), (.5, wid+.1, .3), st); box((fx+n*.06, y0+wid/2, ht-.5), (.24, wid, .12), st)
    box((fx+n*.05, y0+wid/2, 2.75), (.16, wid, .14), st)
    box((x-side*.5, y0+wid*.3, ht+.6), (.8, 1.1, 1.3), paint(lin('#9A4B3A'), 'brick'))
    for k in (-.25, .25): cyl((x-side*.5, y0+wid*.3+k, ht+1.5), .14, .6, paint(lin('#D07A4A')), r2=.1)
    k = 0; nw = max(2, int(wid/2))
    for fl in range(int((ht-3)//2.3)+0):
        for i in range(nw):
            window(fx, y0+wid*(i+.5)/nw, 4.0+fl*2.3, side, k in lit); k += 1
    dy = y0+wid*.28
    box((fx+n*.05, dy, 1.25), (.16, 1.3, 2.5), st); box((fx+n*.12, dy, 1.15), (.1, 1.0, 2.15), paint(lin(random.choice(['#2E7D6B', '#A3382E', '#2F4F8F']))))
    for zz in (.75, 1.6): box((fx+n*.18, dy, zz), (.03, .65, .6), paint(lin('#3b3048')), .01)
    ball((fx+n*.22, dy+.36, 1.1), .05, paint(lin('#F0C050'), rough=.3), .01)
    box((fx+n*.3, dy, .16), (.6, 1.4, .18), paint(lin('#A79C9A')))
    window(fx, y0+wid*.72, 1.55, side, False, 1.2, 1.25)

def lamp(x, y):
    ir = paint(lin('#23303F'), rough=.5)
    cyl((x, y, .25), .16, .5, ir, r2=.1); cyl((x, y, 1.6), .055, 2.6, ir); box((x, y, 2.75), (.5, .06, .06), ir)
    cyl((x, y, 3.15), .13, .5, emit(lin('#FFD27A'), 5), .022, .23, 6); cyl((x, y, 3.5), .28, .2, ir, r2=.05, seg=6)
    light('POINT', (x, y, 3.1), (x, y, 0), lin('#FFB45A'), 90)

def street():
    X = 3.5
    cob = [paint(lin(c)) for c in ('#8A86A6', '#777299', '#9A92A8', '#6C6A92', '#A89A9C')]
    box((0, 14, -.12), (40, 60, .1), paint(lin('#3A355A')), 0)
    # real cobbles near the camera, so light catches them
    y = -9.0; r = 0
    while y < 16:
        x = -2.35+(r % 2)*.16
        while x < 2.4:
            box((x+random.uniform(-.02, .02), y, -.06+random.uniform(-.012, .02)), (.29, .21, .12), random.choice(cob), .008 if y < 2 else 0, (random.uniform(-.05, .05), random.uniform(-.05, .05), random.uniform(-.06, .06)), .04 if y < 2 else 0)
            x += .33
        y += .25; r += 1
    for s in (-1, 1):
        box((s*2.55, 14, .03), (.22, 60, .2), paint(lin('#B7A79D')))
        for k in range(30): box((s*3.1, -9+k*1.2, .02), (.86, 1.17, .16), paint(lin(random.choice(['#8F86A0', '#A096A6', '#857C9C']))), .01)
    cols = ['#B5573F', '#C98A52', '#8E5A7A', '#A8493F', '#B98A5C', '#7C6A94']
    for s in (-1, 1):
        y = -10
        for i in range(7):
            w = random.choice([4.4, 5, 5.6]); h = random.choice([7.2, 8, 9.4])
            building(s, y, w, h, lin(cols[(i*2+(s > 0)*3) % 6]), X, lit=({1} if i in (3, 5) else ())); y += w
    box((0, 29, 4.5), (16, 3, 9), paint(lin('#7A5A86'), 'brick', axis='xz'))
    box((1.0, 27, 9), (2.6, 2.6, 18), paint(lin('#8C6A8E'), 'brick', axis='xz')); cyl((1.0, 27, 19.5), 1.9, 3.4, paint(lin('#4A4C86')), r2=.05, seg=4)
    c = cyl((1.0, 25.6, 14.8), .95, .12, emit(lin('#FFE9B8'), 1.4)); c.rotation_euler = (math.pi/2, 0, 0)
    box((1.0, 25.5, 15.1), (.1, .06, .75), emit(INK), 0); box((.8, 25.5, 14.65), (.5, .06, .1), emit(INK), 0, (0, .5, 0))
    for yy in (5, 13): lamp(2.75, yy)
    lamp(-2.75, 9)
    for k, yy in enumerate((3, 10)):   # washing line
        N = 12; pts = [(-3.4+6.8*i/N, yy, 5.9-.5*math.sin(math.pi*i/N)) for i in range(N+1)]
        for a, b in zip(pts, pts[1:]):
            m = (Vector(a)+Vector(b))/2; L = (Vector(b)-Vector(a)).length
            box(m, (L, .02, .02), emit(INK), 0, (0, -math.atan2(b[2]-a[2], b[0]-a[0]), 0))
        for i, c in ((2, '#E9DCC3'), (4, '#D8503A'), (7, '#5FA7C9'), (9, '#E9DCC3')):
            p = pts[i]; box((p[0], p[1], p[2]-.42), (.55, .03, .8), paint(lin(c)), .014, (0, random.uniform(-.1, .1), 0))

def blob(x, y, r):
    m, n, l, o = base('blob'); e = n.new('ShaderNodeEmission'); e.inputs[0].default_value = (.01, .01, .04, 1)
    tr = n.new('ShaderNodeBsdfTransparent'); mx = n.new('ShaderNodeMixShader'); mx.inputs[0].default_value = .3
    l.new(tr.outputs[0], mx.inputs[1]); l.new(e.outputs[0], mx.inputs[2]); l.new(mx.outputs[0], o.inputs[0])
    m.surface_render_method = 'BLENDED'
    for k in range(4):
        q = r*(1-.2*k); mesh('blob', [(x+q*math.cos(a), y+.5*q*math.sin(a), .035+.004*k) for a in [i*math.tau/32 for i in range(32)]], [tuple(range(32))], m).visible_shadow = False

def pea(p, r=.035): ball(p, r, emit(lin('#CFE36A'), 1.2), r*.3)

if SHOT in 'AB':
    sky([(0, '#FFB26B'), (.14, '#FFD49A'), (.36, '#8FC0EE'), (.8, '#3F7FD6')], 1.0)
    street()
    light('SUN', (14, 13, 15), (0, 0, 0), lin('#FFC486'), 7)
    light('SUN', (-6, -20, 14), (0, 0, 0), lin('#8FA0FF'), 1.5)
    haze((0, 13, 6), (14, 40, 14), .008, lin('#FFC9A0'))

if SHOT == 'A':
    cam = (-.5, -7.6, 1.15); camera(cam, (-.35, 0, 2.25), 26, roll=.05)
    f = Fig((-.12, -4.5, 0.02), cam, 1.2, True, -.06)
    tip = mary_tip(f, (.66, 1.5))
    bpy.context.view_layer.update()
    t = f.e.matrix_world @ Vector((tip.x, -.1, tip.y)); tgt = Vector((-3.35, .9, 4.1))
    for q in (.12, .3, .5, .72): pea(t.lerp(tgt, q)+Vector((0, 0, .35*math.sin(math.pi*q))), .05)
    blob(-.14, -4.3, .42); blob(1.45, -1.2, .45)
    b = Fig((1.45, -1.2, .05), cam, 1.0, False, .06); bobby(b)
    light('AREA', (-2, -8, 3), (.4, -4, 1.2), lin('#FFD9B0'), 120, 2)

if SHOT == 'B':
    cam = (-.22, -5.4, 1.15); camera(cam, (.1, -4.0, 1.14), 27, 1.4, 1.2, -.05)
    f = Fig((-.1, -4.0, 0), cam, 1.0)
    mary(f, (.46, 1.32))
    for q in ((.53, -4.1, 1.5), ): pea(q, .03)
    light('AREA', (1.2, -6, 2.6), (0, -4, 1.4), lin('#FFD9B0'), 35, 1)

if SHOT == 'C':
    sky([(0, '#F7A765'), (.2, '#F2C08C'), (.5, '#8FA3D6'), (.9, '#3D5AA8')], .55)
    wall = paint(lin('#3F7F86'), 'plain'); wood = paint(lin('#A8673C'), 'plank', axis='yx'); trim = paint(lin('#E5D3AE'))
    box((0, 1, -.05), (5, 7, .1), wood, 0)
    # back wall with an opening x .05..1.45, z 1.35..3.05
    box((-1.2, 3, 2), (2.5, .2, 4), wall, 0); box((2.0, 3, 2), (1.1, .2, 4), wall, 0)
    box((.75, 3, .67), (1.4, .2, 1.35), wall, 0); box((.75, 3, 3.55), (1.4, .2, 1.0), wall, 0)
    for s in (-1, 1): box((s*2.35, 0, 2), (.2, 7, 4), wall, 0)
    for k in [q for q in range(13) if not -.1 < -2.2+q*.36 < 1.6]: box((-2.2+k*.36, 2.89, 2.2), (.1, .02, 3.6), paint(lin('#356C78')), 0)
    box((0, 2.86, .12), (4.6, .1, .26), trim); box((0, 2.86, 1.12), (4.6, .07, .08), trim) if False else None
    for k in range(5): box((0, -1+k*1.0, 4.0), (4.8, .22, .26), paint(lin('#6A3F2A')))
    box((0, 1, 4.2), (5, 7, .1), paint(lin('#CBB48C')), 0)
    box((.75, 2.86, 3.1), (1.75, .16, .16), trim); box((.75, 2.8, 1.28), (1.9, .34, .12), trim)
    for x in (-.02, 1.52): box((x, 2.86, 2.2), (.14, .16, 1.75), trim)
    box((.75, 2.9, 2.2), (.07, .08, 1.7), trim, .01); box((.75, 2.9, 2.2), (1.45, .08, .07), trim, .01)
    for s, x in ((-1, -.22), (1, 1.72)):
        for k in range(4): box((x+k*.09*s*-1*-.6, 2.72+.03*(k % 2), 2.1), (.11, .07, 2.1), paint(lin('#C8452F' if k % 2 else '#A93426')), .014, (0, .02*s, 0))
    box((.75, 2.7, 3.2), (2.4, .06, .06), paint(lin('#E0A33A'), rough=.35));
    # outside town
    for k, (x, h) in enumerate(((-.6, 2.2), (.5, 2.75), (1.5, 2.3), (2.6, 2.9))): box((x, 9+k % 2, h/2), (1.05, 1, h*1.0), emit(lin(['#7A4F86', '#9A5F7E', '#6B4A86', '#85577F'][k]), .9), .03)
    # bed
    bedw = paint(lin('#7A4327')); sheet = paint(lin('#EFE3CC')); quilt = ['#D8503A', '#F0B93B', '#2E8F8A', '#E9DCC3']
    box((-.35, 2.5, 1.0), (2.2, .16, 1.5), bedw, .022, bev=.06)
    for x in (-1.4, .7): cyl((x, 2.5, 1.05), .08, 1.9, bedw); ball((x, 2.5, 2.05), .13, paint(lin('#E0A33A'), rough=.3), .02)
    box((-.35, 1.2, .5), (2.1, 2.7, .4), sheet, .022, bev=.1); box((-.7, 2.2, .85), (1.0, .4, .5), sheet, .022, (-.35, .06, 0), bev=.14)
    for i in range(6):
        for j in range(5): box((-1.2+i*.34, -.15+j*.34, .76+.05*math.sin(i*1.3+j)), (.36, .36, .14), paint(lin(quilt[(i*3+j) % 4])), .012, (random.uniform(-.06, .06), random.uniform(-.06, .06), 0), .04)
    box((-.35, -.36, .42), (2.3, .14, .75), bedw, .022, bev=.05)
    for x in (-1.05, -.35, .35): box((x, -.45, .45), (.52, .05, .42), paint(lin('#9A5A34'), 'plank', axis='xz'), .016, bev=.02)
    # bedside: table, candle, clock
    box((1.5, 1.7, .8), (.7, .6, .08), bedw); [box((1.5+a, 1.7+b, .4), (.07, .07, .76), bedw) for a in (-.28, .28) for b in (-.22, .22)]
    cyl((1.35, 1.65, .95), .07, .22, sheet); ball((1.35, 1.65, 1.13), .045, emit(lin('#FFC45A'), 8))
    light('POINT', (1.3, 1.4, 1.25), (0, 0, 0), lin('#FFA050'), 50)
    box((-1.5, 2.86, 2.75), (.8, .06, 1.0), paint(lin('#C99A4A'))); box((-1.5, 2.82, 2.75), (.6, .04, .8), paint(lin('#F2E3BE')), 0)
    cam = (.35, -2.5, 1.9); camera(cam, (-.02, 2, 1.55), 27, roll=-.045)
    f = Fig((-.3, 1.05, .86), cam, 1.15); sleeper(f)
    # peas bursting through
    for p in ((.95, 2.2, 2.4), (.72, 1.5, 2.15), (1.15, 1.9, 2.0), (1.3, 1.2, 1.72), (.55, 2.5, 2.75)): pea(p, .055)
    for k in range(9):
        a = k*math.tau/9; h = Fig((.95, 2.6, 2.4), cam, 1); h.line([(.13*math.cos(a), .13*math.sin(a)), (.3*math.cos(a), .3*math.sin(a))], .04, lin('#FFF2B8'), False, 1.0)
    light('SUN', (2.0, 8, 5.2), (-.1, 1, .8), lin('#FFC27A'), 12)
    light('AREA', (-1.2, -3, 3.4), (-.2, 1.5, 1.3), lin('#C4C8FF'), 300, 2.5)
    haze((0, 1, 2), (4.5, 6, 4), .03, lin('#FFD9B0'))

S.render.engine = 'BLENDER_EEVEE'
E = S.eevee
for k, v in dict(taa_render_samples=48, use_raytracing=True, use_shadows=True, volumetric_tile_size='4', use_volumetric_shadows=True, volumetric_end=60).items():
    try: setattr(E, k, v)
    except Exception as ex: print('skip', k, ex)
S.view_settings.view_transform = 'Standard'
S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = 1080, 1920, PCT
S.render.filepath = os.path.join(OUT, SHOT+'.png')
bpy.ops.render.render(write_still=True)
