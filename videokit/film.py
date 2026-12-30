"""A video's timing, which follows from its narration, and its frames: stills to check and the finished MP4."""

import importlib
import json
import multiprocessing
import os
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
import skia

from .draw import BG, DIM, FPS, H, LINE, MUTED, P, TEAL, W, WHITE, out, rect, txt
from .voice import wav_path

GAP = 0.95  # the usual pause between two narration lines, in seconds


class Film:
    """The narration, timing and figures of the video whose scenes.py is `file`.

    lines           lines.json: [name, text] for each narration line, in order
    ST[n], EN[n]    when line n starts and ends, in seconds of the video
    TOTAL           the length of the video
    at(n, words)    when the narrator starts to say these words of line n
    data            data.json: the figures to show

    hold={line: seconds} keeps a picture for longer after its line, and gap={line: seconds} replaces the
    usual pause after a line.
    """

    def __init__(self, file, hold={}, gap={}):
        self.dir = Path(file).resolve().parent
        self.lines = json.loads((self.dir / "lines.json").read_text(encoding="utf-8"))
        self.voice = json.loads((self.dir / "voice.json").read_text(encoding="utf-8"))
        data = self.dir / "data.json"
        self.data = json.loads(data.read_text(encoding="utf-8")) if data.exists() else None
        self.hold, self.ST, self.EN, t = hold, {}, {}, 1.1
        for n, text in self.lines:
            if self.voice.get(n, {}).get("text") != text:
                raise SystemExit(
                    f"The narration line {n!r} is new or has changed: run `python make.py voice` for this video first."
                )
            self.ST[n] = t
            self.EN[n] = t + self.voice[n]["dur"]
            t = self.EN[n] + gap.get(n, GAP) + hold.get(n, 0)
        self.TOTAL = self.EN["end"] + 3.6

    def at(self, n, words, d=0.0):
        """when the narrator starts to say `words` in line n, plus d"""
        i = self.voice[n]["text"].find(words)
        if i < 0:
            raise ValueError(f"the narration line {n!r} does not say {words!r}")
        return self.ST[n] + max(t for o, t, _ in self.voice[n]["words"] if o <= i) + d

    def fade(self, c, t):
        """to black, over the last moments of the video"""
        fo = P(t, self.TOTAL - 0.8, self.TOTAL - 0.05)
        if fo:
            c.drawColor(skia.Color(0, 0, 0, int(255 * fo)))

    def play(self, module, chapters):
        """The video's frame(c, t), made of the scene functions in `module`, which is the globals() of scenes.py.

        A scene is a function s_<line>(c, t, a, t0), named after a narration line: t is the time in the video, a the
        scene's opacity, and t0 when the scene starts. A line without a function continues the scene before it.
        chapters are the three parts named along the bottom, as (title, first scene, last scene).
        """
        scenes = []  # [name, start, end, draw]
        for n, _ in self.lines:
            if "s_" + n in module:
                scenes.append([n, self.ST[n] - 0.35 if scenes else 0, 0, module["s_" + n]])
            scenes[-1][2] = self.EN[n] + 0.55 + self.hold.get(n, 0)
        scenes[-1][2] = self.TOTAL
        start, end = {n: s for n, s, _, _ in scenes}, {n: e for n, _, e, _ in scenes}
        parts = [(title, start[a], end[b]) for title, a, b in chapters]

        def frame(c, t):
            c.drawImage(BG, 0, 0)
            for n, s, e, draw in scenes:
                if s <= t < e:
                    draw(c, t, out(P(t, s + 0.02, s + 0.4)) * (1 - P(t, e - 0.28, e) if e < self.TOTAL else 1), s)
            a = P(t, parts[0][1], parts[0][1] + 0.5) * (1 - P(t, parts[-1][2] - 0.3, parts[-1][2]))
            for i, (n, s, e) in enumerate(parts):
                x = 96 + i * 584
                p = P(t, s, e)
                rect(c, x, 1012, 560, 5, LINE, a, 2.5)
                rect(c, x, 1012, 560 * p, 5, TEAL, a, 2.5)
                txt(c, n, x, 1050, "s", 24, WHITE if 0 < p < 1 else DIM if p == 0 else MUTED, a)
            self.fade(c, t)

        return frame


def load(folder, name="scenes"):
    """import a video's scenes.py or thumb.py. They have the same names in every video, so one video per run."""
    if str(folder) not in sys.path:
        sys.path.insert(0, str(folder))
    m = importlib.import_module(name)
    if Path(m.__file__).resolve().parent != Path(folder).resolve():
        raise RuntimeError(f"{m.__file__} is already loaded, and only one video can be loaded per run")
    return m


def still(folder, times, dst):
    """Draw moments of the video into one picture. Without times, the end of every narration line."""
    m = load(folder)
    times = times or list(m.film.EN.values())
    s = skia.Surface(W, H)
    sheet = s
    if len(times) > 1:
        w, h, k = 640, 360, 3
        sheet = skia.Surface(w * k, h * -(-len(times) // k))
    for i, t in enumerate(times):
        m.frame(s.getCanvas(), t)
        if sheet is not s:
            sheet.getCanvas().drawImageRect(
                s.makeImageSnapshot(),
                skia.Rect.MakeXYWH(i % k * w, i // k * h, w, h),
                skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear),
            )
    sheet.makeImageSnapshot().save(str(dst))


def thumbnail(folder, dst):
    s = skia.Surface(W, H)
    load(folder, "thumb").thumb(s.getCanvas())
    s.makeImageSnapshot().save(str(dst), skia.kPNG)


def _part(folder, first, last, dst):
    """encode the frames first to last - 1, without sound"""
    m = load(folder)
    s = skia.Surface(W, H)
    buf = np.zeros((H, W, 4), np.uint8)
    info = skia.ImageInfo.Make(W, H, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType)
    ff = subprocess.Popen(
        [
            "ffmpeg",
            "-y",
            "-v",
            "error",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgba",
            "-s",
            f"{W}x{H}",
            "-r",
            str(FPS),
            "-i",
            "-",
            "-c:v",
            "libx264",
            "-threads",
            "1",
            "-preset",
            "medium",
            "-crf",
            "17",
            "-pix_fmt",
            "yuv420p",
            str(dst),
        ],
        stdin=subprocess.PIPE,
    )
    for i in range(first, last):
        m.frame(s.getCanvas(), i / FPS)
        s.readPixels(info, buf)
        ff.stdin.write(buf.tobytes())
    ff.stdin.close()
    if ff.wait():
        raise SystemExit(f"ffmpeg failed on frames {first} to {last}")


def render(folder, dst):
    """Draw the video in parallel parts, join them, and lay the narration over the top."""
    film = load(folder).film
    n = round(film.TOTAL * FPS)
    k = os.cpu_count() or 1
    dst.parent.mkdir(parents=True, exist_ok=True)
    print(f"drawing {n} frames in {k} parallel parts", flush=True)
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        parts = [tmp / f"p{i}.mp4" for i in range(k)]
        with multiprocessing.get_context("spawn").Pool(k) as pool:
            pool.starmap(_part, [(folder, n * i // k, n * (i + 1) // k, p) for i, p in enumerate(parts)])
        (tmp / "parts.txt").write_text("".join(f"file '{p.name}'\n" for p in parts))
        sound, mix = [], []
        for i, (line, _) in enumerate(film.lines):
            sound += ["-i", str(wav_path(folder, line, film.voice[line]["phonemes"]))]
            mix.append(f"[{i + 1}:a]adelay={int(film.ST[line] * 1000)}:all=1[a{i}]")
        j = len(mix)
        mix.append("".join(f"[a{i}]" for i in range(j)) + f"amix=inputs={j}:normalize=0,loudnorm=I=-16:TP=-1.5,apad[o]")
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-v",
                "error",
                "-f",
                "concat",
                "-i",
                str(tmp / "parts.txt"),
                *sound,
                "-filter_complex",
                ";".join(mix),
                "-map",
                "0:v",
                "-map",
                "[o]",
                "-c:v",
                "copy",
                "-c:a",
                "aac",
                "-b:a",
                "192k",
                "-ar",
                "48000",
                "-t",
                str(n / FPS),
                "-movflags",
                "+faststart",
                str(dst),
            ],
            check=True,
        )


def script(folder, about, dst):
    """Write the narration with its times, as a page to read and comment on."""
    film = load(folder).film
    source = (film.data or {}).get("source")
    o = f"# {about['title']}: narration script\n\nVoice: Kokoro TTS, `af_heart` (US English). Length {round(film.TOTAL) // 60} min {round(film.TOTAL) % 60} s.\n\n| Time | Line | Narration |\n|---|---|---|\n"
    for n, text in film.lines:
        o += f"| {film.ST[n]:.1f}–{film.EN[n]:.1f}s | `{n}` | {text} |\n"
    if about.get("notes"):
        o += "\n" + about["notes"].strip() + "\n"
    if source:
        o += f"\nFigures: `{about['model'].split('/')[-1]}` of lifelib {source['lifelib']}, run with modelx {source['modelx']}.\n"
    dst.write_text(o, encoding="utf-8", newline="\n")
