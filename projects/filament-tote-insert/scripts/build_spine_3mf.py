#!/usr/bin/env python3
"""Build the Bambu Studio 3MF for the mesh/snap-lid coupon: modeled-mesh pair + slicer-mesh pair (modifier volumes).
Usage: build_coupon_3mf.py <exports_dir> <artifact_dir> <out.3mf>
Mesh-window settings follow Silvercell's desiccant core (MakerWorld 1193993): modifier volume with
wall_loops 0, top/bottom shell layers 0, sparse infill 40% (standard) / 55% (fine) triangles, 42% rectilinear (ultra fine)."""
import re, sys, zipfile, uuid
from pathlib import Path

exp, art, out = map(Path, sys.argv[1:4])

def load_stl(p):
    txt = Path(p).read_text()
    pts = re.findall(r'vertex\s+(\S+)\s+(\S+)\s+(\S+)', txt)
    idx, verts, tris = {}, [], []
    cur = []
    for x, y, z in pts:
        k = (round(float(x), 5), round(float(y), 5), round(float(z), 5))
        if k not in idx: idx[k] = len(verts); verts.append(k)
        cur.append(idx[k])
        if len(cur) == 3:
            if len(set(cur)) == 3: tris.append(tuple(cur))
            cur = []
    return verts, tris

def obj_xml(oid, verts, tris):
    v = '\n'.join(f'     <vertex x="{x}" y="{y}" z="{z}"/>' for x, y, z in verts)
    t = '\n'.join(f'     <triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in tris)
    return f' <object id="{oid}" type="model">\n  <mesh>\n   <vertices>\n{v}\n   </vertices>\n   <triangles>\n{t}\n   </triangles>\n  </mesh>\n </object>\n'

NS = ('xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" '
      'xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" requiredextensions="p"')

import os
import json
# argv[4]: JSON list of [name, stl_path, brim_width] ; objects are centred on the plate, z dropped to 0
spec = json.loads(sys.argv[4]); title = sys.argv[5]
def bbox(p):
    v, _ = load_stl(p); xs, ys, zs = zip(*v); return (min(xs)+max(xs))/2, (min(ys)+max(ys))/2, min(zs)
objects = []
px = [int(x) for x in sys.argv[6].split(',')]  # plate x positions per object
py = [int(x) for x in sys.argv[7].split(',')]
for i, (name, stl, brim) in enumerate(spec):
    cx, cy, z0 = bbox(stl)
    osets = {'brim_type': 'outer_only', 'brim_width': str(brim)} if brim else {}
    objects.append((i+1, name, [(Path(stl).name, Path(stl), 'normal_part', {})], px[i]-cx, py[i]-cy+23, -z0, osets))

ONLY = os.environ.get('ONLY_OBJS')   # debug: e.g. '4' builds just object 4
if ONLY: objects = [o for o in objects if str(o[0]) in ONLY.split(',')]
res, mset, items, rels = [], [], [], []
part_oid = 100
objfiles = {}
for oid, name, parts, px, py, dz, osets in objects:
    comps, pxml, msp = [], '', []
    fname = f'/3D/Objects/object_{oid}.model'
    ptxt = ''
    pid_first = part_oid
    for pname, stl, sub, st in parts:
        v, t = load_stl(stl)
        part_oid += 1
        ptxt += obj_xml(part_oid, v, t)
        comps.append(f'    <component p:path="{fname}" objectid="{part_oid}" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>')
        sx = ''.join(f'      <metadata key="{k}" value="{val}"/>\n' for k, val in st.items())
        msp.append(f'    <part id="{part_oid}" subtype="{sub}">\n      <metadata key="name" value="{pname}"/>\n'
                   f'      <metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>\n{sx}'
                   f'      <mesh_stat face_count="{len(t)}" edges_fixed="0" degenerate_facets="0" facets_removed="0" facets_reversed="0" backwards_edges="0"/>\n    </part>')
    objfiles[fname] = f'<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" {NS}>\n <metadata name="BambuStudio:3mfVersion">1</metadata>\n <resources>\n{ptxt} </resources>\n <build/>\n</model>\n'
    res.append(f' <object id="{oid}" type="model">\n  <components>\n' + '\n'.join(comps) + '\n  </components>\n </object>')
    items.append(f'  <item objectid="{oid}" transform="1 0 0 0 1 0 0 0 1 {px} {py-23} {dz}" printable="1"/>')
    os_ = ''.join(f'    <metadata key="{k}" value="{val}"/>\n' for k, val in osets.items())
    mset.append(f'  <object id="{oid}">\n    <metadata key="name" value="{name}"/>\n    <metadata key="extruder" value="1"/>\n{os_}' + '\n'.join(msp) + '\n  </object>')

main = (f'<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" {NS}>\n'
        ' <metadata name="Application">BambuStudio-02.09.02.65</metadata>\n <metadata name="BambuStudio:3mfVersion">1</metadata>\n'
        ' <metadata name="Title">'+title+'</metadata>\n <resources>\n' + '\n'.join(res) + '\n </resources>\n <build>\n' + '\n'.join(items) + '\n </build>\n</model>\n')
inst = ''.join(f'    <model_instance>\n      <metadata key="object_id" value="{o[0]}"/>\n      <metadata key="instance_id" value="0"/>\n      <metadata key="identify_id" value="{900+o[0]}"/>\n    </model_instance>\n' for o in objects)
settings = ('<?xml version="1.0" encoding="UTF-8"?>\n<config>\n' + '\n'.join(mset) + '\n  <plate>\n    <metadata key="plater_id" value="1"/>\n'
            '    <metadata key="plater_name" value="Mesh + snap-lid coupon"/>\n    <metadata key="locked" value="false"/>\n' + inst + '  </plate>\n</config>\n')
ct = ('<?xml version="1.0" encoding="UTF-8"?>\n<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">\n'
      ' <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>\n'
      ' <Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>\n</Types>')
rootrels = ('<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n'
            ' <Relationship Target="/3D/3dmodel.model" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n</Relationships>')
mr = ('<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n' +
      ''.join(f' <Relationship Target="{f}" Id="rel-{i+1}" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n' for i, f in enumerate(objfiles)) + '</Relationships>')
with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
    z.writestr('[Content_Types].xml', ct); z.writestr('_rels/.rels', rootrels)
    z.writestr('3D/3dmodel.model', main); z.writestr('3D/_rels/3dmodel.model.rels', mr)
    for f, c in objfiles.items(): z.writestr(f.lstrip('/'), c)
    z.writestr('Metadata/model_settings.config', settings)
print('wrote', out, out.stat().st_size)
