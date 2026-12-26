import os
from pathlib import Path
import shutil
import subprocess
import sys
import unittest

SCRIPT = Path(__file__).with_name("audio_export_smoke.py")
FFMPEG = os.environ.get("FFMPEG_EXE") or shutil.which("ffmpeg")


class SmokeTests(unittest.TestCase):
    def run_cli(self, encoder, muxer, exe=None):
        return subprocess.run([
            sys.executable, str(SCRIPT), "--ffmpeg", exe or FFMPEG or "ffmpeg",
            "--encoder=" + encoder, "--muxer=" + muxer,
        ], capture_output=True, text=True, timeout=36)

    def test_rejects_multiple_muxer_tokens(self):
        self.assertEqual(self.run_cli("aac", "adts -y").returncode, 2)

    def test_reports_missing_executable(self):
        result = self.run_cli("aac", "adts", str(SCRIPT.with_name("not-installed-ffmpeg.exe")))
        self.assertEqual(result.returncode, 1)
        self.assertIn("FAIL:", result.stderr)

    @unittest.skipUnless(FFMPEG, "set FFMPEG_EXE for real encoder tests")
    def test_aac_is_not_an_output_muxer(self):
        result = self.run_cli("aac", "aac")
        self.assertEqual(result.returncode, 1)
        self.assertIn("FAIL: encode:", result.stderr)

    @unittest.skipUnless(FFMPEG, "set FFMPEG_EXE for real encoder tests")
    def test_aac_adts_roundtrip(self):
        result = self.run_cli("aac", "adts")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("aac with adts", result.stdout)

    @unittest.skipUnless(FFMPEG, "set FFMPEG_EXE for real encoder tests")
    def test_wav_roundtrip(self):
        result = self.run_cli("pcm_s16le", "wav")
        self.assertEqual(result.returncode, 0, result.stderr)

    @unittest.skipUnless(FFMPEG, "set FFMPEG_EXE for real encoder tests")
    def test_unavailable_encoder_is_not_a_pass(self):
        result = self.run_cli("invalid_test_encoder", "wav")
        self.assertEqual(result.returncode, 1)
        self.assertIn("FAIL: encode:", result.stderr)


if __name__ == "__main__":
    unittest.main()
