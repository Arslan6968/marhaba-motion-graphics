# Scene Elements Library (Boxes, Graphs, Vectors, Images & UI Mockups)

Use these modular building blocks (`src/lib/elements.tsx`) to compose original scenes matched to each script beat. Never build a whole video from plain text alone when a chart, UI mockup, vector diagram, or media card communicates better.

---

## 1. Scene-to-Element Selection Matrix

| Script / Topic Beat | Recommended Elements | Animation Combo |
| :--- | :--- | :--- |
| **Hook / Big Claim** | Hero Kinetic Typography + Gradient Text + `GlowOrb` | `popIn` word stagger + ambient float + `popOut` |
| **Website / Tool / App Demo** | `BrowserFrame` (`16:9`) or `PhoneFrame` (`9:16`) + Screenshot/Recording | `slideIn("up")` + slow Ken Burns zoom + cursor highlight ring |
| **Numbers / Growth / Stats** | `StatCard` + `BarGraph` or `LineGraph` | Counter roll-up + staggered `scaleY` bars / `drawStroke` line |
| **Percentage / Completion** | `ProgressRing` + `BentoBox` | Animated SVG `strokeDashoffset` arc + tabular counter |
| **Feature Breakdown (2–4 items)** | `BentoBox` grid + custom SVG icons | Staggered `popIn` (`delay = idx * 5`) + icon `drawStroke` |
| **Workflow / Step-by-Step** | Numbered nodes + SVG `drawStroke` connecting arrows | Sequential `slideIn` + line draw-on |
| **Subscribe / Channel CTA** | Real channel screenshot (`record_screen.py --mode element`) + `CursorPointer` | `popIn` card + animated `CursorPointer` click + `click` SFX |
| **Real-World Scene / B-Roll** | Internet B-Roll video (`fetch_broll.py`) inside `MediaCard` (`mediaType="video"`) | `popIn` / `wipeReveal` + Roman English overlay pill |
| **Real-World Context / Image** | `MediaCard` (`<Img>`) + `CalloutPill` | `wipeReveal` / zoom-in + lower-third pill |
| **Code / CLI / Prompt** | `TypewriterText` / `TerminalCard` (dark surface + macOS dots + monospace text) | `popIn` + character typing + `text_type` SFX |

---

## 2. Available Scaffolded Components (`src/lib/elements.tsx`)

`init_project.py` scaffolds lightweight, customizable components using `ThemeTokens`:

1. **`BentoBox`:** Rounded surface container with `1px` border, optional accent header/eyebrow, and built-in `popIn` / `slideIn` motion.
2. **`StatCard`:** Displays a large animated KPI number (`tabular-nums`), unit/prefix, and concise Roman English label.
3. **`BarGraph`:** Accepts `data: { label: string; value: number }[]`, animates each bar's height smoothly with staggered spring timing, and renders clean axis labels.
4. **`ProgressRing`:** Animated circular SVG progress gauge with centered percentage counter.
5. **`BrowserFrame`:** macOS-style browser window chrome (traffic-light dots + URL bar + crisp frame) wrapping screenshots, `<ScreenDemo>`, or `<OffthreadVideo>` screen recordings.
6. **`PhoneFrame`:** Sleek mobile bezel for vertical app/website captures and `9:16` demos.
7. **`MediaCard`:** Framed image or video container (`mediaType="image" | "video"`) with optional caption badge and smooth entrance/zoom.
8. **`ScreenDemo` & `CursorPointer`:** Smooth 60fps scroll/zoom simulator for tall/full-page captures (`scrollDistance`, `zoomTarget`) or real `.mp4` screen recordings (`mediaType="video"`), with an animated SVG cursor and click ripple (`cursorPoints`).

---

## 3. Custom Vectors & Diagrams (SVG Rules)

When a scene calls for a custom diagram, flowchart, or icon:
- Build crisp inline `<svg viewBox="0 0 W H">` elements directly in the scene file.
- Use `pathLength={1}`, `strokeDasharray={1}`, and `drawStroke(frame, start, dur)` from `src/lib/motion.ts` so every arrow, underline, check, or line graph **draws onto the screen** rather than appearing statically.
- Keep stroke widths consistent (`3–6px`), `strokeLinecap="round"`, and match `theme.accent` / `theme.textPrimary`.
