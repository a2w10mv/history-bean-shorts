# Engine cheat-sheet (what `story.py` can call after it execs the engine)

The engine is `engine/frames.py` -> `engine/anim.py` -> `engine/full/full.py`, loaded by exec in that order. `story.py` execs `full.py` up to `# ---------------- scenes ----------------`, deletes the knocker-upper objects, then builds its own sets. Do not edit the engine for one story; add story-specific helpers in `story.py`.

## Timing, Lip-Sync & Living-Idle Helpers
- `ss(f, a, b)`: smootherstep 0 to 1 between frames a and b. Use it for every move.
- `lerp(a, b, t)`, `lv(a, b, t)` (vectors), `spring(f, a, n, k)` (overshoot pop-in), `pulse(f, a, n)` (decaying 1 at frame a), `shake(f, a, amp)` (camera jolt vector).
- Frame values must be integers inside `(-1)**k`-style math. A float frame there crashed Blender once.
- `load_words(path)`: loads `words.json` safely (returns `[]` if missing).
- `speech_mouth(words, f, fps=30, base='flat', mood='neutral', speaking_window=None)`: returns a frame-accurate mouth shape (`'open'`, `'smile'`, `'flat'`, `'shout'`, `'frown'`, `'sigh'`, `'quiver'`) driven by real `words.json` word timestamps and syllable cadence; closes cleanly to `base` during pauses.
- `idle_pose(f, seed=0, speaking=False)`: returns `dict(squ=..., blink=..., lean=..., hrot=...)` giving every visible character continuous subtle breathing, staggered 3-frame natural eye blinks every ~2.8–4.2 s, gentle weight shift, and micro head nods.

## Camera & Cinematic Moves
- `ck(f, [(frame, loc, look, lens_mm, roll), ...])`: keyed camera with smooth moves between keys. Returns the camera location.
- `orbit(f, f0, f1, centre_xy, r0, r1, ang0, ang1, h0, h1, look, lens0, lens1, roll0, roll1)`: arc around a point while radius, height, lens and roll change.
- `setcam(loc, look, lens, roll, focus=None, fstop=2)`: sets camera transform and optional `camd.dof` (reset every frame by the render loop).
- `camo` (camera object), `camd` (camera data; `camd.dof` for depth of field).
- `jolt(cam, v)` for a hit or door slam.
- `cam_drift(f, amp=.018, speed=.06, seed=0)`: subtle multi-sine handheld breathing offset vector (`loc + cam_drift(f)`) so slow emotional holds stay alive.
- `rack_focus(f, f0, f1, d0, d1, fstop0=1.8, fstop1=1.8)`: smoothly shifts `camd.dof.focus_distance` and `aperture_fstop` between a foreground prop and midground character.
- `wipe_pass(f, f0, f1, loc0, loc1, look0, look1, lens0=28, lens1=28, roll0=0, roll1=0)`: smooth lateral/dolly camera pass behind a close foreground occluder (tree trunk, pillar, doorway) for seamless time-skip or mood-swap transitions.

## Materials, Building & Lighting
- **Painted Materials:** `paint(lin('#hex'), kind=..., scale=1.0, rough=.85, axis='yz')`
  - `kind`: `'plain'`, `'brick'`, `'plank'`, `'yero'` (corrugated galvanized iron roof with ridge bump), `'sawali'` (woven bamboo/banig crosshatch), `'tile'` (glossy ceramic wall/floor tiles), `'plaster'` (weathered chipped two-tone plaster), `'wet'` (glossy rain-slick concrete/asphalt with low roughness & ripple bump).
- **Other Materials:** `emit(lin('#hex'), strength)`, `headmat_col(lin('#hex'))` (radial-shaded head shader for any skin color), `water_surface(col='#1E3A4C', rough=.05, scale=2.4, f=0)` (glossy reflective floodwater/pond/sea with animated wave bump), plus story-side `ice_mat()`, `water_mat()`.
- **Shapes:** `box(centre, size, mat, ink, rot, bevel)`, `cyl(centre, r, h, mat, ink, r2)`, `ball(centre, r, mat, ink)`, `mesh(name, verts, faces, mat, parent)`, `hull(ob, ink_width)` (dark outline).
- **World & Split Lighting:**
  - `sky([(pos, '#hex'), ...], strength)`
  - `light('SUN'|'AREA'|'POINT'|'SPOT', loc, look, colour, energy, size)`
  - `split_lights(cool_loc, warm_loc, target, cool_col='#6C9CFF', warm_col='#FFB864', cool_e=180, warm_e=420, size=3.0)`: instant dual-temperature lighting rig (cool moonlight/rain vs. warm tungsten/golden doorway).
  - `haze(centre, size, density, colour)`, `shaft(quad_pts, colour, strength)` (volumetric light beam), `text(str, loc, size, '#hex', rot, glow)`.
- **Atmospheric & Story Props:**
  - `motes(center, size, cam, f, n=28, col='#FFF0C8', r0=.010, r1=.028, speed=.005)`: drifting luminous dust motes / golden bokeh orbs.
  - `rain_streaks(center, size, cam, f, n=55, col='#D8ECFF', slant=.12, speed=.35)`: falling diagonal rain streaks catching light.
  - `prop_phone(loc, cam, title='Nanay', subtitle='312 voice messages', time_str='8:00 PM', body_col='#222633', band_col=None, scale=1.0, keypad=False)`: macro-ready 3D smartphone or keypad phone with glowing readable screen (and optional red rubber band).
  - `burst(point, cam, f, f0, n, r0, r1, '#hex', life)` (spark ring), story-side `snowfall`, `sun`, `sweat`, `cube2d`.

## Characters (2D Cut-Outs Facing Camera — Classic Bean OR Expressive Cinematic)
- `g = Fig2(foot_point, cam, scale)` creates a figure plane at a 3D foot point, turned to the camera.
- `npc(g, t, body='#hex', hair='#hex', style=..., capcol='#hex', kind=..., mouth=..., la=(x,y), ra=(x,y), squ=1, lean=0, hrot=0, hoff=(0,0), step=0, stache=False, extra=fn, ...)`
  - **Backward compatible:** existing calls render identically with classic white heads (`skin=None`, `expressive=False`).
  - **New Reference-Grade Parameters:**
    - `skin='#D99B66'`: radial-shaded skin tone (e.g. fair `'#F7D7BC'`, Filipino moreno `'#D99B66'`, deep kayumanggi `'#B87846'`, elder `'#C88F60'`, or `None` for classic white).
    - `expressive=True`: enables glossy multi-layer eyes (warm amber lower-iris crescent + double white catchlights), soft rose-coral cheek blush (`blush=0.7`), and thick tapered emotional brows.
    - `blink=False`: closes eyes naturally for 3–4 frames (pair with `idle_pose()`).
    - `tears=0.0`: `0..1` watery lower-eyelid shimmer + glossy animated tear droplets falling down cheeks.
    - `blush=None`: `0..1` cheek blush intensity (defaults to `0.7` when `expressive=True`, `0` otherwise).
    - `lashes=False`, `sweat=False`, `bruise=False`, `glasses=False`, `stubble=False`, `elder=False`, `grey=0.0` (0..1 silver/gray hair streaks for aging).
    - `back=False`: renders back-of-head (hair dome + curved specular arc + ears + collar back, no face) for over-the-shoulder and lonely back-view shots.
    - `outfit=None`: `'barong'`, `'striped'`, `'plaid'`, `'uniform'`, `'apron'`, `'dress'` (optional `outfit_col='#hex'` accent color).
  - **`style` (hair & headwear):** classic `flat`, `bald`, `curly`, `bun`, `night`, `curlers`, story-added `tophat`, `straw`, `bandana`, `turban`, PLUS new `short_part`, `long_straight`, `bob`, `elder_bun`, `bridal` (flower crown + translucent veil) — all with curved specular highlight arcs.
  - **`kind` (eyes):** `dot`, `happy`, `shock`, `tired`, `angry`, `smug`, `sleep`, PLUS new `warm`, `sad`, `cry`, `determined`, `hopeful`.
  - **`mouth`:** `flat`, `smile`, `frown`, `open`, `yawn`, `shout`, `grin`, PLUS new `sigh`, `quiver`, `big_grin` (teeth + tongue).
  - **`extra(f_, B, H)`** draws custom props in body space `B(Vector((x,y)))` or head space `H(...)` with `f_.shape(...)`, `f_.line(...)`, `f_.disc(...)`.

## Shots and Rendering
- `@shot('07', first_frame, end_frame, 'group', fast=lambda f: f <= 612)` registers a shot. `fast` marks frames that get 5-sample motion blur (whips, opening crane-downs, and fast camera moves).
- The render loop removes everything that isn't the base set before each frame, so each shot redraws its own figures and props every frame.
- One Blender run renders every shot of one set group. Static set meshes are joined once for speed.
- CLI (Linux or Windows): `BEAN_ENGINE=/path/to/engine blender -b -P story.py -- GROUP pct step shots picks`
  - `step 1` writes finals to `BEAN_FRAMES` and skips existing files.
  - `step 0` writes previews of the pick frames (or each shot's middle frame) to `<story>/prev`. Use `pct 30` for quick looks.
