# coin-track v6: one-piece base, top gate, flush end caps

Date: 2026-12-11. Status: awaiting approval. Nothing modelled yet.

## Intent
Coins rest level with the top of the base so they all show; fewer base parts; outer ends flush with the rails.

- **Goals:** every coin visible; base is one print; 1..N side-by-side joining and the dock mount unchanged; outer faces flush at the rail width (82.4 mm for 2 lanes).
- **Non-goals:** docks, tipping, locks, a stronger rail/crown click (still unproven).
- **Failure even if it prints:** a gate comes out on its own, or a coin catches on its way down.

## Approaches
1. **One-piece base (chosen).** No halves, pegs or comb.
2. Two halves with a built-in dovetail. One more print, only useful for a second colour.

## Base (N x 36.4 wide, y -30..0, z -15..27 as v5)
- **Gate:** top face at y=-0.8 (clears the bottom module's lap), 2.5 thick, 45 degree dovetail section, 23.8 wide at the bottom and 18.8 at the top. Leaves 0.8 walls to the rail/spine slots. 5 mm pull, upturned finger lip in front.
- **Guides:** open-top dovetail channel, only in front of and behind the coin channel.
- **Spring:** 5 x 15, in an open trough under the gate (z 8..24), pushing a tab under the gate to close it.
- **Assembly:** drop the spring in from the top, slide the gate in from the **back** until two snap hooks catch. No pre-compression by hand.
- **Retention:** the hooks flex sideways, within the print layers (strain 2% or less), and are the closed stop. Squeeze them to remove the gate.
- **Back face:** one notch per lane for the gate path, cut up through the back heel so nothing bridges. The heel remains at each divider and edge.
- **Coin exit:** 34 mm wide slot straight down; outer walls 1.2 (v5: 0.9).
- Rail/spine slots, clicks and mount grooves as v5.

## End caps (outer ends only; left and right are mirror images)
- **Base cap:** 4.8 wide, follows the base side outline, recess for the rail. Slides down on two 45 degree dovetails into grooves in the base side face. Grooves stay hidden at a seam.
- **Crown cap:** 4.8 wide, matches the crown profile, sits on the rail end with a clicking peg into a socket in the rail (socket at both rail ends). The crown wall is too thin for a groove.

## Parts, 2-lane module
Removed: base upper, base lower, lock comb. Added: base, 2 base caps, 2 crown caps. Gang bar is refitted to the new finger lips. Bodies, spine and crown unchanged.

## Printing
No supports: base bottom down, gate flat, caps on their outer face.

## Checks before "done"
v5's checks adapted, plus: gate retained at both ends of travel (shoved to its clearance); coin path clear from rest to the bottom exit with the gate open; assembly sweep of spring then gate; caps flush and lock tests; seam with no caps.

## Risks
- Snap hooks are small features; print a one-lane base coupon first.
- A narrow gate under a 33 mm coin: confirm coins do not lean or snag on release.
