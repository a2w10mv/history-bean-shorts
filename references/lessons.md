# Lessons from the knocker-upper and Ice King shorts (Nov 2026)

What the user approved, what they complained about, and what broke. Read this before rendering.

## Sound: the user's biggest complaint
The first Ice King mix had about 70 synthesized cartoon effects (laughs, boings, crickets, saws, birds, dings) and a plucky tune. The user said the effects sounded very bad. What they then accepted:
- **Voice clearly on top:** voice x1.25, and music and SFX each about 11-16 dB below it, in every 6-second window. Check with `scripts/levels.py`; it flags any window under 10 dB.
- **Music:** soft piano with a warm pad and reverb (`piano()`/`pad()` in `templates/edit.py`), very low. Use major chords, switch to minor while the story goes wrong, then back.
- **SFX:** about 20-25 in total, all soft and low-passed:
  - wind or wave beds under outdoor sets
  - a soft whoosh on each whip cut
  - clinks for glass and ice, drips, thuds
  - a muffled door
- **Never use** cartoon-comedy sounds or fake laughter. When unsure, leave an effect out. The user said they are fine with fewer effects.
- **Loudness:** loudnorm to -14 LUFS, true peak -1.5. QC should read about -14 to -15.5 LUFS with the peak below -1 dBFS.
- You can't hear the result. Say so, and ask the user to name a timestamp if anything sounds off.

## Camera
- The user asked for stronger camera movement on the second pass. Flat holds and tiny push-ins read as static. Every shot should travel:
  - crane-downs from high (4-6 m) into eye level
  - orbits of 60-90 degrees around a figure
  - crane-up reveals
  - pans that follow movers
  - lens changes during a move (22 to 28 mm)
- Give a big opening move (frames 0-30) a `fast` lambda so it gets motion blur.
- **Jail-bar glitch:** an orbit through a cell passed so close to a bar that the bar filled the frame. Keep every camera path at least about 1.5 m from thin foreground objects (bars, masts, posts). If the camera must be near them, preview the frames where it is closest.
- Check that heads stay in frame and nothing passes through walls, beds or doors. Heads lean out of open windows only.
- After any camera change, preview 1-3 frames per changed shot at 30% (`step 0`, pick frames) and put them on one contact sheet before the full render.

## Disk and render safety
- The 2,400-frame PNG render (about 1.9 MB per frame, 4.5 GB in all) filled C: and corrupted 78 frames mid-write. Keep frames, `v.mp4` and `mix.wav` on D: (`D:\<Name>Render\frames`, via `BEAN_FRAMES`). Check free space first (`Get-PSDrive C,D`).
- **Never delete the user's files to make room unless they say yes.** They declined once; moving files to D: was fine. Old frames go to a sibling folder (`old_v1`), and the old MP4 is copied to `<name>_v1.mp4` before re-rendering.
- Run `scripts/check_frames.py` before every edit. It renames broken PNGs to `.broken` (no delete) and lists missing ranges.
- PowerShell's `& blender ... *> log` turns Blender's stderr into `NativeCommandError`, which looks like a crash but isn't. Use `cmd /c "... > log 2>&1"` (render_groups.ps1 does this) and search the logs for `Traceback`.
- Parallel jobs: 3 at once is fine on the RTX 5080. A full 80 s video takes about 25-35 minutes, and re-rendering 14 shots takes about 6 minutes.
- Don't leave debug timers or prints inside the per-frame loop.

## Captions
- 1-2 words per caption from `words.json`, broken on punctuation, long words and pauses over 0.22 s. Arial Black 74 px, yellow `#FFE07A` with a dark outline, at y = 1440, with a small pop-in scale.
- Replace the transcript words with the script's words when the counts match, so captions use the script's spelling and punctuation.

## Facts
- History stories mix fact and legend. List the claims you could not confirm (dates, quotes, numbers) when you deliver, so the user can check them before uploading.

## Filipino Shorts Rules (User Preferences + Retention Standards)
See `references/filipino_shorts_rules.md` inside this skill for full details:
- **Voice & BGM:** Default narrator is **Kuya Pedro Penduko** (`voice_id: DxICOrDlizHfox9uSCDm`, `eleven_v4`) via ElevenLabs MCP; default BGM is **`[INSTRUMENTAL] nicole - Panaginip.mp3`**, leveled and sidechain-ducked so voice leads BGM and SFX by **11–16 dB** (0 flagged 6 s windows), with soft/grounded low-passed SFX still clearly audible.
- **Speech-Synced Acting:** Load `words.json` directly inside `story.py` (never fake lip-sync with modulo timers). Drive mouth shapes (`open`/`smile`/`flat`/`shout`/`frown`), eye/brow shifts, head nods, and hand gestures strictly from real word timestamps and pauses.
- **Living Character Movement:** Every visible character needs subtle breathing (`squ`), staggered eye blinks (~2.5–4 s), weight-shift `lean`, micro `hrot`, 4–6 frame anticipation dips, `spring()` overshoot/follow-through, bobbing walk cycles, and continuous natural micro-actions (adjusting umbrella/bag/lanyard, wiping rain/tears, rubbing shoulders, glancing at puddles, stepping back for traffic).
- **Depth & Full Environment:** Render the full environment with **zero empty/unrendered space** (extend ground, walls, ceilings, buildings, and trees beyond every camera orbit/crane move so no void or cut-off set edges ever appear). Stage every shot in 3 layers (FG/MG/BG), use shallow `camd.dof` (`f/1.4–2.4`) on emotional close-ups and prop inserts, maintain continuous 3D parallax, and arc lighting temperature with emotion (cool blue → warm amber → golden bloom).
- **Retention & Engagement Extras:** Open with a 0–3 s motion hook, vary framing every 2.5–4 s, insert 1.5–2.5 s macro prop cutaways, hold listener reaction beats, leave 0.4–0.8 s audio-visual breath on gut-punch lines (swelling *Panaginip*), highlight 2–3 climax caption phrases in coral-gold inside the safe zone, and mirror the opening composition in the ending.

