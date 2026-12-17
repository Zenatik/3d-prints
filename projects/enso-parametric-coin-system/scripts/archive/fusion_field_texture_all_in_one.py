"""Switch the cross-hatch field texture on or off, separately for head and tail, in the built Enso coin model.

The texture is cut by features named TEX_cut_<group>_<A|B> (A and B are the two hatch directions).
Head groups: h3_raised, h3_eng, h2_raised, c1_front.  Tail groups: t3_raised, t3_eng, rt2_back, c1_back.
This script suppresses or un-suppresses those cut features (the sketches and planes stay), so switching
back on restores the texture. Run in Fusion: Utilities > Scripts, or paste into the Fusion MCP.
Each switch recomputes the heavy cut features and can take several minutes (the Fusion MCP call may time out
while Fusion keeps working). Change one side at a time and wait for it to finish; toggling many at once crashed Fusion once.
Only cross-hatch exists in Fusion; the other patterns (snowflakes, stars, ...) are SCAD only for now.

Edit the two switches below: True = textured, False = smooth.
"""
import adsk.core
import adsk.fusion

HEAD_TEXTURE = True
TAIL_TEXTURE = True
HEAD_GROUPS = ('h3_raised', 'h3_eng', 'h2_raised', 'c1_front')
TAIL_GROUPS = ('t3_raised', 't3_eng', 'rt2_back', 'c1_back')


def run(_context: str):
    design = adsk.fusion.Design.cast(adsk.core.Application.get().activeProduct)
    tl = design.timeline
    changed = 0
    for i in range(tl.count):
        item = tl.item(i)
        if not item.name.startswith('TEX_cut_'):
            continue
        group = item.name[len('TEX_cut_'):].rsplit('_', 1)[0]
        want = HEAD_TEXTURE if group in HEAD_GROUPS else TAIL_TEXTURE if group in TAIL_GROUPS else None
        if want is not None and item.isSuppressed == want:
            item.isSuppressed = not want
            changed += 1
    print('texture cuts changed:', changed)
