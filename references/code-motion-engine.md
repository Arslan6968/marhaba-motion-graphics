# Code-Based Motion Graphics Engine (Remotion)

All code-based motion graphics are built and rendered inside the **External Remotion Workspace** (`_remotion_workspaces/<Project_Name>/`) so the user's project folder (`1. Raw`, `2. Reference`, `3. Export`) stays completely clean.

---

## 1. Workspace Setup

`scripts/init_project.py` scaffolds `remotion.config.ts`, `src/index.ts`, `src/Root.tsx`, `src/Composition.tsx`, `src/timeline.generated.ts`, `src/lib/motion.ts`, `src/lib/theme.ts`, `src/lib/sfx.tsx`, `src/lib/effects.tsx`, `src/lib/elements.tsx`, `public/assets/`, and `public/sfx/`. Inside `<External_Workspace>/<Project_Name>/`:
1. If `node_modules` / `package.json` is not installed yet, initialize and install dependencies:
   ```bash
   npm init -y
   npm install remotion @remotion/cli @remotion/media-utils @remotion/google-fonts react react-dom typescript @types/react
   ```
2. Ensure `public/` holds:
   - `voiceover.<ext>` (copied from `1. Raw/` in Voice-over mode)
   - `public/assets/*` (screenshots, screen recordings, and images gathered via `browser` / `fetch_media.py` / `omni_flash.py`)

---

## 2. Resolution & Aspect Ratio Standards

Use the user's exact resolution if provided. Otherwise use these defaults:
- **16:9 (YouTube / Landscape):** `1920 x 1080` @ `30 fps`
- **9:16 (Shorts / Reels / TikTok):** `1080 x 1920` @ `30 fps`
- **1:1 (Square Social):** `1080 x 1080` @ `30 fps`
- **4:5 (Instagram Feed):** `1080 x 1350` @ `30 fps`

---

## 3. Composition, Design System & Animation Rules

In `src/Composition.tsx`:
- Wrap scenes in `<AbsoluteFill>` and `<Sequence from={startFrame} durationInFrames={duration}>`.
- **Timeline & SFX Sync:** Bind scenes to `SCENES` and `SFX_CUES` from `src/timeline.generated.ts` (managed via `scripts/timeline.py`) and mount `<SfxTrack cues={SFX_CUES} />` from `src/lib/sfx.tsx` (or pass `sfx` on `BentoBox`, `ProgressRing`, `BrowserFrame`, `FocusBox`, `CursorPointer`).
- **Theme & Effects:** Apply `ThemeTokens` from `src/lib/theme.ts` and backdrops from `src/lib/effects.tsx` (`GradientBackdrop`, `GridOverlay`, `GlowOrb`). Load chosen Google Fonts cleanly via `@remotion/google-fonts`.
- **Scene Elements:** Use `BentoBox`, `StatCard`, `BarGraph`, `ProgressRing`, `BrowserFrame`, `PhoneFrame`, and `MediaCard` from `src/lib/elements.tsx` plus custom animated SVGs (`drawStroke`).
- **Mandatory Animation Rule:** Use [animation-primitives.md](./animation-primitives.md) and `src/lib/motion.ts` (`popIn`, `popOut`, `slideIn`, `slideOut`, `fadeInOut`, `drawStroke`) so **every** element enters, holds with subtle motion, and exits smoothly.
- **Voice-Over Mode:** Always include `<Audio src={staticFile("voiceover.<ext>")} />` when a voice-over was provided.
- **Raw Video Overlay Mode:** Keep `<AbsoluteFill style={{ backgroundColor: "transparent" }}>` transparent and composite over the raw video via `scripts/render_fast.py --raw-video ...`.

---

## 4. Lightweight & Fast Rendering Rules (8 GB RAM Safe)

To keep renders fast and memory-light:
1. **Animate GPU-composited properties only:** Use `transform` (`translate3d`, `scale`, `rotate`), `opacity`, `clipPath`, and SVG `strokeDashoffset`.
2. **Avoid heavy per-frame CSS filters:** Never animate `filter: blur(...)`, `backdrop-filter`, or huge multi-layered `box-shadow`s—they force slow CPU software rasterization in headless Chromium.
3. **Keep DOM lean:** Render only active scenes inside `<Sequence>` blocks and avoid hundreds of off-screen SVG nodes.
4. **Use `scripts/render_fast.py`:**
   - **Draft preview:** `--mode draft` (`--scale=0.5 --x264-preset=ultrafast`)
   - **Final standard render:** `--mode final` (`--x264-preset=veryfast --crf=20 --concurrency=2`)
   - **Raw video overlay render:** `--raw-video "<Project_Dir>/1. Raw/raw_video.mp4"` (renders transparent VP9 overlay + fast FFmpeg composite, mixing any overlay SFX with raw speech via `amix` `normalize=0`)
5. Verify output with `ffprobe` (handled automatically by `render_fast.py`) and deliver to `<Project_Dir>/3. Export/<Project_Name>_Final.mp4`.
