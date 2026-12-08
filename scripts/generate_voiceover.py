"""Clean TTS scripts and generate locked Charon voice-over (.wav) via Gemini TTS or browser handoff."""

import argparse
import json
import os
import re
import shutil
import sys
import wave
from pathlib import Path

LOCKED_SPEAKER = "Charon"
LOCKED_STYLE_PROMPT = (
    "Speak in a confident, professional, youthful Pakistani male Urdu YouTube presenter voice "
    "(22-28 years old, clear and crisp Pakistani Urdu accent, natural conversational energy, "
    "steady pacing, warm authority, and zero robotic pauses)."
)


def clean_script_for_tts(raw_text: str) -> str:
    """Strip stage directions, headers, and metadata while keeping spoken copy and pause tags."""
    lines = []
    for line in raw_text.splitlines():
        s = line.strip()
        if not s:
            continue
        if s.startswith("#"):
            continue
        if re.match(r"^(Suggested Title|Thumbnail Text|Title|Description|Hook)\s*:", s, re.IGNORECASE):
            continue
        # Remove bracketed directions like [Visual: ...] or [SECTION 1], preserving <short pause> / <long pause>
        s = re.sub(r"\[[^\]]+\]", "", s).strip()
        if s:
            lines.append(s)
    return "\n".join(lines)


def write_pcm_wav(path: Path, audio_bytes: bytes, sample_rate: int = 24000) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if audio_bytes[:4] == b"RIFF":
        path.write_bytes(audio_bytes)
        return
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(audio_bytes)


def main() -> None:
    parser = argparse.ArgumentParser(description="Clean script for TTS and generate locked Charon voice-over.")
    parser.add_argument("--script", required=True, help="Path to 1. Raw/script.txt")
    parser.add_argument("--out", required=True, help="Target voiceover.wav path (e.g. 1. Raw/voiceover.wav)")
    parser.add_argument("--workspace-public", default=None, help="Optional External_Workspace/public/ dir to copy voiceover.wav")
    parser.add_argument("--tts-out", default=None, help="Optional path for cleaned script_tts.txt")
    parser.add_argument("--model", default="gemini-2.5-flash-preview-tts", help="Gemini TTS API model")
    parser.add_argument("--speaker", default=LOCKED_SPEAKER, help="Locked speaker name (default: Charon)")
    parser.add_argument("--style", default=LOCKED_STYLE_PROMPT, help="Voice style instruction")
    parser.add_argument("--prepare-only", action="store_true", help="Only clean and save script_tts.txt without API call")
    args = parser.parse_args()

    script_path = Path(args.script).resolve()
    if not script_path.exists():
        print(f"Error: Script file not found: {script_path}", file=sys.stderr)
        sys.exit(1)

    cleaned = clean_script_for_tts(script_path.read_text(encoding="utf-8"))
    tts_path = Path(args.tts_out).resolve() if args.tts_out else script_path.with_name("script_tts.txt")
    tts_path.parent.mkdir(parents=True, exist_ok=True)
    tts_path.write_text(cleaned, encoding="utf-8")

    out_wav = Path(args.out).resolve()
    if args.prepare_only:
        print(json.dumps({"script_tts": str(tts_path), "speaker": args.speaker, "status": "prepared"}, indent=2))
        return

    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        print(
            json.dumps(
                {
                    "status": "browser_handoff_required",
                    "reason": "GEMINI_API_KEY is not set",
                    "platform": "https://aistudio.google.com/generate-speech",
                    "speaker": args.speaker,
                    "temperature": 0.45,
                    "style_prompt": args.style,
                    "script_tts": str(tts_path),
                    "target_wav": str(out_wav),
                },
                indent=2,
            ),
            file=sys.stderr,
        )
        sys.exit(2)

    try:
        from google import genai  # type: ignore
        from google.genai import types  # type: ignore
    except ImportError:
        print("Error: google-genai package not installed. Use 'pip install google-genai' or Google AI Studio browser workflow.", file=sys.stderr)
        sys.exit(2)

    client = genai.Client(api_key=api_key)
    prompt = f"{args.style}\n\nRead the following script:\n{cleaned}"
    response = client.models.generate_content(
        model=args.model,
        contents=prompt,
        config=types.GenerateContentConfig(
            temperature=0.45,
            response_modalities=["AUDIO"],
            speech_config=types.SpeechConfig(
                voice_config=types.VoiceConfig(
                    prebuilt_voice_config=types.PrebuiltVoiceConfig(voice_name=args.speaker)
                )
            ),
        ),
    )

    audio_data = None
    for cand in getattr(response, "candidates", []) or []:
        for part in getattr(cand.content, "parts", []) or []:
            inline = getattr(part, "inline_data", None)
            if inline and getattr(inline, "data", None):
                audio_data = inline.data
                break
        if audio_data:
            break

    if not audio_data:
        print("Error: Gemini TTS response did not contain audio data.", file=sys.stderr)
        sys.exit(1)

    write_pcm_wav(out_wav, audio_data)
    copied_to = None
    if args.workspace_public:
        pub_dir = Path(args.workspace_public).resolve()
        pub_dir.mkdir(parents=True, exist_ok=True)
        dest = pub_dir / out_wav.name
        shutil.copy2(out_wav, dest)
        copied_to = str(dest)

    print(
        json.dumps(
            {
                "status": "generated",
                "speaker": args.speaker,
                "script_tts": str(tts_path),
                "voiceover_wav": str(out_wav),
                "workspace_public_wav": copied_to,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
