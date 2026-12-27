# Filipino Bean-Shorts — Production Rules & Standards

Always apply these standards when creating or upgrading Filipino / Taglish animated story Shorts (`history-bean-shorts` / 3D Blender bean-cartoon reels). Built from user preferences + deep study of four viral Filipino 2D-in-3D reference stories (`references/reference_study.md`).

## 1. Narrative & Retention: Mandatory HPSPR Framework
Structure every Filipino / Taglish script with **HPSPR** so viewers stay hooked through the last frame and naturally rewatch:
- **H — Hook (0–3 s):** Bold claim, visual paradox, mistake, or immediate emotional tension acted out on frame 0 with an immediate camera move (crane-down, macro prop reveal, or dramatic close-up).
- **P — Premise (3–8 s):** Quick context + stakes + central unanswered question (*"Pero noong huling lusong niya, ayaw na niya akong itali. Ang tagal bago ko naintindihan kung bakit."*). Pair with a tactile macro prop insert + reaction or lonely back-view shot.
- **S — Escalation (8–35 s, or ~60–70% of extended stories):** Rising beats, contrasts (warm golden nostalgia vs. cold rainy crisis; joyful memory vs. lonely night), and proof steps synced to visuals every 2–4 s. Thread a recurring physical motif (rope, keypad phone, 8:00 PM clock, umbrella, mango tree) through the story.
- **P — Payoff (last 5–10 s):** Satisfying answer, twist, or emotional resolution that reframes the opening paradox. Hold a **0.4–0.8 s audio-visual breath** (or brief dramatic black-screen pause) so the music swells right before the gut-punch line.
- **R — Rewatch Loop (final 1–3 s):** End cleanly so the last spoken line and visual composition mirror and connect directly back to the opening hook (no outro, no "like and subscribe").

## 2. Default Voice & Audio Identity
- **Default Narrator Voice:** **Kuya Pedro Penduko** (`voice_id: DxICOrDlizHfox9uSCDm`, model `eleven_v4`) via ElevenLabs MCP, unless the user explicitly asks for a different voice.
- **Default BGM:** **`[INSTRUMENTAL] nicole - Panaginip.mp3`** (`/home/gyjungg/Downloads/[INSTRUMENTAL] nicole - Panaginip.mp3`) via `BGM_FILE` in `templates/edit.py`, smoothly leveled (gentle AGC across quiet verse and chorus) and sidechain-ducked under narration so the voice stays crystal clear while the emotional melody remains warmly present (unless the user requests a different BGM such as upbeat comedy music).
- **Mix Balance Target:** Voice leads both BGM and SFX by roughly **11–16 dB** in every 6-second window (**0 flagged windows**). Target final loudness **-14.0 to -15.5 LUFS**, LRA **2.0–4.5 LU**, true peak **<= -1.5 dBFS** (below `-1.0 dBFS` QC ceiling).
- **Handcrafted Grounded SFX:** Keep SFX warm, subtle, soft, and low-passed — outdoor/indoor rain or floodwater beds (brighter outside, muffled inside), footsteps, fabric/umbrella pops, phone taps/vibrations, doors, distant vehicles, gentle raindrops/drips, bag zippers, and subtle whip whooshes. Never use harsh, synthetic, or cartoon-comedy sounds.

## 3. Character Rendering & Expressive Acting (Reference Grade)
- **Warm Filipino Skin Palettes:** Use radial-shaded skin tones via `npc(..., skin='#D99B66', expressive=True)` (fair `#F7D7BC`, warm moreno `#D99B66`, deep kayumanggi `#B87846`, elder `#C88F60`) with warm sun-side rim highlight arcs (reserve pure white heads for traditional English history-bean stories unless requested).
- **Glossy Multi-Layer Eyes & Facial Detail:** Enable `expressive=True` for glossy espresso eyes with warm amber lower-iris crescent, double white specular catchlights, soft rose-coral cheek blush (`blush=0.7`), thick tapered emotional brows (`warm`, `sad`, `cry`, `determined`, `hopeful`, `shock`), animated glistening tears (`tears=0..1`), eyelashes (`lashes=True`), sweat drops (`sweat=True`), bruises (`bruise=True`), glasses (`glasses=True`), stubble (`stubble=True`), and elder wrinkles (`elder=True`).
- **Glossy Multi-Part Hair & Cultural Outfits:** Use layered hairstyles (`short_part`, `long_straight`, `bob`, `elder_bun`, `bridal`) with white specular crown highlight arcs (and `grey=0..1` for aging time-skips). Dress characters with recognizable outfit motifs (`outfit='barong'|'striped'|'plaid'|'uniform'|'apron'|'dress'`) rather than plain capsules.
- **Back-View Staging (`back=True`):** Use back-to-camera views for lonely contemplation, over-the-shoulder conversations, and walk-aways.
- **Lip-Sync & Speech-Synced Acting (Mandatory):**
  - **Always load `words.json` directly inside `story.py`** (`load_words()` + `speech_mouth()`) — never fake speaking with arbitrary modulo timers (`t % 24`).
  - Drive mouth shapes (`open`, `smile`, `flat`, `shout`, `frown`, `sigh`, `quiver`, `big_grin`), eye/brow shifts, head nods, and hand gestures strictly from real word timestamps and pauses.
- **Living Character Movement (Zero Stiff Statues):**
  - Use `idle_pose(f, seed)` on every visible character every frame: continuous subtle breathing (`squ`), staggered 3–4 frame eye blinks (~2.5–4.0 s), weight-shift `lean`, and micro `hrot`.
  - Add **4–6 frame** anticipation dips (`squ`) before big actions, `spring()` overshoots and secondary follow-through on arms/hats/props, bobbing walk cycles, and continuous human micro-actions (adjusting umbrella/bag/lanyard, wiping rain/tears, gripping a phone/rope, rubbing tired shoulders, glancing at puddles).

## 4. 3D Spatial Depth, Full Environment & Camera Craft
- **Full Environment Rendering (Zero Empty / Unrendered Space):** Every visible area of the frame must have rendered environment geometry, ground, walls, ceiling, sky, distant silhouettes, props, and atmospheric dressing across all camera angles, orbits, and crane moves. Never leave blank/void/unrendered gaps, cut-off set edges, or floating floors.
- **Authentic Filipino Architectural & Prop Textures:** Use `paint(..., kind='yero'|'sawali'|'tile'|'plaster'|'wet'|'plank'|'brick')`, wet glossy puddles/floodwater (`water_surface`), corrugated tin roofs, utility poles with drooping wires, *banderitas*, *sari-sari* signage, *capiz* windows, wall calendars, framed photos, *parol* lanterns, and consistent dark ink outlines (`hull`) on foreground 3D props.
- **Dual-Temperature Split Lighting & Atmospheric Life:** Pair cool rainy/moonlit blue against warm tungsten doorway/lantern/lamp amber (`split_lights`), plus volumetric `haze`, diagonal `shaft` god-rays, drifting luminous `motes` (golden bokeh dust particles), and directional `rain_streaks`.
- **3-Layer Staging & Shallow DoF (`camd.dof`):** Compose FG (window grills, doorway jamb, rain streaks, foreground phone/foliage — never blocking faces) + MG (hero) + BG (lit buildings, windows, trees, bokeh crowds). Use `f/1.4–2.4` on emotional close-ups and macro prop inserts (`prop_phone`, ropes, rings, letters).
- **Signature Camera Choreography & Editorial Transitions:**
  - Continuous motion in every shot: kinetic crane-downs, 60–90° orbits, follow pans, intimate slow push-ins with organic handheld breathing (`cam_drift`), `rack_focus` between foreground prop and reacting face, pull-backs through window grills/doorways, and **foreground occluder wipes (`wipe_pass`)** behind a tree trunk or pillar for seamless time-skips. Keep camera paths **>= 1.5 m** clear of accidental foreground obstacles.
  - Use warm white `FLASHES` in `edit.py` for memory/flashback transitions, `WHIPS` for high-energy hops, and `BLACK_PAUSES` for 0.8–1.5 s dramatic breath beats before major twists.

## 5. Typography, Reaction Beats & Visual Mirror Ending
- **Safe-Zone Typography:** 1–3 word pop-in captions centered inside the vertical safe zone (`y ~ 1440`, clear of TikTok/Reels/Shorts UI overlays). Use `'white_bold'` (crisp white heavy sans with thick dark outline & drop shadow — matching viral Filipino reference reels) or `'yellow'` (`#FFE07A`), highlighting **2–3** climax phrases in warm coral-gold (`#FFA878`) or gold (`#FFE07A`).
- **Macro Cutaways & Reaction Beats:** Weave in **1.5–2.5 s** shallow-DoF macro prop inserts and hold brief reaction beats on the *listener's* face right after emotional lines.
- **Visual Mirror Ending:** Echo the opening composition in the final shot (contrasting *then vs. now* — e.g., cool blue storm vs. warm golden light, or lonely night vs. peaceful smile) so the ending loops effortlessly back into frame 0.
