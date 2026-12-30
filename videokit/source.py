"""Which lifelib a video's figures come from, and whether the model has changed since."""

import hashlib
import importlib.metadata
import importlib.util
import json
import re
import subprocess
import sys
from pathlib import Path


def package(lifelib=None):
    """the lifelib package folder: the installed one, or the one in a clone"""
    if lifelib is None:
        spec = importlib.util.find_spec("lifelib")
        if spec is None:
            raise SystemExit("lifelib is not installed: run `pip install lifelib`, or name a clone with --lifelib PATH")
        return Path(spec.origin).parent
    for p in (Path(lifelib), Path(lifelib) / "lifelib"):
        if (p / "libraries").is_dir():
            return p.resolve()
    raise SystemExit(f"{lifelib} holds no lifelib")


def version(pkg):
    return ".".join(
        re.search(
            r"^VERSION = \((\d+), (\d+), (\d+)\)", (pkg / "__init__.py").read_text(encoding="utf-8"), re.M
        ).groups()
    )


def fingerprint(model):
    """A short hash of a model's formulas and of the input files beside it, so that a change in either shows.

    The files of the seriatim models (*_sec.csv) are left out, and so are line endings, which git may change.
    """
    root = model.parent
    h = hashlib.sha256()
    files = [p for p in model.rglob("*") if p.is_file() and "__pycache__" not in p.parts] + [
        p for p in root.glob("*.csv") if not p.stem.endswith("_sec")
    ]
    for name, p in sorted((p.relative_to(root).as_posix(), p) for p in files):
        h.update(name.encode() + b"\0" + p.read_bytes().replace(b"\r\n", b"\n") + b"\0")
    return h.hexdigest()[:12]


def run(folder, about, lifelib=None):
    """Run the video's data.py on the model, and note in data.json where the figures come from."""
    pkg = package(lifelib)
    model = pkg / "libraries" / about["model"]
    dst = folder / "data.json"
    subprocess.run([sys.executable, "data.py", str(model)], cwd=folder, check=True)
    source = dict(lifelib=version(pkg), modelx=importlib.metadata.version("modelx"), model=fingerprint(model))
    dst.write_text(json.dumps(dict(source=source) | json.loads(dst.read_text(encoding="utf-8"))), encoding="utf-8")
    print(f"{dst}: the figures of {model.name}, lifelib {source['lifelib']}, modelx {source['modelx']}")


def status(folder, about, lifelib=None):
    """(the lifelib version the figures come from, whether the model is still the same)"""
    source = json.loads((folder / "data.json").read_text(encoding="utf-8"))["source"]
    model = package(lifelib) / "libraries" / about["model"]
    return source["lifelib"], (
        "model not found"
        if not model.is_dir()
        else "up to date" if fingerprint(model) == source["model"] else "model has changed"
    )
