"""Make the videos. A video is named by its folder, such as uslib/term_life.

python make.py list                       every video, and whether its model has changed since it was made
python make.py data  VIDEO                run the lifelib model and write its figures to data.json
python make.py voice VIDEO                record the narration lines that are new or have changed
python make.py hear  VIDEO [LINE ...]     print what a speech recogniser hears in the recordings
python make.py still VIDEO [SECONDS ...]  draw moments of the video into out/still.png (default: the end of every line)
python make.py build VIDEO                record, then make the video and its thumbnail in out/, and narration_script.md
"""

import argparse
import tomllib
from pathlib import Path

from videokit import film, source, voice

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "out"


def about(folder):
    """what video.toml says of the video"""
    return tomllib.loads((folder / "video.toml").read_text(encoding="utf-8"))


def show_list(lifelib):
    for f in sorted(ROOT.glob("*/*/video.toml")):
        info = about(f.parent)
        name = f.parent.relative_to(ROOT).as_posix()
        if "model" not in info:
            print(name)
            continue
        made, now = source.status(f.parent, info, lifelib)
        print(f"{name:40s} {info['model'].split('/')[-1]:15s} lifelib {made:8s} {now}")


def build(folder, info):
    name = folder.relative_to(ROOT)
    dst = OUT / name.parent / (name.name + ".mp4")
    voice.record(folder, info)
    film.render(folder, dst)
    if (folder / "thumb.py").exists():
        film.thumbnail(folder, dst.with_suffix(".png"))
    film.script(folder, info, folder / "narration_script.md")
    print(dst)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=("list", "data", "voice", "hear", "still", "build"))
    ap.add_argument("video", nargs="?")
    ap.add_argument("what", nargs="*", metavar="LINE or SECONDS")
    ap.add_argument(
        "--lifelib",
        metavar="PATH",
        help="a clone of lifelib to use in place of the installed package (for list and data)",
    )
    a = ap.parse_args()
    if a.command == "list":
        show_list(a.lifelib)
        raise SystemExit
    folder = (ROOT / (a.video or "")).resolve()
    if not (folder / "video.toml").exists():
        ap.error(f"no video {a.video or ''!r}; see `python make.py list`")
    info = about(folder)
    if a.command == "data":
        if "model" not in info:
            ap.error(f"{a.video} shows no lifelib model")
        source.run(folder, info, a.lifelib)
    elif a.command == "voice":
        voice.record(folder, info)
    elif a.command == "hear":
        voice.hear(folder, a.what)
    elif a.command == "still":
        OUT.mkdir(exist_ok=True)
        film.still(folder, [float(s) for s in a.what], OUT / "still.png")
        print(OUT / "still.png")
    elif a.command == "build":
        build(folder, info)
