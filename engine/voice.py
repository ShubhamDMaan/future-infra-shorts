"""Generate one WAV per line with Kokoro. Usage: python voice.py lines.json outdir [voice] [speed]"""
import json, sys, os
import soundfile as sf
from kokoro_onnx import Kokoro

HERE = os.path.dirname(os.path.abspath(__file__))
lines = json.load(open(sys.argv[1]))
out = sys.argv[2]
voice = sys.argv[3] if len(sys.argv) > 3 else "am_michael"
speed = float(sys.argv[4]) if len(sys.argv) > 4 else 1.1
os.makedirs(out, exist_ok=True)
k = Kokoro(os.path.join(HERE, "kokoro.onnx"), os.path.join(HERE, "voices.bin"))
durs = []
for i, line in enumerate(lines):
    samples, sr = k.create(line["say"], voice=voice, speed=speed, lang="en-us")
    p = os.path.join(out, f"l{i:02d}.wav")
    sf.write(p, samples, sr)
    durs.append(len(samples) / sr)
    print(i, round(durs[-1], 2), line["say"])
json.dump(durs, open(os.path.join(out, "durs.json"), "w"))
