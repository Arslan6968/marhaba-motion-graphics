"""Synthesize clean, copyright-free micro-SFX (.wav) matched to motion-graphic animations."""

import argparse
import json
import math
import random
import struct
import wave
from pathlib import Path

SAMPLE_RATE = 44100


def _write_wav(path: Path, samples: list[float], sample_rate: int = SAMPLE_RATE) -> None:
    """Write normalized mono 16-bit PCM WAV."""
    path.parent.mkdir(parents=True, exist_ok=True)
    peak = max((abs(s) for s in samples), default=1.0)
    scale = 0.88 / peak if peak > 0.88 else 1.0
    pcm = bytearray()
    for s in samples:
        val = max(-32767, min(32767, int(s * scale * 32767)))
        pcm.extend(struct.pack("<h", val))
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(bytes(pcm))


def _env(t: float, dur: float, attack: float = 0.005, release: float = 0.02) -> float:
    if t < attack:
        return t / max(attack, 1e-5)
    if t > dur - release:
        return max(0.0, (dur - t) / max(release, 1e-5))
    return 1.0


def synth_pop(f_start: float, f_end: float, dur: float = 0.09) -> list[float]:
    n = int(SAMPLE_RATE * dur)
    phase = 0.0
    out = []
    for i in range(n):
        t = i / SAMPLE_RATE
        p = t / dur
        freq = f_start + (f_end - f_start) * (p ** 0.7)
        phase += 2.0 * math.pi * freq / SAMPLE_RATE
        decay = math.exp(-t * 28.0)
        sig = (math.sin(phase) + 0.25 * math.sin(phase * 2.0)) * decay * _env(t, dur, 0.003, 0.015)
        out.append(sig * 0.75)
    return out


def synth_box(appear: bool = True) -> list[float]:
    """Warm soft-thud + pop for BentoBox / card appear & disappear."""
    dur = 0.11 if appear else 0.095
    f0, f1 = (190.0, 440.0) if appear else (390.0, 150.0)
    n = int(SAMPLE_RATE * dur)
    phase = 0.0
    out = []
    for i in range(n):
        t = i / SAMPLE_RATE
        p = t / dur
        freq = f0 + (f1 - f0) * (p ** 0.75)
        phase += 2.0 * math.pi * freq / SAMPLE_RATE
        body = math.sin(phase) * math.exp(-t * 24.0)
        sub = math.sin(2.0 * math.pi * 110.0 * t) * math.exp(-t * 32.0) * 0.45
        out.append((body + sub) * _env(t, dur, 0.003, 0.018))
    return out


def synth_whoosh(dur: float = 0.22, reverse: bool = False) -> list[float]:
    n = int(SAMPLE_RATE * dur)
    rng = random.Random(42 if not reverse else 99)
    lp1, lp2 = 0.0, 0.0
    out = []
    for i in range(n):
        t = i / SAMPLE_RATE
        p = (1.0 - t / dur) if reverse else (t / dur)
        alpha = 0.04 + 0.28 * math.sin(math.pi * p)
        white = rng.uniform(-1.0, 1.0)
        lp1 += alpha * (white - lp1)
        lp2 += (alpha * 0.5) * (lp1 - lp2)
        band = lp1 - lp2
        bell = math.sin(math.pi * (t / dur)) ** 1.4
        out.append(band * bell * 1.4)
    return out


def synth_scene_change(dur: float = 0.26) -> list[float]:
    """Clean airy transition whoosh + subtle low-end anchor for scene changes."""
    n = int(SAMPLE_RATE * dur)
    rng = random.Random(101)
    lp1, lp2 = 0.0, 0.0
    phase = 0.0
    out = []
    for i in range(n):
        t = i / SAMPLE_RATE
        p = t / dur
        alpha = 0.05 + 0.34 * math.sin(math.pi * p)
        white = rng.uniform(-1.0, 1.0)
        lp1 += alpha * (white - lp1)
        lp2 += (alpha * 0.45) * (lp1 - lp2)
        whoosh = (lp1 - lp2) * (math.sin(math.pi * p) ** 1.2) * 1.3
        phase += 2.0 * math.pi * (120.0 * math.exp(-t * 8.0) + 55.0) / SAMPLE_RATE
        thump = math.sin(phase) * math.exp(-t * 18.0) * 0.35
        out.append((whoosh + thump) * _env(t, dur, 0.008, 0.03))
    return out


def synth_circle_draw(dur: float = 0.42) -> list[float]:
    """Smooth rising airy shimmer + gentle resonant sweep synced to SVG circle/ring draw-on."""
    n = int(SAMPLE_RATE * dur)
    rng = random.Random(7)
    lp = 0.0
    ph1, ph2 = 0.0, 0.0
    out = []
    for i in range(n):
        t = i / SAMPLE_RATE
        p = t / dur
        f1 = 360.0 + 340.0 * (p ** 0.8)
        f2 = f1 * 1.5
        ph1 += 2.0 * math.pi * f1 / SAMPLE_RATE
        ph2 += 2.0 * math.pi * f2 / SAMPLE_RATE
        white = rng.uniform(-1.0, 1.0)
        lp += 0.12 * (white - lp)
        arc_env = math.sin(math.pi * p) ** 1.1
        tone = 0.45 * math.sin(ph1) + 0.22 * math.sin(ph2) + 0.18 * lp
        out.append(tone * arc_env * _env(t, dur, 0.015, 0.05))
    return out


def synth_graph_up(dur: float = 0.48) -> list[float]:
    """Ascending harmonic synth glide synced to rising bar/line graphs."""
    n = int(SAMPLE_RATE * dur)
    ph1, ph2 = 0.0, 0.0
    out = []
    for i in range(n):
        t = i / SAMPLE_RATE
        p = t / dur
        f1 = 290.0 * (2.0 ** (0.95 * p))
        f2 = f1 * 1.5
        ph1 += 2.0 * math.pi * f1 / SAMPLE_RATE
        ph2 += 2.0 * math.pi * f2 / SAMPLE_RATE
        env = math.sin(math.pi * p) ** 0.85
        sig = 0.55 * math.sin(ph1) + 0.28 * math.sin(ph2)
        out.append(sig * env * _env(t, dur, 0.012, 0.06))
    return out


def synth_click(dur: float = 0.04) -> list[float]:
    n = int(SAMPLE_RATE * dur)
    rng = random.Random(11)
    out = []
    for i in range(n):
        t = i / SAMPLE_RATE
        decay = math.exp(-t * 95.0)
        sig = (0.6 * math.sin(2 * math.pi * 1450 * t) + 0.4 * rng.uniform(-1.0, 1.0)) * decay
        out.append(sig * _env(t, dur, 0.001, 0.008))
    return out


def synth_tick(freq: float = 980.0, dur: float = 0.045) -> list[float]:
    n = int(SAMPLE_RATE * dur)
    out = []
    for i in range(n):
        t = i / SAMPLE_RATE
        decay = math.exp(-t * 80.0)
        sig = math.sin(2 * math.pi * freq * t) * decay * _env(t, dur, 0.001, 0.01)
        out.append(sig * 0.55)
    return out


def synth_text_type(dur: float = 0.028) -> list[float]:
    """Soft crisp tactile micro-blip for text writing / typing reveals."""
    n = int(SAMPLE_RATE * dur)
    rng = random.Random(31)
    out = []
    for i in range(n):
        t = i / SAMPLE_RATE
        decay = math.exp(-t * 130.0)
        sig = (0.5 * math.sin(2 * math.pi * 1850 * t) + 0.35 * rng.uniform(-1.0, 1.0)) * decay
        out.append(sig * _env(t, dur, 0.001, 0.006) * 0.55)
    return out


def synth_chime(dur: float = 0.45) -> list[float]:
    n = int(SAMPLE_RATE * dur)
    out = []
    for i in range(n):
        t = i / SAMPLE_RATE
        decay = math.exp(-t * 6.5)
        sig = (
            0.55 * math.sin(2 * math.pi * 660.0 * t)
            + 0.35 * math.sin(2 * math.pi * 990.0 * t)
            + 0.15 * math.sin(2 * math.pi * 1320.0 * t)
        ) * decay * _env(t, dur, 0.005, 0.05)
        out.append(sig * 0.65)
    return out


def synth_impact(dur: float = 0.26) -> list[float]:
    n = int(SAMPLE_RATE * dur)
    rng = random.Random(23)
    phase = 0.0
    out = []
    for i in range(n):
        t = i / SAMPLE_RATE
        freq = 145.0 * math.exp(-t * 14.0) + 42.0
        phase += 2.0 * math.pi * freq / SAMPLE_RATE
        sub = math.sin(phase) * math.exp(-t * 11.0)
        snap = rng.uniform(-1.0, 1.0) * math.exp(-t * 75.0) * 0.45
        out.append((sub * 0.8 + snap) * _env(t, dur, 0.002, 0.03))
    return out


SFX_GENERATORS = {
    "pop_in": lambda: synth_pop(260.0, 620.0, 0.09),
    "pop_out": lambda: synth_pop(520.0, 210.0, 0.08),
    "box_in": lambda: synth_box(appear=True),
    "box_out": lambda: synth_box(appear=False),
    "whoosh_in": lambda: synth_whoosh(0.22, reverse=False),
    "whoosh_out": lambda: synth_whoosh(0.20, reverse=True),
    "scene_change": lambda: synth_scene_change(0.26),
    "circle_draw": lambda: synth_circle_draw(0.42),
    "graph_up": lambda: synth_graph_up(0.48),
    "click": lambda: synth_click(0.04),
    "tick": lambda: synth_tick(980.0, 0.045),
    "count_tick": lambda: synth_tick(1320.0, 0.03),
    "text_type": lambda: synth_text_type(0.028),
    "chime": lambda: synth_chime(0.45),
    "impact": lambda: synth_impact(0.26),
}


def generate_pack(out_dir: Path) -> list[str]:
    """Generate all standard micro-SFX WAV files in out_dir."""
    out_dir.mkdir(parents=True, exist_ok=True)
    created = []
    for name, fn in SFX_GENERATORS.items():
        target = out_dir / f"{name}.wav"
        _write_wav(target, fn())
        created.append(str(target))
    return created


def main() -> None:
    parser = argparse.ArgumentParser(description="Synthesize animation-synced micro-SFX (.wav) into public/sfx/.")
    parser.add_argument("--out", required=True, help="Target public/sfx directory")
    args = parser.parse_args()

    files = generate_pack(Path(args.out).resolve())
    print(json.dumps({"sfx_dir": str(Path(args.out).resolve()), "files": files}, indent=2))


if __name__ == "__main__":
    main()
