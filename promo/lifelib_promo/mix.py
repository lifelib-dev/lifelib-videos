import json, subprocess, sys

src, out = sys.argv[1], sys.argv[2]
st = json.load(open("starts.json"))
inp = []
flt = []
for i, s in enumerate(st):
    inp += ["-i", f"n_{i}.wav"]
    flt.append(f"[{i+1}:a]adelay={int(s*1000)}:all=1[a{i}]")
flt.append(
    "".join(f"[a{i}]" for i in range(len(st))) + f"amix=inputs={len(st)}:normalize=0,loudnorm=I=-16:TP=-1.5,apad[aout]"
)
subprocess.run(
    [
        "ffmpeg",
        "-v",
        "error",
        "-y",
        "-i",
        src,
        *inp,
        "-filter_complex",
        ";".join(flt),
        "-map",
        "0:v",
        "-map",
        "[aout]",
        "-c:v",
        "copy",
        "-c:a",
        "aac",
        "-b:a",
        "192k",
        "-ar",
        "48000",
        "-shortest",
        "-movflags",
        "+faststart",
        out,
    ],
    check=True,
)
