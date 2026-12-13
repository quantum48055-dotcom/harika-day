# HARIKA'S DAY — run spec

This file is the spec every hourly loop follows. Part A is the user's spec as pasted on
2026-12-12 (it was cut off partway through P2). Part B was drafted by Claude in loop 1 to
complete it. Part C records what loop 1 learned about this machine.

---------------------------------------------------------------------------------------------
## PART A — user's spec (verbatim, as pasted; ends mid-P2)

```
HARIKA'S DAY — 5-min Blender animated short — 50-loop Teacher → Student → Evaluator run
You are ONE hourly loop out of 50. Assume a fresh machine every run: all memory lives in REPO.

CONFIG (edit before first run)
  REPO         github.com/<you>/harika-day   code, story data, motion clips, state, small previews
  DRIVE_DIR    MyDrive/blender/harika_day    L4 renders, final voices, music, master cut
  LOOP_BUDGET  50
  TIME_BOX     ~40 min of work; at 45 min stop building, evaluate or revert, log; hard stop 50 min
  BLENDER      5.x headless here; code must also run on my Blender 5.2 (Windows) and 5.3 (Colab L4)
  FILM         "Harika's Day" · 300 s ±2 s · 1920×1080 · 24 fps (7,200 frames) · previews 480×270
  CAST         Harika (8-year-old girl) · dog "Coco" · cat "Luna" (rename freely)
  SCHOOL_SIGN  "Monte Video"
  PUBLIC_CUT   false  (true = fictional school sign and no identifying details, for public uploads)
  SETTING      sunny, invented neighborhood (edit the city/country feel)
  NARRATION    English: warm storyteller + a few short lines from Harika. Stable line IDs so a
               Telugu (or other) track can replace it.
  MUSIC        Indian classical practice: tanpura drone + beginner swara exercises in Adi tala
               (Carnatic sarali varisai by default; switch to Hindustani alankars if she learns that)
  DANCE        Indian classical basics (adavu-style steps); change if she dances another style

STORY (beat sheet; Loop 2 expands it into script.md, narration.json and ~30 shots of 6–12 s)
  0:00–0:35  Morning: sunrise; the cat curls on Harika's bed, the dog's nose wakes her; stretch,
             quick breakfast, sketchbook into the backpack
  0:35–1:20  Bike to school: helmet on, wave goodbye; she rides through the neighborhood with the
             dog trotting beside her to the corner; stops and looks at the crossing with a crossing
             guard; rings her bell; arrives at Monte Video school
  1:20–2:05  School: class, then art period: she draws her dog and cat; the drawing comes alive and
             hops across the page (Grease Pencil moment); classmates smile
  2:05–2:50  Dance class: the teacher calls the rhythm; Harika steps on the beat, wobbles, tries
             again, nails the final pose in the mirror
  2:50–3:35  Music practice at home: tanpura drone; she sings swaras keeping tala with her hand; the
             cat's tail sways in time, the dog "sings" along, giggles
  3:35–4:40  Golden-hour garden finale: she sings and dances, the dog and cat join, her drawings
             float around her
  4:40–5:00  Bedtime: one last sketch of the three of them; lamp off; pets curl up; end card

LOOK + SAFETY RULES (gate G4)
  - Look: pencil-line toon. 3D toon-shaded characters (Shader-to-RGB ramps) with Grease Pencil
    Line Art outlines, rendered in Eevee. Stylized proportions (~4.5 heads tall), soft palette
    following a color script (dawn → bright morning → classroom → warm afternoon → golden hour →
    blue night).
  - Kid-safe: gentle and positive, no peril or scary beats; helmet on in every bike shot; safe
    crossing behavior; pets handled kindly; age-appropriate outfits (home, school uniform, dance
    practice, evening).
  - Original only: no resemblance to existing cartoon characters, no logos, no copyrighted music.
    Traditional exercises (swara patterns, adavus) are fine; melodies, score and SFX are original
    or CC0 (logged in ASSETS.md).
  - The neighborhood is invented: never model a real street, map or route.
  - PUBLIC_CUT=true: the school sign becomes a fictional name; nothing else identifies her.

CHARACTER + MOTION ENGINE (core tech, built in P1/P4)
  - Character factory: skeleton as plain JSON (joints + radii) → Skin modifier → smoothing → Skin
    "Create Armature" → auto weights. The same factory builds Harika, dog, cat, teacher, crossing
    guard and 3–5 seeded classmates.
  - Faces: eyes with iris/pupil, blink shape keys, brows, mouth visemes (A, I, U, E, O, smile),
    look-at controller.
  - Motion clips as JSON (bone-space keys + contact flags), one file per skill, retargeted by a
    bone-name map: walk, run, bike, adavu set, sing + tala hands, draw, dog trot/wag/jump/sit,
    cat sit/stretch/tail wave.
  - Life layer on top: seeded blinks, breathing, sway; damped-spring secondary on hair, ears, tails.
  - Bike rig: wheel angle = distance ÷ r (20-inch wheels, r = 0.254 m); crank = wheel ÷ 2.0 gear
    ratio; feet IK on pedals, hands on grips; lean into turns = atan(v² / (g·R)).
  - Dance and music share one beat grid from the score's tempo; pose keys land on beats.
  - Drawing: the hand IK follows the same path as a Grease Pencil stroke revealed by a Build modifier.
  - Render: Eevee on L4 for finals. Bootstrap probes Eevee headless here (EGL, else xvfb-run +
    Mesa); if that fails, previews use Cycles CPU with Toon BSDF + Freestyle as a proxy.

AUDIO
  - narration.json (line_id, speaker, text, start, max_dur) shaped for my prosody-JSON → Kokoro →
    reshaping voice-over pipeline. Loops use temp TTS for timing (fallback: timed silence at
    ~2 words/s). Final voices = DRIVE_DIR/voices/<line_id>.wav, preferred when present.
  - Practice-scene singing: swara syllables spoken by TTS, then PSOLA-retuned to the swara pitches
    on the Adi tala grid, so mouth, tala hand and audio share one timeline. Fallback: formant synth.
  - Score synthesized in Python: tanpura drone, light percussion, original raga-based melodies.
    Optional finale song: write lyrics + notes for my song notebook; a file dropped in
    DRIVE_DIR/music/ replaces the synth track.
  - SFX synthesized or CC0. Mix with ffmpeg loudnorm to −14 LUFS; subtitles.srt from narration.json.

HARD RULES
  - Python: procedural functions only, no classes. Content = plain JSON + functions. Fixed seeds.
    Guard API differences with bpy.app.version.
  - Build and render shot by shot; peak RAM ≤ 6 GB; preview rendering ≤ 10 min per loop
    (touched shots only).
  - Procedural first; external assets CC0 only (Poly Haven, ambientCG, Quaternius), re-shaded to
    the toon palette, logged in ASSETS.md with URL + license.
  - main stays green: clean clone → bootstrap → build touched shots → eval must pass.
  - One objective per loop, small diffs, never rewrite working modules. Done early → stop.
  - Blocked (network/tool): try one alternative, then log to state/BLOCKERS.md and use the
    fallback. Never spend two loops on the same failure.
  - REPO unreachable → change nothing, report NEEDS-YOU (local files die with this machine).

REPO LAYOUT (Loop 1 creates it)
  story/    beats.md, script.md, narration.json, shots.json (id, start, dur, set, cast, camera,
            action, audio cues), style.json (palette, color script, line weights)
  chars/    skeletons/*.json, factory.py, faces.py, outfits.py, rigs.py
  motion/   clips/*.json, retarget.py, life_layer.py, beat_grid.py
  sets/     bedroom, street, school, dance_hall, music_room, garden, props (bike, helmet,
            tanpura, sketchbook)
  shots/    build_shot.py (assembles one shot from shots.json), cameras.py
  render/   preview.py, contact_sheet.py
  audio/    synth.py, swaras.py, sfx.py, mix.py, tts_temp.py
  edit/     animatic.py, assemble.py (ffmpeg), subtitles.py
  colab/    render_l4.ipynb: clone REPO, Eevee 1080p in per-shot chunks (resumable) → DRIVE_DIR,
            mux final voices + music → master.mp4 + .srt
  eval/     run_eval.py (continuity, foot slide, beat offsets, bike sync, LUFS, safety/IP checks)
  state/    STATE.json, loops.csv, PENALTIES.md, BLOCKERS.md, loop_NN.md, previews/{latest,best}
  scripts/  bootstrap.sh

EVERY LOOP
  0 GUARD      Clone REPO, read state/STATE.json.
               loop ≥ 50 → reply "DONE — budget spent", change nothing.
               lock < 55 min old → previous loop still running → exit.
               lock older → previous loop crashed: log it, drop its uncommitted work, continue.
               Set lock, commit, push.
  1 BOOTSTRAP  scripts/bootstrap.sh: Blender (official Linux build, fallback pip install bpy),
               Eevee headless probe, ffmpeg, numpy/scipy for audio. < 5 min. Record versions.
  2 TEACHER    Read STATE.json, last 3 rows of loops.csv, PENALTIES.md. Pick ONE objective: this
               loop's phase item, unless a gate failed last loop (fix it first) or the last 2
               loops reverted (halve the scope). Write it + 3–5 testable acceptance checks to
               state/loop_NN.md. Size Student work ≤ 25 min.
  3 STUDENT    Branch loop-NN. Build only the shots/assets the objective touches; render keyframes
               + a ≤ 6 fps preview of touched shots at 480×270; refresh the animatic (rendered
               shots replace storyboard holds).
  4 EVALUATOR  Separate subagent if available: sees only artifacts + rubric, never the Student's
               reasoning. run_eval.py → metrics.json + an 8-frame contact sheet per touched shot;
               compare with previews/best. Score; rewrite PENALTIES.md ranked by
               points lost ÷ fix effort.
  5 DECIDE     KEEP if gates pass AND score ≥ last_kept − 5 AND (acceptance passes OR
               score > last_kept): merge, tag loop-NN, refresh best if higher.
               Else REVERT and record why. P7 loops: KEEP only if score > last_kept.
  6 LOG        Append loops.csv: loop, phase, objective, score, gates, decision, shots_done,
               film_s, foot_slide_cm, beat_offset_f, lufs, preview_render_s, notes.
               Update STATE.json (loop+1, last_kept, best, next hint), clear lock, commit, push.
               Final message ≤ 5 lines: objective · score Δ · KEEP/REVERT · top penalty · next.
               Prefix NEEDS-YOU only when I must act.

RUBRIC (100)
  Gates (any fail = 0 + REVERT)
    G1 every touched shot builds and renders headless, no tracebacks
    G2 continuity: shots.json sums to 300 s ±2 s; every shot has set, cast, camera, audio cues;
       no missing assets; narration lines fit inside their shots
    G3 budget: Eevee samples ≤ 32, ≤ 1.5 M tris per shot, Line Art on characters + key props only,
       preview rendering ≤ 10 min per loop
    G4 look + safety rules above (automated checks + Evaluator visual check)
  20 Story + clarity   every beat reads with sound off; all three hobbies and both pets featured;
                       warm arc from morning to bedtime
  20 Character appeal  readable silhouettes, on-model across shots, expressive faces
  25 Animation         timing + arcs; foot_slide ≤ 1 cm on contacts; exact wheel/crank sync;
                       dance keys within ±1 frame of the beat grid; believable pets + secondary motion
  15 Look              palette + color script, clean lines, lighting per time of day, no artifacts;
                       cite frame + region per deduction; unsure → score lower
  10 Sound + edit      clear narration, swaras in tune and in tala, mix −14 LUFS ±1, picture/sound sync
  10 Code health       functions-only, data-driven (shots.json, motion clips), deterministic,
                       README current

PHASE PLAN (loop 25: Teacher may spend ≤ 10 min re-planning the rest; total stays 50)
  P0 Foundation  1–3    L1 repo, bootstrap, state, eval harness · L2 story bible: script,
                        narration.json, shots.json, style.json · L3 walking skeleton: one shot
                        end-to-end (blockout set + gray proxies + camera → render → animatic stub
                        with temp narration) → scored
  P1 Characters  4–11   character factory, Harika (hair, face, 4 outfits, helmet), dog, cat, teacher,
                        crossing guard, classmates; rig controls (IK, look-at, blinks, tail chains);
                        turnaround + expression sheet renders
  P2 Sets+props  12–18  bedroom, neighborhood street + crossing, school exterior (SCHOOL_SIGN) +
                        classroom, dance hall with mirror, music room, garden at golden hour;
                        child-size bike,
```

---------------------------------------------------------------------------------------------
## PART B — completion of the spec
### DRAFTED BY CLAUDE, LOOP 1. The user may edit any of this; user edits win.

CONFIG RESOLVED
  REPO = github.com/quantum48055-dotcom/harika-day (branch main). Everything else as in Part A.

PHASE PLAN, continued (loops 12–50; P0/P1 unchanged above)
  P2 Sets+props  12–18  (continues) child-size bike (20-inch wheels, r = 0.254 m, wheel/crank/
                        handlebar bones ready for the P4 bike rig, bell), helmet, backpack,
                        sketchbook + pencil, tanpura, dance-hall mirror, bedside lamp, breakfast
                        props. Invented neighborhood only (procedural blocks, no real street or
                        map). Per-set lighting rig keyed to style.json's color script (dawn,
                        bright morning, classroom, warm afternoon, golden hour, blue night).
                        Each set: ≤ 1.5 M tris with cast, toon-shaded, set-turnaround render.
                        Suggested order: 12 bedroom · 13 street + crossing · 14 school exterior
                        + classroom · 15 dance hall + mirror · 16 music room + garden ·
                        17 bike + helmet + small props · 18 lighting pass for all sets.
  P3 Layout+animatic 19–22
                        Every shot in shots.json assembled by shots/build_shot.py with its set,
                        on-model cast in key poses and final camera. Full 300 s animatic
                        (rendered key poses replace storyboard holds) with temp narration and a
                        timing pass. G2 passes over the whole film. 19 morning + bike shots ·
                        20 school + dance shots · 21 music + garden + bedtime shots ·
                        22 full-film animatic timing pass.
  P4 Motion      23–32  motion/: clip JSON format + retarget.py (bone-name map), beat_grid.py
                        (one grid from the score tempo, Adi tala = 8 beats), life_layer.py
                        (seeded blinks, breathing, sway, damped-spring hair/ears/tails), bike rig
                        (wheel = distance ÷ r, crank = wheel ÷ 2.0, pedal IK, lean = atan(v²/(g·R))).
                        eval/ measures foot_slide_cm, beat_offset_f, bike sync for real from here.
                        23 clip format + retarget + walk · 24 life layer · 25 RE-PLAN (≤ 10 min)
                        + bike rig and bike shots · 26 morning sequence · 27 crossing + arrival ·
                        28 classroom + draw (hand IK on the stroke path) · 29 dance adavus on the
                        beat grid · 30 music practice (tala hand, tail sway in time) ·
                        31 garden finale · 32 bedtime + pets curl up.
  P5 Sound+GP    33–39  audio/: synth.py (tanpura drone, light percussion, original raga-based
                        melody), swaras.py (sarali varisai on the Adi tala grid, TTS syllables
                        PSOLA-retuned, formant-synth fallback), tts_temp.py (temp narration,
                        silence fallback at ~2 words/s), sfx.py (synth or CC0), mix.py (ffmpeg
                        loudnorm −14 LUFS), edit/subtitles.py (.srt from narration.json).
                        Mouth visemes driven from narration and swara timing. Grease Pencil: the
                        drawing that comes alive and hops (Build modifier, hand follows stroke),
                        drawings floating in the finale, end card. 33 score + tanpura ·
                        34 swaras on the grid · 35 temp narration + subtitles · 36 SFX + mix
                        to −14 LUFS · 37 lip sync · 38 GP drawing-comes-alive · 39 GP finale +
                        end card. Optional: write finale lyrics + notes for the user's song
                        notebook; a file in DRIVE_DIR/music/ replaces the synth track.
  P6 Look+final render 40–45
                        Line Art weights per style.json (characters + key props only), toon
                        ramp and palette pass per color-script segment, artifact sweep.
                        colab/render_l4.ipynb end to end: reuse the Blender 5.3.1 already on the
                        user's L4 (install only if missing), Eevee 1080p, samples ≤ 32, per-shot
                        chunks that resume from what is already in DRIVE_DIR, prefer
                        DRIVE_DIR/voices/<line_id>.wav and DRIVE_DIR/music/* when present, mux →
                        master.mp4 + subtitles.srt. PUBLIC_CUT=true path tested (fictional sign).
                        40 notebook + one-shot test path · 41 look pass morning→classroom ·
                        42 look pass afternoon→night · 43 GP/Line Art cleanup · 44 PUBLIC_CUT
                        variant · 45 render-ready check of every shot (G1–G4 over the full film).
  P7 Polish      46–50  Fix the top items in PENALTIES.md, one per loop. KEEP only if
                        score > last_kept. Loop 50: final eval of the whole film, README and
                        ASSETS.md current, final report.

NEEDS-YOU CHECK-INS (the loop's final message starts with NEEDS-YOU on these loops only,
plus any loop where REPO is unreachable or a decision only the user can make comes up)
  Loop 3   First end-to-end shot scored: user looks at the preview + contact sheet and confirms
           the look direction and the story bible (script, narration, shot list).
  Loop 25  Re-plan point: user reviews the character turnarounds, set renders and the full
           animatic, and approves or edits the plan for loops 26–50.
  Loop 40  Start of the final-render phase: user runs colab/render_l4.ipynb on the one-shot test
           on their Colab L4 and reports whether it rendered to DRIVE_DIR.
  Loop 50  Budget spent: user runs the full L4 render for master.mp4 and drops final voices
           (DRIVE_DIR/voices/) and any music file (DRIVE_DIR/music/) if not done yet.

---------------------------------------------------------------------------------------------
## PART C — environment adaptations (learned in loop 1; these override Part A where they clash)

  - Blender here: download.blender.org is blocked, so bootstrap uses `pip install bpy==5.3.1`
    (Python 3.13 wheel). Code must still run on Blender 5.2 (Windows) and 5.3 (Colab L4).
  - Git: tags and loop-NN branches are refused by the git proxy. Work on a local loop-NN branch
    if useful, but only main is pushed. Kept loops are recorded as commit SHAs in
    state/STATE.json "kept_commits" instead of tags. A REVERT = do not push the loop's work;
    reset main to the last kept commit (never force-push over kept history).
  - Playwright's browser download is blocked: any web/viewer check is static.
  - STATE.json "loop" is the NEXT loop to run.
  - Eevee headless probe result and tool versions are written to state/env.json each loop.

---------------------------------------------------------------------------------------------
## PART D — user decisions (these win over Parts A–C)

  - 2026-12-13, loop 3 check-in: LOOK APPROVED. "Keep this look": the warm toon street with soft
    shadows from loop 3's s06 preview is the look direction (recorded in story/style.json
    "look_approved"). Refine within it; do not push brighter/more saturated or flat picture-book.
  - 2026-12-13, loop 3 check-in: NARRATION. User asked to rewrite n070, n260, n290 as feeling
    lines (what Harika feels). Done in loop 4, line IDs and timing kept.

---------------------------------------------------------------------------------------------
## PART E — phase shift (Teacher, loop 13; total stays 50)

  P1 ran two loops long on Harika (loops 4–12). Remaining P1 is compressed and P2/P3 shift:
  13 Coco (factory dog + trot in s06) · 14 Luna (factory cat) · 15 teacher + crossing guard +
  3–5 seeded classmates in one factory pass · P2 sets 16–21 (16 bedroom · 17 street crossing +
  school exterior · 18 classroom · 19 dance hall + mirror · 20 music room + garden · 21 props +
  lighting pass) · P3 layout + animatic 22–24 (22 morning + bike + school · 23 dance + music +
  garden + bedtime · 24 full-film timing pass) · loop 25 re-plan check-in unchanged · P4–P7 as in
  Part B.
