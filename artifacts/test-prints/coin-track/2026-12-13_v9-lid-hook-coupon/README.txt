coin-track v9: lid / hook / handle coupon (1 lane)  -  2026-12-13
Test print only. Generator: projects/coin-track/scripts/build_v9.py (N = 1). Not final.

WHAT IT TESTS
  1. Finger room: can you hook two fingers behind the handle post and pull it?
  2. Lid hooks: lid drops in 3.4 mm behind its final place, slides forward onto the 45 deg lugs. Does it stay put, how hard is it to pull off?
  3. Pull stop load: pull the blade to its end (5.2 mm); the post pushes on the lid slot end, so the hooks carry it. Does the lid shift or crack?
  4. Spring: does the 5 mm OD spring sit and compress without binding?

PARTS (each file ships as 3MF + STL + STEP, print orientation, centred on the plate)
  01 Base lid (x1)           36.4 x 20.5 x 2.4   flat, underside down       1.9 g @100%
  02 Base lower slice (x1)   36.4 x 27.0 x 14.0  as modelled, cut face down  11.2 g @100%
       = one lane of the lower base from the tunnel back wall (z 0) to the front, floor trimmed to 3.8 mm under the spring bore.
         No heel, no dock grooves, no strip slot, no end caps in this slice, so strip-stop of the lid (it stops sliding back)
         is NOT tested here.
  03 Blade + handle (x1)     16.8 x 18.4 x 5.0   on its side (5 mm face down) 0.4 g @100%
       Printed on its side so layers run in the plane of the pull load. No overhangs.
  Total about 13.5 g.

HARDWARE TO BUY
  1 x compression spring, 5 mm OD, about 13.5 mm free length, solid length under 8 mm. Spec is unproven: if it is too stiff to pull comfortably, try a lighter one.
  Stand-in if you do not have one: test the fit and finger room without the spring.

ASSEMBLY ORDER
  1. Drop the spring into the bore of the lower slice (from above, open end up).
  2. Drop the blade in from above: bar into the tunnel, seat plate against the spring's rear end, post up. The window behind the coin slot is open, so it drops straight in.
  3. Put the lid on 3.4 mm behind its final place (the long slot lets the post sit inside), seat it down on the lugs.
  4. Slide the lid forward 3.4 mm until it stops against the lug slot ends.
  5. Pull the post back toward you; it should travel 5.2 mm and spring home.

PARAMETERS WORTH TUNING (see PR list and constants at the top of build_v9.py)
  dt_clr 0.15   dovetail clearance per flank
  lh 0.9, la 1.2, ll 3.0   hook lug height, flare and length (retention is small, try ll 4)
  slh 2.2   handle slot half width (blade post is 4 wide)
  lugx 9.0, lugzF 14.0   lug position
  ld 3.4   how far behind final the lid drops

WATCH FOR
  - Lid underside pockets bridge 4.9 mm (under the 5 mm rule, but check sag).
  - Rigid hooks: if the lid will not seat, raise dt_clr; if it is loose, raise the lug height lh.
