# build_enso.py - Enso Parametric Coin System, live-linked Fusion build
# Run with the Fusion MCP `script` tool. Builds a design whose dimensions are bound to user
# parameters, so editing coin_diameter, coin_thickness, design_depth, head/tail diameter or the
# text lines changes the coins immediately. Mirrors scripts/enso_parametric_coin_system.scad.
#
# Fusion cannot switch geometry from a parameter, so every design type and style that can be
# printed exists as its own body (pick the ones you want, hide or export the rest):
#   1_PART_single          coin_<head>_<back>           9  (raised head, engraved back)
#   2_PART_ringtail_head   ringtail_<back> 3 + head_<type>_raised 3
#   3_PART_tail_ring_head  ring, head_<type>_<style> 6, tail_<type>_<style> 6, addon_tail_ring
# One ring fits every head: raised heads are the engraved head's plate with the field sunk inside a
# k_wall_width rim. addon_tail_ring = optional stiffening wall for a raised tail, as its own body.
# types: text, svg, sunburst.  The SVG files (head_svg, tail_svg) are read when this script runs;
# their size is then live (head_diameter / tail_diameter), the artwork itself is fixed.
#
#   user parameters (no prefix) - edit; fixed k_ - tuned from test prints; calculated c_ - formulas.
# Never saves the document. TARGET = 'new' opens an unsaved document, 'active' rebuilds in place.
import adsk.core, adsk.fusion, math, os

TARGET = 'new'
VI = adsk.core.ValueInput
P3 = adsk.core.Point3D.create
EPS = '0.01 mm'
TYPES = ('text', 'svg', 'sunburst')
# Text lines to leave out of the build (no extrude made). Any of: head_text_top, head_text_bottom,
# head_text_center, tail_text_top, tail_text_bottom, tail_text_center. Default: none left out.
SKIP_TEXT_LINES = set()
SAMPLE_SVG = os.path.expanduser('~/Projects-GIT/3d-prints/projects/enso-parametric-coin-system/art/enso-coin.svg')

USER = [
    ('coin_diameter', '33 mm', 'mm', 'Coin outer diameter'),
    ('coin_thickness', '3 mm', 'mm', 'Coin thickness without a disk (disk cavity is added on top)'),
    ('disk_thickness', '0 mm', 'mm', 'Metal disk trapped under the head, 2/3-part (0 = none). Measure the blank'),
    ('design_depth', '0.5 mm', 'mm', 'Relief height (raised) or cut depth (engraved), both faces'),
    ('head_diameter', '20 mm', 'mm', 'Head design diameter (SVG: its width). Capped to the usable face'),
    ('tail_diameter', '29 mm', 'mm', 'Tail design diameter (SVG: its width). Capped to the usable face'),
    ('head_text_top', "'HEADS'", 'Text', 'Head text, top arc'),
    ('head_text_center', "'1'", 'Text', 'Head text, centre'),
    ('head_text_bottom', "'COIN'", 'Text', 'Head text, bottom arc'),
    ('tail_text_top', "'IN COIN WE TRUST'", 'Text', 'Tail text, top arc'),
    ('tail_text_center', "'1'", 'Text', 'Tail text, centre'),
    ('tail_text_bottom', "'ONE'", 'Text', 'Tail text, bottom arc'),
    ('head_svg', "'%s'" % SAMPLE_SVG, 'Text', 'Head SVG file (full path). Read when build_enso.py runs'),
    ('tail_svg', "'%s'" % SAMPLE_SVG, 'Text', 'Tail SVG file (full path). Read when build_enso.py runs'),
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
    ('k_disk_gap', '0.1 mm', 'mm', 'Axial slack added to disk_thickness so the head still snaps in'),
    ('k_front_base', '0.8 mm', 'mm', 'Head base thickness = filament swap height'),
    ('k_wall_width', '0.8 mm', 'mm', 'Raised head rim and tail add-on ring width'),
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
CALC = [
    ('c_r_outer', 'coin_diameter / 2', 'Outer radius'),
    ('c_r_ridge', 'c_r_outer - k_front_rim_width', 'Front ridge bore'),
    ('c_r_face', 'c_r_ridge + k_snap_interference', 'Head radius'),
    ('c_r_mid', 'c_r_face + k_fit_clearance', 'Bore below the ridge'),
    ('c_snap_d', 'c_r_face - c_r_ridge + k_fit_clearance', 'Snap chamfer height'),
    ('c_disk_cavity', 'if(disk_thickness > 0 mm; disk_thickness + k_disk_gap; 0 mm)', 'Height of the disk cavity'),
    ('c_height', 'coin_thickness + c_disk_cavity', 'Total coin thickness'),
    ('c_disk_diameter_max', '2 * (c_r_ridge - k_fit_clearance)', 'Largest disk that passes the snap ridge'),
    ('c_z_head_in', 'c_height - k_recess - design_depth - k_front_base', 'Head underside (same for both head styles)'),
    ('c_z_top_r', 'c_z_head_in + k_front_base', 'Head base top, raised design'),
    ('c_z_top_e', 'c_z_top_r + design_depth', 'Head base top, engraved design (design_depth thicker)'),
    ('c_z_ridge_r', 'c_z_top_r - k_fit_clearance + k_snap_axial_play', 'Ridge contact height, raised head'),
    ('c_z_ridge_e', 'c_z_top_e - k_fit_clearance + k_snap_axial_play', 'Ridge contact height, engraved head'),
    ('c_z_floor', 'c_z_head_in - c_disk_cavity', 'Disk seat: top of the 3-part tail / floor of the 2-part ringtail'),
    ('c_r_lip', 'c_r_outer - k_back_rim_width', 'Back lip bore'),
    ('c_r_tail', 'c_r_ridge - k_fit_clearance', '3-part tail lead-in start'),
    ('c_r_tail_outer', 'c_r_mid - k_tail_side_clearance', '3-part tail snap edge'),
    ('c_tail_lead', 'c_r_tail_outer - c_r_tail', '3-part tail 45 deg lead-in height'),
    ('c_z_lip', 'k_recess + design_depth', 'Back lip top = tail field'),
    ('c_back_r', 'c_r_lip - k_fit_clearance', 'Usable back radius'),
    ('c_head_max_r', 'c_r_ridge - k_fit_clearance - 0.3 mm', 'Largest head design radius'),
    ('c_tail_max_r', 'c_back_r', 'Largest tail design radius'),
    ('c_head_diameter_inside_rim', '2 * (c_r_ridge - k_fit_clearance - k_wall_width)', 'Largest head_diameter that stays inside the raised head rim'),
    ('c_tail_diameter_with_ring', '2 * (c_tail_max_r - k_wall_width)', 'Largest tail_diameter that clears addon_tail_ring'),
] + sum([[
    ('c_%s_r' % k, 'min(%s_diameter / 2; c_%s_max_r)' % (k.split('_')[0], k), 'Design radius used (diameter / 2, capped to the usable face)'),
    ('c_%s_s' % k, 'c_%s_r / 14.9 mm' % k, 'Text / sunburst scale vs a 14.9 mm radius'),
    ('c_%s_cap' % k, 'k_text_arc_height * c_%s_s' % k, 'Arc letter cap height'),
    ('c_%s_ctr' % k, 'k_text_center_height * c_%s_s' % k, 'Centre letter cap height'),
    ('c_%s_r_top' % k, 'c_%s_r - k_text_margin * c_%s_s - 1.05 * c_%s_cap' % (k, k, k), 'Top arc text baseline radius'),
    ('c_%s_r_bot' % k, 'c_%s_r - k_text_margin * c_%s_s - 0.03 * c_%s_cap' % (k, k, k), 'Bottom arc text baseline radius'),
] for k in ('head', 'tail')], [])


def ensure(design):
    up = design.userParameters
    for rows, overwrite in ((USER, False), (FIXED, False)):
        for name, expr, unit, comment in rows:
            p = up.itemByName(name)
            if p is not None and unit == 'Text' and p.unit != 'Text':
                expr = p.expression
                p.deleteMe()
                p = None
            if p is None:
                up.add(name, VI.createByString(expr), unit, comment)
    for name, expr, comment in CALC:
        p = up.itemByName(name)
        if p is None:
            up.add(name, VI.createByString(expr), '' if name.endswith('_s') else 'mm', comment)
        else:
            p.expression = expr
            p.comment = comment


def coll(items):
    c = adsk.core.ObjectCollection.create()
    for i in items:
        c.add(i)
    return c


def solid_profiles(sk):
    """Even-odd fill: drop the profiles that are holes (the inside of an O), keep islands inside holes."""
    def key(loop):
        return frozenset(c.sketchEntity.entityToken for c in loop.profileCurves)
    profs = list(sk.profiles)
    outer = [key(next(l for l in p.profileLoops if l.isOuter)) for p in profs]
    inner = [[key(l) for l in p.profileLoops if not l.isOuter] for p in profs]

    def depth(i):
        for j in range(len(profs)):
            if j != i and outer[i] in inner[j]:
                return depth(j) + 1
        return 0
    return [p for i, p in enumerate(profs) if depth(i) % 2 == 0]


class B:
    """Builder state for one component."""
    def __init__(self, design, comp):
        self.d = design
        self.c = comp
        self.ev = lambda e: design.unitsManager.evaluateExpression(e, 'mm')

    # ---- planes / sketches ----
    def flip_plane(self):
        """XY plane turned 180 deg about Y: normal -Z, sketch x = -X, y = +Y, so a design drawn on it reads
        correctly from below (the back of the coin) with no mirror feature (mirror outputs break on recompute)."""
        if getattr(self, '_flip', None) is None:
            i = self.c.constructionPlanes.createInput()
            i.setByAngle(self.c.yConstructionAxis, VI.createByString('180 deg'), self.c.xYConstructionPlane)
            self._flip = self.c.constructionPlanes.add(i)
            self._flip.isLightBulbOn = False
        return self._flip

    def plane_at(self, z_expr, flipped=False):
        i = self.c.constructionPlanes.createInput()
        if flipped:
            i.setByOffset(self.flip_plane(), VI.createByString('-(' + z_expr + ')'))
        else:
            i.setByOffset(self.c.xYConstructionPlane, VI.createByString(z_expr))
        p = self.c.constructionPlanes.add(i)
        p.isLightBulbOn = False
        return p

    def section(self, name, pts):
        """Revolve a closed (r, z) polygon given as expression strings; every vertex is dimensioned."""
        c, ev = self.c, self.ev
        sk = c.sketches.add(c.xZConstructionPlane)
        sk.name = 'SECTION_' + name
        vals = [(ev(r), ev(z)) for r, z in pts]
        sp = [P3(r, -z, 0) for r, z in vals]       # XZ sketch: sketch y = -model z
        lines = [sk.sketchCurves.sketchLines.addByTwoPoints(sp[i], sp[(i + 1) % len(sp)]) for i in range(len(sp))]
        for i in range(len(lines) - 1):
            sk.geometricConstraints.addCoincident(lines[i].endSketchPoint, lines[i + 1].startSketchPoint)
        sk.geometricConstraints.addCoincident(lines[-1].endSketchPoint, lines[0].startSketchPoint)
        vax = sk.sketchCurves.sketchLines.addByTwoPoints(sk.originPoint, P3(0, -1, 0))
        vax.isConstruction = True
        sk.geometricConstraints.addVertical(vax)
        hax = sk.sketchCurves.sketchLines.addByTwoPoints(sk.originPoint, P3(1, 0, 0))
        hax.isConstruction = True
        sk.geometricConstraints.addHorizontal(hax)
        for (re, ze), (rv, zv), line in zip(pts, vals, lines):
            pt = line.startSketchPoint
            if re.strip() == '0':
                sk.geometricConstraints.addCoincident(pt, vax)
            else:
                d = sk.sketchDimensions.addDistanceDimension(sk.originPoint, pt, adsk.fusion.DimensionOrientations.HorizontalDimensionOrientation, P3(rv / 2, -zv - 0.3, 0))
                d.parameter.expression = re
            if ze.strip() == '0':
                sk.geometricConstraints.addCoincident(pt, hax)
            else:
                d = sk.sketchDimensions.addDistanceDimension(sk.originPoint, pt, adsk.fusion.DimensionOrientations.VerticalDimensionOrientation, P3(rv + 0.3, -zv / 2, 0))
                d.parameter.expression = ze
        ri = c.features.revolveFeatures.createInput(sk.profiles.item(0), c.zConstructionAxis, adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
        ri.setAngleExtent(False, VI.createByString('360 deg'))
        f = c.features.revolveFeatures.add(ri)
        f.name = 'REV_' + name
        b = f.bodies.item(0)
        b.name = name
        sk.isVisible = False
        return b

    def copies(self, base, names):
        """base becomes names[0]; the others are parametric copies of it. Returns bodies in order."""
        out = [base]
        base.name = names[0]
        for n in names[1:]:
            f = self.c.features.copyPasteBodies.add(coll([base]))
            nb = f.bodies.item(0)
            nb.name = n
            out.append(nb)
        return out

    # ---- tools ----
    def extrude_new(self, profile, dist_expr, flipped=False):
        inp = self.c.features.extrudeFeatures.createInput(profile, adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
        inp.setDistanceExtent(False, VI.createByString('-(' + dist_expr + ')' if flipped else dist_expr))   # flipped sketches face -Z: negative goes +Z
        return list(self.c.features.extrudeFeatures.add(inp).bodies)

    def disc(self, z_expr, dist_expr, r_expr):
        sk = self.c.sketches.add(self.plane_at(z_expr))
        circ = sk.sketchCurves.sketchCircles.addByCenterRadius(P3(0, 0, 0), self.ev(r_expr))
        sk.geometricConstraints.addCoincident(circ.centerSketchPoint, sk.originPoint)
        sk.sketchDimensions.addDiameterDimension(circ, P3(1, 1, 0)).parameter.expression = '2 * ' + r_expr
        sk.isVisible = False
        return self.extrude_new(sk.profiles.item(0), dist_expr)

    def annulus(self, z_expr, dist_expr, r_out_expr, wall_expr):
        sk = self.c.sketches.add(self.plane_at(z_expr))
        for r_expr in (r_out_expr, '(' + r_out_expr + ') - ' + wall_expr):
            circ = sk.sketchCurves.sketchCircles.addByCenterRadius(P3(0, 0, 0), self.ev(r_expr))
            sk.geometricConstraints.addCoincident(circ.centerSketchPoint, sk.originPoint)
            sk.sketchDimensions.addDiameterDimension(circ, P3(1, 1, 0)).parameter.expression = '2 * (' + r_expr + ')'
        sk.isVisible = False
        prof = min(sk.profiles, key=lambda p: p.areaProperties().area)
        return self.extrude_new(prof, dist_expr)

    def arc_path(self, sk, top, r_expr):
        R = self.ev(r_expr)
        a = math.radians(170 if top else 190)
        start = P3(R * math.cos(a), R * math.sin(a), 0)
        arc = sk.sketchCurves.sketchArcs.addByCenterStartSweep(P3(0, 0, 0), start, math.radians(-160 if top else 160))
        arc.isConstruction = True
        sk.geometricConstraints.addCoincident(arc.centerSketchPoint, sk.originPoint)
        sk.sketchDimensions.addRadialDimension(arc, P3(R * 0.5, R * 0.2, 0)).parameter.expression = r_expr
        return arc

    def text_items(self, face, z_expr, tag, flipped):
        """Sketch the three text fields (top arc, bottom arc, centre). Returns the SketchTexts."""
        c = self.c
        plane = self.plane_at(z_expr, flipped)
        sk = c.sketches.add(plane)
        sk.name = 'DESIGN_%s_text' % tag
        items = []
        for key, top, rexp in (('top', True, 'c_%s_r_top' % face), ('bottom', False, 'c_%s_r_bot' % face)):
            arc = self.arc_path(sk, top, rexp)
            ti = sk.sketchTexts.createInput2('x', self.ev('c_%s_cap' % face))
            ti.setAsAlongPath(arc, True, adsk.core.HorizontalAlignments.CenterHorizontalAlignment, 0)
            ti.fontName = 'Arial'
            ti.textStyle = adsk.fusion.TextStyles.TextStyleBold
            t = sk.sketchTexts.add(ti)
            t.heightParameter.expression = 'c_%s_cap' % face
            t.textParameter.expression = '%s_text_%s' % (face.split('_')[0], key)
            items.append(t)
        ti = sk.sketchTexts.createInput2('x', self.ev('c_%s_ctr' % face))
        ti.setAsMultiLine(P3(-1.4, -1.4, 0), P3(1.4, 1.4, 0), adsk.core.HorizontalAlignments.CenterHorizontalAlignment, adsk.core.VerticalAlignments.MiddleVerticalAlignment, 0)
        ti.fontName = 'Arial'
        ti.textStyle = adsk.fusion.TextStyles.TextStyleBold
        t = sk.sketchTexts.add(ti)
        t.heightParameter.expression = 'c_%s_ctr' % face
        t.textParameter.expression = '%s_text_center' % face.split('_')[0]
        items.append(t)
        sk.isVisible = False
        return items

    def apply(self, body_name, face, dtype, z_expr, dist_expr, tag, cut, flipped, name):
        """Add (join) or remove (cut) the face design on one body. Text is extruded straight into the body,
        so the number of letters can change without breaking the timeline; other types go through tool bodies."""
        c = self.c
        if dtype == 'text':
            items = self.text_items(face, z_expr, tag, flipped)
            op = adsk.fusion.FeatureOperations.CutFeatureOperation if cut else adsk.fusion.FeatureOperations.JoinFeatureOperation
            for t in items:
                # Optional arc text: a line listed in SKIP_TEXT_LINES (e.g. 'head_text_top') gets no extrude.
                # A blank text still fails to extrude in Fusion, so skipping is how a line is left out.
                if t.textParameter.expression in SKIP_TEXT_LINES:
                    continue
                inp = c.features.extrudeFeatures.createInput(t, op)
                inp.setDistanceExtent(False, VI.createByString('-(' + dist_expr + ')' if flipped else dist_expr))
                inp.participantBodies = [c.bRepBodies.itemByName(body_name)]
                c.features.extrudeFeatures.add(inp).name = name
        else:
            tools = self.design_tools(face, dtype, z_expr, dist_expr, tag, flipped)
            self.combine(c.bRepBodies.itemByName(body_name), tools, cut, name)

    def design_tools(self, face, dtype, z_expr, dist_expr, tag, flipped=False):
        """Sketch the face design on the plane at z_expr and extrude dist_expr up into new tool bodies."""
        c = self.c
        R = 'c_%s_r' % face
        plane = self.plane_at(z_expr, flipped)
        if dtype == 'sunburst':
            sk = c.sketches.add(plane)
            sk.name = 'DESIGN_%s_sunburst' % tag
            U = self.ev(R)
            org = sk.originPoint
            for k, rr in (('0.15', 0.15), ('0.27', 0.27), ('0.36', 0.36)):
                circ = sk.sketchCurves.sketchCircles.addByCenterRadius(P3(0, 0, 0), rr * U)
                sk.geometricConstraints.addCoincident(circ.centerSketchPoint, org)
                sk.sketchDimensions.addDiameterDimension(circ, P3(U, U, 0)).parameter.expression = '2 * %s * %s' % (k, R)
            rw = 0.081 * U
            rect = sk.sketchCurves.sketchLines.addTwoPointRectangle(P3(-rw / 2, 0.45 * U, 0), P3(rw / 2, 0.90 * U, 0))
            sk.sketchDimensions.addDistanceDimension(org, rect.item(0).startSketchPoint, adsk.fusion.DimensionOrientations.VerticalDimensionOrientation, P3(-U, 0.3 * U, 0)).parameter.expression = '0.45 * ' + R
            sk.sketchDimensions.addDistanceDimension(org, rect.item(2).startSketchPoint, adsk.fusion.DimensionOrientations.VerticalDimensionOrientation, P3(U, 0.6 * U, 0)).parameter.expression = '0.90 * ' + R
            sk.sketchDimensions.addDistanceDimension(rect.item(0).startSketchPoint, rect.item(0).endSketchPoint, adsk.fusion.DimensionOrientations.HorizontalDimensionOrientation, P3(0, 0.4 * U, 0)).parameter.expression = 'k_ray_width * ' + R
            vax = sk.sketchCurves.sketchLines.addByTwoPoints(org, P3(0, U, 0))
            vax.isConstruction = True
            sk.geometricConstraints.addVertical(vax)
            sk.geometricConstraints.addSymmetry(rect.item(0).startSketchPoint, rect.item(0).endSketchPoint, vax)
            want = {'disc': math.pi * (0.15 * U) ** 2, 'ring': math.pi * ((0.36 * U) ** 2 - (0.27 * U) ** 2), 'ray': rw * 0.45 * U}
            sel = {}
            for p in sk.profiles:
                a = p.areaProperties().area
                for k, w in want.items():
                    if abs(a - w) < 0.03 * w:
                        sel[k] = p
            assert len(sel) == 3, 'sunburst profiles not found: %s' % list(sel)
            sk.isVisible = False
            bodies = self.extrude_new(sel['disc'], dist_expr, flipped) + self.extrude_new(sel['ring'], dist_expr, flipped)
            ray = self.extrude_new(sel['ray'], dist_expr, flipped)
            pi = self.c.features.circularPatternFeatures.createInput(coll(ray), self.c.zConstructionAxis)
            pi.quantity = VI.createByString('k_ray_count')
            pi.totalAngle = VI.createByString('360 deg')
            pf = self.c.features.circularPatternFeatures.add(pi)
            seen = {b.entityToken for b in ray}
            allray = list(ray) + [b for b in pf.bodies if b.entityToken not in seen]
            return bodies + allray
        if dtype == 'svg':
            svg = self.d.userParameters.itemByName('%s_svg' % face.split('_')[0]).expression.strip("'")
            ref = plane

            def imp(scale, dx, dy):
                s = c.sketches.add(ref)
                assert s.importSVG(svg, dx, dy, scale), 'SVG import failed: ' + svg
                return s
            t = imp(1.0, 0, 0)
            bb = t.boundingBox
            k = 1.0 / (bb.maxPoint.x - bb.minPoint.x)          # normalised to 10 mm wide, scaled live below
            t.deleteMe()
            t = imp(k, 0, 0)
            bb = t.boundingBox
            cx, cy = (bb.minPoint.x + bb.maxPoint.x) / 2, (bb.minPoint.y + bb.maxPoint.y) / 2
            t.deleteMe()
            sk = imp(k, -cx, -cy)
            sk.name = 'DESIGN_%s_svg' % tag
            pt = sk.sketchPoints.add(P3(0, 0, 0))
            bodies = self.extrude_new(coll(solid_profiles(sk)), dist_expr, flipped)
            si = c.features.scaleFeatures.createInput(coll(bodies), pt, VI.createByReal(1))
            si.setToNonUniform(VI.createByReal(1), VI.createByReal(1), VI.createByReal(1))
            sf = c.features.scaleFeatures.add(si)
            sf.xScale.expression = '%s * 2 / 10 mm' % R
            sf.yScale.expression = '%s * 2 / 10 mm' % R
            sk.isVisible = False
            return list(c.bRepBodies.itemByName(b.name) for b in bodies)
        raise ValueError(dtype)

    def combine(self, target, tools, cut, name):
        ci = self.c.features.combineFeatures.createInput(target, coll(tools))
        ci.operation = adsk.fusion.FeatureOperations.CutFeatureOperation if cut else adsk.fusion.FeatureOperations.JoinFeatureOperation
        ci.isKeepToolBodies = False
        self.c.features.combineFeatures.add(ci).name = name


def sections(engraved):
    """Section vertex expressions (r, z) for the raised / engraved head versions."""
    zt = 'c_z_top_e' if engraved else 'c_z_top_r'
    zr = 'c_z_ridge_e' if engraved else 'c_z_ridge_r'
    Ro, Rr, Rf, Rm = 'c_r_outer', 'c_r_ridge', 'c_r_face', 'c_r_mid'
    H, bc, ec, ic = 'c_height', 'k_bottom_edge_chamfer', 'k_edge_chamfer', 'k_inner_chamfer'
    gw, gd, c = 'k_groove_width', 'k_groove_depth', 'k_fit_clearance'
    outer = [(Ro + ' - ' + bc, '0'), (Ro, bc), (Ro, H + ' - ' + ec), (Ro + ' - ' + ec, H)]
    front = [(Rr + ' + ' + ic, H), (Rr, H + ' - ' + ic)]
    groove = [('0', '0'), (Rr + ' - ' + gw + ' / 2', '0'), (Rr, gd), (Rr + ' + ' + gw + ' / 2', '0')]
    bore = [(Rr, zr), (Rm, zr + ' - (' + Rm + ' - ' + Rr + ')')]
    return {
        'P1': groove + outer + front + [(Rr, zt), ('0', zt)],
        'P2RT': groove + outer + front + bore + [(Rm, 'c_z_floor'), ('0', 'c_z_floor')],
        'HEAD': [('0', 'c_z_head_in'), (Rr + ' - ' + c, 'c_z_head_in'), (Rf, 'c_z_head_in + c_snap_d'), (Rf, zt + ' - c_snap_d'), (Rr + ' - ' + c, zt), ('0', zt)],
        'P3R': [('c_r_lip + ' + ic, '0')] + outer + front + bore + [(Rm, 'c_z_lip'), ('c_r_lip', 'c_z_lip'), ('c_r_lip', ic)],
        'TAIL': [('0', 'c_z_lip'), ('c_r_tail', 'c_z_lip'), ('c_r_tail_outer', 'c_z_lip + c_tail_lead'), ('c_r_tail_outer', 'c_z_floor - k_tail_top_chamfer'), ('c_r_tail_outer - k_tail_top_chamfer', 'c_z_floor'), ('0', 'c_z_floor')],
    }


def head_art(b, body, dtype, engraved, tag):
    if engraved:
        b.apply(body.name, 'head', dtype, 'c_z_top_e - design_depth', 'design_depth + ' + EPS, tag, True, False, 'HEAD_art_cut_' + tag)
    else:
        b.apply(body.name, 'head', dtype, 'c_z_top_r - ' + EPS, 'design_depth + ' + EPS, tag, False, False, 'HEAD_art_join_' + tag)


def raised_head_base(b):
    """Raised heads use the engraved head's plate (so one ring fits every head), with the field sunk
    design_depth inside a k_wall_width rim."""
    base = b.section('head_raised_base', sections(True)['HEAD'])
    pocket = b.disc('c_z_top_r', 'design_depth + ' + EPS, '(c_r_ridge - k_fit_clearance - k_wall_width)')
    b.combine(base, pocket, True, 'HEAD_rim_pocket')
    return base


def addon_tail_ring(b):
    """Stiffening wall for any raised tail: a separate body on the tail's perimeter."""
    bodies = b.annulus('k_recess', 'design_depth', 'c_back_r', 'k_wall_width')
    bodies[0].name = 'addon_tail_ring'


def back_art_engraved(b, body, dtype, tag):
    b.apply(body.name, 'tail', dtype, '-' + EPS, 'design_depth + ' + EPS, tag, True, True, 'BACK_art_cut_' + tag)


def run(_context):
    app = adsk.core.Application.get()
    if TARGET == 'new':
        app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
    design = adsk.fusion.Design.cast(app.activeProduct)
    root = design.rootComponent
    for o in list(root.occurrences)[::-1]:
        o.deleteMe()
    ensure(design)
    V = lambda n: design.userParameters.itemByName(n).value
    assert V('design_depth') >= 0.02 - 1e-9, 'design_depth below 0.2 mm will not print'
    assert V('c_z_lip') < V('c_z_head_in'), 'design_depth too large for this thickness'
    assert V('c_r_lip') < V('c_r_tail'), 'k_back_rim_width must be wider than k_front_rim_width'
    for f in ('head', 'tail'):
        if V(f + '_diameter') / 2 > V('c_%s_max_r' % f):
            print('WARNING: %s_diameter capped to %.2f mm' % (f, V('c_%s_max_r' % f) * 20))
    spacing = V('coin_diameter') + 0.8
    secs = {False: sections(False), True: sections(True)}
    made = {}

    def new_comp(name, i):
        m = adsk.core.Matrix3D.create()
        m.translation = adsk.core.Vector3D.create(i * spacing, 0, 0)
        occ = root.occurrences.addNewComponent(m)
        occ.component.name = name
        return occ.component

    # ---- 1-part: head type x back type, raised head, engraved back ----
    c = new_comp('1_PART_single', 0)
    b = B(design, c)
    names = ['coin_%s_%s' % (h, t) for h in TYPES for t in TYPES]
    b.copies(b.section('coin', secs[False]['P1']), names)
    for h in TYPES:
        for t in TYPES:
            n = 'coin_%s_%s' % (h, t)
            head_art(b, c.bRepBodies.itemByName(n), h, False, 'c_%s_%s' % (h, t))
            back_art_engraved(b, c.bRepBodies.itemByName(n), t, 'c_%s_%s' % (h, t))
    made[c.name] = c

    # ---- 2-part: ring-tail per back type + raised heads ----
    c = new_comp('2_PART_ringtail_head', 1)
    b = B(design, c)
    b.copies(b.section('ringtail', secs[True]['P2RT']), ['ringtail_' + t for t in TYPES])
    for t in TYPES:
        back_art_engraved(b, c.bRepBodies.itemByName('ringtail_' + t), t, 'rt_' + t)
    b.copies(raised_head_base(b), ['head_%s_raised' % t for t in TYPES])
    for t in TYPES:
        head_art(b, c.bRepBodies.itemByName('head_%s_raised' % t), t, False, 'h_' + t)
    made[c.name] = c

    # ---- 3-part: one ring, heads and tails, both styles ----
    c = new_comp('3_PART_tail_ring_head', 2)
    b = B(design, c)
    b.section('ring', secs[True]['P3R'])
    for eng in (False, True):
        st = 'engraved' if eng else 'raised'
        b.copies(b.section('head_engraved', secs[True]['HEAD']) if eng else raised_head_base(b), ['head_%s_%s' % (t, st) for t in TYPES])
        for t in TYPES:
            head_art(b, c.bRepBodies.itemByName('head_%s_%s' % (t, st)), t, eng, 'h_%s_%s' % (t, st))
    tnames = ['tail_%s_%s' % (t, st) for st in ('raised', 'engraved') for t in TYPES]
    b.copies(b.section('tail', secs[False]['TAIL']), tnames)
    for st in ('raised', 'engraved'):
        for t in TYPES:
            n = 'tail_%s_%s' % (t, st)
            tag = 't_%s_%s' % (t, st)
            if st == 'engraved':
                b.combine(c.bRepBodies.itemByName(n), b.disc('k_recess', 'design_depth + ' + EPS, 'c_back_r'), False, 'TAIL_plug_join_' + tag)
                b.apply(n, 'tail', t, 'k_recess - ' + EPS, 'design_depth + ' + EPS, tag, True, True, 'TAIL_art_cut_' + tag)
            else:
                b.apply(n, 'tail', t, 'k_recess', 'design_depth + ' + EPS, tag, False, True, 'TAIL_art_join_' + tag)
    addon_tail_ring(b)
    made[c.name] = c

    # ---- show only a default set ----
    show = {'coin_sunburst_text', 'ringtail_text', 'head_sunburst_raised', 'ring', 'tail_text_engraved'}
    for comp in made.values():
        for body in comp.bRepBodies:
            body.isVisible = body.name in show
    for comp in made.values():
        for body in comp.bRepBodies:
            bb = body.boundingBox
            print(comp.name, body.name, 'vol mm3', round(body.volume * 1000, 1), 'lumps', body.lumps.count, 'z mm', round(bb.minPoint.z * 10, 2), round(bb.maxPoint.z * 10, 2))
    design.activateRootComponent()
