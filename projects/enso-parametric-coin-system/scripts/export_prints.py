# export_prints.py - Enso Parametric Coin System
# Run with the Fusion MCP `script` tool (or Fusion's Scripts and Add-Ins).
# Exports every VISIBLE body of the enso doc (scripts/build_enso.py) as 3MF + STL + STEP,
# in print orientation, centered on the plate, into projects/enso-parametric-coin-system/prints/.
# The source document is never modified or saved: each part is copied into a throwaway
# direct-modeling document, exported, and that document is closed without saving.
import adsk.core, adsk.fusion, os, math, json

REPO = os.path.expanduser('~/Projects-GIT/3d-prints')
OUT = os.path.join(REPO, 'projects', 'enso-parametric-coin-system', 'prints')   # change to artifacts/test-prints/... for test prints
CAD = os.path.join(REPO, 'projects', 'enso-parametric-coin-system', 'cad')
SAVE_F3D = True    # also write the .f3d snapshot into CAD (local only, gitignored)
LAYOUT_KEY = '3_PART_tail_ring_head'   # the generated doc (scripts/build_enso.py) has this component


def find_doc(app):
    """The active document if it is the generated enso doc, else any open one, else open it from Fusion."""
    def is_enso(d):
        design = adsk.fusion.Design.cast(d.products.itemByProductType('DesignProductType'))
        return design is not None and design.userParameters.itemByName('c_head_r') is not None and any(o.component.name == LAYOUT_KEY for o in design.rootComponent.occurrences)
    if app.activeDocument and is_enso(app.activeDocument):
        return app.activeDocument
    for d in app.documents:
        if is_enso(d):
            return d
    raise RuntimeError('no open document was built by build_enso.py (needs the c_head_r parameter and a %s component)' % LAYOUT_KEY)


def parts_for(design):
    """(component, body, file name, flip for printing) for every VISIBLE body: show the ones you want, hide the rest.
    Tails are flipped to print back-face up."""
    out = []
    n = 0
    for o in design.rootComponent.occurrences:
        for b in o.component.bRepBodies:
            if not b.isVisible:
                continue
            n += 1
            layout = o.component.name[0] + 'P'
            out.append((o.component.name, b.name, '%02d %s %s (x1)' % (n, layout, b.name.replace('_', ' ')), b.name.startswith('tail')))
    return out


def run(_context):
    app = adsk.core.Application.get()
    src = find_doc(app)
    src.activate()
    design = adsk.fusion.Design.cast(src.products.itemByProductType('DesignProductType'))
    params = {p.name: p.expression for p in design.userParameters}
    comps = {o.component.name: o.component for o in design.rootComponent.occurrences}
    tm = adsk.fusion.TemporaryBRepManager.get()
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(CAD, exist_ok=True)
    report = []
    PARTS = parts_for(design)
    for comp_name, body_name, file_name, flip in PARTS:
        body = comps[comp_name].bRepBodies.itemByName(body_name)
        t = tm.copy(body)
        if flip:
            m = adsk.core.Matrix3D.create()
            m.setToRotation(math.pi, adsk.core.Vector3D.create(0, 1, 0), adsk.core.Point3D.create(0, 0, 0))
            tm.transform(t, m)
        bb = t.boundingBox
        m = adsk.core.Matrix3D.create()
        m.translation = adsk.core.Vector3D.create(-(bb.minPoint.x + bb.maxPoint.x) / 2, -(bb.minPoint.y + bb.maxPoint.y) / 2, -bb.minPoint.z)
        tm.transform(t, m)
        tmp = app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
        td = adsk.fusion.Design.cast(app.activeProduct)
        td.designType = adsk.fusion.DesignTypes.DirectDesignType
        nb = td.rootComponent.bRepBodies.add(t)
        nb.name = file_name
        em = td.exportManager
        base = os.path.join(OUT, file_name)
        o = em.createC3MFExportOptions(nb, base + '.3mf'); o.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh; em.execute(o)
        o = em.createSTLExportOptions(nb, base + '.stl'); o.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh; em.execute(o)
        em.execute(em.createSTEPExportOptions(base + '.step', td.rootComponent))
        b2 = nb.boundingBox
        report.append({'file': file_name, 'volume_cm3': round(nb.volume, 3),
                       'size_mm': [round((b2.maxPoint.x - b2.minPoint.x) * 10, 2), round((b2.maxPoint.y - b2.minPoint.y) * 10, 2), round((b2.maxPoint.z - b2.minPoint.z) * 10, 2)],
                       'bytes': [os.path.getsize(base + e) for e in ('.3mf', '.stl', '.step')]})
        tmp.close(False)
        src.activate()
    if SAVE_F3D:
        em = design.exportManager
        em.execute(em.createFusionArchiveExportOptions(os.path.join(CAD, 'enso_parametric_coin_system.f3d')))
    print(json.dumps({'params': {k: params[k] for k in ('coin_diameter', 'coin_thickness', 'design_depth', 'head_diameter', 'tail_diameter', 'k_front_base', 'k_fit_clearance', 'k_snap_interference', 'k_tail_side_clearance')}, 'parts': report}))
