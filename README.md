# Logo ideas — Top Notch Tint & Detailing

Three first-draft logo directions for Brandon (built 2026-12-11).
**LIVE 2026-12-11 at https://topnotchlogos.vercel.app** (noindex; repo customleadz-sites/topnotchlogos, the git repo is this folder, Vercel project `topnotchlogos`, push to main deploys; `tools/` and this README are not published). Phone layout checked at 390px.
The website preview in `design-preview/` was NOT touched; no logo is on the site yet.

**BRANDON PICKED IDEA 1 (Three Bars), 2026-12-12.** Final square (1:1, 2000 x 2000) files are in `final/`: the full logo and the three bars icon, each on dark, on white and on red (PNG + SVG). The six PNGs were copied to his Google Drive at `Brandon Friesen — Website/Photos & Logo/New Logo/`. Rebuild them with `tools/build.py` then `tools/export_final.py`. Not on the website yet; no transparent versions made yet.

- **View them:** double-click `index.html` (the board: each idea on dark, on white, in one color, and in the website menu).
- **Send to Brandon:** `png/idea-1-three-bars.png`, `idea-2-icon-and-name.png`, `idea-3-round-seal.png` (or `all-three-ideas.png`).
- **Logo files:** `svg/` (letters are already turned into shapes, so they open anywhere without the fonts).

## The three ideas
1. **Three Bars** — bold stacked name (Unbounded, the site's headline font) with three slanted bars at the site's 20 degree slant. Round 2: the bars touch (no gaps) and run dark red, red, white; bar width unchanged. Round 3: each bar casts a soft shadow on the bar to its left so they look stacked, white in front. Round 4: shadow lightened (34% at its darkest), no-shadow version removed, and the all white version now has touching bars with an even lighter shadow (20%). Note: the all white version is no longer a true one color file; a cut-vinyl or stamp version would need gaps instead of the shadow.
2. **TN Icon + Name** — an icon beside the name. Round 6: the icon is Kennedy's own TN mark (slanted T and N locked together, one red flag on top), redrawn as clean vector shapes from his picture `tools/tn-icon-reference.png`. Earlier icons (joined TN tile, notch tile, tinted window) were all dropped.
3. **Round Seal** — round decal; the middle is a pane of glass, half tinted red, half clear with a shine mark. Too detailed for tiny sizes, so in the menu it sits beside the plain-text name.

Colors are the site's: grey `#202124`, off-white `#ecebe7`, red `#cf2330`, plus a darker red `#8f1620` (added in round 2). Name line is "Tint & Detailing" (no "Mobile"), per the 2026-12-10 call.

## Changing them
Everything is drawn by `tools/build.py` (fonts in `tools/fonts/`). Edit it, then run:

    uv run --with fonttools python3 "logo-ideas/tools/build.py"

Then retake the pictures in `png/`:

    uv run --with opencv-python-headless --with numpy python3 "logo-ideas/tools/snap.py"

Round 7: the description paragraph and the "Best for" line were taken off every idea on the board (Kennedy's word).
