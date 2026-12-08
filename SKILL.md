---
name: motion-graphics
description: >-
  AI-Powered Motion Graphics creation skill. Produces complete, original
  motion graphics videos and Raw Video motion-graphic overlays from user
  instructions/topic, script (Urdu, Hindi, or English), voice-over, or raw video
  using code-based rendering (Remotion), professional scriptwriting & locked
  Charon voice-over generation, animation-synced SFX, ripple-edit timeline
  management, frame-by-frame reference analysis, autonomous screenshots/screen-
  recordings/images, kinetic text & vector animations, strict Roman English
  on-screen text, and zero ready-made templates. Use when the user asks to
  create motion graphics, kinetic typography, animated explainers, visual reels,
  script-to-video, or add motion graphics to a raw video.
---

# AI-Powered Motion Graphics Skill

Create complete, original, studio-grade **Motion Graphics** videos—even from a single **Topic**—or overlay professional motion graphics onto **Raw Videos** from a Topic, Script, Voice-over, or Raw Video. This skill is dedicated **exclusively to Motion Graphics** (not general video editing).

---

## Core Principles (Non-Negotiable)

1. **Motion Graphics Only:** Focus strictly on kinetic typography, animated vectors/SVGs, data graphs, UI mockups, boxes, images, gradients, effects, transitions, and visual composition.
2. **Motion-First (Never Static):** Every text block, card, graph, mockup, and vector element **must** have an intentional **Entrance + Hold/Micro-motion + Exit** animation (`popIn`/`popOut`, `fadeInOut`, `slideIn`/`slideOut`, `drawStroke`). Follow [animation-primitives.md](./references/animation-primitives.md).
3. **Zero Ready-Made Templates:** Never use a pre-built video template library. Compose original scenes from modular theme/effect/element primitives (`src/lib/theme.ts`, `src/lib/effects.tsx`, `src/lib/elements.tsx`).
4. **Cohesive Visual Design System:** Every project must establish a deliberate theme, color palette, Google Font pairing, gradient/grid backdrop, type scale, and varied scene compositions per [visual-design-system.md](./references/visual-design-system.md).
5. **Autonomous Visual Assets:** When given only a **Topic** or **Script**, proactively capture **live website screenshots**, **screen recordings**, **verified web images**, or **custom illustrations** per [autonomous-assets.md](./references/autonomous-assets.md)—never build a whole video out of bare plain text when visual proof elevates the scene.
6. **Roman English On-Screen Only:** Understand Urdu, Hindi, and English scripts/voice-overs natively, but render **all on-screen text strictly in Roman English**. Never render Urdu/Arabic or Devanagari script on screen.
7. **Frame-by-Frame Reference Understanding:** Use **Pinterest** as the primary research source (plus YouTube, Behance, Dribbble). Watch reference videos **frame-by-frame** via `fetch_reference.py` (`_seq_*.jpg`, `_motion_burst.jpg`, `color_grading` DNA) to extract themes, fonts, animation easing/stagger, and color grading into `style_brief.json`—never copy verbatim.
8. **Animation-Synced SFX & Timeline Discipline:** Pair animations with micro-SFX (`pop_in`, `circle_draw`, `whoosh_in`, `click`, `tick`) per [sfx-design.md](./references/sfx-design.md) and manage scene timings via `timeline.json` ([timeline-system.md](./references/timeline-system.md))—never scatter hardcoded frame numbers.
9. **Code-Based Primary Engine & Fast Rendering:** Write lightweight, GPU-friendly **Remotion** (`transform` + `opacity` only; avoid heavy CSS `blur()`/`backdrop-filter`) and render via [render_fast.py](./scripts/render_fast.py).
10. **Audio-Driven Restraint & Zero-Key Voice-Over:** In Raw Video Case 1, overlay only at detected cue points. When given only instructions/topic (unless silent requested), write a professional script ([scriptwriting.md](./references/scriptwriting.md)), generate the voice-over using zero-key `edge-tts` ([generate_voiceover.py](./scripts/generate_voiceover.py), default `ur-PK-AsadNeural` for Urdu / `hi-IN-MadhurNeural` for Hindi, or optional `--engine gemini` `Charon`), and keep all audio frame-synced.
11. **Clean Project Isolation & Minimal Questions:** Keep the user's folder clean (`1. Raw`, `2. Reference`, `3. Export`) and run Remotion inside an **External Remotion Workspace**. Skip color/font questions when a reference is given; **always ask** for Aspect Ratio / Format if unspecified (in Raw Video mode, match raw video dimensions by default).

---

## Step 1: Smart Intake & Clarifications

Check what the user provided:

1. **Input Type** *(Required)*:
   - **Topic Only** (draft a tight 4–6 beat script automatically)
   - **Script** (text)
   - **Voice-over** (audio file, or request to generate AI voice-over)
   - **Raw Video** (talking-head / screen-recording / A-roll needing motion graphic overlays)
2. **Aspect Ratio & Resolution**:
   - If Raw Video is provided, default to the raw video's native dimensions unless asked to reframe.
   - If platform/purpose is named: YouTube/Landscape → `16:9` (`1920x1080`), Shorts/Reels/TikTok → `9:16` (`1080x1920`), Square → `1:1` (`1080x1080`), Feed → `4:5` (`1080x1350`).
   - **If neither purpose nor format is specified, ask the user before proceeding.**
3. **Reference** *(Optional)*: Video link, style name, channel name, or local reference file.
4. **Colors & Fonts** *(Optional)*: Only ask if no reference is provided AND the brief gives no mood/direction.

---

## Step 2: Initialize Project & External Workspace

If the user provided **any Raw Video**, inspect its purpose first via [inspect_raw.py](./scripts/inspect_raw.py) (`case_1_talking_video` vs `case_2_screen_recording_narration`) before choosing `--mode`:

```bash
python scripts/init_project.py \
  --name "<Project_Name>" \
  --root "<User_Projects_Root>" \
  --aspect "16:9" \
  --fps 30 \
  --mode "topic" # topic | script | voiceover | raw_video | screen_recording
```

This creates:
- `<User_Projects_Root>/<Project_Name>/{1. Raw, 2. Reference, 3. Export, project.json}`
- `<External_Workspace>/<Project_Name>/` with `public/assets/`, `public/sfx/` (15 micro-SFX `.wav` files), `src/timeline.generated.ts`, `src/lib/{motion.ts,theme.ts,sfx.tsx,effects.tsx,elements.tsx}`, `remotion.config.ts`, `src/index.ts`, `src/Root.tsx`, and `src/Composition.tsx`.

Save the user's script (`script.txt`), voice-over (`voiceover.*`), or raw video (`raw_video.mp4`) into `1. Raw/`.

---

## Step 3: Frame-by-Frame Reference Analysis & Visual Design System

Follow [pinterest-research.md](./references/pinterest-research.md) and [visual-design-system.md](./references/visual-design-system.md):

1. **If a reference video OR image was given (or found):** Run [fetch_reference.py](./scripts/fetch_reference.py) to generate `*_keyframes.jpg`, timestamped sequential sheets (`*_seq_*.jpg`), multi-point 8 fps bursts (`*_burst_01..03.jpg`), and `*_dna.json` (`palette_hex`, `color_grading`, `pacing`, `motion_profile`, `audio_rhythm`).
2. **Watch Frame by Frame & Capture Intent:** Inspect the reference video/image and `_seq_*.jpg` + `_burst_*.jpg` via `read_file`, then write `<External_Workspace>/reference_blueprint.json` capturing `user_intent`, `observed_scenes`, `theme_and_grading`, `typography_dna`, `animation_mechanics`, and `sfx_and_pacing`.
3. **Pinterest Research (Primary):** Use the `browser` subagent across Typography, Color, Vector/Infographic, and Framing queries. Save inspiration into `2. Reference/`.
4. **Synthesize `style_brief.json` & `src/lib/theme.ts`:** Lock the project's theme, color grading, `@remotion/google-fonts` pairing, animation mechanics, and safe-zone mode before coding scenes.

---

## Step 4: Scriptwriting, Voice-Over Generation & Audio/Video Analysis

Follow [scriptwriting.md](./references/scriptwriting.md), [voiceover-generation.md](./references/voiceover-generation.md), [creative-direction.md](./references/creative-direction.md), and [raw-video-editing.md](./references/raw-video-editing.md):

- **Mode A — Instructions / Topic Only (Autonomous Script → Voice-Over):**
  1. Write a high-retention script (`1. Raw/script.txt`) + paired `script_beats.json` per [scriptwriting.md](./references/scriptwriting.md).
  2. Unless silent/text-only is requested, run [generate_voiceover.py](./scripts/generate_voiceover.py) (zero-key `edge-tts` default: `--lang ur` → `ur-PK-AsadNeural`, `--lang hi` → `hi-IN-MadhurNeural`, or `--engine gemini` `Charon`) to create `1. Raw/voiceover.wav` and copy it to `<External_Workspace>/public/voiceover.wav`.
  3. Run [analyze_audio.py](./scripts/analyze_audio.py) on `voiceover.wav` (`--transcribe` if available) and inspect via `read_file` to lock exact spoken beat timestamps.
- **Mode B — Existing Script or Voice-Over:**
  1. If only `script.txt` is given and voice-over is desired, generate `Charon` voice-over via `generate_voiceover.py`; otherwise estimate beat timings (~2.5 words/sec + 0.5–1.0s buffer) and save `script_beats.json`.
  2. If voice-over audio is provided, copy to `public/` and run `analyze_audio.py`.
- **Mode C — Raw Video (Auto-Classified via `inspect_raw.py`):**
  1. Run `python scripts/inspect_raw.py --raw-dir "<Project_Dir>/1. Raw" --out "<External_Workspace>/raw_analysis.json"` to detect **Case 1** vs **Case 2**:
     - **Case 1 (`case_1_talking_video`):** Raw video has speech audio. Run [analyze_audio.py](./scripts/analyze_audio.py) on the video + inspect audio via `read_file` to extract spoken topics/cue points, and inspect `*_keyframes.jpg` for face safe-zones.
     - **Case 2 (`case_2_screen_recording_narration`):** Raw screen recording paired with script/voice-over. Copy recording to `public/assets/screen_raw.mp4`, generate/analyze `voiceover.*` as the **master timeline**, and use `scene_timestamps` + `*_keyframes.jpg` to slice/retime the screen recording to each beat.
- **Convert On-Screen Copy:** Distill key phrases into punchy **Roman English** headlines, stats, and callouts (2–6 words per beat).

---

## Step 5: Timeline Build, Elements, SFX & Autonomous Asset Sourcing

Follow [timeline-system.md](./references/timeline-system.md), [sfx-design.md](./references/sfx-design.md), [scene-elements.md](./references/scene-elements.md), and [autonomous-assets.md](./references/autonomous-assets.md):

1. **Build & Adjust Master Timeline:** Run `python scripts/timeline.py build` from `script_beats.json` or `audio_timeline.json` to generate `timeline.json` and `src/timeline.generated.ts` (auto-inserts `scene_change` transitions + element SFX). Use `timeline.py adjust` (ripple edits) and `timeline.py add-sfx` to fine-tune pacing and animation SFX (`count_tick`, `graph_up`, `box_in`/`box_out`, `scene_change`, `text_type`, `circle_draw`, `click`).
2. **Assign Composition & Elements per Beat:** Vary layouts (`HeroCenter`, `SplitScreen`, `BentoGrid`, `FloatingMockupStage`, `TimelineTrack`) and match elements (`BentoBox`, `StatCard`, `BarGraph`, `ProgressRing`, `BrowserFrame`, `PhoneFrame`, `MediaCard`, `FocusBox`, `KineticText`, `TypewriterText`, custom SVG `drawStroke` diagrams).
3. **Gather Real Visual Assets into `public/assets/` (Never Fake Real UIs):**
   - **Targeted Channel / Website / App Screenshots & Recordings:** Use [record_screen.py](./scripts/record_screen.py) (`--mode element --selector ...` for real channel banners/Subscribe UIs, `--mode video` for live clips, `--mode fullpage` for 60fps `<ScreenDemo>`) and/or `browser` subagent, then animate `CursorPointer` + `FocusBox` over the real capture.
   - **Internet B-Roll Videos:** Use [fetch_broll.py](./scripts/fetch_broll.py) (`--query` or `--url`) to search, download, trim (`3–6s`), and mute real internet videos into `public/assets/` for `<MediaCard mediaType="video" />`.
   - **Web Images:** Use `search_web` + [fetch_media.py](./scripts/fetch_media.py) to download and validate high-res images into `public/assets/`.
   - **Custom Illustrations (Optional):** Use `image-generator` subagent or [omni_flash.py](./scripts/omni_flash.py) ([omni-flash-integration.md](./references/omni-flash-integration.md)).

---

## Step 6: Code-Based Motion Graphics (External Remotion Workspace)

Follow [code-motion-engine.md](./references/code-motion-engine.md):

1. Install Remotion dependencies (plus `@remotion/google-fonts` for custom typography) in `<External_Workspace>/<Project_Name>/` if `node_modules` is missing.
2. Build modular scene components (`src/scenes/Scene01.tsx`, etc.) using `src/lib/motion.ts`, `src/lib/theme.ts`, `src/lib/sfx.tsx`, `src/lib/effects.tsx`, and `src/lib/elements.tsx`, driven by `SCENES` & `SFX_CUES` from `src/timeline.generated.ts`.
3. Mount `<SfxTrack cues={SFX_CUES} />` in `src/Composition.tsx`; scaffolded elements (`BentoBox`, `StatCard`, `BarGraph`, `ProgressRing`, `BrowserFrame`, `FocusBox`, `CursorPointer`, `KineticText`, `TypewriterText`) also emit their matching SFX by default (`sfx = true`).
4. In **Voice-over** or **Case 2 Screen Recording** mode, mount `<Audio src={staticFile("voiceover.<ext>")} />` in `src/Composition.tsx` and use `<ScreenDemo mediaType="video" startFrom={...} endAt={...} playbackRate={...} />` + `<FocusBox>` to sync the muted screen recording to script/VO beats.
5. In **Case 1 Raw Video Overlay** mode, keep `<AbsoluteFill style={{ backgroundColor: "transparent" }}>` transparent and place `<Sequence>` blocks **only** at detected topic/cue points (`render_fast.py` mixes SFX cleanly over raw speech).

---

## Step 7: Fast Render, Verify & Deliver to `3. Export`

Use [render_fast.py](./scripts/render_fast.py) for fast, 8 GB RAM-safe rendering and automatic `ffprobe` verification:

- **Standard / Case 2 Screen-Recording Mode (Topic / Script / Voice-over / Screen Recording):**
  ```bash
  python scripts/render_fast.py \
    --workspace "<External_Workspace>/<Project_Name>" \
    --mode final \
    --export "<Project_Dir>/3. Export/<Project_Name>_Final.mp4"
  ```
- **Case 1 Raw Video Overlay Mode (Transparent Overlay + Fast FFmpeg Composite):**
  ```bash
  python scripts/render_fast.py \
    --workspace "<External_Workspace>/<Project_Name>" \
    --raw-video "<Project_Dir>/1. Raw/raw_video.mp4" \
    --mode final \
    --export "<Project_Dir>/3. Export/<Project_Name>_Final.mp4"
  ```

Confirm to the user with the exact path in `3. Export/` and the verified `ffprobe` summary.
