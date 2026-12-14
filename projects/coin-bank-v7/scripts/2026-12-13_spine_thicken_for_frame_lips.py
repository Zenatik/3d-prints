import adsk.core, adsk.fusion, math
# coin bank v7 (2026-12-13): thicken the spine faces to |y| 7.4 above the decks so the U-frame lips (|y| 7.8)
# bear on the spine after 0.4 mm. Reference only: edits the live doc (spine body in base feature
# 'v7 dovetail joints 2026-12-12'); not idempotent. The ribs from earlier attempts are stripped first.
MM=0.1; P3=adsk.core.Point3D; V3=adsk.core.Vector3D
def run(_c):
    app=adsk.core.Application.get(); d=adsk.fusion.Design.cast(app.activeProduct); root=d.rootComponent
    tb=adsk.fusion.TemporaryBRepManager.get(); B=adsk.fusion.BooleanTypes
    def obox(c,l,w,L,W,H): return tb.createBox(adsk.core.OrientedBoundingBox3D.create(P3.create(*(v*MM for v in c)),V3.create(*l),V3.create(*w),L*MM,W*MM,H*MM))
    def box(x0,x1,y0,y1,z0,z1): return obox(((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),(1,0,0),(0,1,0),x1-x0,y1-y0,z1-z0)
    def half(p0,n,hh=600,lx=1200):
        L=math.sqrt(sum(v*v for v in n)); n=[v/L for v in n]
        ax=(0,0,1) if abs(n[2])<0.9 else (1,0,0)
        la=(n[1]*ax[2]-n[2]*ax[1],n[2]*ax[0]-n[0]*ax[2],n[0]*ax[1]-n[1]*ax[0]); l=math.sqrt(sum(v*v for v in la)); la=[v/l for v in la]
        w=(n[1]*la[2]-n[2]*la[1],n[2]*la[0]-n[0]*la[2],n[0]*la[1]-n[1]*la[0])
        return obox([p0[i]+n[i]*hh/2 for i in range(3)],la,w,lx,lx,hh)
    SP=[b for b in root.bRepBodies if b.name.startswith('Spine')][0]; v0=SP.volume*1000
    NS=tb.copy(SP); tb.booleanOperation(NS,box(-200,200,-5.25,5.25,0,300),B.IntersectionBooleanType)
    for s in (1,-1):
        sl=box(-120.0,134.4,min(s*5.0,s*7.4),max(s*5.0,s*7.4),107.6,212.3)
        tb.booleanOperation(sl,half((0,s*5.0,107.6),(0,s,-1)),B.DifferenceBooleanType)   # 45deg underside
        tb.booleanOperation(NS,sl,B.UnionBooleanType)
    bf=[f for f in root.features.baseFeatures if f.name=='v7 dovetail joints 2026-12-12'][0]
    nm=SP.name; bf.startEdit()
    try: bf.updateBody(min(list(bf.bodies),key=lambda x: abs(x.volume*1000-v0)),NS)
    finally: bf.finishEdit()
    min(list(bf.bodies),key=lambda x: abs(x.volume*1000-NS.volume*1000)).name=nm
    d.activateRootComponent()
