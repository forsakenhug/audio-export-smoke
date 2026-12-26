"""Smoke-test a specific FFmpeg audio encoder and muxer with local silence."""
import argparse
import re
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory


def atom(value):
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,47}", value):
        raise argparse.ArgumentTypeError("expected one FFmpeg encoder or muxer name")
    return value


def ffmpeg_run(exe, stage, args):
    result = subprocess.run(
        [exe, "-nostdin", "-v", "error", *args],
        capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=15,
    )
    if result.returncode:
        raise ValueError(f"{stage}: {(result.stderr.strip() or f'exit {result.returncode}')[:2500]}")


def verify(exe, encoder, muxer):
    with TemporaryDirectory(prefix="audio-export-smoke-", dir=Path.cwd()) as folder:
        target = str(Path(folder) / "encoded.data")
        ffmpeg_run(exe, "encode", [
            "-f", "lavfi", "-i", "anullsrc=r=48000:cl=mono", "-t", "0.15",
            "-map", "0:a:0", "-c:a", encoder, "-f", muxer, target,
        ])
        if Path(target).stat().st_size == 0:
            raise ValueError("encode produced an empty file")
        # Do not pass a demuxer or provide a filename extension to guide detection.
        ffmpeg_run(exe, "decode", ["-xerror", "-i", target, "-map", "0:a:0", "-f", "null", "-"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ffmpeg", default="ffmpeg", help="trusted FFmpeg executable")
    parser.add_argument("--encoder", required=True, type=atom)
    parser.add_argument("--muxer", required=True, type=atom)
    args = parser.parse_args()
    try:
        verify(args.ffmpeg, args.encoder, args.muxer)
    except (OSError, ValueError, subprocess.TimeoutExpired) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1
    print(f"PASS: {args.encoder} with {args.muxer} encoded and decoded local silence")
    return 0


if __name__ == "__main__":
    sys.exit(main())
