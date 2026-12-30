# Hygrometer hook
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
