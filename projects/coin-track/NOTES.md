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
