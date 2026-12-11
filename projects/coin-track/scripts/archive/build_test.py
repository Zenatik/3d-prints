import adsk.core, adsk.fusion, math
MM=0.1
P3=adsk.core.Point3D; V3=adsk.core.Vector3D
PARAMS=[  # name, expr, comment
 ('coin_d','33 mm','coin diameter'),
 ('coin_t','2.5 mm','coin thickness (display coins)'),
 ('coin_t_max','3.0 mm','thickest coin the track must accept'),
 ('clr_d','1.0 mm','channel width clearance (total)'),
 ('clr_t','0.5 mm','channel depth clearance over coin_t_max (total)'),
 ('wall','1.6 mm','track side wall'),
 ('back','4.0 mm','track back wall (groove is cut into it)'),
 ('dt_h','3.0 mm','half-dovetail height on wall tops'),
 ('dt_ang','15 deg','dovetail flank angle from vertical (wall tops + back groove)'),
 ('coins_per_track','5','coins per track module'),
 ('lip','4.0 mm','cap strip lip reach past wall into channel'),
 ('strip_top','1.6 mm','cap strip thickness above dovetail'),
 ('strip_gap','0.2 mm','gap between lip and channel front'),
 ('fit','0.2 mm','cap strip dovetail sliding clearance per flank'),
 ('side_t','1.6 mm','end strip apron outside the outer wall'),
 ('grv_mouth','1.9 mm','back groove half-width at back face'),
 ('grv_d','2.0 mm','back groove depth'),
 ('grv_clr','0.2 mm','backboard rib-to-groove clearance per flank'),
 ('board_t','3.0 mm','backboard plate thickness'),
 ('trk_w','coin_d + clr_d + 2 * wall','derived: track width'),
 ('trk_d','back + coin_t_max + clr_t + dt_h','derived: track depth'),
 ('trk_L','coins_per_track * coin_d + 1 mm','derived: track pitch / length'),
]
def run(_context: str):
    app=adsk.core.Application.get()
    doc=app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
    d=adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'))
    d.designType=adsk.fusion.DesignTypes.ParametricDesignType
    root=d.rootComponent; up=d.userParameters
    for n,e,cm in PARAMS:
        unit='' if n=='coins_per_track' else ('deg' if n=='dt_ang' else 'mm')
        up.add(n,adsk.core.ValueInput.createByString(e),unit,cm)
    g=lambda n: up.itemByName(n).value/MM
    ang=up.itemByName('dt_ang').value; tn=math.tan(ang)
    cd,ct=g('coin_d'),g('coin_t'); wall,back,dth=g('wall'),g('back'),g('dt_h')
    chd=g('coin_t_max')+g('clr_t'); W=g('trk_w'); D=g('trk_d'); L=g('trk_L')
    lip,stop,sgap,fit,side=g('lip'),g('strip_top'),g('strip_gap'),g('fit'),g('side_t')
    gm,gd,gc,bt=g('grv_mouth'),g('grv_d'),g('grv_clr'),g('board_t')
    fitx=fit/math.cos(ang); gcx=gc/math.cos(ang)
    z0=back+chd; zl=z0+sgap; zt=D+stop; H=zt-zl
    hw=lambda z: wall+max(0.0,z-z0)*tn
    ghw=lambda z: gm+z*tn
    def poly(comp,plane,pts):
        sk=comp.sketches.add(plane); ls=sk.sketchCurves.sketchLines
        sp=[sk.modelToSketchSpace(P3.create(*(c*MM for c in p))) for p in pts]
        for i in range(len(sp)): ls.addByTwoPoints(sp[i],sp[(i+1)%len(sp)])
        best=None
        for i in range(sk.profiles.count):
            pr=sk.profiles.item(i); a=pr.areaProperties().area
            if best is None or a>best[0]: best=(a,pr)
        return best[1]
    def move_y(comp,b,y_min):
        dy=y_min*MM-b.boundingBox.minPoint.y
        if abs(dy)>1e-9:
            oc=adsk.core.ObjectCollection.create(); oc.add(b)
            mi=comp.features.moveFeatures.createInput2(oc)
            mi.defineAsTranslateXYZ(adsk.core.ValueInput.createByReal(0),adsk.core.ValueInput.createByReal(dy),adsk.core.ValueInput.createByReal(0),True)
            comp.features.moveFeatures.add(mi)
    def newbody(comp,pr,dist,y_min=None):
        b=comp.features.extrudeFeatures.addSimple(pr,adsk.core.ValueInput.createByReal(dist*MM),adsk.fusion.FeatureOperations.NewBodyFeatureOperation).bodies.item(0)
        if y_min is not None: move_y(comp,b,y_min)
        return b
    def cut(comp,pr,body,dist=400.0):
        ei=comp.features.extrudeFeatures.createInput(pr,adsk.fusion.FeatureOperations.CutFeatureOperation)
        ei.setSymmetricExtent(adsk.core.ValueInput.createByReal(dist*MM),True); ei.participantBodies=[body]
        return comp.features.extrudeFeatures.add(ei)
    protos=[]
    def mkcomp(name):
        occ=root.occurrences.addNewComponent(adsk.core.Matrix3D.create()); occ.component.name=name; protos.append(occ); return occ.component
    # ---------- Track ----------
    ctr=mkcomp('Track (5 coin)')
    xi=W/2-wall
    prof=[(-W/2,0,0),(W/2,0,0),(W/2,0,D),(xi-dth*tn,0,D),(xi,0,z0),(xi,0,back),(-xi,0,back),(-xi,0,z0),(-xi+dth*tn,0,D),(-W/2,0,D)]
    tb=newbody(ctr,poly(ctr,ctr.xZConstructionPlane,prof),L+D+2,y_min=-(D+1)); tb.name='Track'
    cut(ctr,poly(ctr,ctr.yZConstructionPlane,[(0,2,-2),(0,-D-2,D+2),(0,-D-2,-2)]),tb,100)
    cut(ctr,poly(ctr,ctr.yZConstructionPlane,[(0,L+2,-2),(0,L-D-2,D+2),(0,L+2,D+2)]),tb,100)
    cut(ctr,poly(ctr,ctr.xZConstructionPlane,[(-gm,0,-1),(gm,0,-1),(gm,0,0),(ghw(gd),0,gd),(-ghw(gd),0,gd),(-gm,0,0)]),tb)
    # ---------- Strips ----------
    X1=wall+lip; sxl=hw(zl)+fitx; sxt=hw(D+fit)+fitx
    def strip(name,pts,length):
        c=mkcomp(name)
        b=newbody(c,poly(c,c.xZConstructionPlane,[(x,0,z) for x,z in pts]),length+H+2,y_min=-(H+1)); b.name=name
        cut(c,poly(c,c.yZConstructionPlane,[(0,zl-zt-2,zl-2),(0,2,zt+2),(0,zl-zt-2,zt+2)]),b,100)
        cut(c,poly(c,c.yZConstructionPlane,[(0,length+zl-zt-2,zl-2),(0,length+2,zt+2),(0,length+2,zl-2)]),b,100)
        return c
    cpts=[(-X1,zl),(-sxl,zl),(-sxt,D+fit),(sxt,D+fit),(sxl,zl),(X1,zl),(X1,zt),(-X1,zt)]
    lpts=[(-side,zl),(-fit,zl),(-fit,D+fit),(sxt,D+fit),(sxl,zl),(X1,zl),(X1,zt),(-side,zt)]
    rpts=[(-x,z) for x,z in reversed(lpts)]
    c_sc=strip('Cap strip',cpts,L); c_sch=strip('Cap strip half',cpts,L/2)
    c_el=strip('End strip L',lpts,L); c_elh=strip('End strip L half',lpts,L/2)
    c_er=strip('End strip R',rpts,L); c_erh=strip('End strip R half',rpts,L/2)
    # ---------- Backboard (2 col) ----------
    cbb=mkcomp('Backboard (2 col)')
    rh=gd-gc; r0=gm-gcx; r1=ghw(rh)-gcx
    bpts=[(-W,0,-bt),(W,0,-bt),(W,0,0)]
    for cx in (W/2,-W/2): bpts+=[(cx+r0,0,0),(cx+r1,0,rh),(cx-r1,0,rh),(cx-r0,0,0)]
    bpts+=[(-W,0,0)]
    bbody=newbody(cbb,poly(cbb,cbb.xZConstructionPlane,bpts),2*L,y_min=0.0); bbody.name='Backboard'
    # ---------- Coin ----------
    cc=mkcomp('Coin 33x2.5')
    sk=cc.sketches.add(cc.xYConstructionPlane); sk.sketchCurves.sketchCircles.addByCenterRadius(P3.create(0,0,0),cd/2*MM)
    cb=cc.features.extrudeFeatures.addSimple(sk.profiles.item(0),adsk.core.ValueInput.createByReal(ct*MM),adsk.fusion.FeatureOperations.NewBodyFeatureOperation).bodies.item(0); cb.name='Coin'
    # ---------- appearances ----------
    lib=[app.materialLibraries.item(i) for i in range(app.materialLibraries.count) if 'Appearance' in app.materialLibraries.item(i).name][0]
    src=[lib.appearances.item(i) for i in range(lib.appearances.count) if 'Plastic' in lib.appearances.item(i).name and 'Matte' in lib.appearances.item(i).name][0]
    def ap(name,r,g_,b):
        a=d.appearances.itemByName(name) or d.appearances.addByCopy(src,name)
        for k in range(a.appearanceProperties.count):
            p=adsk.core.ColorProperty.cast(a.appearanceProperties.item(k))
            if p:
                try: p.value=adsk.core.Color.create(r,g_,b,255); break
                except: pass
        return a
    stone=ap('Stone gray',165,160,150); gold=ap('Lip gold',212,170,60); red=ap('Board red',150,55,45); bronze=ap('Bronze',176,110,60)
    tb.appearance=stone; bbody.appearance=red; cb.appearance=bronze
    for c in (c_sc,c_sch,c_el,c_elh,c_er,c_erh): c.bRepBodies.item(0).appearance=gold
    # ---------- 2x2 assembly (upright: local Y -> world Z, local front +Z -> world -Y) ----------
    R=adsk.core.Matrix3D.create(); R.setToRotation(math.pi/2,V3.create(1,0,0),P3.create(0,0,0))
    def M(pos):
        m=adsk.core.Matrix3D.create(); t=adsk.core.Matrix3D.create(); t.translation=V3.create(*(c*MM for c in pos)); m.transformBy(t); m.transformBy(R); return m
    plan=[(ctr,(x,r*L,0)) for x in (-W/2,W/2) for r in (0,1)]
    for full,half,xj in ((c_sc,c_sch,0.0),(c_el,c_elh,-W),(c_er,c_erh,W)):
        plan+=[(half,(xj,0,0)),(full,(xj,L/2,0)),(half,(xj,1.5*L,0))]
    plan+=[(cbb,(0,0,0))]
    zc=back+(chd-ct)/2
    plan+=[(cc,(-W/2,0.5+cd/2+i*cd,zc)) for i in range(10)]+[(cc,(W/2,0.5+cd/2+i*cd,zc)) for i in range(6)]
    for comp,pos in plan: root.occurrences.addExistingComponent(comp,M(pos))
    for o in reversed(protos): o.deleteMe()
    if d.snapshots.hasPendingSnapshot: d.snapshots.add()
    d.activateRootComponent(); app.activeViewport.fit()
    print('W',round(W,3),'D',round(D,3),'L',round(L,3),'zl',round(zl,3),'zt',round(zt,3),'occ',root.occurrences.count)
