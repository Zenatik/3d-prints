# coin-track: self-contained column module + dock mount (rev 2)

Date: 2026-12-11. Status: awaiting approval. Nothing modelled yet.

## Intent
Track, rails, spine, crown and base form one unit that works with no other parts. Docks are swappable coin handlers (compartments, rolling tracks, slides, tube stacking). The only thing a dock and a module share is the mounting interface.

- **Goals:** module holds itself together when picked up by any part; releases coins on its own; bases butt together at lane pitch with one base design.
- **Non-goals:** any dock design, tipping/stability, locks, decoration.
- **Failure even if it prints:** a part drops off when the unit is lifted, or modules need left/right/middle bases.

## Approaches (how the base holds the rails)
1. **Rails and spines run down into the base (chosen).** The base carries the same 45° male dovetail as the bodies. No cheeks, and a seam spine clamps neighbouring bases too.
2. Keep side cheeks on the base. Breaks side-by-side joining.
3. Bolt-on end cheeks. Modular, but two extra mirrored parts.

## Changes from v4
Coordinates as in `build_v4.py` (x across, y up, z depth). Base floor y=0, bottom y=-30.

| Item | Change |
|---|---|
| Base width | 88.7 → 72.8 mm. Side cheeks, cheek detents and front tabs removed. Back heel kept. |
| Base upper | Slots for spine and rail, y -12..0, with the male dovetail and back-edge chamfer continued down. Clear of the spring bore (top y≈-14.3). |
| Spine / rail | 344 → 356 mm. Fits the plate angled about 20°. |
| Strip → base | Detent click in the base slot (0.15 interference). |
| Base upper ↔ lower | Today: loose pegs only, so the lower falls off when lifted. Replace with a glueless positive lock (sliding dovetail or hooks). |
| Crown | Today: sits by gravity. Add a click to the strips. |

| Crown width | Added during planning: v4's crown is also 88.7 wide, so it becomes 72.8 too. |
| Base lock | Added during planning: one comb of dovetail keys slid in from the back. |

Shutters, springs, gang bar and U bodies are unchanged.

## Mounting interface (builder's proposal for "any dock")
- Two 45° female dovetail grooves running **across** (x) the bottom face, at about z=-8 and z=19, clear of the coin slot (z 2.7..6.8). Mouth 1.8, depth 1.5, roof 4.8 (bridge under 5).
- Modules slide onto a dock's rails from the end. Shutter pull is at right angles to the slide, so it cannot drag the module off. Also holds against lifting.
- A detent sets the position along x.
- **Coin exit:** straight down through the bottom face, one 34.6 × 4.1 slot per lane at 36.4 pitch.
- A dock must provide the two rails and leave the slots open (33 mm free drop before a coin touches anything).

Without a dock the module releases coins only when held or raised: set flat on a table, the slots are blocked.

## Printing
No supports. Base lower flat bottom down; base upper split face down; strips front face down.

## Checks before "done"
Zero interference; coin path clear; lock tests (strip ±x/±y/±z, base halves, crown) collide; two modules side by side with a seam spine, zero interference. Coupon first for the strip-into-base slot and the mount dovetail.

## Left to the builder
Lock method for the base halves, detent sizes, slot lead-ins; clearances from the AGENTS.md table.
