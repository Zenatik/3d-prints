# enso-parametric-coin-system

**Status:** final (template v1). 3-part snap fit proven in test prints; 1-part and 2-part layouts and the tight 3-part tail edge are untested (see Open items).

## What it is
A parametric snap-fit coin system that prints multicolor coins **without an AMS**: colors come from layer-height filament swaps, and separate parts for the ring, head (front) and tail (back) give each face its own color. Three layouts share one set of parameters:
- **1-part:** one body; swap at half thickness for a split-color ring.
- **2-part:** ring + tail in one piece (back on the plate), head snaps in from the front.
- **3-part:** tail drops in from the front, head snaps in and locks it. Both faces print as top surfaces for the cleanest detail.

Tails come with a text back (top arc, center, bottom arc) or a sunburst back, engraved or raised, with an optional stiffening ring. Published as the shareable version of the private `coin_templates` doc (same geometry, without the CT monogram tail).

**Nozzle override:** this project is designed for the **0.2 mm stainless nozzle** (fine text, 0.16 mm snap). Default layer height 0.08–0.12 mm.

## Fusion documents
- Fusion models are generated, one coin type per document, by `scripts/build_enso.py`: set `COIN_TYPE` (`1part`, `2part`, `3part`), the head/back art (`text`, `svg`, `sunburst`, none), the 3-part head/tail style and the two texture switches at the top, then run it in Fusion. It opens a new unsaved document (about 25-40 timeline items); to change the art type, run it again. Sizes, text lines and texture settings stay live Fusion parameters.
- `cad/archive/` (local, git-ignored): the earlier all-in-one Fusion files (one document with every art type as its own body, 330 timeline items). Kept for reference; `scripts/archive/build_all_bodies.py` is the script that made them.
- Art: `art/enso-coin.svg` is the current ring art; earlier revisions are in `art/archive/`.
- `enso_parametric_coin_system` v5 in `_ARCHIVE`: the previous version (variant bodies, 14 print files). Frozen; the Parts table below still describes its exports.
- `coin_templates` (same folder): private superset with the CT monogram tail; personal coins are copied from it into `designs/`
- Frozen / do not modify: `coins_snapfit_all` (`_ARCHIVE`, the v2–v4 snap-fit test history)

## Parts
All parts at 33 mm × 3.0 mm defaults. Print each one as exported (already oriented). Grams are at 100% infill, PLA.

| # | Part | Qty | Colour / swap | Orientation | g |
|---|---|---|---|---|---|
| 01 | 1P coin, text back | 1 | body; optional swap at 1.50 mm for a split ring | back down | 2.5 |
| 02 | 1P coin, sunburst back | 1 | same as 01 | back down | 2.5 |
| 03 | 2P ring-tail, text back | 1 | one colour | back down | 1.7 |
| 04 | 2P ring-tail, sunburst back | 1 | one colour | back down | 1.7 |
| 05 | 2P head | 1 | base, swap at 0.80 mm for art | base down | 0.8 |
| 06 | 3P ring | 1 | one colour | back down | 0.4 |
| 07 | 3P head | 1 | base, swap at 0.80 mm for art | base down | 0.8 |
| 08 | 3P head, stiffening ring | 1 | base, swap at 0.80 mm (ring takes the art colour) | base down | 0.9 |
| 09 | 3P tail, engraved text | 1 | one colour | flipped, back face up | 1.1 |
| 10 | 3P tail, engraved sunburst | 1 | one colour | flipped, back face up | 1.1 |
| 11 | 3P tail, raised text | 1 | field, swap at 0.80 mm for letters | flipped, back face up | 0.8 |
| 12 | 3P tail, raised sunburst | 1 | field, swap at 0.80 mm | flipped, back face up | 0.9 |
| 13 | 3P tail, raised text, stiffening ring | 1 | field, swap at 0.80 mm | flipped, back face up | 0.9 |
| 14 | 3P tail, raised sunburst, stiffening ring | 1 | field, swap at 0.80 mm | flipped, back face up | 0.9 |

A coin uses: 1-part = 01 or 02; 2-part = 03 or 04 + 05; 3-part = 06 + 07 or 08 + one of 09–14.

## Hardware to buy
- none (glueless snap fit)
- Optional: metal disk, 30 mm diameter (must be under 30.6), 0.5 or 0.8 mm, for a heavier 2/3-part coin. Set `disk_thickness` to the **measured** thickness; the coin grows by that plus 0.1 mm (3.6 or 3.9 mm). Assembly: tail into ring, drop in disk, snap head in. 1-part coins only get thicker; the disk does not go in them. Untested in print.

## Key parameters
**Settings you edit** (`.scad` customizer in `scripts/enso_parametric_coin_system.scad`; the Fusion doc built by `scripts/build_enso.py` has the numeric ones as live user parameters):
- Coin: `coin_diameter` 33, `coin_thickness` 3.0, `design_depth` 0.5 (raised height or cut depth, both faces), `stiffening_ring`, `disk_thickness` 0 (optional metal disk, see below).
- Head and tail, identical options each: `*_type` (text, svg, sunburst, none), `*_style` (raised, engraved), `*_diameter` (SVG: its width), `*_svg` file, and `*_text_top/center/bottom`.
- Layout: `coin_type`, `part`, `view`, `ring_style` (standard or "no" ring).
- Field texture (ironed PLA Silk gets no shine on flat faces): `head_texture` and `tail_texture`, each none, crosshatch, radial, rings, snowflakes, ribbon, stars, plaid or pine (`.scad`). Fusion has cross-hatch only (`HEAD_TEXTURE` / `BACK_TEXTURE`). Not yet test printed.

**Fixed `k_` constants** (tuned from test prints; edit the file, not the customizer): fit (`k_fit_clearance` 0.1, `k_snap_interference` 0.16, `k_snap_axial_play` 0, `k_tail_side_clearance` 0.05), `k_recess`, `k_front_base`, rims, chamfers, groove, text sizing, sunburst. **Calculated** (`H`, `Rr`, `zft`, ...) are derived and never edited.

Depth limit: `zl < zfi`, i.e. `2 x design_depth < thickness - 2 x k_recess - k_front_base` (0.9 mm at 3.0 mm thickness). An engraved head gets `design_depth` thicker so its floor stays 0.8 mm; the head underside (`zfi`) is the same for both styles.

## Open items
- Test print the 1-part and 2-part layouts.
- Test print the tight 3P tail edge (`tail_side_clearance` 0.05 mm, 0.21 mm press past the ridge). If it is too hard to press in, raise it to 0.10.
- Fusion cannot taper text on a path or digits, so engraved text in the Fusion doc has straight walls; the `.scad` version builds a 45° layer-step chamfer instead.
- MakerWorld listing: see `docs/makerworld.md`.
