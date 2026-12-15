# coin-bank-v7

**Status:** final release in `prints/`. The 2026-12-12 joinery changes (7 parts) haven't been test-printed yet.

## What it is
Bank-vault styled chore-coin bank, one per kid.
- **Cartridges:** two walls of v6 chore cartridges (5 columns × 2 rows per side) back to back on a central spine.
- **Coin path:** a released coin rolls down the run block ramps into the wallet cavity at the back.
- **Vault:** a removable vault drawer pulls out the front, behind a portcullis held by rack-and-pinion key locks. Kid key (C/T) + parent key (H), both needed.

## Fusion documents
- **coin bank v7 - v6 cartridges** (project "Chore Chart Coin Tracker"): source of truth.
- **Frozen, do not modify:** `coin bank v5`.

## Joinery (glueless except the name plates)
| Joint | Type | Assembly |
|---|---|---|
| Run block → plinth | 2× 45° sliding dovetail along the length (y = ±44, 0.2 clr, peaked groove roof) | slide in from the back, stops at the front |
| Door frame → plinth + run block (vault wall) | 2× vertical 45° dovetail rails (y = ±39.5), groove spans the plinth/run block seam | drop in from the top |
| Decks → run block | V-notched deck edges + 45° run block lips (1.2 mm) | slide in from the back |
| Deck end trims | trim strip at both ends of each deck; covers the door-frame groove; notched to ride over the lips | part of the deck |
| Spine → facades | 45° male dovetail on both ends. Front: full height, facade groove open at the bottom. Back: 38 mm male (z 175–212.7), keyhole entry pocket in the back facade, so the wallet lip stays solid | front facade slides down; back facade: hold 90 mm up, push in, slide down |
| Back facade → plinth + run block | vertical dovetails (original) | slide down |
| U-frames ↔ spine | spine faces thickened to y = ±7.4 above the decks, so the frame lips bear on it after 0.4 mm (frame body stays clear) | spine drops in last |
| Roof → spine | 2× tenon 16 × 4 × 4 mm into slots (0.2 clr), replaced 3 mm pegs that snapped | drop on |

**Assembly order:**
1. Plinth
2. Run block (slide from the back)
3. Door frame (down from the top; must go **before** the decks)
4. Decks (slide from the back)
5. Spine
6. Front facade (slide down), then back facade (hold ~90 mm up, push in, slide down)
7. Roof, U-frames, cartridges, top caps

## Print files
`prints/` holds every part as **3MF + STL**, plus **STEP** for the parts changed since 2026-12-12. The older parts were exported as 3MF only, so their STLs are converted from those 3MFs. See `prints/README.txt`.

**Orientation:** files are in **model orientation**, as the original release was. The filename says how to print when it isn't obvious (e.g. Roof "UPSIDE DOWN, top on bed"). This is an exception to the repo rule; re-export in print orientation on the next full re-release.

## History
- `NOTES.md`: dated change log.
- `docs/handoff-2026-12-07.md`: full context from before the joinery rework.
- `scripts/`: the Fusion scripts that made the 2026-12-12 changes. They're kept for reference: they edit the live doc and are not idempotent.
