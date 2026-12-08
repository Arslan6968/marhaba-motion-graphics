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

## 2. Asset Plan per Scene

Before coding scenes, map every beat to real visual assets stored in `<External_Workspace>/<Project_Name>/public/assets/`:
- **Product / Website / Dashboard Mentioned?** → Capture a **live screenshot** or **screen recording** via the `browser` subagent!
- **Real-World Person, Object, Place, or Concept?** → Source a verified high-resolution **photo/image** via `search_web` + `scripts/fetch_media.py`.
- **Abstract / Editorial Metaphor?** → Generate a custom illustration via `image-generator` subagent or `scripts/omni_flash.py` (or build custom animated SVGs).
- **Numbers / Comparisons / Lists?** → Build animated `BarGraph`, `ProgressRing`, `StatCard`, or `BentoBox` in Remotion.

---

## 3. Capturing Live Website Screenshots & Screen Recordings

### Option A: Automated Screen Recording (`scripts/record_screen.py`)
When `playwright` is installed, record a live `.mp4` screen recording (scroll, hover, click, type) or full-page 2× `.png` directly into `public/assets/`:
```bash
# Real .mp4 screen recording (uses system Chrome/Edge automatically):
python scripts/record_screen.py \
  --url "https://example.com" \
  --out "<External_Workspace>/<Project_Name>/public/assets" \
  --name "site_demo" \
  --mode video \
  --duration 4.5 \
  --scroll-px 900

# Or full-page 2x screenshot for crisp 60fps simulated scrolling in <ScreenDemo>:
python scripts/record_screen.py \
  --url "https://example.com" \
  --out "<External_Workspace>/<Project_Name>/public/assets" \
  --name "site_fullpage" \
  --mode fullpage
```

### Option B: Browser Subagent + `<ScreenDemo>` 60fps Simulation
If `playwright` is not installed (or login/interactive inspection is needed):
1. Use the `browser` subagent to navigate to the URL, dismiss popups, and capture high-res `.png` screenshots into `public/assets/`.
2. Wrap the asset inside `<BrowserFrame>` or `<PhoneFrame>` using `<ScreenDemo>` + `cursorPoints` (for smooth 60fps scrolling, section zoom, and animated cursor click ripples) or `<ScreenDemo mediaType="video" src={staticFile("assets/site_demo.mp4")} />` for real `.mp4` clips!

---

## 4. Sourcing & Validating Web Images (`scripts/fetch_media.py`)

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
