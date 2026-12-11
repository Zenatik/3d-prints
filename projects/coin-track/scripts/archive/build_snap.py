import adsk.core, adsk.fusion, math
MM=0.1
P3=adsk.core.Point3D; V3=adsk.core.Vector3D
# Snap pegs (bottom end) / sockets (top end) in the track back wall; sockets in the base module, pegs on the top cap.
SP={'peg_x':('12 mm','peg/socket centre offset from track centre'),
    'peg_w':('3.0 mm','peg width (x) - forked'),
    'peg_h':('2.6 mm','peg height (z, from the back face)'),
    'peg_len':('6 mm','peg length below the lap face'),
    'peg_slot':('0.6 mm','fork slot width'),
    'peg_bump':('0.3 mm','snap bump height per side'),
    'peg_bump_y':('4.5 mm','bump position below the seam'),
    'peg_clr':('0.1 mm','socket clearance per side')}
def run(_context: str):
    app=adsk.core.Application.get(); d=adsk.fusion.Design.cast(app.activeProduct)
    assert app.activeDocument.name.startswith('coin_track')
    root=d.rootComponent; up=d.userParameters
    for n,(e,c) in SP.items():
        if not up.itemByName(n): up.add(n,adsk.core.ValueInput.createByString(e),'mm',c)
    g=lambda n: up.itemByName(n).value/MM
    L=g('trk_L'); px=g('peg_x'); pw=g('peg_w'); ph=g('peg_h'); pl=g('peg_len'); ps=g('peg_slot')
    pb=g('peg_bump'); pby=g('peg_bump_y'); pc=g('peg_clr')
    tb=adsk.fusion.TemporaryBRepManager.get(); B=adsk.fusion.BooleanTypes
    def box(x0,x1,y0,y1,z0,z1):
        return tb.createBox(adsk.core.OrientedBoundingBox3D.create(P3.create((x0+x1)/2*MM,(y0+y1)/2*MM,(z0+z1)/2*MM),V3.create(1,0,0),V3.create(0,1,0),(x1-x0)*MM,(y1-y0)*MM,(z1-z0)*MM))
    def half(p0,n,h=200,lx=400):
        Ln=math.sqrt(sum(v*v for v in n)); n=[v/Ln for v in n]
        ax=(0,0,1) if abs(n[2])<0.9 else (1,0,0)
        la=(n[1]*ax[2]-n[2]*ax[1], n[2]*ax[0]-n[0]*ax[2], n[0]*ax[1]-n[1]*ax[0]); Ll=math.sqrt(sum(v*v for v in la)); la=[v/Ll for v in la]
        w=(n[1]*la[2]-n[2]*la[1], n[2]*la[0]-n[0]*la[2], n[0]*la[1]-n[1]*la[0]); Lw=math.sqrt(sum(v*v for v in w)); w=[v/Lw for v in w]
        cen=[p0[i]+n[i]*h/2 for i in range(3)]
        return tb.createBox(adsk.core.OrientedBoundingBox3D.create(P3.create(*(v*MM for v in cen)),V3.create(*la),V3.create(*w),lx*MM,lx*MM,h*MM))
    def cylz(x,y,r,z0,z1): return tb.createCylinderOrCone(P3.create(x*MM,y*MM,z0*MM),r*MM,P3.create(x*MM,y*MM,z1*MM),r*MM)
    def U(a,b): tb.booleanOperation(a,b,B.UnionBooleanType)
    def S(a,b): tb.booleanOperation(a,b,B.DifferenceBooleanType)
    def I(a,b): tb.booleanOperation(a,b,B.IntersectionBooleanType)
    br=0.6                                   # bump radius
    def pegs(y0):
        """two forked pegs hanging below a 45 deg lap face y = y0 - z"""
        out=None
        for s in (-1,1):
            cx=s*px
            p=box(cx-pw/2,cx+pw/2,y0-pl-ph-2,y0+1,0.0,ph)
            S(p,half((0,y0-pl,0),(0,-1,-1)))                       # tip parallel to the lap face
            S(p,box(cx-ps/2,cx+ps/2,y0-pl-ph-3,y0+2,-1,ph+1))       # fork slot (closed again by the track body)
            for t in (-1,1):                                        # snap bumps
                b=cylz(cx+t*(pw/2+pb-br),y0-pby,br,0.0,ph); I(b,box(cx+t*pw/2-(0 if t>0 else 5),cx+t*pw/2+(5 if t>0 else 0),-1e3,1e3,-1,ph+1)); U(p,b)
            for t in (-1,1):                                        # 45 deg lead-in on the tip outer edges
                S(p,half((cx+t*pw/2,y0-pl+0.6,0),(t,-1,-1)))
            if out is None: out=p
            else: U(out,p)
        return out
    def sockets(y0,zlo=-1.0):
        """two sockets with snap dimples under a 45 deg lap face y = y0 - z (the face the pegs enter)"""
        out=None
        for s in (-1,1):
            cx=s*px
            k=box(cx-pw/2-pc,cx+pw/2+pc,y0-pl-ph-2.5,y0+1,zlo,ph+0.2)
            S(k,half((0,y0-pl-0.5,0),(0,-1,-1)))
            for t in (-1,1):
                U(k,cylz(cx+t*(pw/2+pb-br),y0-pby,br+0.05,zlo,ph+0.2))
            if out is None: out=k
            else: U(out,k)
        return out
    log=[]
    # ---- track: pegs at the bottom end (seam y=0), sockets at the top end (seam y=L) ----
    trk=[o.component for o in root.occurrences if o.component.name.startswith('Track')][0]; tbody=trk.bRepBodies.item(0)
    bf=trk.features.baseFeatures.add(); bf.name='snap tools'; bf.startEdit()
    try:
        trk.bRepBodies.add(pegs(0.0),bf); trk.bRepBodies.add(sockets(L),bf)
    finally: bf.finishEdit()
    pegb,sockb=bf.bodies.item(0),bf.bodies.item(1)
    v0=tbody.volume
    oc=adsk.core.ObjectCollection.create(); oc.add(pegb); ci=trk.features.combineFeatures.createInput(tbody,oc); ci.operation=adsk.fusion.FeatureOperations.JoinFeatureOperation; trk.features.combineFeatures.add(ci)
    oc=adsk.core.ObjectCollection.create(); oc.add(sockb); ci=trk.features.combineFeatures.createInput(tbody,oc); ci.operation=adsk.fusion.FeatureOperations.CutFeatureOperation; trk.features.combineFeatures.add(ci)
    log.append(('track',trk.bRepBodies.count,round((trk.bRepBodies.item(0).volume-v0)*1000,1),trk.bRepBodies.item(0).lumps.count))
    # ---- base module upper: sockets at its seat (seam y=0) ----
    def edit(name,tool,op):
        cmp=[o.component for o in root.occurrences if o.component.name.startswith(name)][0]; bfx=cmp.features.baseFeatures.item(0)
        body=tb.copy(cmp.bRepBodies.item(0)); v=body.volume
        tb.booleanOperation(body,tool,op)
        bfx.startEdit()
        try: bfx.updateBody(bfx.bodies.item(0),body)
        finally: bfx.finishEdit()
        log.append((name,round((body.volume-v)*1000,1),body.lumps.count))
    edit('Base module upper',sockets(0.0,0.0),B.DifferenceBooleanType)
    # ---- top cap: pegs below its seat (seam y=0) ----
    edit('Top cap',pegs(0.0),B.UnionBooleanType)
    d.activateRootComponent()
    print(log)
