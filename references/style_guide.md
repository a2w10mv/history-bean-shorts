# Style guide: narrated 2D-in-3D story Shorts

Synthesized from private study of classic narrated history-bean Shorts and four high-retention Filipino 2D-in-3D Blender stories (see `references/reference_study.md`). Use the craft; never copy scripts, characters, shots, footage, or audio.

## Measured Benchmarks
| | Classic History Shorts (3 videos) | Cinematic Story Shorts (4 videos) |
|---|---|---|
| Length | 63–78 s | 133–385 s (adaptable to 60–90 s Shorts) |
| Words per second | 3.65–3.83 wps | 2.6–3.4 wps (with intentional emotional breaths) |
| Loudness | -14.0 to -14.1 LUFS | -14.0 to -14.2 LUFS |
| Loudness range | 1.9–2.6 LU | 1.0–4.3 LU |
| Setup / angle change | Every 2–4 s | Every 2–4 s (continuous camera motion) |

## Story Architecture: HPSPR Framework (Mandatory)
Design every script around **HPSPR** — zero slow intros, zero filler, zero generic outros:

1. **H — Hook (0–3 s):** Bold claim, visual paradox, mistake, or immediate emotional tension acted out on frame 0 with immediate camera motion.
2. **P — Premise (3–8 s):** Quick context + personal stakes + the unanswered question (paired with a macro prop insert or expressive reaction/back-view beat).
3. **S — Escalation (8–35 s, or ~60–70% of longer runtimes):** Rising beats, contrasts, or proof steps strictly synced to visuals.
   - Escalate in clear visual steps (concrete numbers, physical props, doubters, or emotional turning points).
   - Alternate contrasting color/lighting palettes between beats (e.g., golden memory vs. cold storm; crowded joy vs. lonely night).
   - Plant a recurring physical motif (rope, clock, phone, coin, tree) that returns with heavier meaning.
4. **P — Payoff (last 5–10 s):** Satisfying answer, twist, or emotional resolution that reframes the opening paradox.
   - Leave a **0.4–0.8 s audio-visual breath** (or brief dramatic dip to black) so the music swells before the gut-punch line.
   - Explain the twist once, late, in plain spoken words.
5. **R — Rewatch Loop (final 1–3 s):** End cleanly so the last spoken line and visual composition mirror and connect directly back to the opening hook. Stop right there — no outro or call to action.

Style: present tense or intimate first-person, short spoken sentences, concrete visual verbs, deadpan humor (history) or sincere restraint (drama).

## Character Look & Acting
- **Silhouette:** Round bean head, clean dark ink outline, structured capsule body, stick limbs with clean rounded hands/feet. One unmistakable costume silhouette and color palette per character (never bare plain capsules — add collars, stripes, plaid, barong pleats, aprons, lanyards, hats, or veils).
- **Skin & Shading:** Choose classic cream-white (`#FFFDF6`) for traditional history-bean stories, OR warm radial-shaded human skin tones (`#F7D7BC`, `#D99B66`, `#B87846`, `#C88F60`) with sun-side warm rim arcs for Filipino / dramatic stories.
- **Expressive Faces (`expressive=True`):** Large glossy espresso eyes with warm lower-iris crescent + double white catchlights, soft rose-coral cheek blush, thick tapered expressive eyebrows, animated teardrops/watery sheen, sweat drops, bruises, glasses, eyelashes, stubble, and elder wrinkles.
- **Hair:** Layered silhouette + curved white specular highlight arc (plus optional graying streaks for time-skips).
- **Back-View Acting (`back=True`):** Use back-to-camera views for lonely contemplation, over-the-shoulder staging, and walk-aways.
- **Living Motion & Lip-Sync:** Continuous breathing (`squ`), staggered eye blinks, subtle weight shifts, anticipation dips, `spring()` overshoots, and frame-accurate `words.json` lip-sync (`speech_mouth`).

## 3D Sets, Lighting & Atmosphere
- **Zero Void / 360° Complete Sets:** Dress walls, floors, ceilings, distant silhouettes, power lines, signage, and lived-in props well past every camera orbit/crane path.
- **Dual-Temperature Split Lighting:** Contrast cool moonlight/rain/night blue against warm tungsten lamp/doorway/lantern/golden-hour light in the same shot (`split_lights`).
- **Tactile Painted Materials:** Brick, plank, corrugated iron (`yero`), woven bamboo (`sawali`), ceramic tile (`tile`), weathered plaster (`plaster`), glossy wet asphalt/floodwater (`wet` / `water_surface`).
- **Atmospheric Life:** Volumetric haze (`haze`), diagonal god-rays (`shaft`), drifting luminous dust motes/bokeh (`motes`), and directional rain streaks (`rain_streaks`).
- **Consistent Ink Weight:** Subtle dark outline (`hull`) on 3D foreground props and furniture visually unifies 2D characters with 3D sets.

## Camera, Staging & Transitions
- **Always Moving:** Crane-downs, 60–90° orbits, follow pans, slow intimate push-ins with gentle handheld drift (`cam_drift`), and subtle lens shifts (22–28 mm).
- **3-Layer Depth & Shallow DoF:** Foreground framing element (window bars, doorway jamb, foliage, passing blur) -> sharp midground hero -> bokeh background (`camd.dof` `f/1.4–2.4` on close-ups and macro prop inserts).
- **Signature Cinema Moves:**
  - **Macro Prop Inserts:** Tight shallow-DoF close-ups of phones, knots, letters, clocks, tickets, or hands.
  - **Rack Focus (`rack_focus`):** Shift focus mid-shot from foreground prop to reacting face (or reverse).
  - **Foreground Occluder Wipe (`wipe_pass`):** Pass closely behind a tree trunk, doorway, or pillar to execute a seamless time-skip or mood/season shift.
  - **Pull-Back Through Framing:** Pull backward out of a warm interior through window grills/doorways into the cool night exterior.
- **Editorial Transitions:** Whip cuts (`WHIPS`) for kinetic energy, warm white flash-fades (`FLASHES`) for flashbacks/memories, and brief dip-to-black breaths (`BLACK_PAUSES`) before twists.

## Captions
- **1–2 words** (up to 3 for natural Filipino/spoken chunks) from `words.json`, broken on punctuation, long words, and pauses > 0.22 s.
- Heavy sans-serif (Arial Black / Noto Sans Black) with thick dark stroke + drop shadow + subtle pop-in scale, centered in the safe zone (`y ~ 1440`).
- **Color modes:** `'yellow'` (`#FFE07A`, classic history-bean) or `'white_bold'` (`#FFFFFF`, dramatic/Filipino reference look), with warm coral-gold (`#FFA878`) or gold accent highlights on 2–3 climax phrases.
