"""Search, download, trim, and mute internet B-roll video clips into Remotion public/assets/."""

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def check_tool(name: str) -> str:
    path = shutil.which(name)
    if not path:
        print(f"Error: '{name}' is not installed or not in PATH.", file=sys.stderr)
        sys.exit(1)
    return path


def probe_video(path: Path) -> dict:
    ffprobe = check_tool("ffprobe")
    proc = subprocess.run(
        [
            ffprobe,
            "-v",
            "error",
            "-select_streams",
            "v:0",
            "-show_entries",
            "stream=width,height:format=duration",
            "-of",
            "json",
            str(path),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    data = json.loads(proc.stdout)
    streams = data.get("streams") or [{}]
    return {
        "width": int(streams[0].get("width", 0) or 0),
        "height": int(streams[0].get("height", 0) or 0),
        "duration_sec": round(float(data.get("format", {}).get("duration", 0) or 0), 3),
    }


def download_broll(source: str, tmp_dir: Path, is_query: bool) -> Path:
    yt_dlp = check_tool("yt-dlp")
    target_tpl = str(tmp_dir / "broll_src.%(ext)s")
    query_str = f"ytsearch5:{source} no copyright stock footage" if is_query else source
    cmd = [
        yt_dlp,
        "-f",
        "bv*[height<=1080][ext=mp4]/bv*[height<=1080]/b[height<=1080]/b",
        "--merge-output-format",
        "mp4",
        "--max-downloads",
        "1",
        "--no-playlist",
        "-o",
        target_tpl,
        "--print",
        "after_move:filepath",
    ]
    if is_query:
        cmd += ["--match-filter", "duration <= 180 & duration >= 4"]
    cmd.append(query_str)

    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    lines = [l.strip() for l in proc.stdout.splitlines() if l.strip() and Path(l.strip()).exists()]
    if not lines:
        candidates = sorted(tmp_dir.glob("broll_src*"))
        if not candidates:
            print(f"Error: Failed to fetch B-roll.\n{proc.stderr}", file=sys.stderr)
            sys.exit(1)
        return candidates[0]
    return Path(lines[-1])


def trim_and_normalize(src: Path, out_mp4: Path, start: float, duration: float, keep_audio: bool) -> dict:
    ffmpeg = check_tool("ffmpeg")
    meta = probe_video(src)
    total_dur = meta["duration_sec"]
    safe_start = start if (start + duration <= total_dur) else 0.0

    cmd = [
        ffmpeg,
        "-y",
        "-ss",
        f"{safe_start:.2f}",
        "-i",
        str(src),
        "-t",
        f"{duration:.2f}",
        "-c:v",
        "libx264",
        "-preset",
        "veryfast",
        "-crf",
        "20",
        "-pix_fmt",
        "yuv420p",
    ]
    if not keep_audio:
        cmd.append("-an")
    else:
        cmd += ["-c:a", "aac", "-b:a", "128k"]
    cmd.append(str(out_mp4))

    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if proc.returncode != 0:
        print(proc.stderr, file=sys.stderr)
        sys.exit(proc.returncode)
    return probe_video(out_mp4)


def main() -> None:
    parser = argparse.ArgumentParser(description="Search, download, trim, and mute internet B-roll clips into public/assets/.")
    parser.add_argument("--query", default=None, help="Topic search query (e.g. 'ai data center dark tech')")
    parser.add_argument("--url", default=None, help="Direct video URL to download and trim")
    parser.add_argument("--file", default=None, help="Local video file to trim into public/assets/")
    parser.add_argument("--out", required=True, help="Target public/assets directory")
    parser.add_argument("--name", required=True, help="Output clip filename stem (e.g. broll_server)")
    parser.add_argument("--start", type=float, default=2.0, help="Trim start offset in seconds (default: 2.0)")
    parser.add_argument("--duration", type=float, default=5.0, help="Clip duration in seconds (default: 5.0)")
    parser.add_argument("--keep-audio", action="store_true", help="Keep source audio (muted by default)")
    args = parser.parse_args()

    out_dir = Path(args.out).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    safe_name = "_".join(args.name.strip().split())
    out_mp4 = out_dir / f"{safe_name}.mp4"

    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        if args.file:
            src_path = Path(args.file).resolve()
            if not src_path.exists():
                print(f"Error: File not found: {src_path}", file=sys.stderr)
                sys.exit(1)
            source_desc = str(src_path)
        elif args.url:
            src_path = download_broll(args.url, tmp_dir, is_query=False)
            source_desc = args.url
        elif args.query:
            src_path = download_broll(args.query, tmp_dir, is_query=True)
            source_desc = args.query
        else:
            print("Error: Provide --query, --url, or --file.", file=sys.stderr)
            sys.exit(1)

        final_meta = trim_and_normalize(src_path, out_mp4, args.start, args.duration, args.keep_audio)

    rel_static = f"assets/{out_mp4.name}" if out_dir.name == "assets" else out_mp4.name
    print(
        json.dumps(
            {
                "path": str(out_mp4),
                "static_file": rel_static,
                "media_type": "video",
                "source": source_desc,
                **final_meta,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
