import json, sys, soundfile as sf
from pathlib import Path
from kokoro_onnx import Kokoro

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from videokit import voice as shared

shared.fetch()  # the voice model
k = Kokoro(str(shared.MODEL / "kokoro-v1.0.onnx"), str(shared.MODEL / "voices-v1.0.bin"))
voice = sys.argv[1]
LINES = json.load(open("lines.json"))
out = {}
for i, (start, text) in enumerate(LINES):
    s, sr = k.create(text, voice=voice, speed=1.0, lang="en-us")
    sf.write(f"n_{i}.wav", s, sr)
    out[i] = len(s) / sr
    print(i, start, round(len(s) / sr, 2), text)
