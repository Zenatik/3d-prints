# coin-bank-v7: design log

Earlier history (v5 → v7: v6 cartridges merged, vault +48 mm, keys A–Z, brick joints, VAULT face repair) is in `docs/handoff-2026-12-07.md`.

## 2026-12-12: glueless joinery
- **Problem:** the run block, decks and plinth only located with V-ridges, so they needed glue. The door frame used diamond pegs. The spine had a dovetail at the front end only.
- **Run block ↔ plinth:** the V-ridges at y = ±44 were replaced by 45° sliding dovetails.
  - Male on the plinth: neck 3.0 at z 60.6, flare to 6.0, 45° peak to z 65.1, x −112 → 134.6.
  - Female in the run block, 0.2 clr, open at the back, closed front end = stop.
- **Door frame:** the pegs were removed and the sockets filled.
  - Vertical 45° rails at y = ±39.5: neck 3.0, flare to 7.0, peak to x −114.5. Two segments, z 18.5–58.5 and 76.5–100.5.
  - Grooves (0.2 clr) run from z 17.5 up through the run block top, so the door frame drops in from above.
- **Decks:** 1.2 mm 45° V-notch on both long edges. The run block gets lips (strip + wedge, 0.2 clr), x −113 → 134.6.
- **Spine back end:** male dovetail mirrored from the front, plus a matching groove in the back facade, open at the bottom (z 15 → 213.5).
- **Checks:**
  - Zero interference vs plinth, run block, decks, door frame, facades, roof, vault drawer, U-frames, H modules.
  - Locks verified: 0.5 mm shifts are blocked.

## 2026-12-12: deck trims + roof tenons
- **Deck end trims**, front and back, both decks (L and R are the same part rotated 180°, still print ×2).
  - 7 mm along x, out to |y| = 47, z 104.9–109.6.
  - 45° chamfers on the outer top edge and on the edge facing the cartridges.
  - Underside channel |y| 35.4–39 up to z 108 clears the run block lip, so the deck can slide in from the back. Slide path checked at 6 offsets.
- **Roof:** 3 mm pegs (snapped on the first print) → 2 tenons 16 × 4 × 4 mm with 0.8 lead-in chamfers. The spine gets slots 16.4 × 4.4 (0.2 clr).
- **Changed parts, re-exported 3MF/STL/STEP:** 10 Deck, 14 Roof, 20 Plinth, 21 Run block, 22 Spine, 24 Back facade, 31 Door frame.

## 2026-12-13: spine backs up the U-frame lips
- **Problem:** there was a ~4 mm gap between the spine (|y| 5.2) and the U-frame backs. Pressing the swing bar pushed the frames sideways into that gap.
- **Tried and reverted:**
  - Ribs on the frame posts.
  - Ribs on the spine at the posts. These forced the spine to go in before the frames.
- **Final:** the spine faces are thickened to |y| 7.4 from z 107.6 to 212.3, on both sides. The interior void is untouched.
  - The frame upper and lower lips (|y| 7.8) now bear on the spine after 0.4 mm. The frame body stays 1.8 mm off.
  - Below z 107.6 the spine is still 10.4 wide, so it fits the run block slot and the deck inner lips.
  - The underside step is 45°, so the spine still prints upright.
- **Assembly order unchanged:** frames into decks → decks slide into the run block → spine drops in last.
- **Checks:**
  - Zero clashes with frames, cartridges, decks, top caps, roof, facades and run block.
  - Spine drop path clear at 3/20/60/110 mm.
  - Every frame blocked by the spine when pushed 0.6 mm toward it.
- **Spine mass:** ~366 g → ~506 g at 100% infill. Re-exported `22 Spine` (3MF/STL/STEP).

## 2026-12-14: back facade lip solid again, keyhole entry for the spine dovetail
- **Problem:** the full-height spine groove (open at the bottom) cut a hole through the back facade's wallet-opening lip.
- **Why it was there:** the back facade drops ~90 mm onto the plinth/run block dovetails, so a 103 mm spine male needed a channel the whole way down.
- **Spine:** back male shortened to z 175–212.7 (~38 mm), 45° bottom. The front dovetail is unchanged.
- **Back facade:**
  - The old groove is filled (lip and wall below z 84 solid).
  - A straight entry pocket at z 84–124.5 (x to 137.6, y ±4.8) takes the male when the facade is held 90 mm up.
  - A dovetail-profile channel runs up to the 45° female at z 175–213.5. All of it is hidden behind the spine end and run block.
- **Install:** hold the back facade ~90 mm up (bottom just above the run block), push in, slide down.
- **Checks:**
  - Zero clashes.
  - Clear along the push-in path (dx 1–20 at dz 90) and the slide-down path (dz 0–90).
  - Facade pulled back 0.5 mm off the spine is blocked.
- **Option:** the male can start as low as ~z 165 for more engagement. Below that, the entry pocket reaches the wallet opening.
- Re-exported 22 Spine and 24 Back facade (3MF/STL/STEP).

## 2026-12-15: vault drawer finger pull
- **Problem:** the old top notch (24 × 5.7 mm) left no room for a finger. The drawer top sits 0.4 mm under the run block, and the drawer has no lip, so it was hard to pull.
- **New notch:** 28 mm wide, ~14 mm deep (z 46 → top), through the 3 mm lattice wall (x −120…−117), 4 mm 45° bottom corners.
- **Rim:** a solid 2 mm rim follows the notch outline, including the 45° corners, and is flush front and back with the diamond lattice. It closes the lattice cleanly; the corner lattice tips are filled so there are no slits.
- **Front:** flat, no inner pull lip. Fingers hook over the rim.
- **Checks:** no new clashes; pull-out path clear to 134 mm (portcullis off); 1 body.
- Re-exported 30 Vault drawer (3MF/STL/STEP), ~47 g @100%.

## 2026-12-15: rack bolts 0.75 mm longer
- Both rack bolts (kid and parent side) lengthened 0.75 mm at the inner tip, the end that reaches over the portcullis. Portcullis overlap is now 2.95 mm (was 2.2 mm). The outer end, rack teeth and cross-section are unchanged.
- **Checks:** no new clashes; locked, the portcullis can't lift; with the bolt slid back 4 mm, it lifts clear; the door-frame channel still has room for that travel; 1 body each.
- Re-exported 33/34 Rack bolt kid/parent side (3MF/STL/STEP).
