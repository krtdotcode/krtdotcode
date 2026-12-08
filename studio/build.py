"""Build the profile: fetch GitHub activity, render every plate, write README.md.

    python studio/build.py                      # plates -> dist/ (live data)
    python studio/build.py --offline --data X   # render from a saved data.json, no network
    python studio/build.py --readme             # also rewrite README.md from studio/content.py
    python studio/build.py --check-readme       # only report whether README.md is up to date

Each plate is rendered for 3 widths (desktop 840 / medium 600 / compact 360) x 2 themes (light / dark).
CI (.github/workflows/build.yml) runs this daily, force-pushes dist/ to the `output` branch, and commits
README.md to main if it changed.
"""
import argparse
import datetime as dt
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import data as D                                                    # noqa: E402
import readme                                                       # noqa: E402
from content import LINKS, PROFILE                                  # noqa: E402
from kit import theme as T                                          # noqa: E402
from kit.svg import Canvas                                          # noqa: E402
from plates import achievements, activity, buttons, experience, hero, research, stack  # noqa: E402

MANILA = dt.timezone(dt.timedelta(hours=8), "Asia/Manila")
PLATES = [("hero", hero), ("experience", experience), ("research", research),
          ("achievements", achievements), ("stack", stack), ("activity", activity)]
LABELS = dict(readme.PLATES)


def render_plate(name, mod, vp, theme, ctx):
    cv = Canvas(T.VIEWPORTS[vp], T.THEMES[theme], LABELS[name])
    cv.add(f'<rect width="100%" height="100%" fill="{cv.col("canvas")}"/>')
    r = mod.render(cv, vp, dict(ctx, theme=theme))
    h, css = r if isinstance(r, tuple) else (r, "")
    return cv.svg(h, css)


def build(out, data, now):
    os.makedirs(out, exist_ok=True)
    updated = dt.datetime.fromisoformat(data["fetched_at"]).astimezone(MANILA)
    ctx = {"data": data, "now": now, "updated": updated}
    sizes = {}
    for name, mod in PLATES:
        for vp in T.VIEWPORTS:
            for theme in T.THEMES:
                svg = render_plate(name, mod, vp, theme, ctx)
                fn = f"{name}-{vp}-{theme}.svg"
                with open(os.path.join(out, fn), "w", encoding="utf-8", newline="\n") as fh:
                    fh.write(svg)
                sizes[fn] = len(svg.encode())
    for i, link in enumerate(LINKS):
        for vp in T.VIEWPORTS:
            for theme in T.THEMES:
                fn = f"key-{link['id']}-{vp}-{theme}.svg"
                svg = buttons.render(link, i == 0, vp, theme)
                with open(os.path.join(out, fn), "w", encoding="utf-8", newline="\n") as fh:
                    fh.write(svg)
                sizes[fn] = len(svg.encode())
    with open(os.path.join(out, "data.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(data, fh, indent=1)
    with open(os.path.join(out, "README.md"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(f"# output\n\nGenerated plates for the [{PROFILE['handle']}](https://github.com/{PROFILE['handle']}) "
                 "profile README.\nBuilt by `.github/workflows/build.yml` from `studio/` on `main` — do not edit; "
                 "this branch is replaced on every build.\n")
    return sizes


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", default="dist")
    ap.add_argument("--data", help="last good data.json, used if live data can't be fetched or validated")
    ap.add_argument("--offline", action="store_true", help="skip the network; requires --data")
    ap.add_argument("--readme", action="store_true", help="rewrite README.md at the repo root")
    ap.add_argument("--check-readme", action="store_true", help="only report whether README.md is up to date")
    a = ap.parse_args()
    readme_path = os.path.join(os.path.dirname(HERE), "README.md")

    if a.check_readme:
        with open(readme_path, encoding="utf-8") as fh:
            ok = fh.read().replace("\r\n", "\n") == readme.render()
        print("README.md is up to date" if ok else
              "::warning file=README.md::README.md is out of date with studio/ — run: python studio/build.py --readme")
        return

    t0 = time.time()
    token = os.environ.get("GITHUB_TOKEN")
    data, stale = D.load(PROFILE["handle"], token, a.data, a.offline)
    print(f"data: {data['total_all_time']} contributions all-time, {data['active_days']} active days, "
          f"{data['public_repos']} repos ({'cached' if stale else data['source']})")
    sizes = build(a.out, data, dt.datetime.now(MANILA))
    big = max(sizes, key=sizes.get)
    print(f"wrote {len(sizes)} SVGs to {a.out}/ — {sum(sizes.values()) // 1024} KB total, "
          f"largest {big} {sizes[big] // 1024} KB — {time.time() - t0:.1f}s")
    if a.readme:
        with open(readme_path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(readme.render())
        print(f"wrote {readme_path}")


if __name__ == "__main__":
    main()
