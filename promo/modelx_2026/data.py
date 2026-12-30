"""Data for the modelx 2026 look-back video.
  python data.py PATH_TO_A_MODELX_CLONE      writes data.json
weeks    non-merge commits on main dated in 2026, per week of the year
rel      [package, version, day of the year], dated as in the release notes of modelx, spyder-modelx and
         modelx-cython; spymx-kernels, modelx-bridge and modelx-mcp by their upload dates on PyPI
tests    what `pytest modelx/tests --collect-only -q` counts at the last commit of 2025 and on main,
         measured by hand on the day in `asof`; update both by hand when the video is rebuilt later
"""

import datetime, json, subprocess, sys

D = lambda m, d: datetime.date(2026, m, d).timetuple().tm_yday
REL = [
    ("modelx", "0.30.1", D(1, 24)),
    ("spyder-modelx", "0.15.0", D(1, 25)),
    ("modelx", "0.31.0", D(5, 17)),
    ("modelx", "0.31.1", D(5, 31)),
    ("spyder-modelx", "0.15.1", D(7, 3)),
    ("spymx-kernels", "0.3.0", D(7, 3)),
    ("modelx-cython", "0.0.9", D(8, 2)),
    ("modelx", "0.32.0", D(8, 8)),
    ("spyder-modelx", "0.15.2", D(8, 9)),
    ("spymx-kernels", "0.4.0", D(8, 9)),
    ("modelx", "0.33.0", D(9, 5)),
    ("modelx-cython", "0.1.0", D(9, 5)),
    ("modelx-bridge", "0.10.0", D(10, 7)),
    ("modelx-mcp", "0.1.0", D(10, 7)),
]
if __name__ == "__main__":
    days = subprocess.run(
        [
            "git",
            "-C",
            sys.argv[1],
            "log",
            "main",
            "--no-merges",
            "--since=2026-01-01T00:00",
            "--until=2026-12-31T23:59",
            "--format=%ad",
            "--date=short",
        ],
        capture_output=True,
        text=True,
        check=True,
    ).stdout.split()
    weeks = [0] * 53
    for d in days:
        weeks[(datetime.date.fromisoformat(d).timetuple().tm_yday - 1) // 7] += 1
    json.dump(
        dict(weeks=weeks, rel=REL, ncommit=len(days), tests=[958, 2049], asof="2026-12-28"), open("data.json", "w")
    )
    print(len(days), "commits;", len(REL), "releases")
