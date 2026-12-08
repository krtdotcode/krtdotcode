# studio

Source for the [profile README](../README.md). Every section of the profile is an SVG "plate" rendered by
this folder; GitHub Actions rebuilds them daily and publishes them to the `output` branch.

```
studio/
├── build.py          entry point: fetch data → render plates → dist/ (+ README.md with --readme)
├── content.py        everything the profile says — edit this
├── data.py           GitHub activity (public calendar, validated; GraphQL + last-good fallbacks)
├── readme.py         writes README.md (<picture> per plate, light/dark via GitHub's theme links)
├── kit/              rendering toolkit
│   ├── svg.py        canvas + exact monospace text layout (wrapping, rich runs, inline marks)
│   ├── fonts.py      glyph metrics and per-plate WOFF2 subsetting
│   ├── theme.py      colour tokens, plate widths, pane spacing
│   ├── pixel.py      krt.code wordmark, dither strips, pixel icons, QR
│   ├── assets.py     logos (raster + vector) and stack icons
│   ├── figure.py     the live pixel figure (9 s seamless loop), drawn in assets/avatar/figure.txt
│   └── lights.py     "city lights" motion for the contribution grid
├── plates/           one module per section: hero, buttons, experience, research, achievements, stack, activity
├── assets/           fonts (OFL), brand logos, Simple Icons, pixel-icons.json, figure bitmap + profile picture
└── tools/pixelize.py regenerates assets/pixel-icons.json (needs Chrome)
```

## Edit and preview

```sh
pip install -r studio/requirements.txt
python studio/build.py --readme          # plates → dist/, and refresh README.md
```

Open any `dist/*.svg` in a browser to check it. Commit and push to `main`: the workflow rebuilds and
republishes within a minute or two (`raw.githubusercontent.com` caches images for ~5 minutes).

`README.md` only lists the plate images and contact links. If a push changes what it lists (links in
`content.py`, plates in `readme.py`), CI rewrites it and commits it to `main` for you; pull before your next edit.

## How it works

- **Plates** — each section is drawn for 3 widths (desktop 840, medium 600, compact 360) × 2 themes. The README
  shows them at `width="100%"`, so the whole column scales as one; a `<picture>` picks the width variant.
- **Theme** — every plate appears twice, linked with `#gh-light-mode-only` / `#gh-dark-mode-only`; GitHub's CSS
  hides the copy that doesn't match the viewer's GitHub theme (including "sync with system").
- **Text** — fonts are subset per plate and embedded, and every line is positioned by `kit/svg.py` from the real
  glyph advances, so the plates render identically everywhere.
- **Motion** — the figure, the cursor and the contribution "city lights" are CSS keyframes inside the SVGs. They
  are already mid-loop at load, loop seamlessly, and stop under `prefers-reduced-motion`.
- **Data** — `data.py` reads the public contributions calendar and checks that the daily counts add up to the
  header total before using it. If GitHub can't be read, the build reuses the last published `data.json`; if
  that is missing too, the build fails and the previous plates stay live.

## Automation

`.github/workflows/build.yml` runs on every push to `main` that touches `studio/`, daily at 00:15 Asia/Manila,
and on demand (Actions → Build profile → Run workflow). It force-pushes a single fresh commit to `output`,
so the daily rebuild never adds commits to `main` — the README's image URLs stay the same and the images behind
them change. The only commit CI ever makes on `main` is a `README.md` refresh when `studio/` changes what it
lists. Scheduled runs also re-enable the workflow so GitHub doesn't pause it after 60 days of inactivity.

## Avatar

`assets/avatar/avatar.png` is the 920×920 GitHub profile picture (avatars can't animate). For a still of the
README figure in the same format, run `figure.avatar_png(path)` from `kit/figure.py`. Upload either at
github.com/settings/profile.

## Credits

Departure Mono (Helena Zhang) and JetBrains Mono (JetBrains), both SIL OFL 1.1 — see `assets/fonts/`.
Brand icons from [Simple Icons](https://simpleicons.org) (CC0); logos belong to their respective owners.
