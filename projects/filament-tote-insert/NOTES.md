# Filament tote insert: design log

Tote: IRIS WeatherPro 32 qt (8 gal) letter/legal file box with gasket: https://www.irisusainc.com/products/file-box-letter-legal-weatherpro-32-qt-8-gal-gasket-box?variant=39358776770725
- 2026-12-27: Spine redesign for desiccant: trough + skirt snap-on lid (friction/bump, no dovetail), 45 deg gable roof (v1 cavity roof had near-flat overhangs), mesh vent windows on roof faces and end walls. Coupon: modeled mesh (patterns A-D) vs slicer-mesh modifiers (40/55% triangles, 42% rectilinear, 0 shells, 0-1 wall). See artifacts/test-prints/filament-tote-insert/2026-12-27_mesh-window-coupon/.
- 2026-12-27 rev3: slicer-mesh windows switched triangles -> rectilinear 20-25% (triangles seal a 2.4 mm wall). Front pad underside chamfered 45 deg. See coupon README for measurements.
- 2026-12-27 rev4: bump_r 1.2 -> 3.5 (fixes Studio floating-regions on lid); windows cubic not "rectilinear" (invalid name); frame bars round modeled windows.

## 2026-12-27 coupon rev5
- Bumps/dimples were inverted in rev1-4 (balls / through-slots); rebuilt as caps. Infill-based mesh abandoned (sealed in thin walls); Silvercell mesh is modeled single-wall geometry. New mesh = modeled louver slots; objects 3-4 use a 1-wall modifier. Floating-region warning gone.
- rev6: lid failed by peeling (skirt-down, thin footprint). Now printed on end with brim; roof-window bars run along lid length. Full lid will need the same orientation (check bridge-free windows).
- rev7: lid windows -> grid (ribs printed inconsistently); lid loose, so clr 0.15 and bumps 0.5/0.7 (interference 0.35/0.55). Windows only in the final part; walls stay solid.
- rev8: all lid windows use trough-wall grid; clr 0.10, bumps 0.55/0.80 (interference 0.45/0.70).

## 2026-12-28 v2 spine (full)
- New scad/spine_v2.scad: trough (arc-shaped wedge, vertical 47 mm cavity, rim with dimples) + 3 lids (2 closed-end, 1 middle) 96 mm each, flat roof at z=34, skirt 8..16. Coupon fit values reused (clr 0.10, bumps 0.55/0.80). Lids print on end, trough floor-down. Windows: trough end walls and both lid slopes (coupon grid sizing).
- Exports in artifacts/test-prints/filament-tote-insert/2026-12-28_v2-spine-full/. Assumptions: roof height 34, 60 degree arc faces carry the bumps. Build 3MF via scripts/build_spine_3mf.py.

## 2026-12-28 v3 spine concept + coupon (scad/spine_v3.scad)
- User idea: cut the wings, run the arc walls to the roof, drop the bumps, use a roof plate that pops under a small ridge on the walls.
- Wings: vertical wall below zw = 6 (half width 46.9). Arc walls to ztop = 34. Plate: keystone, ledge 0.8 at z 28, lip 0.6 at z 30.4, clearance 0.10.
- Hollow arc walls overhang 40 to 65 degrees, so segments MUST print standing on end (3 x 96 mm planned, plus one 290 mm flat plate).
- Coupon: 48 mm segment + 48 mm plate, slices clean (18.8 g, ~70 min). Folder: artifacts/test-prints/filament-tote-insert/2026-12-28_v3-pop-in-coupon/
- Snap strain is tiny (about 0.1% at 0.5 mm deflection, hand calc). Unprinted.

## 2026-12-28 v4 spine (user sketch) scad/spine_v4.scad
- User sketch replaced v3: trough = floor + vertical vented side walls (zw 14, inward ridge) + full-height curved end walls; lid = thin curved hat shell with skirt+hook snapping under the ridge, resting on wall tops.
- Trough prints flat; lid prints on end (3 x 95 planned for 290). Coupon 60 mm trough + 48 mm lid slices clean (17.8 g). v3 is superseded.
- v4 update: added end-wall lip (2.5 mm ledge under the lid roof, both end walls); coupon lid moved to one end to test it; overlap 0.0 mm3; slice clean.
- v4 fix: lid roof was missing (two separate arcs). Inner cut now offset(envw(ztop)) so the roof is one piece; mesh has 1 connected component; slice re-run.

## 2026-12-28 v5: pull tab + modular trough (scad/spine_v5.scad)
- Coupon feedback: v4 lid snaps and releases fine but has nothing to grip.
- Lid: centred thin pull fin (1.6 thick, 6 tall, top z 40; the first mushroom-head tab was too wide for the spool curve and was dropped). 45 deg ramped ends, prints on end with no support.
- Trough split into E (end wall, x2) + M (middle) so each piece fits small beds (95 / 99.8 / 95 mm). Joint = drop-in half dovetail at each side wall (neck 4, length 5, flare 30 deg, 5.5 tall, 0.10 clearance). Dovetail height 5.5 stays under the lid skirt bottoms (z 6).
- Coupon: E 36 + M 36 + 48 lid straddling the joint. Slice clean, 20.4 g, ~104 min.
- Artifacts: artifacts/test-prints/filament-tote-insert/2026-12-28_v5-joint-tab-coupon/, artifacts/exports/filament-tote-insert-v5/
- v5 update: first coupon sat loose between the spools, so column distance +5 mm (cd 170.3 -> 175.3, cd_extra in the scad). Full length set to 12 in (304.8 mm): end pieces 101.5, middle 101.6, three lids 100 mm each.

## 2026-12-28 v6: curve-following walls, 2-piece trough (scad/spine_v6.scad)
- User asks: max length 11 5/8 in, +2 mm width, walls up the curve (more beads), lid = top of the arch only, trough in 2 identical pieces, overlap at the floor, male dovetail one corner / female the other, taller joinery.
- Length 295.2 mm (2 x 147.55 + 0.1 gap). cd_extra 5 -> 7 (cd 177.3), interpreted as +2 mm on top of the earlier +5.
- Wall profile: vertical wing to z 5.6, 45 deg chamfer (inside the curve; true curve is ~32 deg from horizontal there and would need support), 5.5 mm vertical band z 30.5-36 with the 0.5 mm ridge. Trough cavity 797 -> 1352 mm2.
- Lid: arch above z 36 only, 1.6 shell, solid pinch wedge above z 44 as the grip (pull fin dropped, arch tip is the tab), skirts/hooks as v5. 3 lids x 96.8, print on end (tall, thin: footprint 19.7 x 22.3).
- Joint: plan-view half dovetail (male +x, female -x), blocks fill the corner under the chamfer wall so engagement is ~16-20 mm tall (was 5.5). Floor overlap is a STAGGERED floor tongue (plan overlap), not a stacked lap: a stacked lap cannot be dropped in together with plan-view dovetails (the tongue under another tongue cannot descend), and two identical rotated pieces cannot both be the upper one.
- End lip removed (lid is now an arch resting on the band tops). Checks: 1 component each, joint overlap empty, lid contact 0 volume. Coupon slice 32 g ~150 min; full set ~95 g ~7.9 h. Unprinted.

## v7 (2026-12-28): standalone troughs + bowtie keys
- Replaced the single-part dovetail/tongue joint with two standalone troughs (each has its own end walls) joined by two vertical bowtie keys (8 mm ends, 4 mm neck, 14 mm long, 17 mm tall) at x = +/-14. Same part printed twice, rotated 180 deg.
- Keys are vertical, not floor keys: end walls span the full width so floor keys can't drop in, and underside pockets would need an 8-10 mm bridge.
- Seam end wall capped at z 27.5 (lid skirt bottoms are at z 28; the middle lid straddles the seam). Seam venting is a centre window x +/-6 only. Bosses (8 deep, 26 tall) hold the key pockets.
- Total 295.2 mm. Lid unchanged from v6. Checks: troughs, key single bodies; trough/trough, lid/assembly overlaps empty; key touch is zero volume.
- Slice: full set ~8.3 h / ~101 g; coupon ~2.95 h / ~39 g. Unprinted; key clearance 0.10 is a guess.

## v8 (2026-12-29): corner half dovetails instead of bowtie keys
- Feedback on v7 coupon: width +2 mm, height +2 mm, female bowtie pocket came out flattened on one side; wanted a less invasive joint, bond strength not critical (lids split the joints and hold the tops aligned).
- cd_extra 7 -> 9 (cd 179.3). zj 36 -> 38 (lid_fill 46). Arch tip is now z 52.1 (widening alone raises it ~1.8 mm), so total height is +1.8 over v7 from width and +2 from zj. Lid footprint 18.6 x 22.1.
- Removed bosses/keys/pockets and floor tongue. Each trough keeps its own full arch end wall and a low seam wall (z 29.5). Corners reuse the v6 vertical half dovetail (male +x, female -x); the second trough is the same part rotated 180 deg.
- Probable cause of the v7 flat pocket: the key's outer end (x up to 18) sat outside the leaning wall above z ~22, so the boss was clipped. Not confirmed on the printed piece.
- Checks: trough and lid single bodies, trough/trough and lid/trough overlaps empty. Slice: full ~8.4 h / 99 g, coupon ~2.9 h / 36 g, no supports.

## v9 (2026-12-29): closed tube printed on end + end plug; two-piece and single-piece options
- New concept from the user: each container is a closed curved triangle printed standing on its closed end, filled from the open end, closed with an end plug; dovetails move onto the plugs. Printing on end removes the 45 deg chamfer: the walls follow the true spool curve.
- Cross-section: floor, vertical wing to z 14, true curve to a 1.2 mm flat tip (z 51.3), wall 1.6, end plate 2.0. cd 179.3. Cavity 1814 mm2 (v8: ~1487 mm2 incl. lid arch), about +22% per section; with longer plugs about +15-20% total volume (estimate).
- Vent mesh only on the two curved sides (z 8 to 44, y 10 to len-12.6); none on floor or end plate so dust stays in.
- Plug instead of a skirt cap: a cap with plate + skirt + tails cannot print without supports (plate and tails want opposite faces on the bed). A solid plug with the seam face up prints tails growing up (30 deg flare) and a pocket cut down. Plug is flush, 0.10 clearance, 0.3 mm detent ridge into a 0.4 mm groove.
- Two-piece: 2 bodies (147.55) + 2 dovetail plugs (6.6 thick, 5 mm tail, 5.0 mm pocket), second set rotated 180 deg. Single: body 295.2 + plain 4.6 mm plug.
- Checks: body 1 solid, plug 1 solid, body/body and plug/plug overlaps empty, plug/body zero volume. Slices: two-piece 6.5 h / 96 g; single 8.1 h / 84 g; coupon 2.65 h / 51 g; no supports.
- Risks: vent mesh orientation untested; tall single (295 mm, aspect 5.8); detent strength guessed.

## v10 (2026-12-29): slide-in plug, one union plug, no detent
Feedback on v9: fit was too good, plugs could not be removed without risking the body; two plugs unnecessary.
Change: removed detent groove and dovetails. One union plug for the two-piece set (8 mm stub in each body, 3 mm flange between, bodies 146.1 mm). Stub clearance 0.15/side, crush ribs 0.25 tall (3 per curved side + 1 per wing), pull ears (7 x 7 mm) at floor level on the flange. Single set: body 292.2 + end plug. Plugs print lying flat.
Checks: all parts 1 solid; plug/body overlap = ribs only (20 mm3). Slices, no supports: two-piece 98.7 g, single 90.2 g, coupon 60.9 g. Untested: rib squeeze, ear grip, vent mesh on end. Spec file: scad/spine_v10.scad.

v10b: wing rib removed from the union plug only (no low overhang). Single plug unchanged.

v10c: union plug flange trimmed to z >= 1.75 so the whole underside is one flat plane (stub floor was 1.75 above the flange bottom = overhang when printed flat). Leaves a ~1.75 x 3 mm floor gap at the seam. Pull ears now 5.25 tall. Single plug unchanged.

v10d: union plug wing ribs restored (they were removed by mistake; single plug had them, union did not = looser). Union rib height rhu 0.35 (net squeeze 0.20); single plug stays rh 0.25. Underside still flat at z 1.75.

v10e: union rib height set back to 0.25 (matches the cap); wing ribs stay. rhu is the knob if still loose.

## 2026-12-30: hygrometer holder v11 added to the v10 export set as files 05-07 (README updated, stale single-plug rib note fixed).

## 2026-12-30: cleanup. Versioned exports, coupons and older SCAD versions deleted. Final SCAD renamed spine.scad / hook.scad (was spine_v10 / hook_v11). Final STLs in artifacts/exports/<project>/.

## Final 3MF: artifacts/iris_file_tote_dessicant_container.3mf (built manually, 4 plates)
Plate 1 coupler + end cap, 2 two half containers, 3 full-length container, 4 hygrometer hanger. Uses the final STLs in artifacts/exports/.
Regenerate STLs: scad/spine.scad -D 'part="print_body2"' (half body), "uplug" (coupler), "print_body1" (full body), "plug1" (end cap). Hygrometer: scad/hygrometer_hook.scad part="head" (hook, print top down via rotate([-90,0,0])) and part="plate" (carrier, print via rotate([180,0,0])).


# Hygrometer holder (merged into this project 2026-12-30)
Hangs on the tote's channel lip. Source: scad/hygrometer_hook.scad. Reference STL/photo: source/hygrometer/. Final STLs: exports/05 and 06. Earlier hook_v*.scad references below mean this file's history.
v1: J hook (2 mm lip) + dovetail groove added to holder. Groove depth 2.0 (wall behind it >= 1.7 mm incl. over the hollow bottom). Two parts, no supports. Untested.

v2 (2026-12-30): redesigned per feedback. Hygrometer not angled; face toward the wall, flush-ish (0.8 mm lip). Cup size from example STL (dia 41.5 / 50). 2 parts: plate (cup+strip+bead) and J head with L-groove. scad/hook_v2.scad. v1 (dovetail on angled holder) superseded.

v3 (2026-12-30): hygrometer flange against the wall in a counterbore (photo), body through a dia 41.5 hole, plate 3.6 thick. v2 had the face behind a lip = backwards. scad/hook_v3.scad.

v4 (2026-12-30): v3 cutout fit well but bead/L-groove joint was loose. Replaced with a flat T (neck 10, ears 22x5) on the plate and a T pocket (0.1 clearance, 0.2 neck crush ribs) in the head wall face; plate pushes in from the wall side. Slice: 6.3 g, no supports. scad/hook_v4.scad.

v5 (2026-12-30): plate hangs 20 mm lower (dd). Ears get a front-bottom notch (1.4 x 1.5) and the head gets wing lips: lift 1.5, push in, drop = locked. Mesh test: hung blocked, lifted free. scad/hook_v5.scad.

v6 (2026-12-30): T removed. Dovetail neck (45 deg, center slit, 2 barbs) on the plate; head has a matching channel closed at the top plus catch windows. Head prints upside down on the hook end so nothing overhangs. Plate slides up the wall after the head is on the lip. Strain est <1.3%. Slice: see README. scad/hook_v6.scad.

v7 (2026-12-30): carrier prints wall face UP (flange recess was an overhang face-down). Back to a T, but the keyhole is on the hook's room-side face: hook goes on the lip first, then the carrier with the hygrometer is pushed in and dropped. 3.6 thick everywhere. Mesh test: hung blocked, lifted 1.4+ free. scad/hook_v7.scad.

v8 (2026-12-30): pocket opened through the top of the hook so it prints top down; hook 32 wide. Same lock as v7 (mesh test: hung blocked, lifted 1.4+ free). scad/hook_v8.scad.

## v9 - U channel with T catch (sketch from user)
Hook has a full-height U channel: solid front wall, back feet with neck-wide gap, closed top stop. Carrier T slides up from below. Mesh test: stop blocks +0.3 mm up, z/x play blocked, free sliding down. Slice 6.4 g, 0 supports.

## v10 - neck gap moved to front, open top drop-in
Solid back wall, front lips with neck gap, pocket open at top, carrier offset 1.3 mm from wall. Mesh: drop from above free (ribs only), floor/x/z blocked.

## v11 - T bars 3.6 thick
Ears = neck thickness 3.6, pocket 3.8 deep, back wall 1.4, lips 2.2, stem hs 7.4. Carrier 1.5 off wall.

## 2026-12-30: COMPLETE. 3MFs removed from export folders (STL only). Final: hygrometer v11, fit confirmed.

## 2026-12-30: cleanup. Versioned exports, coupons and older SCAD versions deleted. Final SCAD renamed spine.scad / hook.scad (was spine_v10 / hook_v11). Final STLs in artifacts/exports/<project>/.
