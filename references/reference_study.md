# Reference Video Craft Study (2D-in-3D Cinematic Bean/Cartoon Stories)

Deep visual, technical, and narrative study of four high-retention Filipino 2D-in-3D Blender animated story videos (720×1280, 30 fps, -14.0 to -14.2 LUFS; runtimes 2m 13s to 6m 25s). Use the **craft, rendering principles, camera grammar, and HPSPR pacing**; never copy scripts, IP, branding, or audio.

---

## 1. Narrative Structure: The HPSPR Framework (Mandatory)

Every story — whether a tight 60–90 s Short or an extended 2–4 min emotional story — must be architected around **HPSPR**:

| Stage | Target Window (60–90 s Short) | Purpose | Proven Patterns Observed in Reference Study |
|---|---|---|---|
| **H — Hook** | **0–3 s** | Bold claim, visual paradox, mistake, or immediate emotional tension. | Start *in media res* on frame 0 with immediate kinetic camera motion: e.g., fast crane-down over a flooded street onto a hero gripping a rope; extreme macro POV of a keypad phone bound with a red rubber band showing *"312 voice messages"*; or a weeping best friend walking the bride down the aisle wearing the groom's barong. |
| **P — Premise** | **3–8 s** | Quick context + stakes + the central unanswered question. | State the personal stake in 1–2 short spoken sentences and plant an emotional paradox (*"He tied me first — then on his final dive, he refused to tie me. It took me years to understand why."* / *"She has been gone for three years, yet every night at 8:00 PM I still listen."*). Pair with a tactile macro prop insert + quiet reaction or lonely back-view shot. |
| **S — Escalation** | **8–35 s** *(or ~60–70% of longer stories)* | Rising beats, contrasts, or proof steps synced to visuals. | Alternate **emotional contrast palettes** (golden sunlit nostalgia vs. cold stormy crisis; warm birthday glow vs. lonely night office). Change camera setup/angle every **2–4 s**. Use **recurring physical motifs** (a yellow rope, an 8:00 PM clock, missed-call screens, a mango tree bench) that accumulate emotional weight across 3–5 escalating beats. Hold brief listener reaction beats so empathy lands. |
| **P — Payoff** | **Last 5–10 s** *(or final climax)* | Satisfying answer, twist, or emotional resolution. | Reframe the opening paradox in plain, gut-punch words. Insert a **0.4–0.8 s audio-visual breath** (or brief dramatic dip to black) before the reveal so the score swells cleanly. Deliver a visual transformation (e.g., foreground tree-trunk camera wipe from young couple to elderly couple under golden sunlight; rescue hands reaching down; quiet acceptance under a warm lamp). |
| **R — Rewatch Loop** | **Final 1–3 s** | End cleanly so the last line and composition connect straight back to frame 0. | Mirror the opening image/prop with reversed emotional lighting or deeper meaning (e.g., pulling back from the phone at 8:00 PM as the narrator says *"That's why every night at 8:00, I still listen..."*, looping seamlessly into the opening hook). **No generic outro, no "like and subscribe."** |

---

## 2. Character Rendering Craft (Why These Characters Feel Alive)

Comparing the studied references against basic flat white-head bean figures reveals **7 concrete upgrades** that dramatically raise emotional connection and visual polish:

1. **Warm, Shaded Skin Palettes (Optional vs. Classic White):**
   - For Filipino / human-grounded stories, use warm radial-shaded skin tones (fair `#F7D7BC`, warm moreno `#D99B66`, deep kayumanggi `#B87846`, elder `#C88F60`) with a subtle cool-purple lower-edge shadow and a **warm sun-side rim highlight arc** along the cheek/temple. Keep classic cream-white (`#FFFDF6`) for traditional history-bean stories.
2. **Expressive Glossy Multi-Layer Eyes (The #1 Emotion Driver):**
   - Slightly larger dark espresso ovals (`rx ~ .042, ry ~ .052`) instead of tiny plain black dots.
   - **Warm amber/golden-brown lower iris crescent** inside the dark eye so characters look soulful and warm.
   - **Double white catchlights**: one large upper-left specular dot + one tiny lower-right sparkle.
   - **Watery lower-eyelid shimmer** during sad/crying beats, plus **animated teardrop beads** (glossy sky-blue droplets with white highlight dots) pooling at eye corners and rolling down the cheeks.
3. **Soft Rose-Coral Cheek Blush & Micro-Details:**
   - Warm soft cheek blush ovals (`#E87461` / `#F28C7A`) directly below the outer eyes bring flat 2D faces to life.
   - Story-driven facial accents: **eyelashes** for female characters, **sweat drops** for strain/tension, **bruises/scuffs** during physical struggle, **thin-rim glasses**, **stubble**, **elder wrinkles**, and **graying hair streaks** to show aging across time-skips.
4. **Thick Tapered Expressive Eyebrows & Dynamic Mouths:**
   - Eyebrows do 50% of the acting: angled sharply upward-inner for grief/pleading (`sad`/`cry`), pressed downward-inner for grit/determination (`determined`/`angry`), high-arched for hope/shock (`hopeful`/`shock`).
   - Mouths track real `words.json` speech intervals (`open`, `smile`, `flat`, `shout`, `frown`, `sigh`, `quiver`, `big_grin` with crisp upper teeth and pink tongue) and close cleanly during pauses.
5. **Multi-Part Hair with Glossy Specular Highlight Arcs:**
   - Sculpt hair silhouettes with layered bangs/parts, side volume, buns, or braids — and always add a **curved pale/white specular highlight arc** across the crown/bangs so hair catches scene lighting.
6. **Back-View Acting (`back=True`):**
   - One of the highest-impact cinematic tricks in all four videos: turning a 2D character **away from the camera** (full hair dome + specular arc + collar/shirt back + ear silhouettes, no face). Use back views for:
     - Lonely contemplation (child staring out at flooded rooftops holding a rope)
     - Over-the-shoulder dialogue framing (foreground character's back blurred softly, listener's reacting face sharp in midground)
     - Poignant walk-aways and two-shots facing a sunset, altar, or doorway.
7. **Culturally Grounded Silhouette Outfits:**
   - Never leave characters as bare solid-color capsules. Add instant visual identity with embroidered *barong tagalog* pleats & gold buttons, horizontal striped tees, plaid/checkered polos, collared school/office uniforms with ID lanyards, bridal flower crowns + translucent veils, aprons, or worn jackets — all framed with clean dark ink outlines (`hull` / 2D brush-weighted ink).

---

## 3. 3D Environment, Materials & Lighting Craft

1. **Zero Void, 360° Complete Dressing:**
   - Every background, side wall, floor, ceiling, and horizon line is fully dressed so wide orbits and crane moves never reveal cut-off set edges or blank sky voids.
   - Layer recognizable lived-in props: corrugated tin roofs (*yero*), wooden utility poles with sagging power lines & transformers, hanging *banderitas* (fiesta flags), *sari-sari* store signage, woven *sawali* / *banig* upper walls, *capiz*-shell sliding windows, wall calendars, framed graduation portraits & medals, plaid tablecloths, bedside lamps, *parol* Christmas lanterns, potted plants, and distant misty hills.
2. **Dual-Temperature Split Lighting (Signature Cinematic Look):**
   - Almost every standout frame contrasts **two opposite color temperatures** in the same shot:
     - Cool moonlit/rainy midnight blue (`#4D78C8`–`#6C9CFF`) on one side vs. warm tungsten doorway/lantern/desk-lamp amber (`#FFB864`–`#FF9838`) on the other.
     - Cold stormy slate-grey exterior vs. golden-hour sunlit memory flashback.
   - Use **volumetric haze (`haze`) + diagonal god-rays (`shaft`)** pouring through windows, doorways, and tree canopies.
3. **Wet Reflective Surfaces & Living Atmospheric Particles:**
   - Floodwater and rain-slick streets use **low-roughness (`0.04–0.08`) glossy shaders with animated noise/ripple bump** so warm window lights and streetlamps smear across the water surface.
   - **Floating luminous dust motes / golden bokeh orbs (`motes`)** drift lazily across nearly every warm interior, golden-hour, and emotional night shot.
   - **Diagonal rain streaks & splash droplets (`rain_streaks`)** catch rim lighting during storm scenes.
4. **Consistent Dark Ink Outlines on 3D Props & Architecture:**
   - Subtle flipped-normal solidify outlines (`hull`) on foreground furniture, beds, phones, ropes, utility poles, and window frames visually fuse 2D characters into the 3D Blender world so nothing feels pasted on.

---

## 4. Camera Choreography & Transitions

Measured across the 4 reference videos, the camera is **almost never dead-static** (even quiet emotional holds have gentle drift or slow push-in, and visual setups change every **2–4 s**):

1. **Kinetic Opening Crane-Down (0–3 s Hook):** Start elevated (3–6 m high) sweeping down and forward into eye level on the hero or central prop, with motion blur on the fast opening frames.
2. **Macro Prop Inserts (`f/1.4–2.0` Shallow DoF):** Cut tightly to storytelling objects — a glowing phone screen (*"Nanay ❤️ Missed call"* / *"312 voice messages"*), a braided rope knot, a wedding ring, a calendar date, a steaming cup — melting the background characters/lights into creamy bokeh.
3. **Rack Focus (`rack_focus`):** Shift `camd.dof.focus_distance` smoothly mid-shot from a crisp foreground object (phone, hand, window bars) to the reacting character behind it (or reverse).
4. **Foreground Occluder Wipe / Seamless Time-Skip (`wipe_pass`):** Pan or dolly the camera closely behind a vertical foreground element (mango tree trunk, doorway jamb, church pillar, utility pole) so it fills the frame for 3–5 frames; swap character age/hair/lighting/season on the exact occlusion frame so time transforms seamlessly without a hard cut.
5. **Pull-Back Reveal Through Foreground Framing:** Begin tight on a character's emotional face inside a warm room, then pull straight backward *through* window grills or an open doorway out into the cool night exterior, isolating the character inside a warm glowing frame.
6. **Handheld Breathing Drift (`cam_drift`):** On intimate close-ups and slow dialogue beats, add tiny multi-sine camera float so the frame breathes organically.
7. **Editorial Transitions (in `edit.py`):**
   - **Whip pans (`WHIPS`)** for energetic location hops and comedic/action escalations.
   - **Warm white flash-fades (`FLASHES`, 8–14 frames)** to enter/exit warm golden memories or flashbacks.
   - **Dramatic dip-to-black pauses (`BLACK_PAUSES`, 0.8–2.0 s)** before a jaw-dropping twist or final reveal line (music continues softly through the dark breath).

---

## 5. Audio, Mix & Caption Measurements

Measured via `ffmpeg ebur128` across all 4 reference videos:

| Metric | Measured Range (4 Reference Videos) | Target for Our Pipeline |
|---|---|---|
| Integrated Loudness | **-14.0 to -14.2 LUFS** | **-14.0 to -15.5 LUFS** |
| Loudness Range (LRA) | **1.0 to 4.3 LU** (tighter on action, wider 3–4 LU on emotional arcs with swells) | **2.0 to 4.5 LU** |
| True Peak Ceiling | Reference uploads hit 0.0 dBFS after platform re-encode | **<= -1.5 dBFS** pre-upload (QC < -1.0 dBFS) |
| Voice Lead vs. BGM/SFX | Narration always crystal clear up front; BGM blooms gently inside 0.4–0.8 s pauses | **11–16 dB** lead per 6 s window (0 flagged < 10 dB) |
| BGM Style | Warm emotional acoustic/indie guitar, piano + strings, or *Panaginip* instrumental — **never harsh comic MIDI** | Real instrumental BGM (`BGM_FILE` with AGC + ducking) or soft reverb piano + warm pad |
| SFX Palette | Grounded low-passed ambience (floodwater, rain, night crickets, crowd murmur) + subtle UI taps, phone buzz, footsteps, soft whooshes | Few, warm, low-passed grounded cues (never cartoon boings/laughs) |
| Captions | Crisp bold heavy sans, thick dark outline + drop shadow, **1–3 words** per beat, centered in vertical safe zone (~70–75% down) | Configurable `'white_bold'` (Filipino/dramatic) or `'yellow'` (`#FFE07A`, history) + coral-gold/gold accent on 2–3 climax phrases |
