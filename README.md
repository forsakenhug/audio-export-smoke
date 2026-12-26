# Audio Export Smoke

Check that the *deployed* FFmpeg can encode and decode a configured audio export before wiring it into a TTS or media endpoint. Codec, container and API format labels are not interchangeable. The smoke runs on 150 ms of generated silence, uses no voice samples or user files, and never plays audio. It requires Python 3.10+ and a trusted FFmpeg build with `lavfi` and the required codec/muxer.

```sh
python audio_export_smoke.py --encoder aac --muxer adts
python audio_export_smoke.py --encoder pcm_s16le --muxer wav
python -m unittest -v
```

Set `FFMPEG_EXE` for the tests if FFmpeg is not on PATH; the CLI takes `--ffmpeg`. An encoding failure, an empty file or a decode error fails the smoke. Output is temporary and generated only in the current directory. The decode step requires an audio stream and detects the format from the generated file, not its extension.

## Example: OpenVoiceOS

[OVOS TTS Server #187](https://github.com/OpenVoiceOS/ovos-tts-server/issues/187) reports that its requested AAC format is passed unchanged to the exporter. In FFmpeg the pair `aac + aac` fails during muxer selection; `aac + adts` encodes and decodes. Keep the API label and MIME type independent from the muxer. This smoke checks the real FFmpeg command with synthetic input, not the OVOS HTTP endpoint, runtime dependency selection, response headers, speech quality or general media conformance.
