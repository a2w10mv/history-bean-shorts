---
name: history-bean-shorts
description: Make narrated 9:16 true-history and emotional story Shorts (Ice King, knocker-upper, and cinematic Filipino/Taglish 2D-in-3D Blender style). Flat 2D expressive bean/cartoon figures (classic white-head or warm Filipino skin tones with glossy catchlight eyes, blush, tears, specular hair, and back-view acting) act inside detailed 360° 3D Blender sets with dual-temperature lighting, floating motes, heavy camera moves (crane-downs, orbits, rack focus, occluder wipes, whip cuts), HPSPR retention pacing, 1-3 word safe-zone captions, voiceover, BGM/piano and grounded SFX. Works on both Linux and Windows (auto-setup on Windows). Use it whenever the user says "install this" with this skill's zip, wants another video "like the Ice King", "like the knocker-upper", or cinematic Filipino/history bean-cartoon shorts, video ideas or a script for one, or wants one re-rendered, re-edited, re-mixed or fixed, even if they never say Blender or skill.
---

# History Bean Shorts (2D-in-3D Blender Story Shorts)

These are vertical 9:16 narrated story shorts (1080×1920, 30 fps; typically 60–90 s, or 2–4 min for extended emotional dramas) where expressive 2D bean/cartoon characters act inside richly painted, fully enclosed 3D Blender sets.

Read before rendering:
- `references/reference_study.md`: visual, camera, lighting, audio, and HPSPR study from 4 high-retention viral 2D-in-3D reference videos.
- `references/style_guide.md`: HPSPR storytelling, look, lighting, camera, and caption rules.
- `references/lessons.md`: approved sound/camera lessons and failure modes.
- `references/filipino_shorts_rules.md`: mandatory rules for Filipino / Taglish stories (voice, BGM, expressive faces, lip-sync, living idle, zero-void sets).
- `references/engine_api.md`: all Blender engine helpers (characters, materials, split lighting, motes, rain, rack focus, occluder wipes, speech lip-sync).

`SKILL` below means this skill's folder:
- On **Linux / Antigravity**: `~/.gemini/config/skills/history-bean-shorts` (use `scripts/*.sh`)
- On **Windows / Claude Code**: `%USERPROFILE%\.claude\skills\history-bean-shorts` (use `scripts\*.ps1`)

Reply in plain, simple language matching the user (English, Tagalog/Taglish, or Hindi/Urdu), keep choices to buttons (`ask_question`) where appropriate, and give a time estimate whenever a long step starts.

## The flow the user expects
After "install this" or "make a video":
1. **Check** the PC (`blender`, `python3`, `ffmpeg`).
2. **Ask** once to install anything missing (never install without explicit user approval).
3. **Show video ideas** as buttons.
4. The user **picks one**.
5. **Make** the video and deliver it, asking only for the voice recording (or generating via ElevenLabs if requested/Filipino default) along the way.

## First run on a PC (and whenever something is missing)
- **Windows:** run `powershell -ExecutionPolicy Bypass -File <folder>\install.ps1` (from zip) or `scripts\setup.ps1 -Check`. If anything is missing, ask once via buttons before running `setup.ps1 -Install`.
- **Linux:** check `which blender python3 ffmpeg` and `blender --version`. Verify Python has `numpy` and `PIL` (`pillow`) + `cv2` (or use Blender's bundled Python for rendering and system/venv Python for `edit.py`).
- **Quick smoke test:** copy `templates/story.py` to a scratch folder and run:
  - Linux: `bash SKILL/scripts/preview.sh <scratch> jail 13 1300`
  - Windows: `powershell -File SKILL\scripts\preview.ps1 -Story <scratch> -Group jail -Shots 13 -Picks 1300`
  Inspect the generated PNG in `<scratch>/prev/` before telling the user the machine is ready.

## Ideas
Offer 4 original, surprising stories through buttons (`ask_question`). Every pitch must have a sharp **HPSPR** spine (hook paradox, personal stakes, escalating proof/contrast, late twist/payoff, rewatch loop):
- Option label: story title (2–5 words).
- Description: one plain sentence stating the hook paradox.
- Never repeat stories already made (check the working folder for earlier `VOICEOVER.txt` files).

## Making the video

### 1. Script and voice (Mandatory HPSPR Framework)
Write the voiceover following **HPSPR** (`references/style_guide.md` & `references/reference_study.md`):
- **H — Hook (0–3 s):** Bold claim, visual paradox, mistake, or immediate emotional tension acted out on frame 0.
- **P — Premise (3–8 s):** Quick context + stakes + central unanswered question.
- **S — Escalation (8–35 s, or ~60–70% of longer stories):** Rising beats, contrasts (warm nostalgia vs. cold crisis; joy vs. dread), or proof steps strictly synced to visuals and recurring physical motifs.
- **P — Payoff (last 5–10 s):** Satisfying answer, twist, or emotional resolution that reframes the opening. Leave a **0.4–0.8 s audio-visual breath** before the gut-punch line.
- **R — Rewatch Loop (final 1–3 s):** End cleanly so the last line and final visual mirror and connect back to the opening hook. No outro or call to action.
- Target ~280–330 words (~75–85 s at ~3.7 wps) for tight history shorts, or ~2.6–3.4 wps with emotional pauses for Taglish dramatic shorts.

Save as `<story>/VOICEOVER.txt` and show it to the user.
- For **Filipino / Taglish shorts**, default to **Kuya Pedro Penduko** (`voice_id: DxICOrDlizHfox9uSCDm`, `eleven_v4`) via ElevenLabs MCP and **`[INSTRUMENTAL] nicole - Panaginip.mp3`** via `BGM_FILE` in `edit.py` (see `references/filipino_shorts_rules.md`), unless the user asks otherwise.
- Otherwise ask the user to record in ElevenLabs and drop `voice.wav` (or MP3, converted with `ffmpeg`) into `<story>/`. While waiting, build sets and previews.
- Note any historical claims you could not independently verify.

### 2. Project folder and timing
Create `<story>` in the working directory and copy `templates/story.py` and `templates/edit.py` into it.
- Run `python3 SKILL/scripts/transcribe.py <story> "Proper Names, Places"` (add `--lang tl` for Filipino/Taglish so it uses the multilingual Whisper model instead of `small.en`). It writes `words.json` and prints word start times and `NF`.
- Write `<story>/SHOTS.md`: one row per shot with frames, HPSPR stage (`H`/`P`/`S`/`P`/`R`), words, set group, visual staging (FG/MG/BG), character expressions/acting, and camera move.
  - Cut or shift framing every **2–4 s**, on word starts.
  - Include **macro prop inserts** (`f/1.4–2.0`), **listener reaction beats**, **back-view beats**, and at least one signature cinematic move (**rack focus**, **pull-back through window/doorway**, or **foreground occluder wipe**).
  - Keep each set as a group; one Blender run renders one group.

### 3. Sets, characters, shots in `story.py`
Read `references/engine_api.md`. Keep the template's header, engine loader, materials, props, render loop, and `HATS` patch. Replace `set_*`, character wrappers, `@shot` functions, and `SETS` for the new story.
- **360° Zero-Void Sets & Dual-Temperature Lighting:** Extend floors, walls, ceilings, foliage, and horizons well beyond every camera orbit/crane path. Contrast cool moonlight/rain blue against warm tungsten/golden doorway/lantern amber (`split_lights`), use rich painted textures (`paint(..., kind='brick'|'plank'|'yero'|'sawali'|'tile'|'plaster'|'wet')`), glossy reflective water (`water_surface`), volumetric `haze`, diagonal `shaft` god-rays, and living atmospheric particles (`motes`, `rain_streaks`).
- **Expressive Characters & Living Motion:**
  - Make one hero wrapper with a fixed recognizable silhouette/outfit (`outfit='barong'|'striped'|'plaid'|'uniform'|'apron'|'dress'`), and seed crowds by index.
  - Use `expressive=True` (glossy double-catchlight eyes, warm lower iris, rose cheek blush, thick emotional brows, animated `tears`, `sweat`, `lashes`, `glasses`, `elder`, `grey`), warm Filipino `skin` tones when fitting (or classic white for history-bean), and `back=True` for poignant back-views and over-the-shoulder shots.
  - Load `words.json` directly in `story.py` (`load_words()` + `speech_mouth()`) for frame-accurate lip-sync, and call `idle_pose(f, seed)` on every visible character for breathing, staggered blinks, weight shifts, and micro-nods.
- **Kinetic Camera Craft:** Every shot travels (crane-downs, 60–90° orbits, follow pans, slow push-ins with `cam_drift`, `rack_focus`, `wipe_pass` behind foreground occluders, pull-backs through window/door frames). Keep camera paths >= 1.5 m clear of accidental foreground bars/poles unless intentionally wiping behind them. Give fast opening moves and whips a `fast` lambda for motion blur.

### 4. Preview
Render 1–3 pick frames per shot at 30% resolution and inspect them as a contact sheet:
- Linux: `bash SKILL/scripts/preview.sh <story> <group> <shots> <picks>`
- Windows: `powershell -File SKILL\scripts\preview.ps1 -Story <story> -Group <g> -Shots <list> -Picks <frames>`
- Fix framing, cut-off heads, clipping, empty set edges, lighting balance, and camera clearance before committing to the full render.

### 5. Final render (background)
- Linux: `bash SKILL/scripts/render_groups.sh <story> g1,g2,...`
- Windows: `powershell -File SKILL\scripts\render_groups.ps1 -Story <story> -Groups g1,g2,...`
- Scale your time estimate after the first group finishes.
- Always run `python3 SKILL/scripts/check_frames.py <frames> <NF>` afterwards and re-render any missing/broken frames before editing.

### 6. Edit and mix
In `<story>/edit.py`:
- Set `NAME`, `NF`, `BEAN_FRAMES`, `CAPTION_STYLE` (`'white_bold'` or `'yellow'`), and `ACCENT_WORDS` (2–3 climax/hook highlight words).
- Set `WHIPS` (whip-cut frames), `FLASHES` (warm white flashback bloom transitions), and `BLACK_PAUSES` (dramatic breath dips before twists).
- Set `BGM_FILE` (e.g., `Panaginip.mp3` with automatic AGC + sidechain ducking) OR leave `None` to use the built-in soft piano + pad score (setting the `sad` minor-chord window).
- Rewrite `STORY CUES` with a few soft, grounded, low-passed ambience beds and accents (never comic/harsh SFX).

Run `python3 <story>/edit.py --audio`, then `python3 SKILL/scripts/levels.py <story>`. Voice must lead BGM and SFX by **11–16 dB** with zero flagged 6 s windows. Then run full `python3 <story>/edit.py` in the background.

### 7. QC and deliver
- Linux: `bash SKILL/scripts/qc.sh <story>/<NAME>.mp4 <story>/prev/final.jpg`
- Windows: `powershell -File SKILL\scripts\qc.ps1 -Video <story>\<NAME>.mp4 -Sheet <story>\prev\final.jpg`
- Verify: zero unintended black/frozen stretches, loudness **-14.0 to -15.5 LUFS**, peak **< -1.0 dBFS**. Inspect every tile of the contact sheet.
- Deliver the MP4 with a concise summary (HPSPR beats, sets/shots, QC results, reminder that you cannot hear the final mix, and any unverified historical facts).

### Revisions
1. Copy the old MP4 to `<name>_v1.mp4`.
2. Move frames of changed shots to `old_v1` (never delete user files without asking).
3. Preview, re-render only changed shots, then re-run edit and QC.

## Files in this skill
- `install.ps1`, `README_FIRST.md`: Windows installation helper.
- `scripts/`:
  - `preview.sh` / `preview.ps1`, `render_groups.sh` / `render_groups.ps1`, `qc.sh` / `qc.ps1`: cross-platform Linux + Windows rendering and QC.
  - `setup.ps1`, `common.ps1`: Windows dependency check/install.
  - `transcribe.py`: word timings (supports English & multilingual/Tagalog via `--lang`).
  - `check_frames.py`: broken and missing frame scanner (OpenCV or Pillow).
  - `levels.py`: voice/music/SFX dB balance checker.
- `engine/`: shared 2D-in-3D figure, material, lighting, atmosphere, and camera engine (`frames.py`, `anim.py`, `full/full.py`). Don't edit it for a single story.
- `templates/`: `story.py` (scene script template) and `edit.py` (grade, whips, flash-fades, black pauses, captions, external BGM / piano synth, SFX, and loudness mix).
- `references/`:
  - `reference_study.md`: deep study of 4 viral 2D-in-3D reference videos + HPSPR blueprint
  - `engine_api.md`: engine helper reference
  - `style_guide.md`: HPSPR story, character, set, camera, and caption rules
  - `lessons.md`: approved sound/camera preferences and pitfalls
  - `filipino_shorts_rules.md`: Filipino / Taglish production standards
  - `example_ice_king/`: finished Ice King reference example
