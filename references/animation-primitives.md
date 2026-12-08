# Pro Animation Primitives (Text & Vector)

Every graphic element (headline, badge, card, icon, shape) **must** have an intentional **Entrance + Hold/Micro-motion + Exit** lifecycle. Static, un-animated graphics are never acceptable.

All animations **must** use GPU-composited properties only (`transform`, `opacity`, `clipPath`, `strokeDashoffset`) to keep rendering fast and 8 GB RAM safe.

---

## 1. Core Entrance & Exit Primitives (`src/lib/motion.ts`)

`init_project.py` scaffolds `src/lib/motion.ts` with these reusable helpers:

| Primitive | Effect | Best Used For |
| :--- | :--- | :--- |
| `popIn(frame, fps, delay)` | Spring overshoot (`scale: 0.78 -> 1.04 -> 1`) + `opacity` | Badges, hook headlines, stat numbers, icons |
| `popOut(frame, fps, startOut)` | Smooth shrink (`scale: 1 -> 0.82`) + `opacity: 1 -> 0` | Clean exits before scene cuts |
| `fadeInOut(frame, duration, fadeInFrames, fadeOutFrames)` | Clamped `opacity` fade in and out | Subtle callouts, background layers, lower-thirds |
| `slideIn(frame, fps, direction, distance, delay)` | Spring slide from `up` / `down` / `left` / `right` + `opacity` | Cards, lower-thirds, bullet points, step lists |
| `slideOut(frame, fps, direction, distance, startOut)` | Accelerated exit slide + `opacity: 1 -> 0` | Directional scene transitions |
| `wipeReveal(frame, start, end, direction)` | `clipPath: inset(...)` reveal | Editorial headlines, divider bars, highlight sweeps |

---

## 2. Text Animation Patterns

### A. Staggered Word-by-Word Kinetic Pop
Split short Roman English phrases (2–6 words) so each word pops in 3–4 frames apart:
```tsx
{words.map((word, i) => {
  const anim = popIn(frame, fps, i * 3);
  return (
    <span
      key={i}
      style={{
        display: "inline-block",
        marginRight: 14,
        opacity: anim.opacity,
        transform: `scale(${anim.scale}) translateY(${anim.y}px)`,
      }}
    >
      {word}
    </span>
  );
})}
```

### B. Masked Line-Up Reveal (Editorial)
Wrap text in `overflow: "hidden"` and animate `translateY(110% -> 0%)` using `spring()`:
```tsx
<div style={{ overflow: "hidden" }}>
  <div style={{ transform: `translateY(${(1 - progress) * 110}%)` }}>
    {headline}
  </div>
</div>
```

### C. Animated Number Counter
For stats, percentages, and prices:
```tsx
const value = Math.round(
  interpolate(frame, [0, 28], [0, targetNumber], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.out(Easing.cubic),
  })
);
```

### D. Highlight-Box Sweep
Animate an accent rectangle's `scaleX(0 -> 1)` with `transformOrigin: "left center"` behind a key Roman English word.

---

## 3. Vector (SVG) Animation Patterns

### A. SVG Line / Icon Draw-On (`strokeDashoffset`)
Measure or set `pathLength={1}` on `<path>`, `<circle>`, `<rect>`, or `<line>`:
```tsx
const draw = interpolate(frame, [0, 24], [1, 0], {
  extrapolateLeft: "clamp",
  extrapolateRight: "clamp",
  easing: Easing.out(Easing.cubic),
});

<path
  d="M10 50 L45 85 L95 20"
  pathLength={1}
  strokeDasharray={1}
  strokeDashoffset={draw}
  strokeWidth={6}
  strokeLinecap="round"
  fill="none"
/>
```

### B. Animated Progress Ring
Use `<circle r={R} strokeDasharray={C} strokeDashoffset={C * (1 - pct * progress)} />` where `C = 2 * Math.PI * R`.

### C. Growing Bar / Comparison Chart
Animate `transform: scaleY(progress)` with `transformOrigin: "bottom"` (or `scaleX` from `"left"`) — never animate layout `height`/`width` if `transform` works, as `transform` is faster.

### D. Subtle Ambient Hold Motion
During 1–3s hold phases, apply gentle breathing (`Math.sin(frame / 18) * 3` px `translateY`) to floating badges or vector accents so the frame never feels frozen.
