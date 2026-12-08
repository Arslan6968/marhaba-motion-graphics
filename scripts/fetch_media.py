"""Download or import and validate image/video assets into Remotion public/assets/."""

import argparse
import json
import shutil
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".gif"}
VIDEO_EXTS = {".mp4", ".webm", ".mov"}
MIME_TO_EXT = {
    "image/png": ".png",
    "image/jpeg": ".jpg",
    "image/webp": ".webp",
    "image/gif": ".gif",
    "video/mp4": ".mp4",
    "video/webm": ".webm",
}


def validate_image(path: Path, min_width: int, min_height: int) -> tuple[int, int, str]:
    """Verify file is a readable image meeting minimum resolution via Pillow."""
    try:
        from PIL import Image  # type: ignore
    except ImportError:
        print("Error: Pillow is required to validate images.", file=sys.stderr)
        sys.exit(1)

    with Image.open(path) as img:
        img.verify()
    with Image.open(path) as img:
        w, h = img.size
        fmt = (img.format or "PNG").lower()
    if w < min_width or h < min_height:
        raise ValueError(f"Image too small ({w}x{h}); minimum is {min_width}x{min_height}.")
    ext = ".jpg" if fmt == "jpeg" else f".{fmt}"
    return w, h, ext


def validate_video(path: Path) -> tuple[int, int]:
    """Verify video readability and resolution via ffprobe."""
    ffprobe = shutil.which("ffprobe")
    if not ffprobe:
        return 0, 0
    proc = subprocess.run(
        [
            ffprobe,
            "-v",
            "error",
            "-select_streams",
            "v:0",
            "-show_entries",
            "stream=width,height",
            "-of",
            "json",
            str(path),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    streams = json.loads(proc.stdout).get("streams") or []
    if not streams:
        raise ValueError("No video stream found in file.")
    return int(streams[0].get("width", 0) or 0), int(streams[0].get("height", 0) or 0)


def download_url(url: str, dest_dir: Path, name: str) -> Path:
    """Download URL to a temporary file inside dest_dir and return its path."""
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            "Accept": "image/*,video/*,*/*;q=0.8",
        },
    )
    tmp_path = dest_dir / f"{name}.tmp"
    try:
        with urllib.request.urlopen(req, timeout=25) as resp:
            ctype = (resp.headers.get("Content-Type") or "").split(";")[0].strip().lower()
            data = resp.read(50 * 1024 * 1024)
    except urllib.error.URLError as exc:
        print(f"Error downloading URL: {exc}", file=sys.stderr)
        sys.exit(1)

    if len(data) < 512:
        print("Error: Downloaded response is too small to be a valid media asset.", file=sys.stderr)
        sys.exit(1)

    ext = MIME_TO_EXT.get(ctype) or Path(url.split("?")[0]).suffix.lower() or ".bin"
    tmp_path.write_bytes(data)
    target = dest_dir / f"{name}{ext}"
    if target.exists():
        target.unlink()
    tmp_path.rename(target)
    return target


def main() -> None:
    parser = argparse.ArgumentParser(description="Fetch/import and validate scene assets for Remotion public/assets/.")
    parser.add_argument("--url", default=None, help="Direct image or video URL")
    parser.add_argument("--file", default=None, help="Local image/screenshot/video file to import")
    parser.add_argument("--out", required=True, help="Target public/assets directory")
    parser.add_argument("--name", required=True, help="Base filename without extension (e.g. site_hero)")
    parser.add_argument("--min-width", type=int, default=300, help="Minimum image width (default: 300)")
    parser.add_argument("--min-height", type=int, default=200, help="Minimum image height (default: 200)")
    args = parser.parse_args()

    out_dir = Path(args.out).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    safe_name = "_".join(args.name.strip().split())

    if args.url:
        raw_target = download_url(args.url, out_dir, safe_name)
    elif args.file:
        src = Path(args.file).resolve()
        if not src.exists():
            print(f"Error: File not found: {src}", file=sys.stderr)
            sys.exit(1)
        raw_target = out_dir / f"{safe_name}{src.suffix.lower()}"
        shutil.copy2(src, raw_target)
    else:
        print("Error: Provide either --url or --file.", file=sys.stderr)
        sys.exit(1)

    ext = raw_target.suffix.lower()
    if ext in VIDEO_EXTS:
        w, h = validate_video(raw_target)
        media_type = "video"
        final_path = raw_target
    else:
        try:
            w, h, real_ext = validate_image(raw_target, args.min_width, args.min_height)
        except Exception as exc:
            raw_target.unlink(missing_ok=True)
            print(f"Error: Invalid image asset: {exc}", file=sys.stderr)
            sys.exit(1)
        final_path = raw_target.with_suffix(real_ext)
        if final_path != raw_target:
            if final_path.exists():
                final_path.unlink()
            raw_target.rename(final_path)
        media_type = "image"

    rel_static = f"assets/{final_path.name}" if out_dir.name == "assets" else final_path.name
    print(
        json.dumps(
            {
                "path": str(final_path),
                "static_file": rel_static,
                "media_type": media_type,
                "width": w,
                "height": h,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
