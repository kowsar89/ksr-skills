"""Print timestamped speech from an audio file: transcribe.py <audio> <model> <models dir> <offset seconds>."""
import sys

from faster_whisper import WhisperModel

audio, model, models_dir, offset = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4])
whisper = WhisperModel(model, device="cpu", compute_type="int8", download_root=models_dir)
segments, _ = whisper.transcribe(audio, beam_size=5, vad_filter=True)
for s in segments:
    print(f"[{s.start + offset:.1f}s-{s.end + offset:.1f}s] {s.text.strip()}")
