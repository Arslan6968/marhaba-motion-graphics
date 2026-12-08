"""Optional Google Omni Flash 1.2 helper for complex visual scenes."""

import argparse
import os
import sys
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate complex visual assets via Google Omni Flash 1.2 (optional).")
    parser.add_argument("--prompt", required=True, help="Visual generation prompt in English")
    parser.add_argument("--out", required=True, help="Target output file path inside external Remotion public/")
    parser.add_argument("--aspect", default="16:9", help="Aspect ratio (16:9, 9:16, 1:1)")
    args = parser.parse_args()

    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        print(
            "GEMINI_API_KEY is not set. Falling back to interactive/browser workflow:\n"
            f"1. Generate the visual in Google Omni Flash 1.2 using prompt:\n   {args.prompt}\n"
            f"2. Save the resulting file to:\n   {Path(args.out).resolve()}\n"
            "3. Layer it inside Remotion using <OffthreadVideo> or <Img>.",
            file=sys.stderr,
        )
        sys.exit(2)

    try:
        from google import genai  # type: ignore
    except ImportError:
        print(
            "google-genai package is not installed. Install with 'pip install google-genai' "
            "or use the browser workflow to save the asset to "
            f"{Path(args.out).resolve()}.",
            file=sys.stderr,
        )
        sys.exit(2)

    client = genai.Client(api_key=api_key)
    out_path = Path(args.out).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)

    response = client.models.generate_images(
        model="imagen-3.0-generate-002",
        prompt=args.prompt,
        config={"number_of_images": 1, "aspect_ratio": args.aspect},
    )
    generated = response.generated_images[0]
    out_path.write_bytes(generated.image.image_bytes)
    print(f"Saved generated visual to {out_path}")


if __name__ == "__main__":
    main()
