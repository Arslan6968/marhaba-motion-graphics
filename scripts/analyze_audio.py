"""Analyze voice-over or raw-video audio for pauses, energy peaks, and cue points."""

import argparse
import json
import math
import re
import shutil
import statistics
import struct
import subprocess
import sys
from pathlib import Path


def check_tool(name: str) -> str:
    path = shutil.which(name)
    if not path:
        print(f"Error: '{name}' is not installed or not in PATH.", file=sys.stderr)
        sys.exit(1)
    return path


def has_audio_stream(media_path: Path) -> bool:
    """Return True if media contains at least one audio stream."""
    ffprobe = check_tool("ffprobe")
    proc = subprocess.run(
        [ffprobe, "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0", str(media_path)],
        capture_output=True,
        text=True,
        check=False,
    )
    return bool(proc.stdout.strip())


def get_duration(media_path: Path) -> float:
    """Return exact media/audio duration in seconds via ffprobe."""
    ffprobe = check_tool("ffprobe")
    proc = subprocess.run(
        [ffprobe, "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(media_path)],
        capture_output=True,
        text=True,
        check=True,
    )
    return round(float(proc.stdout.strip()), 3)


def detect_silences(media_path: Path, noise_db: str = "-35dB", min_silence: float = 0.35) -> list[dict]:
    """Detect silence intervals using ffmpeg silencedetect."""
    ffmpeg = check_tool("ffmpeg")
    cmd = [
        ffmpeg,
        "-i",
        str(media_path),
        "-vn",
        "-af",
        f"silencedetect=noise={noise_db}:d={min_silence}",
        "-f",
        "null",
        "-",
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    silences = []
    current_start = None
    for line in proc.stderr.splitlines():
        start_match = re.search(r"silence_start:\s*([0-9.]+)", line)
        end_match = re.search(r"silence_end:\s*([0-9.]+)\s*\|\s*silence_duration:\s*([0-9.]+)", line)
        if start_match:
            current_start = float(start_match.group(1))
        elif end_match and current_start is not None:
            silences.append({
                "start_sec": round(current_start, 3),
                "end_sec": round(float(end_match.group(1)), 3),
                "duration_sec": round(float(end_match.group(2)), 3),
            })
            current_start = None
    return silences


def build_speech_segments(duration: float, silences: list[dict], fps: int) -> list[dict]:
    """Invert silence intervals into active speech segments with frame boundaries."""
    segments = []
    cursor = 0.0
    for s in silences:
        if s["start_sec"] > cursor + 0.05:
            segments.append({
                "start_sec": round(cursor, 3),
                "end_sec": s["start_sec"],
                "start_frame": round(cursor * fps),
                "end_frame": round(s["start_sec"] * fps),
            })
        cursor = max(cursor, s["end_sec"])
    if duration > cursor + 0.05:
        segments.append({
            "start_sec": round(cursor, 3),
            "end_sec": duration,
            "start_frame": round(cursor * fps),
            "end_frame": round(duration * fps),
        })
    return segments


def detect_energy_peaks(media_path: Path, window_sec: float = 0.5) -> list[dict]:
    """Compute RMS energy per window from mono 8kHz PCM and return vocal emphasis peaks."""
    ffmpeg = check_tool("ffmpeg")
    sample_rate = 8000
    cmd = [
        ffmpeg,
        "-i",
        str(media_path),
        "-vn",
        "-ac",
        "1",
        "-ar",
        str(sample_rate),
        "-f",
        "s16le",
        "-",
    ]
    proc = subprocess.run(cmd, capture_output=True, check=False)
    raw = proc.stdout
    if len(raw) < 4:
        return []

    samples_per_win = max(1, int(sample_rate * window_sec))
    bytes_per_win = samples_per_win * 2
    windows: list[tuple[float, float]] = []

    for idx in range(0, len(raw) - bytes_per_win + 1, bytes_per_win):
        chunk = raw[idx : idx + bytes_per_win]
        vals = struct.unpack(f"<{samples_per_win}h", chunk)
        rms = math.sqrt(sum(v * v for v in vals) / samples_per_win)
        db = 20.0 * math.log10(max(rms, 1.0) / 32768.0)
        t_start = round((idx // 2) / sample_rate, 3)
        windows.append((t_start, db))

    active_dbs = [db for _, db in windows if db > -45.0]
    if len(active_dbs) < 3:
        return []

    median_db = statistics.median(active_dbs)
    threshold_db = median_db + 3.5
    return [
        {"start_sec": t, "end_sec": round(t + window_sec, 3), "energy_db": round(db, 2)}
        for t, db in windows
        if db >= threshold_db
    ]


def build_cue_points(
    duration: float,
    speech_segments: list[dict],
    silences: list[dict],
    peaks: list[dict],
    fps: int,
) -> list[dict]:
    """Synthesize non-overlapping suggested cue points for motion graphic overlays."""
    cues: list[dict] = []
    min_gap_sec = 2.0
    last_cue_sec = -min_gap_sec

    if speech_segments:
        first = speech_segments[0]
        end_s = min(duration, round(first["start_sec"] + 2.5, 3))
        cues.append({
            "start_sec": first["start_sec"],
            "end_sec": end_s,
            "start_frame": round(first["start_sec"] * fps),
            "end_frame": round(end_s * fps),
            "reason": "opening_hook",
        })
        last_cue_sec = first["start_sec"]

    for s in silences:
        if s["duration_sec"] >= 0.4 and s["end_sec"] - last_cue_sec >= min_gap_sec and s["end_sec"] + 1.0 <= duration:
            end_s = min(duration, round(s["end_sec"] + 2.2, 3))
            cues.append({
                "start_sec": s["end_sec"],
                "end_sec": end_s,
                "start_frame": round(s["end_sec"] * fps),
                "end_frame": round(end_s * fps),
                "reason": "post_pause_beat",
            })
            last_cue_sec = s["end_sec"]

    for p in peaks:
        if p["start_sec"] - last_cue_sec >= min_gap_sec and p["start_sec"] + 1.0 <= duration:
            end_s = min(duration, round(p["start_sec"] + 2.0, 3))
            cues.append({
                "start_sec": p["start_sec"],
                "end_sec": end_s,
                "start_frame": round(p["start_sec"] * fps),
                "end_frame": round(end_s * fps),
                "reason": "emphasis_peak",
                "energy_db": p["energy_db"],
            })
            last_cue_sec = p["start_sec"]

    cues.sort(key=lambda c: c["start_sec"])
    return cues


def try_faster_whisper(media_path: Path, fps: int) -> list[dict] | None:
    """If faster-whisper is installed, extract segment & word timestamps."""
    try:
        from faster_whisper import WhisperModel  # type: ignore
    except ImportError:
        return None

    model = WhisperModel("small", device="cpu", compute_type="int8")
    segments, _ = model.transcribe(str(media_path), word_timestamps=True)
    results = []
    for seg in segments:
        words = [
            {
                "word": w.word.strip(),
                "start_sec": round(w.start, 3),
                "end_sec": round(w.end, 3),
                "start_frame": round(w.start * fps),
                "end_frame": round(w.end * fps),
            }
            for w in (seg.words or [])
        ]
        results.append({
            "text": seg.text.strip(),
            "start_sec": round(seg.start, 3),
            "end_sec": round(seg.end, 3),
            "start_frame": round(seg.start * fps),
            "end_frame": round(seg.end * fps),
            "words": words,
        })
    return results


def main() -> None:
    parser = argparse.ArgumentParser(description="Analyze audio/raw-video timing, pauses, and cue points for Remotion.")
    parser.add_argument("--audio", required=True, help="Path to voice-over audio or raw video file")
    parser.add_argument("--fps", type=int, default=30, help="Target video FPS (default: 30)")
    parser.add_argument("--noise-db", default="-35dB", help="Silence detection threshold (default: -35dB)")
    parser.add_argument("--min-silence", type=float, default=0.35, help="Minimum silence duration in sec (default: 0.35)")
    parser.add_argument("--out", default=None, help="Optional output JSON path")
    parser.add_argument("--transcribe", action="store_true", help="Run faster-whisper if installed")
    args = parser.parse_args()

    media_path = Path(args.audio).resolve()
    if not media_path.exists():
        print(f"Error: File not found: {media_path}", file=sys.stderr)
        sys.exit(1)

    duration = get_duration(media_path)
    has_audio = has_audio_stream(media_path)

    if has_audio:
        silences = detect_silences(media_path, noise_db=args.noise_db, min_silence=args.min_silence)
        speech_segments = build_speech_segments(duration, silences, args.fps)
        peaks = detect_energy_peaks(media_path)
        cue_points = build_cue_points(duration, speech_segments, silences, peaks, args.fps)
    else:
        silences = []
        speech_segments = []
        cue_points = []

    payload: dict = {
        "media_file": str(media_path),
        "has_audio": has_audio,
        "fps": args.fps,
        "duration_sec": duration,
        "total_frames": round(duration * args.fps),
        "pauses": silences,
        "speech_segments": speech_segments,
        "suggested_cue_points": cue_points,
    }

    if args.transcribe and has_audio:
        transcript = try_faster_whisper(media_path, args.fps)
        payload["transcript"] = transcript if transcript is not None else "faster-whisper not installed"

    output_json = json.dumps(payload, indent=2)
    if args.out:
        out_path = Path(args.out).resolve()
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(output_json, encoding="utf-8")
        print(f"Saved timeline to {out_path}")
    else:
        print(output_json)


if __name__ == "__main__":
    main()
