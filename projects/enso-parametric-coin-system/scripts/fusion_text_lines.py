"""Turn text lines on or off in an already built Enso coin model (run in Fusion: Utilities > Scripts).

Fusion cannot extrude an empty text, so a blank text parameter makes the extrude features fail.
This script suppresses the extrude features of the lines you switch off and un-suppresses the ones
you switch on. A line that is off keeps its text parameter, so switching back on restores it.

Edit LINES below: True = shown (default), False = left out.
"""
import adsk.core
import adsk.fusion

LINES = {
    'head_text_top': True,
    'head_text_bottom': True,
    'head_text_center': True,
    'tail_text_top': True,
    'tail_text_bottom': True,
    'tail_text_center': True,
}


def run(_context: str):
    design = adsk.fusion.Design.cast(adsk.core.Application.get().activeProduct)
    tl = design.timeline
    changed = 0
    for i in range(tl.count):
        item = tl.item(i)
        e = item.entity
        if not isinstance(e, adsk.fusion.ExtrudeFeature):
            continue
        prof = e.profile
        if not isinstance(prof, adsk.fusion.SketchText):
            continue
        key = prof.textParameter.expression
        if key in LINES and item.isSuppressed == LINES[key]:
            item.isSuppressed = not LINES[key]
            changed += 1
    adsk.core.Application.get().userInterface.messageBox('Text lines updated: %d features changed' % changed)
