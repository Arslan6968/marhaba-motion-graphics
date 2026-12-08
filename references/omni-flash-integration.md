# Google Omni Flash 1.2 & Optional Software Integration

## 1. When to Use Google Omni Flash 1.2

Code-based Remotion graphics are the **primary** method. Use **Google Omni Flash 1.2** only as a secondary enhancement when:
- A scene requires complex organic, 3D, or illustrative motion that pure SVG/CSS/Canvas code cannot produce cleanly.
- An AI-generated background loop or visual metaphor significantly elevates the storytelling.

---

## 2. Integration Workflow

### Option A: Automated API Mode (`scripts/omni_flash.py`)
If `GEMINI_API_KEY` is configured in the environment:
```bash
python scripts/omni_flash.py \
  --prompt "<Detailed visual prompt in English>" \
  --out "<External_Workspace>/public/omni_scene_01.mp4" \
  --aspect "16:9"
```
Then composite `omni_scene_01.mp4` inside Remotion using `<OffthreadVideo src={staticFile("omni_scene_01.mp4")} muted />` layered behind Roman English typography and vector callouts.

### Option B: Browser / Interactive Mode
If `GEMINI_API_KEY` is not set:
- Use the `browser` subagent (or ask the user) to generate the clip in Google's web interface and save it into `<External_Workspace>/public/` for Remotion compositing.

---

## 3. Adobe After Effects (Optional)
After Effects is **not required** and the skill never depends on it. If the user explicitly requests an After Effects project, you may additionally generate an ExtendScript (`.jsx`) file inside `3. Export/` alongside the primary Remotion-rendered `.mp4`.
