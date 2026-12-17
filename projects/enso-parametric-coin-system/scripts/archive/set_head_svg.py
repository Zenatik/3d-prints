# set_head_svg.py - Enso Parametric Coin System
# Run with the Fusion MCP `script` tool (or Scripts and Add-Ins) with the doc
# "enso_parametric_coin_system" active. Replaces the head art (star placeholder, or a
# previous SVG) with the SVG at SVG_PATH, on every head: 1P coins, 2P head, 3P head + head_ring.
#
# How it stays parametric: the SVG is imported, normalised to 10 mm wide and centred on its
# bounding box, extruded `art_relief`, then a non-uniform Scale feature (X/Y only, Z = 1)
# scales it by `head_art_diameter / 10 mm` about the coin centre, then it joins the head.
# Change `head_art_diameter` (user parameter) to resize. To use a different SVG, set SVG_PATH
# and run again (previous SVG_* features are removed first).
# Never saves the document.
import adsk.core, adsk.fusion, os, math

REPO = os.path.expanduser('~/Projects-GIT/3d-prints/projects/enso-parametric-coin-system')
SVG_PATH = os.path.join(REPO, 'art', 'enso-sample.svg')
DIAMETER = '20 mm'      # initial value of head_art_diameter (only used if the parameter is missing)
BASE_W = 1.0            # cm: art is normalised to 10 mm wide before the Scale feature

# component, sketch holding the old star, old star join features, bodies that carry head art
JOBS = [
    ('1_PART_single', 'ART_front', ['ART_join_coin_text', 'ART_join_coin_generic'], ['coin_text', 'coin_generic']),
    ('2_PART_ringtail_head', 'ART_head', ['ART_join_head'], ['head']),
    ('3_PART_tail_ring_head', 'ART_head', ['ART_join_head', 'ART_join_head_ring'], ['head', 'head_ring']),
]


def coll(items):
    c = adsk.core.ObjectCollection.create()
    for i in items:
        c.add(i)
    return c


def run(_context):
    app = adsk.core.Application.get()
    design = adsk.fusion.Design.cast(app.activeProduct)
    assert app.activeDocument.name.startswith('enso_parametric_coin_system'), app.activeDocument.name
    design.timeline.moveToEnd()
    root = design.rootComponent
    VI = adsk.core.ValueInput

    if not design.userParameters.itemByName('head_art_diameter'):
        design.userParameters.add('head_art_diameter', VI.createByString(DIAMETER), 'mm',
                                  'Head art: width of the SVG art (scales it about the coin centre; star placeholder removed)')

    for comp_name, sk_name, old_joins, targets in JOBS:
        c = next(o.component for o in root.occurrences if o.component.name == comp_name)
        # remove a previous SVG build, newest first
        for coll_, names in ((c.features.combineFeatures, None), (c.features.scaleFeatures, None), (c.features.extrudeFeatures, None)):
            for f in [f for f in coll_ if f.name.startswith('SVG_')][::-1]:
                f.deleteMe()
        s_old = c.sketches.itemByName('SVG_head')
        if s_old:
            s_old.deleteMe()
        # remove the star joins
        for n in old_joins:
            f = c.features.extrudeFeatures.itemByName(n)
            if f:
                f.deleteMe()

        ref = c.sketches.itemByName(sk_name)
        # imported curves are fixed, so measure with a throwaway import, then import again
        # with the right scale and offset (normalised to BASE_W wide, centred on its bounding box)
        def do_import(scale, dx, dy):
            s_ = c.sketches.add(ref.referencePlane)
            assert s_.importSVG(SVG_PATH, dx, dy, scale), 'SVG import failed'
            return s_
        t = do_import(1.0, 0, 0)
        bb = t.boundingBox
        k = BASE_W / (bb.maxPoint.x - bb.minPoint.x)
        t.deleteMe()
        t = do_import(k, 0, 0)
        bb = t.boundingBox
        cx, cy = (bb.minPoint.x + bb.maxPoint.x) / 2, (bb.minPoint.y + bb.maxPoint.y) / 2
        t.deleteMe()
        sk = do_import(k, -cx, -cy)
        sk.name = 'SVG_head'
        bb = sk.boundingBox
        print('  svg sketch centre (mm)', round((bb.minPoint.x + bb.maxPoint.x) * 5, 4), round((bb.minPoint.y + bb.maxPoint.y) * 5, 4), 'width mm', round((bb.maxPoint.x - bb.minPoint.x) * 10, 4))
        pt = sk.sketchPoints.add(adsk.core.Point3D.create(0, 0, 0))

        ei = c.features.extrudeFeatures.createInput(coll(list(sk.profiles)), adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
        ei.setDistanceExtent(False, VI.createByString('art_relief'))
        ef = c.features.extrudeFeatures.add(ei)
        ef.name = 'SVG_art'
        for i, b in enumerate(ef.bodies):
            b.name = 'svg_art_%d' % i
        art = [b for b in c.bRepBodies if b.name.startswith('svg_art_')]

        si = c.features.scaleFeatures.createInput(coll(art), pt, VI.createByReal(1))
        si.setToNonUniform(VI.createByString('head_art_diameter / 10 mm'), VI.createByString('head_art_diameter / 10 mm'), VI.createByReal(1))
        sf = c.features.scaleFeatures.add(si)
        sf.name = 'SVG_scale'
        # createInput only stores the evaluated number; setting the expression afterwards binds the parameter
        sf.xScale.expression = 'head_art_diameter / 10 mm'
        sf.yScale.expression = 'head_art_diameter / 10 mm'
        art = [b for b in c.bRepBodies if b.name.startswith('svg_art_')]

        # report art size / radius before joining
        rmax = 0
        zmin, zmax = 1e9, -1e9
        for b in art:
            for e in b.edges:
                ev = e.evaluator
                ok, p0, p1 = ev.getParameterExtents()
                ok, pts = ev.getStrokes(p0, p1, 0.0005)
                for p in pts:
                    rmax = max(rmax, math.hypot(p.x, p.y))
            zmin = min(zmin, b.boundingBox.minPoint.z)
            zmax = max(zmax, b.boundingBox.maxPoint.z)
        print(comp_name, 'art bodies', len(art), 'max radius mm', round(rmax * 10, 3), 'z mm', round(zmin * 10, 3), round(zmax * 10, 3))

        for i, t in enumerate(targets):
            tb = c.bRepBodies.itemByName(t)
            v0 = tb.volume
            ci = c.features.combineFeatures.createInput(tb, coll(art))
            ci.operation = adsk.fusion.FeatureOperations.JoinFeatureOperation
            ci.isKeepToolBodies = i < len(targets) - 1
            cf = c.features.combineFeatures.add(ci)
            cf.name = 'SVG_join_' + t
            tb = c.bRepBodies.itemByName(t)
            print('  ', t, 'volume mm3', round(v0 * 1000, 2), '->', round(tb.volume * 1000, 2), 'lumps', tb.lumps.count)
            art = [b for b in c.bRepBodies if b.name.startswith('svg_art_')]
        sk.isVisible = False

    p = design.userParameters
    print('art_max_r mm', round(p.itemByName('art_max_r').value * 10, 3), 'art_max_r_wall mm', round(p.itemByName('art_max_r_wall').value * 10, 3),
          'head_art_diameter', p.itemByName('head_art_diameter').expression)
    design.activateRootComponent()
