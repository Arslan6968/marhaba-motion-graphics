"""Initialize a clean Motion Graphics project and its external Remotion workspace."""

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

ASPECT_DEFAULTS = {
    "16:9": (1920, 1080),
    "9:16": (1080, 1920),
    "1:1": (1080, 1080),
    "4:5": (1080, 1350),
}

PROJECT_MODES = ("topic", "script", "voiceover", "raw_video", "screen_recording")

THEME_TS = '''export interface ThemeTokens {
  bg: string;
  surface: string;
  surfaceBorder: string;
  textPrimary: string;
  textMuted: string;
  accent: string;
  accentSecondary: string;
  fontDisplay: string;
  fontBody: string;
  fontMono: string;
}

export const THEME_PRESETS: Record<string, ThemeTokens> = {
  midnight_saas: {
    bg: "#0B0E14",
    surface: "#131924",
    surfaceBorder: "rgba(255, 255, 255, 0.12)",
    textPrimary: "#F8FAFC",
    textMuted: "#94A3B8",
    accent: "#22D3EE",
    accentSecondary: "#818CF8",
    fontDisplay: "Space Grotesk, Inter, system-ui, sans-serif",
    fontBody: "Inter, system-ui, sans-serif",
    fontMono: "JetBrains Mono, monospace",
  },
  editorial_light: {
    bg: "#F7F5F0",
    surface: "#FFFFFF",
    surfaceBorder: "rgba(17, 24, 39, 0.10)",
    textPrimary: "#111827",
    textMuted: "#4B5563",
    accent: "#E11D48",
    accentSecondary: "#0D9488",
    fontDisplay: "Syne, Georgia, serif",
    fontBody: "Plus Jakarta Sans, system-ui, sans-serif",
    fontMono: "JetBrains Mono, monospace",
  },
  bold_kinetic: {
    bg: "#050505",
    surface: "#141414",
    surfaceBorder: "rgba(255, 255, 255, 0.14)",
    textPrimary: "#FFFFFF",
    textMuted: "#A1A1AA",
    accent: "#D9F99D",
    accentSecondary: "#F59E0B",
    fontDisplay: "Montserrat, system-ui, sans-serif",
    fontBody: "DM Sans, system-ui, sans-serif",
    fontMono: "JetBrains Mono, monospace",
  },
  fintech_data: {
    bg: "#0A1628",
    surface: "#11223D",
    surfaceBorder: "rgba(148, 163, 184, 0.18)",
    textPrimary: "#F1F5F9",
    textMuted: "#94A3B8",
    accent: "#34D399",
    accentSecondary: "#FBBF24",
    fontDisplay: "Space Grotesk, system-ui, sans-serif",
    fontBody: "Inter, system-ui, sans-serif",
    fontMono: "JetBrains Mono, monospace",
  },
};

export const DEFAULT_THEME: ThemeTokens = THEME_PRESETS.midnight_saas;
'''

EFFECTS_TSX = '''import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";

export const GridOverlay: React.FC<{
  color?: string;
  size?: number;
  opacity?: number;
}> = ({ color = "rgba(255,255,255,0.06)", size = 64, opacity = 1 }) => (
  <AbsoluteFill
    style={{
      opacity,
      backgroundImage: `linear-gradient(${color} 1px, transparent 1px), linear-gradient(90deg, ${color} 1px, transparent 1px)`,
      backgroundSize: `${size}px ${size}px`,
      pointerEvents: "none",
    }}
  />
);

export const GlowOrb: React.FC<{
  color: string;
  size?: number;
  x?: string;
  y?: string;
  opacity?: number;
}> = ({ color, size = 680, x = "50%", y = "35%", opacity = 0.28 }) => {
  const frame = useCurrentFrame();
  const dx = Math.sin(frame / 45) * 24;
  const dy = Math.cos(frame / 55) * 18;
  const scale = 1 + Math.sin(frame / 60) * 0.06;

  return (
    <div
      style={{
        position: "absolute",
        left: x,
        top: y,
        width: size,
        height: size,
        marginLeft: -size / 2,
        marginTop: -size / 2,
        borderRadius: "50%",
        opacity,
        background: `radial-gradient(circle, ${color} 0%, transparent 70%)`,
        transform: `translate3d(${dx}px, ${dy}px, 0) scale(${scale})`,
        pointerEvents: "none",
      }}
    />
  );
};

export const GradientBackdrop: React.FC<{
  bg: string;
  accent: string;
  accentSecondary: string;
  showGrid?: boolean;
}> = ({ bg, accent, accentSecondary, showGrid = true }) => (
  <AbsoluteFill style={{ backgroundColor: bg, overflow: "hidden" }}>
    <GlowOrb color={accent} size={760} x="22%" y="25%" opacity={0.22} />
    <GlowOrb color={accentSecondary} size={680} x="82%" y="78%" opacity={0.18} />
    {showGrid ? <GridOverlay /> : null}
  </AbsoluteFill>
);
'''

ELEMENTS_TSX = '''import React from "react";
import { Easing, Img, OffthreadVideo, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { popIn, slideIn } from "./motion";
import { SfxBurst, SfxCue, SfxName } from "./sfx";
import { DEFAULT_THEME, ThemeTokens } from "./theme";

export const BentoBox: React.FC<{
  children: React.ReactNode;
  delay?: number;
  exitFrame?: number;
  sfx?: boolean | SfxName;
  theme?: ThemeTokens;
  style?: React.CSSProperties;
}> = ({ children, delay = 0, exitFrame, sfx = true, theme = DEFAULT_THEME, style }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const anim = popIn(frame, fps, delay);
  const exitOpacity = exitFrame !== undefined ? interpolate(frame, [exitFrame, exitFrame + 8], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }) : 1;
  const exitScale = exitFrame !== undefined ? interpolate(frame, [exitFrame, exitFrame + 8], [1, 0.86], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }) : 1;
  const sfxName: SfxName | null = sfx === true ? "box_in" : sfx || null;

  return (
    <div
      style={{
        backgroundColor: theme.surface,
        border: `1px solid ${theme.surfaceBorder}`,
        borderRadius: 24,
        padding: 32,
        boxShadow: "0 20px 50px rgba(0, 0, 0, 0.30)",
        opacity: anim.opacity * exitOpacity,
        transform: `scale(${anim.scale * exitScale}) translateY(${anim.y}px)`,
        ...style,
      }}
    >
      {sfxName ? <SfxCue name={sfxName} from={delay} volume={0.26} /> : null}
      {sfx && exitFrame !== undefined ? <SfxCue name="box_out" from={exitFrame} volume={0.20} /> : null}
      {children}
    </div>
  );
};

export const StatCard: React.FC<{
  label: string;
  value: number;
  prefix?: string;
  suffix?: string;
  delay?: number;
  sfx?: boolean;
  theme?: ThemeTokens;
}> = ({ label, value, prefix = "", suffix = "", delay = 0, sfx = true, theme = DEFAULT_THEME }) => {
  const frame = useCurrentFrame();
  const f = Math.max(0, frame - delay);
  const count = Math.round(
    interpolate(f, [0, 28], [0, value], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
      easing: Easing.out(Easing.cubic),
    })
  );

  return (
    <BentoBox delay={delay} sfx={sfx ? "box_in" : false} theme={theme}>
      {sfx ? <SfxBurst name="count_tick" from={delay + 3} count={5} everyFrames={4} volume={0.16} /> : null}
      <div
        style={{
          fontFamily: theme.fontBody,
          fontSize: 22,
          color: theme.textMuted,
          marginBottom: 10,
          textTransform: "uppercase",
          letterSpacing: "0.08em",
        }}
      >
        {label}
      </div>
      <div
        style={{
          fontFamily: theme.fontDisplay,
          fontSize: 72,
          fontWeight: 800,
          color: theme.accent,
          fontVariantNumeric: "tabular-nums",
          lineHeight: 1.05,
        }}
      >
        {prefix}
        {count.toLocaleString()}
        {suffix}
      </div>
    </BentoBox>
  );
};

export const BarGraph: React.FC<{
  data: { label: string; value: number }[];
  height?: number;
  delay?: number;
  sfx?: boolean | SfxName;
  theme?: ThemeTokens;
}> = ({ data, height = 280, delay = 0, sfx = true, theme = DEFAULT_THEME }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const maxVal = Math.max(1, ...data.map((d) => d.value));
  const sfxName: SfxName | null = sfx === true ? "graph_up" : sfx || null;

  return (
    <div style={{ display: "flex", alignItems: "flex-end", gap: 24, height }}>
      {sfxName ? <SfxCue name={sfxName} from={delay} volume={0.26} /> : null}
      {data.map((item, idx) => {
        const progress = spring({
          frame: Math.max(0, frame - delay - idx * 4),
          fps,
          config: { damping: 14, stiffness: 140 },
        });
        const barH = (item.value / maxVal) * (height - 64);
        return (
          <div key={item.label} style={{ flex: 1, display: "flex", flexDirection: "column", alignItems: "center", gap: 10 }}>
            <div style={{ fontFamily: theme.fontMono, fontSize: 20, color: theme.textPrimary, opacity: progress }}>
              {Math.round(item.value * progress)}
            </div>
            <div
              style={{
                width: "100%",
                height: barH,
                borderRadius: 12,
                background: `linear-gradient(180deg, ${theme.accent} 0%, ${theme.accentSecondary} 100%)`,
                transformOrigin: "bottom",
                transform: `scaleY(${progress})`,
              }}
            />
            <div style={{ fontFamily: theme.fontBody, fontSize: 20, color: theme.textMuted }}>{item.label}</div>
          </div>
        );
      })}
    </div>
  );
};

export const ProgressRing: React.FC<{
  percent: number;
  size?: number;
  strokeWidth?: number;
  label?: string;
  delay?: number;
  sfx?: boolean | SfxName;
  theme?: ThemeTokens;
}> = ({ percent, size = 220, strokeWidth = 18, label, delay = 0, sfx = true, theme = DEFAULT_THEME }) => {
  const frame = useCurrentFrame();
  const f = Math.max(0, frame - delay);
  const progress = interpolate(f, [0, 30], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.out(Easing.cubic),
  });
  const radius = (size - strokeWidth) / 2;
  const circumference = 2 * Math.PI * radius;
  const offset = circumference * (1 - (percent / 100) * progress);
  const sfxName: SfxName | null = sfx === true ? "circle_draw" : sfx || null;

  return (
    <div style={{ position: "relative", width: size, height: size, display: "flex", alignItems: "center", justifyContent: "center" }}>
      {sfxName ? <SfxCue name={sfxName} from={delay} volume={0.28} /> : null}
      <svg width={size} height={size} style={{ transform: "rotate(-90deg)" }}>
        <circle cx={size / 2} cy={size / 2} r={radius} stroke={theme.surfaceBorder} strokeWidth={strokeWidth} fill="none" />
        <circle
          cx={size / 2}
          cy={size / 2}
          r={radius}
          stroke={theme.accent}
          strokeWidth={strokeWidth}
          strokeLinecap="round"
          strokeDasharray={circumference}
          strokeDashoffset={offset}
          fill="none"
        />
      </svg>
      <div style={{ position: "absolute", textAlign: "center" }}>
        <div style={{ fontFamily: theme.fontDisplay, fontSize: 44, fontWeight: 800, color: theme.textPrimary, fontVariantNumeric: "tabular-nums" }}>
          {Math.round(percent * progress)}%
        </div>
        {label ? <div style={{ fontFamily: theme.fontBody, fontSize: 18, color: theme.textMuted }}>{label}</div> : null}
      </div>
    </div>
  );
};

export const BrowserFrame: React.FC<{
  url?: string;
  children: React.ReactNode;
  delay?: number;
  sfx?: boolean | SfxName;
  theme?: ThemeTokens;
  style?: React.CSSProperties;
}> = ({ url = "https://example.com", children, delay = 0, sfx = true, theme = DEFAULT_THEME, style }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const anim = slideIn(frame, fps, "up", 56, delay);
  const sfxName: SfxName | null = sfx === true ? "whoosh_in" : sfx || null;

  return (
    <div
      style={{
        backgroundColor: theme.surface,
        border: `1px solid ${theme.surfaceBorder}`,
        borderRadius: 22,
        overflow: "hidden",
        boxShadow: "0 28px 70px rgba(0, 0, 0, 0.45)",
        opacity: anim.opacity,
        transform: `translate3d(${anim.x}px, ${anim.y}px, 0)`,
        ...style,
      }}
    >
      {sfxName ? <SfxCue name={sfxName} from={delay} volume={0.25} /> : null}
      <div
        style={{
          height: 46,
          padding: "0 18px",
          display: "flex",
          alignItems: "center",
          gap: 10,
          borderBottom: `1px solid ${theme.surfaceBorder}`,
          backgroundColor: "rgba(0, 0, 0, 0.25)",
        }}
      >
        <span style={{ width: 12, height: 12, borderRadius: "50%", backgroundColor: "#EF4444" }} />
        <span style={{ width: 12, height: 12, borderRadius: "50%", backgroundColor: "#F59E0B" }} />
        <span style={{ width: 12, height: 12, borderRadius: "50%", backgroundColor: "#10B981" }} />
        <div
          style={{
            marginLeft: 14,
            flex: 1,
            backgroundColor: "rgba(255, 255, 255, 0.06)",
            borderRadius: 8,
            padding: "5px 14px",
            fontFamily: theme.fontMono,
            fontSize: 15,
            color: theme.textMuted,
          }}
        >
          {url}
        </div>
      </div>
      <div style={{ position: "relative", overflow: "hidden" }}>{children}</div>
    </div>
  );
};

export const PhoneFrame: React.FC<{
  children: React.ReactNode;
  delay?: number;
  theme?: ThemeTokens;
  style?: React.CSSProperties;
}> = ({ children, delay = 0, theme = DEFAULT_THEME, style }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const anim = popIn(frame, fps, delay);

  return (
    <div
      style={{
        backgroundColor: "#0F172A",
        border: `6px solid ${theme.surfaceBorder}`,
        borderRadius: 42,
        padding: 12,
        boxShadow: "0 28px 70px rgba(0, 0, 0, 0.5)",
        overflow: "hidden",
        opacity: anim.opacity,
        transform: `scale(${anim.scale}) translateY(${anim.y}px)`,
        ...style,
      }}
    >
      <div style={{ borderRadius: 30, overflow: "hidden", position: "relative" }}>{children}</div>
    </div>
  );
};

export const MediaCard: React.FC<{
  src: string;
  mediaType?: "image" | "video";
  caption?: string;
  zoom?: boolean;
  delay?: number;
  theme?: ThemeTokens;
  style?: React.CSSProperties;
}> = ({ src, mediaType = "image", caption, zoom = true, delay = 0, theme = DEFAULT_THEME, style }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const anim = popIn(frame, fps, delay);
  const kenBurns = zoom ? interpolate(frame, [0, 120], [1, 1.08], { extrapolateRight: "clamp" }) : 1;

  return (
    <div
      style={{
        position: "relative",
        borderRadius: 22,
        overflow: "hidden",
        border: `1px solid ${theme.surfaceBorder}`,
        boxShadow: "0 24px 60px rgba(0, 0, 0, 0.4)",
        opacity: anim.opacity,
        transform: `scale(${anim.scale}) translateY(${anim.y}px)`,
        ...style,
      }}
    >
      {mediaType === "video" ? (
        <OffthreadVideo src={src} muted style={{ width: "100%", height: "100%", objectFit: "cover" }} />
      ) : (
        <Img src={src} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${kenBurns})` }} />
      )}
      {caption ? (
        <div
          style={{
            position: "absolute",
            left: 18,
            bottom: 18,
            padding: "8px 16px",
            borderRadius: 10,
            backgroundColor: "rgba(11, 14, 20, 0.85)",
            color: theme.textPrimary,
            fontFamily: theme.fontBody,
            fontSize: 20,
            fontWeight: 600,
          }}
        >
          {caption}
        </div>
      ) : null}
    </div>
  );
};

export const CursorPointer: React.FC<{
  points: { frame: number; x: number; y: number; click?: boolean }[];
  accentColor?: string;
  sfx?: boolean;
}> = ({ points, accentColor = "#22D3EE", sfx = true }) => {
  const frame = useCurrentFrame();
  if (!points.length) return null;

  const frames = points.map((p) => p.frame);
  const xs = points.map((p) => p.x);
  const ys = points.map((p) => p.y);
  const x = points.length === 1 ? xs[0] : interpolate(frame, frames, xs, { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.inOut(Easing.cubic) });
  const y = points.length === 1 ? ys[0] : interpolate(frame, frames, ys, { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.inOut(Easing.cubic) });

  const activeClick = points.find((p) => p.click && frame >= p.frame && frame <= p.frame + 16);
  const rippleProgress = activeClick ? interpolate(frame, [activeClick.frame, activeClick.frame + 16], [0, 1], { extrapolateRight: "clamp" }) : 0;

  return (
    <>
      {sfx ? points.filter((p) => p.click).map((p, idx) => <SfxCue key={idx} name="click" from={p.frame} volume={0.32} />) : null}
      <div style={{ position: "absolute", left: 0, top: 0, transform: `translate3d(${x}px, ${y}px, 0)`, pointerEvents: "none", zIndex: 20 }}>
        {activeClick ? (
          <div
            style={{
              position: "absolute",
              left: -18,
              top: -18,
              width: 36,
              height: 36,
              borderRadius: "50%",
              border: `3px solid ${accentColor}`,
              opacity: 1 - rippleProgress,
              transform: `scale(${0.4 + rippleProgress * 1.4})`,
            }}
          />
        ) : null}
        <svg width={28} height={28} viewBox="0 0 24 24" fill="none">
          <path d="M4 2L20 11L12 13L9 21L4 2Z" fill="#FFFFFF" stroke="#0B0E14" strokeWidth={1.8} strokeLinejoin="round" />
        </svg>
      </div>
    </>
  );
};

export const ScreenDemo: React.FC<{
  src: string;
  mediaType?: "image" | "video";
  startFrom?: number;
  endAt?: number;
  playbackRate?: number;
  scrollDistance?: number;
  scrollStartFrame?: number;
  scrollEndFrame?: number;
  zoomTarget?: number;
  cursorPoints?: { frame: number; x: number; y: number; click?: boolean }[];
  accentColor?: string;
  style?: React.CSSProperties;
}> = ({
  src,
  mediaType = "image",
  startFrom = 0,
  endAt,
  playbackRate = 1,
  scrollDistance = 0,
  scrollStartFrame = 12,
  scrollEndFrame = 75,
  zoomTarget = 1.04,
  cursorPoints,
  accentColor,
  style,
}) => {
  const frame = useCurrentFrame();
  const scrollY =
    mediaType === "image" && scrollDistance > 0
      ? interpolate(frame, [scrollStartFrame, scrollEndFrame], [0, -scrollDistance], {
          extrapolateLeft: "clamp",
          extrapolateRight: "clamp",
          easing: Easing.inOut(Easing.cubic),
        })
      : 0;
  const zoom = interpolate(frame, [0, scrollEndFrame], [1, zoomTarget], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  return (
    <div style={{ position: "relative", width: "100%", height: "100%", overflow: "hidden", ...style }}>
      {mediaType === "video" ? (
        <OffthreadVideo
          src={src}
          startFrom={startFrom}
          endAt={endAt}
          playbackRate={playbackRate}
          muted
          style={{ width: "100%", height: "100%", objectFit: "cover" }}
        />
      ) : (
        <Img
          src={src}
          style={{
            width: "100%",
            display: "block",
            transformOrigin: "top center",
            transform: `translate3d(0, ${scrollY}px, 0) scale(${zoom})`,
          }}
        />
      )}
      {cursorPoints && cursorPoints.length ? <CursorPointer points={cursorPoints} accentColor={accentColor} /> : null}
    </div>
  );
};

export const FocusBox: React.FC<{
  x: number | string;
  y: number | string;
  width: number | string;
  height: number | string;
  label?: string;
  delay?: number;
  sfx?: boolean | SfxName;
  theme?: ThemeTokens;
}> = ({ x, y, width, height, label, delay = 0, sfx = true, theme = DEFAULT_THEME }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const anim = popIn(frame, fps, delay);
  const pulse = 1 + Math.sin(frame / 10) * 0.015;
  const sfxName: SfxName | null = sfx === true ? "pop_in" : sfx || null;

  return (
    <div
      style={{
        position: "absolute",
        left: x,
        top: y,
        width,
        height,
        borderRadius: 14,
        border: `3px solid ${theme.accent}`,
        backgroundColor: "rgba(34, 211, 238, 0.08)",
        boxShadow: `0 0 24px rgba(34, 211, 238, 0.25)`,
        opacity: anim.opacity,
        transform: `scale(${anim.scale * pulse})`,
        pointerEvents: "none",
      }}
    >
      {sfxName ? <SfxCue name={sfxName} from={delay} volume={0.28} /> : null}
      {label ? (
        <div
          style={{
            position: "absolute",
            top: -38,
            left: 0,
            padding: "4px 12px",
            borderRadius: 8,
            backgroundColor: theme.accent,
            color: "#050505",
            fontFamily: theme.fontBody,
            fontSize: 16,
            fontWeight: 700,
            whiteSpace: "nowrap",
          }}
        >
          {label}
        </div>
      ) : null}
    </div>
  );
};

export const KineticText: React.FC<{
  text: string;
  delay?: number;
  staggerFrames?: number;
  sfx?: boolean;
  theme?: ThemeTokens;
  style?: React.CSSProperties;
}> = ({ text, delay = 0, staggerFrames = 3, sfx = true, theme = DEFAULT_THEME, style }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const words = text.trim().split(/\\s+/);

  return (
    <div style={{ fontFamily: theme.fontDisplay, fontSize: 64, fontWeight: 800, color: theme.textPrimary, lineHeight: 1.1, ...style }}>
      {sfx ? <SfxBurst name="text_type" from={delay} count={Math.min(words.length, 6)} everyFrames={Math.max(3, staggerFrames)} volume={0.16} /> : null}
      {words.map((w, i) => {
        const anim = popIn(frame, fps, delay + i * staggerFrames);
        return (
          <span key={`${w}-${i}`} style={{ display: "inline-block", marginRight: 14, opacity: anim.opacity, transform: `scale(${anim.scale}) translateY(${anim.y}px)` }}>
            {w}
          </span>
        );
      })}
    </div>
  );
};

export const TypewriterText: React.FC<{
  text: string;
  delay?: number;
  charsPerFrame?: number;
  sfx?: boolean;
  theme?: ThemeTokens;
  style?: React.CSSProperties;
}> = ({ text, delay = 0, charsPerFrame = 0.85, sfx = true, theme = DEFAULT_THEME, style }) => {
  const frame = useCurrentFrame();
  const f = Math.max(0, frame - delay);
  const shown = Math.min(text.length, Math.floor(f * charsPerFrame));
  const totalFrames = Math.max(4, Math.ceil(text.length / charsPerFrame));
  const ticks = Math.min(8, Math.max(2, Math.floor(totalFrames / 4)));

  return (
    <div style={{ fontFamily: theme.fontMono, fontSize: 36, fontWeight: 600, color: theme.textPrimary, ...style }}>
      {sfx ? <SfxBurst name="text_type" from={delay} count={ticks} everyFrames={4} volume={0.15} /> : null}
      <span>{text.slice(0, shown)}</span>
      <span style={{ opacity: frame % 16 < 8 ? 1 : 0, color: theme.accent }}>|</span>
    </div>
  );
};
'''


SFX_TSX = '''import React from "react";
import { Audio, Sequence, staticFile } from "remotion";

export type SfxName =
  | "pop_in"
  | "pop_out"
  | "box_in"
  | "box_out"
  | "whoosh_in"
  | "whoosh_out"
  | "scene_change"
  | "circle_draw"
  | "graph_up"
  | "click"
  | "tick"
  | "count_tick"
  | "text_type"
  | "chime"
  | "impact";

export interface SfxCueItem {
  id: string;
  name: string;
  frame: number;
  volume?: number;
}

export const SfxCue: React.FC<{
  name: SfxName | string;
  from: number;
  volume?: number;
  durationInFrames?: number;
}> = ({ name, from, volume = 0.28, durationInFrames = 30 }) => {
  const file = name.includes(".") ? name : `${name}.wav`;
  return (
    <Sequence from={Math.max(0, from)} durationInFrames={durationInFrames}>
      <Audio src={staticFile(`sfx/${file}`)} volume={volume} />
    </Sequence>
  );
};

export const SfxBurst: React.FC<{
  name: SfxName | string;
  from: number;
  count: number;
  everyFrames?: number;
  volume?: number;
}> = ({ name, from, count, everyFrames = 4, volume = 0.16 }) => (
  <>
    {Array.from({ length: Math.max(0, count) }).map((_, i) => (
      <SfxCue key={`${name}-${i}`} name={name} from={from + i * everyFrames} volume={volume} durationInFrames={16} />
    ))}
  </>
);

export const SfxTrack: React.FC<{ cues: SfxCueItem[] }> = ({ cues }) => (
  <>
    {cues.map((c) => (
      <SfxCue key={c.id} name={c.name} from={c.frame} volume={c.volume ?? 0.28} />
    ))}
  </>
);
'''


def parse_resolution(aspect: str, resolution: str | None) -> tuple[int, int]:
    """Return (width, height) from explicit resolution or aspect ratio default."""
    if resolution:
        parts = resolution.lower().replace(" ", "").split("x")
        if len(parts) != 2 or not all(p.isdigit() for p in parts):
            raise ValueError(f"Invalid resolution format '{resolution}'. Expected WxH (e.g. 1920x1080).")
        return int(parts[0]), int(parts[1])
    if aspect not in ASPECT_DEFAULTS:
        raise ValueError(f"Unsupported aspect ratio '{aspect}'. Choose from: {', '.join(ASPECT_DEFAULTS)}")
    return ASPECT_DEFAULTS[aspect]


def _write_if_missing(path: Path, content: str) -> None:
    """Create file with content only if it does not already exist."""
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")


def scaffold_remotion_files(remotion_dir: Path, width: int, height: int, fps: int, mode: str) -> None:
    """Scaffold lightweight Remotion entrypoints, themes, effects, and element primitives."""
    _write_if_missing(
        remotion_dir / "remotion.config.ts",
        'import { Config } from "@remotion/cli/config";\n\n'
        'Config.setVideoImageFormat("jpeg");\n'
        "Config.setOverwriteOutput(true);\n",
    )

    _write_if_missing(
        remotion_dir / "src" / "index.ts",
        'import { registerRoot } from "remotion";\n'
        'import { RemotionRoot } from "./Root";\n\n'
        "registerRoot(RemotionRoot);\n",
    )

    bg_default = "transparent" if mode == "raw_video" else "#0B0E14"
    _write_if_missing(
        remotion_dir / "src" / "Composition.tsx",
        'import React from "react";\n'
        'import { AbsoluteFill } from "remotion";\n\n'
        "export const MainComposition: React.FC = () => {\n"
        "  return (\n"
        f'    <AbsoluteFill style={{{{ backgroundColor: "{bg_default}" }}}}>\n'
        "      {/* Add <Sequence> scenes here */}\n"
        "    </AbsoluteFill>\n"
        "  );\n"
        "};\n",
    )

    _write_if_missing(
        remotion_dir / "src" / "timeline.generated.ts",
        "// Auto-generated by scripts/timeline.py\n"
        f"export const TIMELINE_FPS = {fps};\n"
        f"export const TOTAL_FRAMES = {fps * 10};\n"
        f'export const TIMELINE_MODE = "{mode}";\n'
        "export const SCENES: any[] = [];\n"
        "export const SFX_CUES: any[] = [];\n",
    )

    _write_if_missing(
        remotion_dir / "src" / "Root.tsx",
        'import React from "react";\n'
        'import { Composition } from "remotion";\n'
        'import { MainComposition } from "./Composition";\n'
        'import { TIMELINE_FPS, TOTAL_FRAMES } from "./timeline.generated";\n\n'
        "export const RemotionRoot: React.FC = () => {\n"
        "  return (\n"
        "    <Composition\n"
        '      id="MainComp"\n'
        "      component={MainComposition}\n"
        "      durationInFrames={TOTAL_FRAMES}\n"
        "      fps={TIMELINE_FPS}\n"
        f"      width={{{width}}}\n"
        f"      height={{{height}}}\n"
        "    />\n"
        "  );\n"
        "};\n",
    )

    _write_if_missing(
        remotion_dir / "src" / "lib" / "motion.ts",
        'import { Easing, interpolate, spring } from "remotion";\n\n'
        'export type Direction = "up" | "down" | "left" | "right";\n\n'
        "export const popIn = (frame: number, fps: number, delay = 0) => {\n"
        "  const f = Math.max(0, frame - delay);\n"
        "  const s = spring({ frame: f, fps, config: { damping: 12, stiffness: 180, mass: 0.8 } });\n"
        '  const opacity = interpolate(f, [0, 6], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });\n'
        '  const scale = interpolate(s, [0, 1], [0.78, 1]);\n'
        '  const y = interpolate(s, [0, 1], [16, 0]);\n'
        "  return { opacity, scale, y };\n"
        "};\n\n"
        "export const popOut = (frame: number, startOut: number, duration = 8) => {\n"
        '  const p = interpolate(frame, [startOut, startOut + duration], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.in(Easing.cubic) });\n'
        "  return { opacity: 1 - p, scale: interpolate(p, [0, 1], [1, 0.82]) };\n"
        "};\n\n"
        "export const fadeInOut = (frame: number, totalFrames: number, fadeIn = 8, fadeOut = 8) => {\n"
        '  const enter = interpolate(frame, [0, fadeIn], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });\n'
        '  const exit = interpolate(frame, [Math.max(fadeIn, totalFrames - fadeOut), totalFrames], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });\n'
        "  return Math.min(enter, exit);\n"
        "};\n\n"
        'export const slideIn = (frame: number, fps: number, direction: Direction = "up", distance = 48, delay = 0) => {\n'
        "  const f = Math.max(0, frame - delay);\n"
        "  const s = spring({ frame: f, fps, config: { damping: 14, stiffness: 150 } });\n"
        '  const opacity = interpolate(f, [0, 8], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });\n'
        "  const offset = interpolate(s, [0, 1], [distance, 0]);\n"
        '  const x = direction === "left" ? offset : direction === "right" ? -offset : 0;\n'
        '  const y = direction === "up" ? offset : direction === "down" ? -offset : 0;\n'
        "  return { opacity, x, y };\n"
        "};\n\n"
        'export const slideOut = (frame: number, startOut: number, direction: Direction = "down", distance = 48, duration = 10) => {\n'
        '  const p = interpolate(frame, [startOut, startOut + duration], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.in(Easing.cubic) });\n'
        "  const offset = interpolate(p, [0, 1], [0, distance]);\n"
        '  const x = direction === "left" ? -offset : direction === "right" ? offset : 0;\n'
        '  const y = direction === "up" ? -offset : direction === "down" ? offset : 0;\n'
        "  return { opacity: 1 - p, x, y };\n"
        "};\n\n"
        "export const drawStroke = (frame: number, start = 0, duration = 20) => {\n"
        '  return interpolate(frame, [start, start + duration], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });\n'
        "};\n",
    )

    _write_if_missing(remotion_dir / "src" / "lib" / "theme.ts", THEME_TS)
    _write_if_missing(remotion_dir / "src" / "lib" / "sfx.tsx", SFX_TSX)
    _write_if_missing(remotion_dir / "src" / "lib" / "effects.tsx", EFFECTS_TSX)
    _write_if_missing(remotion_dir / "src" / "lib" / "elements.tsx", ELEMENTS_TSX)


def init_project(
    name: str,
    root: Path,
    aspect: str = "16:9",
    resolution: str | None = None,
    fps: int = 30,
    mode: str = "script",
    external_root: Path | None = None,
    with_sfx: bool = True,
) -> dict:
    """Create <Project_Name>/{1. Raw, 2. Reference, 3. Export} and an external Remotion workspace."""
    safe_name = "_".join(name.strip().split())
    project_dir = root.resolve() / safe_name
    raw_dir = project_dir / "1. Raw"
    ref_dir = project_dir / "2. Reference"
    export_dir = project_dir / "3. Export"

    for folder in (raw_dir, ref_dir, export_dir):
        folder.mkdir(parents=True, exist_ok=True)

    if external_root is None:
        external_root = Path.home() / ".gemini" / "antigravity" / "scratch" / "_remotion_workspaces"
    remotion_dir = external_root.resolve() / safe_name
    for sub in ("public", "public/assets", "public/sfx", "src", "out"):
        (remotion_dir / sub).mkdir(parents=True, exist_ok=True)

    width, height = parse_resolution(aspect, resolution)
    scaffold_remotion_files(remotion_dir, width, height, fps, mode)

    if with_sfx:
        try:
            import generate_sfx  # type: ignore
            generate_sfx.generate_pack(remotion_dir / "public" / "sfx")
        except ImportError:
            pass

    manifest = {
        "project_name": safe_name,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "mode": mode,
        "aspect_ratio": aspect,
        "width": width,
        "height": height,
        "fps": fps,
        "on_screen_language": "Roman English",
        "folders": {
            "raw": str(raw_dir),
            "reference": str(ref_dir),
            "export": str(export_dir),
        },
        "external_remotion_workspace": str(remotion_dir),
    }

    manifest_path = project_dir / "project.json"
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return manifest


def main() -> None:
    parser = argparse.ArgumentParser(description="Initialize a Motion Graphics project and external Remotion workspace.")
    parser.add_argument("--name", required=True, help="Project name (e.g. AI_Explainer)")
    parser.add_argument("--root", default=".", help="Parent directory for the user's project folder")
    parser.add_argument("--aspect", default="16:9", choices=list(ASPECT_DEFAULTS.keys()), help="Target aspect ratio")
    parser.add_argument("--resolution", default=None, help="Optional explicit resolution WxH (e.g. 1920x1080)")
    parser.add_argument("--fps", type=int, default=30, help="Frames per second (default: 30)")
    parser.add_argument("--mode", default="script", choices=list(PROJECT_MODES), help="Project mode: topic, script, voiceover, raw_video, or screen_recording")
    parser.add_argument("--no-sfx", action="store_true", help="Skip generating default micro-SFX WAV pack")
    parser.add_argument("--external-root", default=None, help="Override external Remotion workspace root")
    args = parser.parse_args()

    ext_root = Path(args.external_root) if args.external_root else None
    manifest = init_project(
        name=args.name,
        root=Path(args.root),
        aspect=args.aspect,
        resolution=args.resolution,
        fps=args.fps,
        mode=args.mode,
        external_root=ext_root,
        with_sfx=not args.no_sfx,
    )
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
