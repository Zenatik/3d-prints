import adsk.core, adsk.fusion, math
MM=0.1
P3=adsk.core.Point3D; V3=adsk.core.Vector3D
# Per-column base module. Track space (mm): x across (module centered on its column), y up, z depth (track back face z=0).
BP={ 'br_shut_y':('-20 mm','shutter top (coin rest) below track seam'),
     'br_shut_t':('2.5 mm','shutter plate thickness'),
     'br_shut_travel':('5 mm','shutter pull travel'),
     'br_clr':('0.2 mm','shutter pocket clearance'),
     'br_back_z':('-15 mm','module rear edge (anti-tip foot behind backboard)'),
     'br_front_z':('27 mm','module front face'),
     'br_btn':('6 mm','pull tongue protrusion past front face'),
     'br_bot_y':('-30 mm','module bottom'),
     'spring_od':('5 mm','return spring OD (buy: 5 x 15 mm compression, 1 per column)'),
     'spring_len':('15 mm','return spring free length') }
def run(_context: str):
    app=adsk.core.Application.get(); d=adsk.fusion.Design.cast(app.activeProduct)
    assert app.activeDocument.name.startswith('coin_track')
    root=d.rootComponent; up=d.userParameters
    for n in ('br_end_w','br_end_wall'):
        p=up.itemByName(n)
        if p: p.deleteMe()
    for n,(e,c) in BP.items():
        p=up.itemByName(n)
        if p: p.expression=e
        else: up.add(n,adsk.core.ValueInput.createByString(e),'mm',c)
    g=lambda n: up.itemByName(n).value/MM
    W=g('trk_w'); D=g('trk_d'); wall=g('wall'); back=g('back')
    chd=g('coin_t_max')+g('clr_t'); ch0=back; ch1=back+chd; xi=W/2-wall
    ys=g('br_shut_y'); st=g('br_shut_t'); tr=g('br_shut_travel'); c=g('br_clr')
    zb=g('br_back_z'); zf=g('br_front_z'); btn=g('br_btn'); yb=g('br_bot_y'); so=g('spring_od'); sl=g('spring_len')
    tb=adsk.fusion.TemporaryBRepManager.get(); B=adsk.fusion.BooleanTypes
    def box(x0,x1,y0,y1,z0,z1):
        return tb.createBox(adsk.core.OrientedBoundingBox3D.create(P3.create((x0+x1)/2*MM,(y0+y1)/2*MM,(z0+z1)/2*MM),V3.create(1,0,0),V3.create(0,1,0),(x1-x0)*MM,(y1-y0)*MM,(z1-z0)*MM))
    def cylz(x,y,r,z0,z1): return tb.createCylinderOrCone(P3.create(x*MM,y*MM,z0*MM),r*MM,P3.create(x*MM,y*MM,z1*MM),r*MM)
    def U(a,b): tb.booleanOperation(a,b,B.UnionBooleanType)
    def S(a,b): tb.booleanOperation(a,b,B.DifferenceBooleanType)
    def I(a,b): tb.booleanOperation(a,b,B.IntersectionBooleanType)
    hW=W/2; m=0.3
    hx=xi+m; cz0=ch0-m; cz1=ch1+m                 # coin cavity / drop opening (widened 0.3 mm)
    ysp=ys+c; ysb=ys-st; ypk=ysb-c               # split plane, shutter bottom, pocket floor
    pw=16.0                                       # shutter half-width (coin rests on its edge near x=0)
    sb0=cz0-0.5                                   # shutter rear edge, closed (covers the opening)
    shoulder=zf-2.0-tr-0.2                        # shoulder of the pull tongue (hard stop when open)
    tw=9.8                                        # tongue half-width
    sh_z1=zf+btn
    sax=0.0; say=ys+3.0; sr=so/2+0.2              # spring axis (above the plate, in the upper half)
    tab_z0=cz1+1.2; tab_t=2.0; tab_hw=2.25; tab_top=say+so/2
    spr_end=tab_z0+tab_t+(sl-1.0)                 # spring bore front wall (1 mm preload)
    assert spr_end<=zf-1.5, ('module too shallow for spring',spr_end,zf)
    # ---------------- shutter ----------------
    sh=box(-pw,pw,ysb,ys,sb0,shoulder)
    U(sh,box(-tw,tw,ysb,ys,shoulder-0.01,sh_z1))
    U(sh,box(-tw,tw,ys-0.01,ys+4.0,sh_z1-2.0,sh_z1))                     # pull lip
    U(sh,box(-tab_hw,tab_hw,ys-0.01,tab_top,tab_z0,tab_z0+tab_t))          # spring tab
    # ---------------- lower ----------------
    lo=box(-hW,hW,yb,ysp,zb,zf)
    S(lo,box(-pw-c,pw+c,ypk,ysp+1,sb0-c,shoulder+tr+c))                  # plate pocket
    S(lo,box(-tw-c,tw+c,ypk,ysp+1,shoulder,zf+1))                        # tongue exit (open front)
    S(lo,box(-hx,hx,yb-1,ysp+1,cz0,cz1))                                 # drop opening (through the split plane)
    pegs=[(-10,(zb+sb0)/2),(10,(zb+sb0)/2)]
    for px,pz in pegs: U(lo,box(px-2,px+2,ysp-0.01,ysp+3,pz-2,pz+2))
    # ---------------- upper ----------------
    upb=box(-hW,hW,ysp,0.0,zb,zf)
    wedge=tb.createBox(adsk.core.OrientedBoundingBox3D.create(P3.create(0,(50/math.sqrt(2))*MM,(50/math.sqrt(2))*MM),V3.create(1,0,0),V3.create(0,1/math.sqrt(2),-1/math.sqrt(2)),300*MM,300*MM,100*MM))
    I(wedge,box(-hW-1,hW+1,-50,50,0,D)); S(upb,wedge)                     # 45 deg seat for the track lap
    S(upb,box(-hW-1,hW+1,-D,1,D,zf+1))                                    # front shelf at y=-D
    S(upb,box(-hx,hx,ysp-1,1,cz0,cz1))                                   # coin cavity
    S(upb,box(-tab_hw-c,tab_hw+c,ysp-1,tab_top+c,tab_z0-c,tab_z0+tab_t+tr+c))   # tab travel
    S(upb,cylz(sax,say,sr,tab_z0,spr_end))                               # spring bore
    for px,pz in pegs: S(upb,box(px-2.15,px+2.15,ysp-1,ysp+3.2,pz-2.15,pz+2.15))
    spring=cylz(sax,say,so/2,tab_z0+tab_t+0.01,spr_end-0.01); S(spring,cylz(sax,say,so/2-0.6,tab_z0,spr_end+1))
    # ---------------- gang bar (2 wide) ----------------
    gl0=sh_z1-2.0; gap=0.2
    gb=box(-W+0.3,W-0.3,ys,ys+7.0,gl0-1.8-gap,sh_z1+1.8+gap)
    S(gb,box(-W,W,ys-1,ys+4.0+gap,gl0-gap,sh_z1+gap))                    # slot over the lips (drops on from above)
    # ---------------- add to design ----------------
    R=adsk.core.Matrix3D.create(); R.setToRotation(math.pi/2,V3.create(1,0,0),P3.create(0,0,0))
    def M(x):
        mm=adsk.core.Matrix3D.create(); t=adsk.core.Matrix3D.create(); t.translation=V3.create(x*MM,0,0); mm.transformBy(t); mm.transformBy(R); return mm
    old=('Base rail lower (2 col)','Base rail upper (2 col)','Shutter (2 col)','Spring 5x15 (buy x2)','Base module lower','Base module upper','Shutter (1 col)','Spring 5x15 (buy)','Gang bar (2)')
    for o in [o for o in root.occurrences if o.component.name in old]: o.deleteMe()
    out=[]
    def addcomp(name,body,apname,xs):
        occ=root.occurrences.addNewComponent(adsk.core.Matrix3D.create()); cmp=occ.component; cmp.name=name
        bf=cmp.features.baseFeatures.add(); bf.startEdit()
        try: cmp.bRepBodies.add(body,bf)
        finally: bf.finishEdit()
        bd=cmp.bRepBodies.item(0); bd.name=name
        a=d.appearances.itemByName(apname)
        if a: bd.appearance=a
        for x in xs: root.occurrences.addExistingComponent(cmp,M(x))
        occ.deleteMe()
        out.append((name,body.lumps.count,round(body.volume*1000,1)))
    cols=[-hW,hW]
    addcomp('Base module lower',lo,'Stone gray',cols)
    addcomp('Base module upper',upb,'Stone gray',cols)
    addcomp('Shutter (1 col)',sh,'Lip gold',cols)
    addcomp('Spring 5x15 (buy)',spring,'Board red',cols)
    addcomp('Gang bar (2)',gb,'Board red',[0.0])
    # coins: rest on the shutter
    coins=[o for o in root.occurrences if o.component.name.startswith('Coin')]
    if coins:
        lowest=min(o.transform2.translation.z for o in coins)/MM-g('coin_d')/2
        dz=(ys-lowest)*MM
        for o in coins:
            mm=o.transform2; t=mm.translation; mm.translation=V3.create(t.x,t.y,t.z+dz); o.transform2=mm
    if d.snapshots.hasPendingSnapshot: d.snapshots.add()
    d.activateRootComponent()
    print(out)
    print('closed rear edge',round(sb0,2),'opening',round(cz0,2),round(cz1,2),'open rear edge',round(sb0+tr,2),'tab',round(tab_z0,2),'spring',round(tab_z0+tab_t,2),'-',round(spr_end,2),'shoulder',round(shoulder,2))
