# AI-Powered Motion Graphics Skill (`motion-graphics`)

> **Code-first, studio-grade motion graphics and audio-synced video overlay engine for Google Antigravity — powered by Remotion, frame-by-frame visual DNA analysis, autonomous script & voice-over pipelines, and animation-synced sound design.**

---

## Table of Contents

1. [Project Name and Tagline](#1-project-name-and-tagline)
2. [Overview](#2-overview)
3. [Project Vision](#3-project-vision)
4. [The Problem It Solves](#4-the-problem-it-solves)
5. [Key Features](#5-key-features)
6. [How It Works](#6-how-it-works)
7. [Workflow Architecture](#7-workflow-architecture)
8. [Supported Inputs](#8-supported-inputs)
9. [Output Structure](#9-output-structure)
10. [Installation Guide](#10-installation-guide)
11. [Google Antigravity Setup](#11-google-antigravity-setup)
12. [Usage Instructions](#12-usage-instructions)
13. [Example Workflow](#13-example-workflow)
14. [Configuration and Customization](#14-configuration-and-customization)
15. [Dependencies and Requirements](#15-dependencies-and-requirements)
16. [Limitations and Known Issues](#16-limitations-and-known-issues)
17. [Troubleshooting](#17-troubleshooting)
18. [Roadmap](#18-roadmap)
19. [Author and Creator Attribution](#19-author-and-creator-attribution)
20. [Copyright Notice](#20-copyright-notice)

---

## 1. Project Name and Tagline

**AI-Powered Motion Graphics Skill (`motion-graphics`)**
*Turn brief instructions, multilingual scripts, voice-overs, or raw videos into original, animation-first, sound-designed motion graphics rendered cleanly via Remotion and FFmpeg.*

---

## 2. Overview

`motion-graphics` is a specialized **Google Antigravity Agent Skill** built exclusively for **Motion Graphics** (kinetic typography, animated SVG vectors, data visualizations, UI mockups, and cue-driven raw video overlays)—not general cut-and-splice video editing.

It combines:
- A structured skill specification (`SKILL.md`) and 13 specialized reference guides (`references/*.md`).
- 11 modular Python automation scripts (`scripts/*.py`) for project scaffolding, raw-video purpose classification, audio cue detection, frame-by-frame reference extraction, screen recording, web media validation, DSP sound-effect synthesis, ripple-edit timeline management, voice-over preparation/generation, and fast FFmpeg-composited rendering.
- A lightweight, zero-template **Remotion** code engine scaffolded per project inside an isolated external workspace (`~/.gemini/antigravity/scratch/_remotion_workspaces/<Project_Name>/`).

---

## 3. Project Vision

Most AI video tools either rely on repetitive pre-built templates or produce static slides with robotic pacing. The vision of this skill is to give an AI coding agent the complete toolkit of a **Motion Designer + Creative Director + Sound Designer**:

- **Zero Ready-Made Templates:** Every project designs its own theme, palette, typography, and scene choreography fresh from references and script meaning.
- **Motion-First Craft:** Every on-screen graphic enters, holds with subtle life, and exits smoothly with matching micro-SFX.
- **Multilingual Understanding, Universal Roman English Output:** Understands **Urdu, Hindi, Roman Urdu/Hindi, and English** scripts or spoken audio natively while keeping all rendered on-screen typography strictly in crisp **Roman English**.
- **8 GB RAM Safe Performance:** Optimized CSS/SVG animation rules and transparent FFmpeg overlay compositing keep renders fast on standard consumer laptops.

---

## 4. The Problem It Solves

| Pain Point in Existing Workflows | How `motion-graphics` Solves It |
| :--- | :--- |
| Static, lifeless graphics without easing or exit motion | Scaffolds reusable GPU-friendly primitives (`popIn`, `popOut`, `slideIn`, `slideOut`, `fadeInOut`, `drawStroke`) and mandates Entrance + Hold + Exit motion on every element. |
| No audio reactivity or missing sound effects | Synthesizes 9 copyright-free micro-SFX (`pop_in`, `circle_draw`, `whoosh_in`, `click`, `tick`, `impact`, `chime`, etc.) synced directly to animations and timeline cues. |
| Hardcoded frame numbers that break when editing scenes | Uses `timeline.json` + `scripts/timeline.py` ripple editing (`build`, `adjust`, `add-sfx`, `validate`) to emit `src/timeline.generated.ts` as a single source of truth. |
| Slow Remotion renders on long raw videos | Renders transparent VP9 alpha overlays (`overlay.webm`) and composites them over raw footage with `ffmpeg` (`-c:a copy` or `amix` `normalize=0`), avoiding Chrome decoding of long A-roll. |
| Ambiguous handling of talking videos vs. screen recordings | `scripts/inspect_raw.py` auto-classifies `1. Raw/` into **Case 1** (talking video cue overlays) or **Case 2** (muted/sliced screen recording synced to master script/voice-over). |
| Coarse reference inspiration | `scripts/fetch_reference.py` stamps frame numbers & timestamps onto sequential strips (`_seq_*.jpg`), builds an 8 fps `_motion_burst.jpg`, and extracts color-grading & motion telemetry (`*_dna.json`). |

---

## 5. Key Features

- **End-to-End Autonomous Production:** Capable of starting from brief instructions/a topic alone—drafting a high-retention script (`script.txt` + `script_beats.json`), generating the locked **`Charon`** voice-over (`voiceover.wav`), analyzing audio timing, synthesizing SFX, sourcing screenshots/screen recordings/images, and rendering the final MP4.
- **Dual-Case Raw Video Intelligence (`inspect_raw.py`):**
  - **Case 1 (`case_1_talking_video`):** Detects spoken audio, maps face safe zones, finds `opening_hook`, `post_pause_beat`, and `emphasis_peak` cue points, and composites transparent overlays + SFX without lowering the speaker's voice.
  - **Case 2 (`case_2_screen_recording_narration`):** Pairs silent/ambient screen recordings with a script or separate voice-over, slicing and retiming clips (`<ScreenDemo startFrom endAt playbackRate muted />`) with `<FocusBox>` callouts.
- **Visual Design System & Scene Elements:** Scaffolds `src/lib/theme.ts` (4 curated theme presets), `src/lib/effects.tsx` (`GradientBackdrop`, `GridOverlay`, `GlowOrb`), and `src/lib/elements.tsx` (`BentoBox`, `StatCard`, `BarGraph`, `ProgressRing`, `BrowserFrame`, `PhoneFrame`, `MediaCard`, `ScreenDemo`, `CursorPointer`, `FocusBox`).
- **Frame-by-Frame Reference Analysis:** Extracts dominant palettes, shadow/midtone/highlight color grading splits, luminance/saturation profiles, scene cuts, motion intensity curves, timestamped sequential frame strips, and 8 fps motion-burst sheets.
- **Live Screen Recording & Asset Validation:** Automates browser video/full-page capture via Playwright (`record_screen.py`) using system Chrome/Edge, and validates web media dimensions/headers with Pillow and `ffprobe` (`fetch_media.py`).
- **Clean Workspace Isolation:** Keeps user deliverables strictly separated into `1. Raw/`, `2. Reference/`, and `3. Export/`, while isolating Remotion code and `node_modules` in an external scratch workspace.

---

## 6. How It Works

1. **Smart Intake:** Identifies input type (`topic`, `script`, `voiceover`, `raw_video`, or `screen_recording`) and target aspect ratio (`16:9`, `9:16`, `1:1`, `4:5`, or custom `WxH`).
2. **Project Initialization:** `init_project.py` creates the clean user project directories and scaffolds the external Remotion workspace (`src/lib/*`, `src/Root.tsx`, `src/Composition.tsx`, `src/timeline.generated.ts`, `public/assets/`, `public/sfx/`).
3. **Reference & Style DNA:** `fetch_reference.py` + Pinterest/Behance/Dribbble research produce `*_seq_*.jpg`, `*_motion_burst.jpg`, `*_dna.json`, and `style_brief.json`.
4. **Script, Voice-Over & Media Analysis:**
   - Topic-only briefs generate `1. Raw/script.txt`, `script_beats.json`, and locked `Charon` TTS (`generate_voiceover.py`).
   - Raw videos run through `inspect_raw.py` + `analyze_audio.py` to classify Case 1 vs. Case 2 and extract frame-accurate cues.
5. **Timeline, SFX & Asset Assembly:** `timeline.py` builds/adjusts `timeline.json` and emits `src/timeline.generated.ts`; `generate_sfx.py` populates `public/sfx/*.wav`; `record_screen.py` / `fetch_media.py` / `omni_flash.py` populate `public/assets/`.
6. **Remotion Scene Composition:** Modular `src/scenes/*.tsx` components render GPU-composited animations, Roman English copy, SVG vectors, graphs, and `<SfxTrack cues={SFX_CUES} />`.
7. **Fast Render & Verification:** `render_fast.py` renders draft or final MP4s (using transparent VP9 overlay + FFmpeg composite for Case 1 raw videos), runs `ffprobe` checks, and delivers `<Project_Name>_Final.mp4` into `3. Export/`.

---

## 7. Workflow Architecture

```mermaid
flowchart TD
    A["User Input: Topic / Script / Voice-Over / Raw Video"] --> B{"Raw Video?"}
    B -- Yes --> C["scripts/inspect_raw.py"]
    C -->|Case 1: Speech Video| D["analyze_audio.py + Safe-Zone Keyframes"]
    C -->|Case 2: Screen Recording| E["Master Script/VO + scene_timestamps"]
    B -- No --> F["scriptwriting.md + generate_voiceover.py (Charon)"]
    F --> G["scripts/analyze_audio.py"]

    H["Reference URL / Pinterest"] --> I["scripts/fetch_reference.py"]
    I --> J["*_seq_*.jpg + *_motion_burst.jpg + *_dna.json"]
    J --> K["style_brief.json & src/lib/theme.ts"]

    D --> L["scripts/timeline.py (timeline.json -> timeline.generated.ts)"]
    E --> L
    G --> L

    L --> M["scripts/generate_sfx.py (public/sfx/*.wav)"]
    K --> N["Assets: record_screen.py / fetch_media.py / omni_flash.py"]
    M --> O["External Remotion Workspace (src/scenes/*.tsx)"]
    N --> O

    O --> P["scripts/render_fast.py (--mode draft|final / --raw-video)"]
    P --> Q["ffprobe Verification -> 3. Export/<Project>_Final.mp4"]
```

### Repository Directory Layout

```text
Motion Skill/
├── SKILL.md                          # Core Antigravity skill definition & 7-step workflow
├── NOTICE                            # Authorship & proprietary copyright notice
├── README.md                         # Project documentation
├── .gitignore                        # Excludes caches, secrets, node_modules, and user media
├── references/
│   ├── animation-primitives.md       # GPU-friendly entrance/hold/exit text & SVG recipes
│   ├── autonomous-assets.md          # Topic-to-asset sourcing, screenshots, & screen recordings
│   ├── code-motion-engine.md         # Remotion workspace, performance, & rendering rules
│   ├── creative-direction.md         # Roman English rules, visual restraint, & pacing modes
│   ├── omni-flash-integration.md     # Optional Google Omni Flash 1.2 / Imagen & AE notes
│   ├── pinterest-research.md         # Frame-by-frame reference inspection & style_brief.json
│   ├── raw-video-editing.md          # Dual-case (Case 1 Talking vs. Case 2 Screen Recording) guide
│   ├── scene-elements.md             # Element selection matrix & UI/chart building blocks
│   ├── scriptwriting.md              # High-retention script structure & script_beats.json
│   ├── sfx-design.md                 # Animation-to-SFX mapping & audio mixing rules
│   ├── timeline-system.md            # timeline.json & ripple-edit CLI workflow
│   ├── visual-design-system.md       # Theme directions, @remotion/google-fonts, & layouts
│   └── voiceover-generation.md       # Locked Charon TTS config (API & Google AI Studio)
└── scripts/
    ├── analyze_audio.py              # ffprobe/ffmpeg silence, energy peaks, cues, & Whisper
    ├── fetch_media.py                # Image/video download & Pillow/ffprobe validation
    ├── fetch_reference.py            # yt-dlp download, stamped sheets, motion burst, & DNA JSON
    ├── generate_sfx.py               # Pure-Python DSP micro-SFX (.wav) synthesizer
    ├── generate_voiceover.py         # Script cleaner & locked Charon Gemini TTS generator
    ├── init_project.py               # Clean project folder & external Remotion scaffolder
    ├── inspect_raw.py                # Case 1 vs. Case 2 raw video purpose classifier
    ├── omni_flash.py                 # Optional google-genai visual generator & browser fallback
    ├── record_screen.py              # Playwright Chrome/Edge video (.mp4) & full-page capture
    ├── render_fast.py                # Fast Remotion renderer, raw FFmpeg compositor, & ffprobe check
    └── timeline.py                   # Timeline builder, ripple adjuster, SFX attacher, & validator
```

---

## 8. Supported Inputs

| Input Type | Mode Flag (`init_project.py`) | Behavior |
| :--- | :--- | :--- |
| **Topic / Instructions Only** | `--mode topic` | Drafts a 4–6 beat script (`script.txt` + `script_beats.json`), generates locked `Charon` voice-over (unless silent requested), sources visuals/screenshots, and renders synced motion graphics. |
| **Text Script** *(Urdu, Hindi, Roman Urdu, English)* | `--mode script` | Converts key beats to concise Roman English on-screen copy; optionally generates `Charon` voice-over or uses reading-speed pacing (~2.5 words/sec). |
| **Voice-Over Audio** *(Provided or AI-Generated)* | `--mode voiceover` | Uses `analyze_audio.py` as the frame-accurate timing source of truth and mounts `<Audio>` in Remotion. |
| **Talking / Speech Raw Video** *(Case 1)* | `--mode raw_video` | Preserves raw footage & speech, detects topic/energy cue points + face safe zones, and composites transparent overlays + mixed SFX. |
| **Screen Recording + Script/VO** *(Case 2)* | `--mode screen_recording` | Uses script/voice-over as master timeline, mutes raw screen noise, slices/retimes screen video via `ScreenDemo`, and adds `FocusBox` highlights + kinetic scenes. |

---

## 9. Output Structure

Every initialized project separates clean user deliverables from Remotion build files:

```text
<User_Projects_Root>/<Project_Name>/
├── 1. Raw/                           # Original script.txt, script_tts.txt, voiceover.wav, raw_video.mp4
├── 2. Reference/                     # Reference videos, *_keyframes.jpg, *_seq_*.jpg, *_motion_burst.jpg, *_dna.json
├── 3. Export/                        # Final verified deliverable: <Project_Name>_Final.mp4
└── project.json                      # Project manifest (mode, aspect ratio, width, height, fps, workspace path)

~/.gemini/antigravity/scratch/_remotion_workspaces/<Project_Name>/
├── public/
│   ├── assets/                       # Validated screenshots, screen recordings, and images
│   └── sfx/                          # 9 synthesized micro-SFX .wav files
├── src/
│   ├── lib/                          # motion.ts, theme.ts, sfx.tsx, effects.tsx, elements.tsx
│   ├── scenes/                       # Project-specific scene components
│   ├── timeline.generated.ts         # Auto-generated timeline constants & SFX cues
│   ├── Composition.tsx
│   ├── Root.tsx
│   └── index.ts
├── out/                              # draft.mp4 / final.mp4 / overlay.webm
├── timeline.json                     # Master ripple-editable timeline
└── remotion.config.ts
```

---

## 10. Installation Guide

1. **Clone the Private Repository** *(requires authorized access)*:
   ```bash
   git clone https://github.com/<owner>/<repo-name>.git
   cd <repo-name>
   ```
2. **Install Core System Tools:**
   - **Python 3.12+** (`python --version`)
   - **Node.js & npm** (`node --version`, tested on Node v26)
   - **FFmpeg & ffprobe** in `PATH` (`ffmpeg -version`, `ffprobe -version`)
   - **yt-dlp** in `PATH` (`yt-dlp --version`, for downloading reference URLs)
3. **Install Optional Python Packages (as needed):**
   ```bash
   pip install pillow playwright google-genai faster-whisper
   playwright install ffmpeg
   ```
   - `pillow`: Required for reference color-grading analysis, stamped sequential sheets, and `fetch_media.py` image validation.
   - `playwright` + `playwright install ffmpeg`: Required for automated screen recording (`record_screen.py`) using system Chrome or Edge.
   - `google-genai`: Optional for API-based TTS (`generate_voiceover.py`) and visual generation (`omni_flash.py`) when `GEMINI_API_KEY` is set.
   - `faster-whisper`: Optional for `--transcribe` word-level timestamps in `analyze_audio.py`.
4. **Verify Python Scripts:**
   ```bash
   python -m py_compile scripts/*.py
   ```

---

## 11. Google Antigravity Setup

Google Antigravity discovers skills via progressive disclosure from either machine-local global configuration or workspace-level `.agents/` directories:

### Option A: Global Installation (Available in All Workspaces)
Copy the repository contents into `~/.gemini/config/skills/motion-graphics/`:
- **Windows (PowerShell):**
  ```powershell
  $dst = "$env:USERPROFILE\.gemini\config\skills\motion-graphics"
  New-Item -ItemType Directory -Force -Path $dst | Out-Null
  Copy-Item -Path ".\SKILL.md", ".\references", ".\scripts" -Destination $dst -Recurse -Force
  ```
- **macOS / Linux:**
  ```bash
  mkdir -p ~/.gemini/config/skills/motion-graphics
  cp -r SKILL.md references scripts ~/.gemini/config/skills/motion-graphics/
  ```

### Option B: Project-Local Installation
Place the skill folder at `<your-workspace>/.agents/skills/motion-graphics/` (ensure `SKILL.md` is directly inside `motion-graphics/`).

Once installed, Antigravity automatically indexes `SKILL.md` metadata (`name: motion-graphics`) and activates the full workflow whenever you ask to create motion graphics, kinetic typography, animated explainers, visual reels, or raw-video motion-graphic overlays.

---

## 12. Usage Instructions

### Initialize a Project
```bash
python scripts/init_project.py \
  --name "My_Explainer" \
  --root "./projects" \
  --aspect "16:9" \
  --fps 30 \
  --mode "topic"
```

### Classify Raw Video Purpose (Case 1 vs. Case 2)
```bash
python scripts/inspect_raw.py \
  --raw-dir "./projects/My_Explainer/1. Raw" \
  --out "./workspace/raw_analysis.json"
```

### Analyze Reference Frame-by-Frame
```bash
python scripts/fetch_reference.py \
  --url "https://www.youtube.com/watch?v=EXAMPLE" \
  --out "./projects/My_Explainer/2. Reference"
```

### Generate Locked `Charon` Voice-Over
```bash
python scripts/generate_voiceover.py \
  --script "./projects/My_Explainer/1. Raw/script.txt" \
  --out "./projects/My_Explainer/1. Raw/voiceover.wav" \
  --workspace-public "./workspace/public"
```

### Build & Ripple-Adjust Timeline + SFX
```bash
python scripts/timeline.py build --workspace "./workspace" --beats "./workspace/script_beats.json" --fps 30
python scripts/timeline.py adjust --workspace "./workspace" --scene S01 --duration 120
python scripts/timeline.py add-sfx --workspace "./workspace" --scene S02 --offset 10 --name circle_draw
python scripts/timeline.py validate --workspace "./workspace"
```

### Capture Screen Recording or Validate Web Media
```bash
python scripts/record_screen.py --url "https://example.com" --out "./workspace/public/assets" --name "site_demo" --mode video --duration 4.5
python scripts/fetch_media.py --url "https://example.com/photo.jpg" --out "./workspace/public/assets" --name "hero_bg"
```

### Render & Verify Output
```bash
# Standard / Case 2 Screen-Recording Mode:
python scripts/render_fast.py --workspace "./workspace" --mode final --export "./projects/My_Explainer/3. Export/My_Explainer_Final.mp4"

# Case 1 Talking Raw Video Overlay Mode:
python scripts/render_fast.py --workspace "./workspace" --raw-video "./projects/My_Explainer/1. Raw/raw_video.mp4" --mode final --export "./projects/My_Explainer/3. Export/My_Explainer_Final.mp4"
```

---

## 13. Example Workflow

**Goal:** Create a `16:9` motion graphics explainer from a brief instruction: *"Explain why teams switch to automated motion pipelines."*

1. **Initialize:** Run `init_project.py --name AutoMotion --aspect 16:9 --mode topic`.
2. **Script & Voice-Over:** Draft `1. Raw/script.txt` (Pakistani Urdu narration with Roman English callouts) and `script_beats.json`, then run `generate_voiceover.py` to produce `voiceover.wav` (`Charon`).
3. **Analyze & Build Timeline:** Run `analyze_audio.py --audio voiceover.wav --out audio_timeline.json`, then run `timeline.py build` to populate `timeline.json` and `src/timeline.generated.ts`.
4. **Capture Visuals:** Run `record_screen.py` on the product webpage into `public/assets/site_demo.mp4` and synthesize SFX into `public/sfx/` (auto-done by `init_project.py`).
5. **Compose Remotion Scenes:** Install Remotion packages in the external workspace (`npm install remotion @remotion/cli @remotion/media-utils @remotion/google-fonts react react-dom typescript @types/react`), compose scenes using `BentoBox`, `ProgressRing` (`sfx` → `circle_draw`), and `BrowserFrame` + `ScreenDemo` + `<SfxTrack cues={SFX_CUES} />`.
6. **Render:** Run `render_fast.py --mode draft` to preview quickly, ripple-adjust any scene with `timeline.py adjust`, and run `render_fast.py --mode final --export ".../3. Export/AutoMotion_Final.mp4"`.

---

## 14. Configuration and Customization

- **Aspect Ratios & Resolutions:** `init_project.py` supports `--aspect` presets (`16:9`, `9:16`, `1:1`, `4:5`) or any custom `--resolution WxH` and `--fps`.
- **Theme Tokens (`src/lib/theme.ts`):** Four built-in presets (`midnight_saas`, `editorial_light`, `bold_kinetic`, `fintech_data`) customizable via `style_brief.json`.
- **Voice Identity (`references/voiceover-generation.md`):** Locked by default to speaker `Charon` at `Temperature: 0.45` with the Pakistani male Urdu presenter style prompt; overridable via `--speaker` and `--style` in `generate_voiceover.py`.
- **Audio Detection Thresholds (`analyze_audio.py`):** Adjustable `--noise-db` (default `-35dB`) and `--min-silence` (default `0.35s`).
- **SFX Library (`public/sfx/`):** Replace or add custom `.wav` / `.mp3` files into `public/sfx/` and reference them by name in `timeline.py add-sfx` or `<SfxCue name="..." />`.
- **External Workspace Location:** Override `~/.gemini/antigravity/scratch/_remotion_workspaces` with `--external-root` in `init_project.py`.

---

## 15. Dependencies and Requirements

| Dependency | Type | Required / Optional | Purpose |
| :--- | :--- | :--- | :--- |
| **Python 3.12+** | Runtime | Required | Executes all `scripts/*.py` tooling |
| **FFmpeg & ffprobe** | CLI Binary | Required | Audio analysis, silence/scene detection, keyframe sheets, VP9/H.264 compositing, output verification |
| **Node.js & npm** | Runtime | Required for rendering | Runs Remotion CLI & React/TypeScript video rendering |
| **Remotion Packages** | npm (`remotion`, `@remotion/cli`, `@remotion/media-utils`, `@remotion/google-fonts`) | Required per workspace | Code-based motion rendering & Google Fonts |
| **yt-dlp** | CLI Binary | Optional | Downloads reference videos from URLs (`fetch_reference.py`) |
| **Pillow (`PIL`)** | Python Package | Recommended | Reference color-grading telemetry, stamped frame sheets, image validation (`fetch_media.py`) |
| **Playwright + `ffmpeg` helper** | Python Package | Optional | Automated Chrome/Edge screen recording (`record_screen.py`) |
| **google-genai** | Python Package | Optional | Gemini TTS (`generate_voiceover.py`) & visual generation (`omni_flash.py`) via `GEMINI_API_KEY` |
| **faster-whisper** | Python Package | Optional | Local CPU word-level timestamps (`analyze_audio.py --transcribe`) |

---

## 16. Limitations and Known Issues

- **Remotion Dependencies Are Installed Per Workspace:** `init_project.py` scaffolds TypeScript/Remotion source files without running `npm install` automatically; dependencies (`remotion`, `@remotion/cli`, etc.) must be installed in the external workspace before rendering.
- **API TTS & Visual Generation Depend on `GEMINI_API_KEY`:** Without `GEMINI_API_KEY` and `google-genai`, `generate_voiceover.py` and `omni_flash.py` exit with status `2` and hand off to the Google AI Studio / browser workflow.
- **TTS Model Availability:** `generate_voiceover.py` defaults to `gemini-2.5-flash-preview-tts` for API calls while `voiceover-generation.md` documents `gemini-3.8-flash-tts` in the Google AI Studio web UI; use `--model` if your API tier uses a different TTS model ID.
- **Playwright Video Recording Helper:** `record_screen.py --mode video` requires `playwright install ffmpeg` in addition to `pip install playwright` (even when using system Chrome/Edge).
- **8 GB RAM Rendering Constraints:** Complex scenes with CSS `filter: blur()` or `backdrop-filter` slow down headless Chromium significantly; follow the GPU-composited `transform`/`opacity` rules in `references/code-motion-engine.md`.
- **Roman English On-Screen Rule:** By design, Perso-Arabic Urdu and Devanagari Hindi scripts are excluded from on-screen visuals; all rendered text is normalized to Roman English.

---

## 17. Troubleshooting

| Issue | Cause | Solution |
| :--- | :--- | :--- |
| `Error: 'ffmpeg' is not installed or not in PATH.` | FFmpeg/ffprobe missing from system `PATH` | Install FFmpeg and add its `bin/` folder to `PATH`, then restart your terminal. |
| `BrowserContext.new_page: ... ffmpeg-win64.exe` in `record_screen.py` | Playwright's video helper binary not downloaded | Run `playwright install ffmpeg` once. |
| `status: browser_handoff_required` in `generate_voiceover.py` | `GEMINI_API_KEY` is not set | Either export `GEMINI_API_KEY` (and install `google-genai`) or use the generated `1. Raw/script_tts.txt` in Google AI Studio (`Charon`, `Temperature: 0.45`). |
| `Missing SFX file in public/sfx/` in `timeline.py validate` | `init_project.py` ran with `--no-sfx` or custom SFX file missing | Run `python scripts/generate_sfx.py --out "<Workspace>/public/sfx"` or add the custom `.wav`/`.mp3` file. |
| `analyze_audio.py` returns empty cues on a raw video | Raw video has no audio stream (`has_audio: false`) or is ambient | Run `inspect_raw.py`—if it is a screen recording (Case 2), pair it with `script.txt` or `voiceover.wav` as the master timeline. |

---

## 18. Roadmap

- Automated `package.json` template + optional `--install-deps` flag in `init_project.py`.
- Direct Remotion still-frame visual QA helper (`npx remotion still` contact-sheet verification) before final render.
- Background music (BGM) bed mixing with automatic speech-ducking envelopes in `render_fast.py`.
- Word-level kinetic caption preset generator driven directly from `faster-whisper` JSON output.

---

## 19. Author and Creator Attribution

- **Original Creator:** Arslan Rasheed

---

## 20. Copyright Notice

Copyright © 2026 **Arslan Rasheed**. All Rights Reserved.

This project and all associated files (`SKILL.md`, reference guides, Python scripts, and documentation) are **proprietary and confidential**. No open-source or public license is granted. Do not copy, redistribute, publish, or share outside authorized private access without explicit written permission from the Original Creator. See [NOTICE](./NOTICE) for details.
