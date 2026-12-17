# build_enso.py - Enso Parametric Coin System, Fusion generator
# Run with the Fusion MCP `script` tool. Builds (or rebuilds) all three layouts in a design from the
# user parameters it creates on first run. Mirrors scripts/enso_parametric_coin_system.scad.
#
#   user parameters  - edit these (no prefix): coin_diameter, coin_thickness, design_depth,
#                      stiffening_ring, head_* and tail_* (type, style, diameter, svg, text lines)
#   fixed  k_...     - tuned from test prints; created once, never overwritten
#   calculated c_... - expressions, rewritten on every run
#
# Fusion cannot switch geometry from a parameter, so type and style are text parameters that this
# script reads. Change a parameter, then run the script again: it deletes the three layouts and
# rebuilds them (heads, tails and rings are rebuilt from the current values).
# Never saves the document. TARGET = 'active' opens an unsaved document; 'active' rebuilds in place.
import adsk.core, adsk.fusion, math, os

TARGET = 'active'
VI = adsk.core.ValueInput
P3 = adsk.core.Point3D.create
EPS = 0.001  # cm (0.01 mm)

# ---- parameters: (name, expression, unit, comment) -----------------------------------------
USER = [
    ('coin_diameter', '33 mm', 'mm', 'Coin outer diameter'),
    ('coin_thickness', '3 mm', 'mm', 'Total coin thickness'),
    ('design_depth', '0.5 mm', 'mm', 'Relief height (raised) or cut depth (engraved), both faces'),
    ('stiffening_ring', '0', '', '1 = perimeter wall around raised designs (3-part heads and tails)'),
    ('head_type', "'sunburst'", 'Text', 'Head design: text, svg, sunburst or none'),
    ('head_style', "'raised'", 'Text', 'Head design style: raised or engraved'),
    ('head_diameter', '20 mm', 'mm', 'Head design diameter (SVG: its width). Capped to the usable face'),
    ('head_svg', "''", 'Text', 'Head SVG file (full path). Black fills; rescaled and centered'),
    ('head_text_top', "'HEADS'", 'Text', 'Head text, top arc'),
    ('head_text_center', "'1'", 'Text', 'Head text, centre'),
    ('head_text_bottom', "'COIN'", 'Text', 'Head text, bottom arc'),
    ('tail_type', "'text'", 'Text', 'Tail design: text, svg, sunburst or none'),
    ('tail_style', "'engraved'", 'Text', 'Tail design style: engraved or raised'),
    ('tail_diameter', '29 mm', 'mm', 'Tail design diameter (SVG: its width). Capped to the usable face'),
    ('tail_svg', "''", 'Text', 'Tail SVG file (full path)'),
    ('tail_text_top', "'IN COIN WE TRUST'", 'Text', 'Tail text, top arc'),
    ('tail_text_center', "'1'", 'Text', 'Tail text, centre'),
    ('tail_text_bottom', "'ONE'", 'Text', 'Tail text, bottom arc'),
]
FIXED = [
    ('k_recess', '0.2 mm', 'mm', 'Design tops / tail field sit this far below the ring faces'),
    ('k_front_rim_width', '1.1 mm', 'mm', 'Visible front rim width'),
    ('k_back_rim_width', '1.6 mm', 'mm', 'Back lip / rim width'),
    ('k_fit_clearance', '0.1 mm', 'mm', 'Radial clearances'),
    ('k_snap_interference', '0.16 mm', 'mm', 'Head overlap past the front ridge (snap)'),
    ('k_snap_axial_play', '0 mm', 'mm', 'Axial slack at the ridge (0 = no click)'),
    ('k_tail_side_clearance', '0.05 mm', 'mm', '3-part tail centering (raise to 0.10 if too hard to press in)'),
    ('k_tail_top_chamfer', '0.2 mm', 'mm', '3-part tail top-edge chamfer (elephant foot relief)'),
    ('k_front_base', '0.8 mm', 'mm', 'Head base thickness = filament swap height'),
    ('k_wall_width', '0.8 mm', 'mm', 'Stiffening ring width'),
    ('k_edge_chamfer', '0.3 mm', 'mm', 'Outer edge chamfer, face printed up'),
    ('k_bottom_edge_chamfer', '0.01 mm', 'mm', 'Outer edge chamfer, face on the plate (0.01 = square)'),
    ('k_inner_chamfer', '0.2 mm', 'mm', 'Rim bore edge chamfer'),
    ('k_groove_width', '0.6 mm', 'mm', '1/2-part back rim V-groove width'),
    ('k_groove_depth', '0.3 mm', 'mm', '1/2-part back rim V-groove depth'),
    ('k_text_arc_height', '2.7 mm', 'mm', 'Arc letter cap height at a 14.9 mm design radius (scales with diameter)'),
    ('k_text_center_height', '11.5 mm', 'mm', 'Centre letter cap height at a 14.9 mm design radius'),
    ('k_text_margin', '1.6 mm', 'mm', 'Gap between arc text and the design edge at a 14.9 mm radius'),
    ('k_ray_count', '24', '', 'Sunburst rays'),
    ('k_ray_width', '0.081', '', 'Sunburst ray width, x design radius'),
]


def calc(head_engraved, tail_raised, ring):
    ring_head = ' - k_wall_width' if (ring and not head_engraved) else ''
    ring_tail = ' - k_wall_width' if (ring and tail_raised) else ''
    return [
        ('c_r_outer', 'coin_diameter / 2', 'mm', 'Outer radius'),
        ('c_r_ridge', 'c_r_outer - k_front_rim_width', 'mm', 'Front ridge bore'),
        ('c_r_face', 'c_r_ridge + k_snap_interference', 'mm', 'Head radius'),
        ('c_r_mid', 'c_r_face + k_fit_clearance', 'mm', 'Bore below the ridge'),
        ('c_snap_d', 'c_r_face - c_r_ridge + k_fit_clearance', 'mm', 'Snap chamfer height'),
        ('c_z_head_in', 'coin_thickness - k_recess - design_depth - k_front_base', 'mm', 'Head underside (same for both head styles)'),
        ('c_z_head_top', 'c_z_head_in + k_front_base' + ('' if not head_engraved else ' + design_depth'), 'mm', 'Head base top (engraved heads are design_depth thicker)'),
        ('c_z_ridge', 'c_z_head_top - k_fit_clearance + k_snap_axial_play', 'mm', 'Ridge contact height'),
        ('c_r_lip', 'c_r_outer - k_back_rim_width', 'mm', 'Back lip bore'),
        ('c_r_tail', 'c_r_ridge - k_fit_clearance', 'mm', '3-part tail lead-in start'),
        ('c_r_tail_outer', 'c_r_mid - k_tail_side_clearance', 'mm', '3-part tail snap edge'),
        ('c_tail_lead', 'c_r_tail_outer - c_r_tail', 'mm', '3-part tail 45 deg lead-in height'),
        ('c_z_lip', 'k_recess + design_depth', 'mm', 'Back lip top = tail field'),
        ('c_back_r', 'c_r_lip - k_fit_clearance', 'mm', 'Usable back radius'),
        ('c_head_max_r', 'c_r_ridge - k_fit_clearance - 0.3 mm' + ring_head, 'mm', 'Largest head design radius'),
        ('c_tail_max_r', 'c_back_r' + ring_tail, 'mm', 'Largest tail design radius'),
    ]


def ensure(design, rows, overwrite):
    up = design.userParameters
    for name, expr, unit, comment in rows:
        p = up.itemByName(name)
        if p is not None and unit == 'Text' and p.unit != 'Text':
            expr = p.expression          # a text parameter must be created with unit 'Text': recreate, keep the value
            p.deleteMe()
            p = None
        if p is None:
            up.add(name, VI.createByString(expr), unit, comment)
        elif overwrite:
            p.expression = expr
            p.comment = comment


def sval(design, name):
    return design.userParameters.itemByName(name).expression.strip("'")


def coll(items):
    c = adsk.core.ObjectCollection.create()
    for i in items:
        c.add(i)
    return c


def plane_at(c, z):
    i = c.constructionPlanes.createInput()
    i.setByOffset(c.xYConstructionPlane, VI.createByReal(z))
    p = c.constructionPlanes.add(i)
    p.isLightBulbOn = False
    return p


def revolve(c, name, pts):
    sk = c.sketches.add(c.xZConstructionPlane)
    sk.name = 'SECTION_' + name
    sp = [P3(r, -z, 0) for r, z in pts]    # XZ sketch: sketch y = -model z
    lines = []
    for i in range(len(sp)):
        a = sp[i]
        b = sp[(i + 1) % len(sp)]
        lines.append(sk.sketchCurves.sketchLines.addByTwoPoints(a, b))
    axis = sk.sketchCurves.sketchLines.addByTwoPoints(P3(0, 0, 0), P3(0, -1, 0))
    axis.isConstruction = True
    ri = c.features.revolveFeatures.createInput(sk.profiles.item(0), axis, adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
    ri.setAngleExtent(False, VI.createByString('360 deg'))
    f = c.features.revolveFeatures.add(ri)
    f.name = 'REV_' + name
    b = f.bodies.item(0)
    b.name = name
    sk.isVisible = False
    return b


def import_svg(c, plane, path, U):
    def imp(scale, dx, dy):
        s = c.sketches.add(plane)
        assert s.importSVG(path, dx, dy, scale), 'SVG import failed: ' + path
        return s
    t = imp(1.0, 0, 0)
    bb = t.boundingBox
    k = 2 * U / (bb.maxPoint.x - bb.minPoint.x)
    t.deleteMe()
    t = imp(k, 0, 0)
    bb = t.boundingBox
    cx, cy = (bb.minPoint.x + bb.maxPoint.x) / 2, (bb.minPoint.y + bb.maxPoint.y) / 2
    t.deleteMe()
    s = imp(k, -cx, -cy)
    return s


def draw_arc_text(sk, text, height, R, top):
    if not text:
        return None
    a = math.radians(80)
    if top:     # left -> over the top -> right (clockwise), letters outside
        pts = (P3(-R * math.sin(a), R * math.cos(a), 0), P3(0, R, 0), P3(R * math.sin(a), R * math.cos(a), 0))
    else:       # left -> under the bottom -> right (counter-clockwise), letters inside
        pts = (P3(-R * math.sin(a), -R * math.cos(a), 0), P3(0, -R, 0), P3(R * math.sin(a), -R * math.cos(a), 0))
    arc = sk.sketchCurves.sketchArcs.addByThreePoints(*pts)
    arc.isConstruction = True
    ti = sk.sketchTexts.createInput2(text, height)
    ti.setAsAlongPath(arc, True, adsk.core.HorizontalAlignments.CenterHorizontalAlignment, 0)
    ti.fontName = 'Arial'
    ti.textStyle = adsk.fusion.TextStyles.TextStyleBold
    return sk.sketchTexts.add(ti)


def draw_face(c, plane, d, U, Umax, texts, svg):
    """Draw the face design on `plane`. Returns (sketch, items) where items are profiles or SketchTexts."""
    s = U / 1.49                       # 14.9 mm radius reference, in cm
    if d == 'svg':
        sk = import_svg(c, plane, svg, U)
        sk.name = 'DESIGN_svg'
        return sk, [list(sk.profiles)]
    sk = c.sketches.add(plane)
    if d == 'text':
        sk.name = 'DESIGN_text'
        cap = c.parentDesign.userParameters.itemByName('k_text_arc_height').value * s
        marg = c.parentDesign.userParameters.itemByName('k_text_margin').value * s
        ch = c.parentDesign.userParameters.itemByName('k_text_center_height').value * s
        items = []
        t = draw_arc_text(sk, texts[0], cap, U - marg - 1.05 * cap, True)
        if t: items.append(t)
        t = draw_arc_text(sk, texts[2], cap, U - marg - 0.03 * cap, False)
        if t: items.append(t)
        if texts[1]:
            ti = sk.sketchTexts.createInput2(texts[1], ch)
            ti.setAsMultiLine(P3(-U, -ch, 0), P3(U, ch, 0), adsk.core.HorizontalAlignments.CenterHorizontalAlignment, adsk.core.VerticalAlignments.MiddleVerticalAlignment, 0)
            ti.fontName = 'Arial'
            ti.textStyle = adsk.fusion.TextStyles.TextStyleBold
            items.append(sk.sketchTexts.add(ti))
        return sk, [[t] for t in items]
    if d == 'sunburst':
        sk.name = 'DESIGN_sunburst'
        up = c.parentDesign.userParameters
        n = int(round(up.itemByName('k_ray_count').value))
        rw = up.itemByName('k_ray_width').value * U
        ctr = P3(0, 0, 0)
        sk.sketchCurves.sketchCircles.addByCenterRadius(ctr, 0.15 * U)
        sk.sketchCurves.sketchCircles.addByCenterRadius(ctr, 0.27 * U)
        sk.sketchCurves.sketchCircles.addByCenterRadius(ctr, 0.36 * U)
        for i in range(n):
            th = 2 * math.pi * i / n
            rx, ry = math.cos(th), math.sin(th)      # radial
            tx, ty = -ry, rx                          # tangent
            r0, r1 = 0.45 * U, 0.90 * U
            q = [(rx * r0 - tx * rw / 2, ry * r0 - ty * rw / 2), (rx * r1 - tx * rw / 2, ry * r1 - ty * rw / 2),
                 (rx * r1 + tx * rw / 2, ry * r1 + ty * rw / 2), (rx * r0 + tx * rw / 2, ry * r0 + ty * rw / 2)]
            for j in range(4):
                a = q[j]; b = q[(j + 1) % 4]
                sk.sketchCurves.sketchLines.addByTwoPoints(P3(a[0], a[1], 0), P3(b[0], b[1], 0))
        want = [math.pi * (0.15 * U) ** 2, math.pi * ((0.36 * U) ** 2 - (0.27 * U) ** 2), rw * 0.45 * U]
        keep = []
        for p in sk.profiles:
            a = p.areaProperties().area
            if any(abs(a - w) < 0.02 * w for w in want):
                keep.append(p)
        return sk, [keep]
    raise ValueError(d)


def make_tools(c, z0, dist, d, U, Umax, texts, svg, name):
    """Sketch the design at plane z0 and extrude `dist` upward into new bodies. Returns list of bodies."""
    sk, groups = draw_face(c, plane_at(c, z0), d, U, Umax, texts, svg)
    bodies = []
    for g in groups:
        inp = c.features.extrudeFeatures.createInput(coll(g) if len(g) > 1 else g[0], adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
        inp.setDistanceExtent(False, VI.createByReal(dist))
        f = c.features.extrudeFeatures.add(inp)
        bodies.extend(list(f.bodies))
    for i, b in enumerate(bodies):
        b.name = 'tool_%s_%d' % (name, i)
    sk.isVisible = False
    return bodies


def mirror(c, bodies):
    mi = c.features.mirrorFeatures.createInput(coll(bodies), c.yZConstructionPlane)
    f = c.features.mirrorFeatures.add(mi)
    new = list(f.bodies)
    for b in bodies:
        c.features.removeFeatures.add(b)
    return new


def cyl_tool(c, z0, dist, r_out, r_in=None):
    """Disc (or annulus when r_in) from z0 up `dist`, as a new body."""
    sk = c.sketches.add(plane_at(c, z0))
    sk.sketchCurves.sketchCircles.addByCenterRadius(P3(0, 0, 0), r_out)
    if r_in:
        sk.sketchCurves.sketchCircles.addByCenterRadius(P3(0, 0, 0), r_in)
    prof = min(sk.profiles, key=lambda p: p.areaProperties().area) if r_in else sk.profiles.item(0)
    inp = c.features.extrudeFeatures.createInput(prof, adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
    inp.setDistanceExtent(False, VI.createByReal(dist))
    f = c.features.extrudeFeatures.add(inp)
    sk.isVisible = False
    return list(f.bodies)


def combine(c, target, tools, op, name):
    if not tools:
        return
    ci = c.features.combineFeatures.createInput(target, coll(tools))
    ci.operation = op
    ci.isKeepToolBodies = False
    f = c.features.combineFeatures.add(ci)
    f.name = name


JOIN = adsk.fusion.FeatureOperations.JoinFeatureOperation
CUT = adsk.fusion.FeatureOperations.CutFeatureOperation


def run(_context):
    app = adsk.core.Application.get()
    if TARGET == 'new':
        app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
    design = adsk.fusion.Design.cast(app.activeProduct)
    root = design.rootComponent
    for o in list(root.occurrences)[::-1]:
        o.deleteMe()

    # ---- parameters ----
    ensure(design, USER, False)
    ensure(design, FIXED, False)
    head_style, tail_style = sval(design, 'head_style'), sval(design, 'tail_style')
    ring = int(round(design.userParameters.itemByName('stiffening_ring').value))
    ensure(design, calc(head_style == 'engraved', tail_style == 'raised', ring), True)
    V = lambda n: design.userParameters.itemByName(n).value   # cm
    S = lambda n: sval(design, n)

    H, depth, recess = V('coin_thickness'), V('design_depth'), V('k_recess')
    Ro, Rr, Rf, Rm, sd = V('c_r_outer'), V('c_r_ridge'), V('c_r_face'), V('c_r_mid'), V('c_snap_d')
    zfi, zft, zr = V('c_z_head_in'), V('c_z_head_top'), V('c_z_ridge')
    Rl, Rt, Rto, lead, zl, U3 = V('c_r_lip'), V('c_r_tail'), V('c_r_tail_outer'), V('c_tail_lead'), V('c_z_lip'), V('c_back_r')
    c_ = V('k_fit_clearance')
    ec, bc, ic = V('k_edge_chamfer'), V('k_bottom_edge_chamfer'), V('k_inner_chamfer')
    gw, gd, tc, wall = V('k_groove_width'), V('k_groove_depth'), V('k_tail_top_chamfer'), V('k_wall_width')
    head_raised, tail_raised = head_style == 'raised', tail_style == 'raised'
    htype, ttype = S('head_type'), S('tail_type')
    Uh = min(V('head_diameter') / 2, V('c_head_max_r'))
    Ut = min(V('tail_diameter') / 2, V('c_tail_max_r'))
    if V('head_diameter') / 2 > V('c_head_max_r'):
        print('WARNING: head_diameter capped to %.2f mm' % (V('c_head_max_r') * 20))
    if V('tail_diameter') / 2 > V('c_tail_max_r'):
        print('WARNING: tail_diameter capped to %.2f mm' % (V('c_tail_max_r') * 20))
    assert depth >= 0.02 - 1e-9, 'design_depth below 0.2 mm will not print'
    assert zl < zfi, 'design_depth too large for this thickness'
    assert Rl < Rt, 'k_back_rim_width must be wider than k_front_rim_width'

    outer = [(Ro - bc, 0), (Ro, bc), (Ro, H - ec), (Ro - ec, H)]
    front = [(Rr + ic, H), (Rr, H - ic)]
    groove = [(0, 0), (Rr - gw / 2, 0), (Rr, gd), (Rr + gw / 2, 0)]
    bore = [(Rr, zr), (Rm, zr - (Rm - Rr))]
    P1 = groove + outer + front + [(Rr, zft), (0, zft)]
    P2RT = groove + outer + front + bore + [(Rm, zfi), (0, zfi)]
    HEAD = [(0, zfi), (Rr - c_, zfi), (Rf, zfi + sd), (Rf, zft - sd), (Rr - c_, zft), (0, zft)]
    P3R = [(Rl + ic, 0)] + outer + front + bore + [(Rm, zl), (Rl, zl), (Rl, ic)]
    TAIL = [(0, zl), (Rt, zl), (Rto, zl + lead), (Rto, zfi - tc), (Rto - tc, zfi), (0, zfi)]

    htexts = (S('head_text_top'), S('head_text_center'), S('head_text_bottom'))
    ttexts = (S('tail_text_top'), S('tail_text_center'), S('tail_text_bottom'))

    def head_art(c, body):
        if htype == 'none':
            return
        if head_raised:
            tools = make_tools(c, zft - EPS, depth + EPS, htype, Uh, V('c_head_max_r'), htexts, S('head_svg'), 'head')
            combine(c, body, tools, JOIN, 'HEAD_art_join')
        else:
            tools = make_tools(c, zft - depth, depth + EPS, htype, Uh, V('c_head_max_r'), htexts, S('head_svg'), 'head')
            combine(c, body, tools, CUT, 'HEAD_art_cut')

    def head_ring(c, body):
        if ring and head_raised:
            combine(c, body, cyl_tool(c, zft - EPS, H - zft + EPS, Rr - c_, Rr - c_ - wall), JOIN, 'HEAD_ring_join')

    def back_art(c, body, flat_back):
        """flat_back: 1P/2P bodies (flat at z=0). 3P tails handled separately."""
        if ttype == 'none':
            return
        if tail_raised:
            combine(c, body, cyl_tool(c, -EPS, zl + EPS, Rl), CUT, 'BACK_pocket_cut')
            tools = mirror(c, make_tools(c, recess, depth + EPS, ttype, Ut, V('c_tail_max_r'), ttexts, S('tail_svg'), 'back'))
            combine(c, body, tools, JOIN, 'BACK_art_join')
        else:
            tools = mirror(c, make_tools(c, -EPS, depth + EPS, ttype, Ut, V('c_tail_max_r'), ttexts, S('tail_svg'), 'back'))
            combine(c, body, tools, CUT, 'BACK_art_cut')

    def tail_art(c, body):
        if not tail_raised:
            combine(c, body, cyl_tool(c, recess, depth + EPS, U3), JOIN, 'TAIL_plug_join')
            if ttype != 'none':
                tools = mirror(c, make_tools(c, recess - EPS, depth + EPS, ttype, Ut, V('c_tail_max_r'), ttexts, S('tail_svg'), 'tail'))
                combine(c, body, tools, CUT, 'TAIL_art_cut')
        else:
            if ttype != 'none':
                tools = mirror(c, make_tools(c, recess, depth + EPS, ttype, Ut, V('c_tail_max_r'), ttexts, S('tail_svg'), 'tail'))
                combine(c, body, tools, JOIN, 'TAIL_art_join')
            if ring:
                combine(c, body, cyl_tool(c, recess, depth + EPS, U3, U3 - wall), JOIN, 'TAIL_ring_join')

    spacing = (V('coin_diameter') + 0.8)
    layouts = []

    def new_comp(name, i):
        m = adsk.core.Matrix3D.create()
        m.translation = adsk.core.Vector3D.create(i * spacing, 0, 0)
        occ = root.occurrences.addNewComponent(m)
        occ.component.name = name
        return occ.component

    c = new_comp('1_PART_single', 0)
    b = revolve(c, 'coin', P1)
    head_art(c, c.bRepBodies.itemByName('coin'))
    back_art(c, c.bRepBodies.itemByName('coin'), True)
    layouts.append(c)

    c = new_comp('2_PART_ringtail_head', 1)
    revolve(c, 'ringtail', P2RT)
    back_art(c, c.bRepBodies.itemByName('ringtail'), True)
    revolve(c, 'head', HEAD)
    head_art(c, c.bRepBodies.itemByName('head'))
    head_ring(c, c.bRepBodies.itemByName('head'))
    layouts.append(c)

    c = new_comp('3_PART_tail_ring_head', 2)
    revolve(c, 'ring', P3R)
    revolve(c, 'head', HEAD)
    head_art(c, c.bRepBodies.itemByName('head'))
    head_ring(c, c.bRepBodies.itemByName('head'))
    revolve(c, 'tail', TAIL)
    tail_art(c, c.bRepBodies.itemByName('tail'))
    layouts.append(c)

    for c in layouts:
        for b in c.bRepBodies:
            bb = b.boundingBox
            print(c.name, b.name, 'vol mm3', round(b.volume * 1000, 1), 'lumps', b.lumps.count, 'z mm', round(bb.minPoint.z * 10, 2), round(bb.maxPoint.z * 10, 2), 'r mm', round(max(bb.maxPoint.x - bb.minPoint.x, bb.maxPoint.y - bb.minPoint.y) * 5, 2))
    design.activateRootComponent()
