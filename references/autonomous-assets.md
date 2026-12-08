# Topic-to-Video & Autonomous Asset Sourcing

When the user provides **only a Topic** (or a short **Script** without media files), act like a full creative studio: write a tight script (if needed), plan visual beats, and **autonomously capture screenshots, screen recordings, and images** for each scene.

---

## 1. Topic-Only Workflow (No Script Provided)

If the user gives only a **topic** (e.g. *"Make a 20s explainer on Gemini Student Free Plan"*):
1. **Draft a Punchy Script:** Write 4–6 concise beats (~15–45 seconds total depending on format), structured as:
   - **Beat 1 (Hook):** Bold curiosity gap or outcome.
   - **Beat 2–4 (Value / Proof / Steps):** Stats, live product/website proof, or 1-2-3 steps.
   - **Beat 5 (CTA / Takeaway):** Clear action or closing punchline.
2. Save the script to `<Project_Dir>/1. Raw/script.txt` (and generate `Charon` voice-over per [voiceover-generation.md](./voiceover-generation.md) if the user wants voice-over, or pace as kinetic typography + visual scenes).
3. Distill on-screen copy to **strictly Roman English** (2–6 words per visual beat).

---

## 2. Real Visuals First Rule (Never Fake Real UIs)

When a script mentions a **real YouTube channel** (e.g., *"Subscribe to our channel"*), **website**, **GitHub repo**, **dashboard**, or **app**:
- **DO NOT** draw a generic dummy rectangle with fake text!
- **ALWAYS** capture the **actual live page or specific UI element** (`record_screen.py --mode element --selector ...` or `--clip ...`, or `browser` subagent screenshot) into `public/assets/`, wrap it in `BrowserFrame` / `PhoneFrame` / `MediaCard`, and animate `CursorPointer` + `FocusBox` directly over the real screenshot (e.g., clicking the real channel's Subscribe button)!

### Asset Plan per Scene

Before coding scenes, map every beat to real visual assets stored in `<External_Workspace>/<Project_Name>/public/assets/`:
- **Channel / Website / Tool Mentioned?** → Targeted **real UI screenshot** (`record_screen.py --mode element`) or **live screen recording** (`--mode video`).
- **Real-World Action, Place, Tech, or Lifestyle Scene?** → Search & download a **real internet B-roll video** via `scripts/fetch_broll.py` (trimmed to `3–6s` muted `.mp4`), or verified high-res image via `scripts/fetch_media.py`.
- **Abstract / Editorial Metaphor?** → Custom illustration via `image-generator` subagent / `scripts/omni_flash.py` or animated SVGs.
- **Numbers / Comparisons / Lists?** → Animated `BarGraph`, `ProgressRing`, `StatCard`, or `BentoBox` in Remotion.

---

## 3. Capturing Targeted Screenshots & Screen Recordings (`scripts/record_screen.py`)

```bash
# 1. Targeted element screenshot (e.g. real YouTube channel header/subscribe bar, pricing card):
python scripts/record_screen.py \
  --url "https://www.youtube.com/@aiwitharslan.1" \
  --out "<External_Workspace>/<Project_Name>/public/assets" \
  --name "channel_subscribe_real" \
  --mode element \
  --selector "#channel-header"

# 2. Real .mp4 screen recording (scroll/click/type):
python scripts/record_screen.py \
  --url "https://example.com" \
  --out "<External_Workspace>/<Project_Name>/public/assets" \
  --name "site_demo" \
  --mode video \
  --duration 4.5 \
  --scroll-px 900

# 3. Full-page 2x screenshot for crisp 60fps simulated scrolling in <ScreenDemo>:
python scripts/record_screen.py \
  --url "https://example.com" \
  --out "<External_Workspace>/<Project_Name>/public/assets" \
  --name "site_fullpage" \
  --mode fullpage
```

---

## 4. Finding & Downloading Internet B-Roll Videos (`scripts/fetch_broll.py`)

When the script/voice-over calls for real video footage (coding, city skyline, AI robotics, workspace, server room, etc.):
```bash
python scripts/fetch_broll.py \
  --query "futuristic ai data center dark technology" \
  --out "<External_Workspace>/<Project_Name>/public/assets" \
  --name "broll_datacenter" \
  --start 2.0 \
  --duration 5.0
```
`fetch_broll.py` searches via `yt-dlp`, downloads a clean HD video, trims a muted `3–6s` H.264 `.mp4` clip, verifies resolution via `ffprobe`, and prints the `staticFile("assets/...")` path ready for `<MediaCard mediaType="video" />` or `<OffthreadVideo muted />`.

---

## 5. Sourcing & Validating Direct Images & Videos (`scripts/fetch_media.py`)

When downloading images found via `search_web`:
```bash
python scripts/fetch_media.py \
  --url "<DIRECT_IMAGE_URL>" \
  --out "<External_Workspace>/<Project_Name>/public/assets" \
  --name "hero_photo"
```
`fetch_media.py` automatically:
- Verifies the response is a real image (rejects HTML error pages or broken links).
- Checks dimensions via Pillow (rejects tiny `< 300px` thumbnails by default, configurable via `--min-width`).
- Outputs the saved path and `staticFile("assets/...")` identifier so you can mount `<Img src={staticFile("assets/hero_photo.jpg")} />` inside `MediaCard` safely.
