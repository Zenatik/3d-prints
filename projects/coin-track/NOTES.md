Pockets/keys are two-stage: vertical walls to key_wall, then a -45 deg tapered extrude to key_d
(roof instead of flat ceiling; max flat ledge ~1.15 mm at open edges). Keys: vertical to key_wall-0.05,
then -45 deg taper to key_d-0.2. build_test.py still has the old single-stage pocket/key code -> port the
two-stage version (see the in-doc edit script) before regenerating.
Placement: set transform2 on all occurrences then d.snapshots.add(); first addNewComponent occurrences
of Track refused transforms -> recreate via addExistingComponent and delete originals.
2026-12-06: Replaced cross node keys with horizontal back dovetail splines (glueless).
 Groove at each track end on back face, centered on seam: mouth half 1.5, 15deg flare to 1.2 deep, 45deg roof to 2.2, flat top.
 Spline = groove minus 0.15 (half-widths) and top at 2.05; length = N * trk_w. Extra cut at track bottom end removes
 knife-edge sliver (region y<roof line, z 1.2..2.2) -> leaves ~1.4 mm flat ledge at z=2.2 under the lap wedge.
 Params added: spl_mouth, spl_flare_h, spl_d, spl_clr. key_* params now unused.
 TODO: spline snap stop or frame uprights; base rail + shutter; top rail; port all of this into build_test.py.
2026-12-06 (later): Option B chosen. Removed back splines/grooves + sliver cut. Track now has ONE full-length vertical
 female dovetail groove centered on its back (grv_mouth 1.9 half, 15deg, grv_d 2.0 -> top width 4.87, 1.0 mm wall left
 behind coin channel). Backboard component: plate board_t 3.0 + male ribs at column pitch (clearance grv_clr 0.2/flank,
 rib height 1.8). Cap strips kept (front lips + accent color). Ends = single 45deg lap only.
 Vertical capture is by frame: base rail/shutter below, top rail above.
2026-12-06: Base rail added to saved doc coin_track via build_base.py (TemporaryBRep -> base features, R placement).
 Parts: Base rail lower (2 col) [prints as-is, shutter pocket open on top], Base rail upper (2 col) [print split-face DOWN],
 Shutter (2 col) [flat, tabs up], Spring 5x15 x2 (buy). Split plane y = br_shut_y + br_clr = -15.8; 4 pegs 4x4x3 (0.15 clr).
 Coins rest on shutter top y=-16. Shutter: closed slot z 8.7-12.8, open (pushed 5 back) 3.7-7.8 = drop opening.
 Spring pocket per end tower x=+-45.2, axis y=-17.2, z -0.6..13.4 (1 mm preload). Tab stop captured between halves.
 Checks: no interference closed/open; 3 mm coin path clear when open.
2026-12-06: Replaced 2-col base rail with per-column BASE MODULE (build_base_module.py): lower/upper halves 37.2 wide,
 PULL-to-release shutter (no slot -> no thin ligaments): plate rear edge closed z3.2 covers drop opening z3.7-7.8, pull 5 -> 8.2.
 Spring 5x15 per column in a bore in the UPPER half above the plate (axis y=-17, z11-25), tab on plate z9-11; shoulder hard stop.
 Coin rest y=-20; split y=-19.8; module z -15..27, y -30..0. Gang bar (2) drops over the pull lips (slot opens down).
 Fixed: drop opening now cut through split plane (removed 0.2 mm ledge at coin edges). Checks: no interference, coin path clear.
2026-12-06: Base module upper now has (in its base feature body): back dovetail POST = backboard section (plate z -3..0, x full
 module width, y 0..br_post_h=20) + male rib (same profile as backboard rib) engaging the track's back groove; and two FRONT LIPS
 (x 16.2..18.6 each side = in front of wall tops, z D+0.2..D+2.2, y -D..-D+7.5) under the cap strips. Backboard bottom cut
 to y=20 so it stacks on the posts. build_base_module.py does NOT yet include post/lips -> port before regenerating.
2026-12-06: Front lips replaced (absorbed) by GUSSETS on base module upper: x = strip footprint (hW-X1..hW each side), from z=D+0.2
 up under the strip's 45deg bottom end (0.2 gap, parallel) to a peak at strip front-bottom corner (z=zt, y=-0.2), then sloping
 down (34.7 deg) to the module's front top edge (z=zf, y=-D). Reads as the accent strips continuing to the front.
2026-12-06: Exported 10-13 (base lower/upper, shutter, gang bar) from occurrences (world = print orientation).
 TOP CAP (1 col) via build_top_cap.py (component got named 'Top cap (1 col) (1)'): seam at stack top; bottom = max(-z, z-zt)
 so it sits on the top track lap and over strip tops; back groove (rib in the 45 wedge part), groove filled above board top;
 straight 34x3.5 channel + 45deg funnel (2.5 front/back, 0.8 sides) at top; 3 mm front-top chamfer; rear lip hooks over
 backboard top (0.2 clr, 6 mm drop). Print upside down (top face on bed). ~8.5 g. No interference; entry path clear.
2026-12-06: SNAP PEGS (build_snap.py). In the 4 mm back wall at x=+-peg_x(12): forked pegs (3.0w x 2.6z x 6 long, 0.6 slot,
 0.3 mm rounded bumps at y=-4.5, 45deg tip lead-in, tip parallel to the lap) hang below every track's bottom lap; sockets
 (0.1 clr/side, 0.5 deeper, open to back face, dimples r0.65) in every track's top lap. Base module upper gets sockets (closed
 at z=0); top cap gets pegs. Track: added via base feature 'snap tools' + combine join/cut. Zero interference in assembly.
 Previously exported 01 Track is now SUPERSEDED.
2026-12-07: v3 REDESIGN (build_v3.py, new doc, unsaved 'Untitled' -> user to save as coin_track v3). N lanes x NS modules (2x2).
 U body: back 3, outer wall 2.4, dividers 1.6 (+1.0 tongue into face groove), channel 34 x 3.5, 45deg half-dovetail ridge
 on outer walls (z 2.0..6.5, proj 1.5), 0.8 coin chamfer on top inside edges. H=166.
 Faces slide on (0.2 clr hooks), STAGGERED half a module: end piece (stub+H/2=95, used top+bottom rotated 180 about z),
 full pieces 166. Windows 26 wide with 3 mm end bars (face stays one piece). Face skirt carries 2nd ridge for rails.
 Rails (side border) slide on face ridges, joints at U joints (staggered vs faces), plate overlaps face front 3 mm.
 Base: N-lane lower/upper, same shutter/spring/gang bar mechanism, 12 mm U-profile stub with ridges + detent bumps
 (r0.6, 0.15 interference) so bottom face clicks on. Crown: stub + bumps, funnel, overhang captures face/rail tops.
 Checks: zero clashes, 3 mm coin path clear. Backboard dropped. Concern: 42 mm deep base under ~386 mm column = tippy.
2026-12-07: v4 (build_v4.py, rebuilt in place in the unsaved Untitled doc). Faces replaced by SNAP-ON strips, continuous windows.
 U dividers + outer walls carry a 1.6 wide tongue 3 mm proud of wall front with r0.5 beads (0.2 proud/side, z 8.7).
 Spine (9.6 wide, lips 4, raised mullion 5.6 wide to z 11) and border rails (outer lip + frame body to x=42, back to z=0)
 clip on: slot 0.05 clr/side, 0.8 flex walls with 0.8 reliefs, bead groove r0.55, 0.35 mouth lead-in; 0.15 entry interference.
 Bricked: end pieces 95 (stub+H/2), full 166; joints at 83/249 vs U joints 0/166/332. Base/crown stubs carry tongues.
 Ridges, skirts, window bars, detent bumps removed. Overall width 84. Zero clashes, coin path clear, 10 coins/lane.
2026-12-08: Spine/rail wings beveled 45deg (no face-down overhang). Spine/rail end chamfers removed (square, flush seams).
 U bottom (and crown stub bottom) now has a 45deg MALE lap (leg cham-0.15 = 0.65) under each channel side wall + back wall,
 filling the lower module's 0.8 FEMALE top chamfer; channel faces stay flush across the joint, lap self-centers the stack.
 Checks: zero clashes, coin path clear, nothing intrudes into the 34 x 3.5 channel envelope.
2026-12-08: FIX prismy() axis bug (long dim was diagonal in xz, not along y) -> it punched ~0.5x0.7 mm square holes through spine/rail mid-length and the slot-mouth lead-in was missing. Now correct; spine/rail have 0 inner loops.
2026-12-08: SIDE-BY-SIDE TILING. Body edge walls = div/2 (0.8) with HALF tongue (bead on lane side only); body width = N*pitch
 (2 lane = 71.2). Two bodies butted -> 1.6 divider + full tongue, standard spine clips across the seam and locks them.
 Back face: half-bowtie pockets (1.8 deep, 8 long each side, neck 1.5, end 3.0 half widths) at H/4 and 3H/4 on each edge;
 printed bowtie key (0.1 clr) presses in from the back across the seam. Rail now stands in for the neighbour body: solid half
 tongue + body against the 0.8 edge wall, single flexing inner clip wall. Rail width 4.8 past edge -> overall 80.8.
 Checks: zero clashes; join test (2 bodies + seam spine + 2 keys) zero clashes; lane pitch across seam 35.6 = interior.
 TODO: base/crown tiling (per-body bases joined; gang bar spanning), rear heel snap (option C) once base settled.
2026-12-08: div 1.6 -> 2.4 everywhere (edge walls 1.2, half tongues 1.2), tg_w 2.4, raise_w 3.2. Pitch 36.4; 2-lane body 72.8, column 82.4. Clashes/join/coin path all clean.
2026-12-08: SNAP -> 45deg SPLIT DOVETAIL. Male on every divider: neck 0.8 (width = div 2.4), 45deg flare 1.2/side (top 4.8 wide,
 z 6.5..8.5). Body edges carry HALF male (flare on lane side, flat at seam); two bodies butted = full male, the spine (female,
 0.15 normal clr) slides down and clamps them. Rail = solid stand-in for the neighbour half + hook under the body half.
 Bowtie keys, beads, clip reliefs removed. Spines/rails ONE PIECE (BRICK=False) 356 long for 10 high: fits H2S plate at ~20deg.
 15 high (522) does not fit even diagonally -> set BRICK=True. Assemble: base, stack bodies, slide spines/rails down, crown.
 Checks: zero clashes, coin path clear, join clean, pitch 36.4 at seam, 0.25 mm x-shift of seam spine collides (locked).
2026-12-10: Rail BACK LIP: body back edges get a 2.0 x 45deg chamfer; rail carries a matching 45deg lip (0.15 clr) seated in it
 -> rail clamps the body edge front (dovetail) + back (lip); prints support-free face-down. Applies to every body/joint.
 BASE SOCKET replaces the base stub: base upper top = floor at y=0 with female coin chamfers (bottom body's male lap seats in it);
 12 mm socket walls: heel behind the bodies (z -15..-0.15), cheeks outside the rails (3 mm), front tabs in front of spines/rails
 only (lanes open). Detent bump r0.6 on each cheek (0.15 interference) clicks into rail dimple (rail has one at each end).
 Spines/rails now y 0..344. Lock tests: rail +x/+z/-z blocked; column held in base via heel (back) + front tabs (through rails).
 Base upper ~105 g (heavy heel). Whole-unit forward tipping on 42 mm deep base still unsolved -> foot/stand/wall mount.
2026-12-10: removed base socket front tab in front of center spines (only rail end tabs remain).
2026-12-11: v5 (build_v5.py, own scratch doc, unsaved). Self-contained module that tiles side by side.
 Base and crown now N x 36.4 wide (72.8 for 2 lanes); base cheeks/front tabs removed, back heel kept.
 Spines/rails run 12 mm down into the base (356 long) over the same male dovetail; 0.15 click to base (front bumps) and to
 crown (bumps on stub dovetail top). Same bump pattern on edges and dividers, so seams behave like interiors.
 Base halves tied by a one-piece lock comb (dovetail keys from the back). Dock mount: two 45deg grooves across the bottom
 (neck 1.8, depth 1.5, z=-8 and 19) + x-detent dimple per lane in the rear groove.
 FIX (v4 bug): spring bore was closed by a 0.1 mm skin, springs could not be installed. Bore now opens downward.
 The 2026-12-11 v4 test export has this defect in its base upper.
 BRICK option dropped (it no longer ran in v4); a 15-high column needs a split-strip design.
 Checks (static, coin path, seam, width, locks, mount, assembly sweeps) pass at 1, 2 and 5 lanes. Max flat bridge 4.9 mm;
 two 1.9 mm triangle ledges under the heel corners. Nothing test-printed yet; click strength is unproven.
2026-12-11 (review fixes): clicks were defeated by joint play (strip can shift 0.15-0.2, bumps engaged 0.15). Bumps deepened:
 base click 0.35, crown click 0.56 above the dovetail top, comb 0.51 above groove floor, so about 0.15 stays engaged with the
 part shoved to the end of its play. New check locks_with_play. Still rigid bumps with no flex member: holding force unproven.
 Crown: funnel front flare 3.5 -> 2.5, side 0.5 -> 0.4, front chamfer 2.0 -> 1.0 (front wall was a knife edge; sides 0.7).
 All checks pass at 1, 2, 5 lanes.
 Deferred minors: sealed r0.65 voids inside rail ends (unused crown dimple), 0.9 mm base walls beside the coin slot, no
 lead-in on base slots, unused dimples visible on strip fronts, comb plate stands 1.6 proud of the back, gang bar lifts off.
2026-12-11: v6 (build_v6.py, own scratch doc tagged v6; v5 doc untouched). Design: docs/2026-12-11-v6-top-gate-design.md.
 One-piece base replaces upper, lower, comb and pegs. Gate rests at y=-0.8 so coins sit level with the base top (all 10 show;
 10 coins = 329 of the 332 stack). Gate: 45deg dovetail slide, 23.6 wide, spring tab below, two hook arms flexing sideways in
 the print layers (about 1.3% strain), tongue with a finger slot (replaces the upturned lip, which could not print with the tab).
 Gang bar now has ribs that drop into the tongue slots. Assembly: spring in from the top, gate in from the back until the hooks
 catch (rear face of notch = closed stop, tab hits the end of its slot = open stop). Back heel notched per lane for the gate.
 Coin slot 34 wide (outer walls 1.2). Base side dovetail grooves (z=-9, 19) take end caps; crown caps peg into rail-end sockets.
 Caps are left/right mirror parts, fitted at outer ends only; overall width 82.4 for 2 lanes. Rail has a socket at each end.
 Caps go on before the rails. Checks (static, coin path incl. gate open, level, seam, width, flush, locks, locks with play,
 crown walls, mount, assembly sweeps) pass at 1, 2 and 5 lanes. Not self-reviewed by a second agent; not printed.
 Deferred: base is still 30 mm tall (could be about 18 now); dimple pockmarks on strip fronts; crown cap click is a rigid bump.
2026-12-11: v7 (scripts/build_v7.py, scratch doc tagged v7). Replaces the v6 top gate.
 A PRESS release is impossible with a straight blade: the pusher follows the blade through the coin channel and holds the coins up
 (rod top = blade top). A PULL works because the blade leaves toward the user. So: pull handle on top, spring return.
 Blade (5 wide x 2.4, y -4.3..-1.9) runs in a closed tunnel (5.4 wide, roof 1.6) across the coin slot; coins rest at y=-1.9 (1.9 below top).
 Neck through a 2.6 slot in the top roof (z 7.8, open at the front), grip fin 7 high. Pull travel 5.4: rear end 1.8 -> 7.2, clear of the slot (2.7-6.8).
 Stops: closed = blade rear end vs tunnel back wall (0.2 gap), open = post vs plug rib (z 15.4). Compression spring 5 OD x 13.5 in the bore
 ahead of the blade (rest 13.5, pulled 8.1), seat plate on the blade. Spring plug (per lane) goes in from the front last, rib fills the slot
 flush to the top; click bump on the plug, dimple in the bore floor (so blade and spring slide in clean).
 Base is one piece again; no gate guide, hooks, tab path or gang bar. End caps now slide in from the back on two front-to-back
 dovetails (y=-16.5, -25), blind at the front (z 25.5), click bump at z=22; nothing is exposed on the top. Rails lock the caps against
 backing out. User accepted the 5.4 mm bridges (tunnel roof, spring bore); slot splits the roof into 1.4 mm ledges.
 Checks (static, coin path incl. blade pulled, level, seam, width, flush, locks, locks with play, crown walls, mount, tunnel walls,
 assembly sweeps from the front) pass at 1, 2, 5 lanes. Overhangs: only 5.4 bridges, 4.8 groove roofs, 1.9 heel ledges, 2.0 blade neck underside.
 Open: plug is held by a rigid click against spring preload (about 0.5 N est.), unproven; blade is retained only by the plug rib (pull it
 and the plug must be in). Not reviewed by a second agent; not printed.
2026-12-11: v8 (scripts/build_v8.py, scratch doc tagged v8). Base split horizontally at the blade top (y=-2.4); no plug, no open slot.
 Reason: handle was 1.5 mm from the coins (no finger room) and v7 needed a plug. Now: lower holds tunnel, spring bore (under the blade bar,
 closed front wall z=23.7), strip slots, mount grooves; lids are flat 2.4 mm plates over it: a back piece (heel, z<6.5, male dovetails) and a
 front piece (z>11.15, handle slot). They cannot be one piece: the strip slots cut the lid between them (the lower joins them).
 Order: spring and blade drop into the lower from above -> lids drop on 3.4 mm behind final, slide forward onto 45deg hook lugs (0.9 high,
 3 long, two per lane per lid) -> caps from the back -> strips. After the strips go in they stop the lids sliding back (0.15), so the hooks stay engaged.
 Handle: post (4 x 2 x 9.4, one width so the lid can drop over it) at z 18.2-20.2, so 11.7 mm of air behind it for fingers; pulled it reaches 25.4.
 Slot 4.4 wide, closed both ends (z 18.0-25.6, wall 1.4 at the front). Open stop = post at the slot end, which pushes the front lid, so the hooks carry that load.
 Spring (5 OD, 13.5 free, 8.1 pulled) sits below the bar, seat plate hangs from the bar, front wall of the lower is the fixed end.
 Coins rest at y=-2.4 (2.4 below the top, was 1.9). Closed stop = bar rear end vs tunnel back wall; pull travel 5.2 (rear end 1.8 -> 7.0, slot ends 6.8).
 Caps unchanged from v7 (front-to-back dovetails). Tried a cap lip over the lid edge: dropped (leaves a groove at butted sides and thins the lid).
 Checks as v7 plus lid locks and lid drop-and-slide sweeps; all pass at 1, 2, 5 lanes. Overhangs: pockets in the lid underside 4.9 wide, dock grooves 4.8.
 Open: lid hooks are rigid, 3 mm long (retention is small, load is mostly the pull stop); blade has no retention except the lid; not reviewed, not printed.
2026-12-11: v9 (scripts/build_v9.py, scratch doc tagged v9). Back lid removed: it covered nothing (only the 0.9 mm of blade rear and the base top fill).
 The lower is now solid to the top (y=0) behind the coin slot, with a blade window (z 1.6-3.0, over the tunnel) so the bar drops straight in.
 One lid left, over the blade/spring only (z>6.8, handle slot), on the same drop-and-slide hooks (one lug pair per lane, z 14). 2 base parts instead of 3.
 Lid gets 5.6 wide notches (to z 12.1) around the strip male dovetails so it can sit 3.4 behind final while the lower is solid there.
 All checks pass at 1, 2, 5 lanes (assembly sweeps now test the lid against the full lower). Lid is 3.8 g at 2 lanes, a 2.4 mm plate: thin and flat, prints face-down.
 Open: same as v8 (rigid 3 mm hooks carry the pull stop; spring spec; no coupon, no second review, not printed).
