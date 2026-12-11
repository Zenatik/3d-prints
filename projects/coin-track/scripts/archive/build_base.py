import adsk.core, adsk.fusion, math
MM=0.1
P3=adsk.core.Point3D; V3=adsk.core.Vector3D
# All coordinates in track space (mm): x across, y up the column, z depth (back face of tracks z=0, front +z).
BP=[ # base rail parameters
 ('br_shut_y','-16 mm','shutter top (coin rest) height below track seam'),
 ('br_shut_t','2.5 mm','shutter plate thickness'),
 ('br_shut_travel','5 mm','shutter push travel'),
 ('br_clr','0.2 mm','shutter pocket clearance (each side)'),
 ('br_back_z','-15 mm','base rail rear edge (foot behind backboard)'),
 ('br_front_z','18 mm','base rail front face'),
 ('br_btn','6 mm','shutter button protrusion past front face'),
 ('br_bot_y','-26 mm','base rail bottom'),
 ('br_end_w','12 mm','end tower width (spring housing)'),
 ('br_end_wall','2 mm','end tower outer wall'),
 ('spring_od','5 mm','return spring OD (buy: 5 x 15 mm compression)'),
 ('spring_len','15 mm','return spring free length'),
]
def run(_context: str):
    app=adsk.core.Application.get(); d=adsk.fusion.Design.cast(app.activeProduct)
    assert app.activeDocument.name.startswith('coin_track')
    root=d.rootComponent; up=d.userParameters
    for n,e,c in BP:
        if not up.itemByName(n): up.add(n,adsk.core.ValueInput.createByString(e),'mm',c)
    g=lambda n: up.itemByName(n).value/MM
    W=g('trk_w'); D=g('trk_d'); wall=g('wall'); back=g('back'); side=g('side_t')
    chd=g('coin_t_max')+g('clr_t'); ch0=back; ch1=back+chd; xi=W/2-wall      # channel z range, half-width
    ys=g('br_shut_y'); st=g('br_shut_t'); tr=g('br_shut_travel'); c=g('br_clr')
    zb=g('br_back_z'); zf=g('br_front_z'); btn=g('br_btn'); yb=g('br_bot_y'); ew=g('br_end_w'); eww=g('br_end_wall')
    so=g('spring_od'); sl=g('spring_len')
    tb=adsk.fusion.TemporaryBRepManager.get(); B=adsk.fusion.BooleanTypes
    def box(x0,x1,y0,y1,z0,z1):
        return tb.createBox(adsk.core.OrientedBoundingBox3D.create(P3.create((x0+x1)/2*MM,(y0+y1)/2*MM,(z0+z1)/2*MM),V3.create(1,0,0),V3.create(0,1,0),(x1-x0)*MM,(y1-y0)*MM,(z1-z0)*MM))
    def cylz(x,y,r,z0,z1): return tb.createCylinderOrCone(P3.create(x*MM,y*MM,z0*MM),r*MM,P3.create(x*MM,y*MM,z1*MM),r*MM)
    def U(a,b): tb.booleanOperation(a,b,B.UnionBooleanType)
    def S(a,b): tb.booleanOperation(a,b,B.DifferenceBooleanType)
    def I(a,b): tb.booleanOperation(a,b,B.IntersectionBooleanType)
    cols=[-W/2,W/2]
    m=0.3                                   # coin path widens downward by m on every side
    hx=xi+m; cz0=ch0-m; cz1=ch1+m           # cavity under the track channel
    xe0=W+side+0.4; xe1=xe0+ew; xo=xe1+eww   # end tower inner/outer, rail outer x
    ysp=ys+c                                 # split plane = top of shutter pocket
    ybot_sh=ys-st                            # shutter bottom
    ypk0=ybot_sh-c                           # pocket floor
    # shutter slot positions (closed / open)
    sw=cz1-cz0                               # slot length in z
    oz0=cz0; zs_closed0=oz0+tr               # slot z when closed
    sh_z0=0.0; sh_z1=zf+btn                  # shutter z extent (closed)
    xs_main=xe0-0.4
    # spring + tab geometry (one per end tower)
    sxc=(xe0+xe1)/2; sr=so/2+0.2; sy=ybot_sh+1.3+0.0   # spring axis
    tab_z0=zs_closed0+sw+0.6; tab_t=2.0; tab_hw=2.25; tab_top=ys+2.8
    pin_hw=1.3; pin_len=4.0
    spr_wall=tab_z0-(sl-1.0)                 # spring pocket rear wall -> 1 mm preload
    lug_z0=tab_z0
    # ---------------- shutter ----------------
    sh=box(-xs_main,xs_main,ybot_sh,ys,sh_z0,sh_z1)
    for s in (-1,1):
        x0,x1=sorted((s*xs_main,s*(xe1-0.3))); U(sh,box(x0,x1,ybot_sh,ys,lug_z0,sh_z1))
        U(sh,box(s*sxc-tab_hw,s*sxc+tab_hw,ybot_sh,tab_top,tab_z0,tab_z0+tab_t))
        U(sh,box(s*sxc-pin_hw,s*sxc+pin_hw,ybot_sh,ybot_sh+2*pin_hw,tab_z0-pin_len,tab_z0))
    for cx in cols: S(sh,box(cx-hx,cx+hx,ybot_sh-1,ys+1,zs_closed0,zs_closed0+sw))
    # ---------------- lower rail ----------------
    lo=box(-xo,xo,yb,ysp,zb,zf)
    S(lo,box(-xs_main-c,xs_main+c,ypk0,ysp+1,sh_z0-tr-c-0.1,zf+1))            # main shutter pocket (open top + front)
    for s in (-1,1):
        x0,x1=sorted((s*(xs_main-0.5),s*(xe1-0.3+c))); S(lo,box(x0,x1,ypk0,ysp+1,lug_z0-tr-c,zf+1))   # lug pocket
        S(lo,box(s*sxc-tab_hw-c,s*sxc+tab_hw+c,ypk0,tab_top+c,tab_z0-tr-c,tab_z0+tab_t+c))          # tab travel
        S(lo,cylz(s*sxc,sy,sr,spr_wall,tab_z0))                                                       # spring
    for cx in cols: S(lo,box(cx-hx,cx+hx,yb-1,ys,oz0,oz0+sw))                  # drop openings
    pegs=[(-20,(zb+sh_z0-tr)/2),(20,(zb+sh_z0-tr)/2),(-sxc,(zb+spr_wall)/2),(sxc,(zb+spr_wall)/2)]
    for px,pz in pegs: U(lo,box(px-2,px+2,ysp-0.01,ysp+3,pz-2,pz+2))
    # ---------------- upper rail ----------------
    upb=box(-xo,xo,ysp,0.0,zb,zf)
    wedge=tb.createBox(adsk.core.OrientedBoundingBox3D.create(P3.create(0,(50/math.sqrt(2))*MM,(50/math.sqrt(2))*MM),V3.create(1,0,0),V3.create(0,1/math.sqrt(2),-1/math.sqrt(2)),300*MM,300*MM,100*MM))
    I(wedge,box(-xe0,xe0,-50,50,0,D)); S(upb,wedge)                            # 45 deg seat for the track laps
    S(upb,box(-xe0,xe0,-D,1,D,zf+1))                                           # front shelf at y=-D
    for cx in cols: S(upb,box(cx-hx,cx+hx,ysp-1,1,cz0,cz1))                    # channel continuation
    for s in (-1,1):
        S(upb,box(s*sxc-tab_hw-c,s*sxc+tab_hw+c,ypk0,tab_top+c,tab_z0-tr-c,tab_z0+tab_t+c))
        S(upb,cylz(s*sxc,sy,sr,spr_wall,tab_z0))
    for px,pz in pegs: S(upb,box(px-2.15,px+2.15,ysp-1,ysp+3.2,pz-2.15,pz+2.15))
    spring=cylz(sxc,sy,so/2,spr_wall,tab_z0-0.01); S(spring,cylz(sxc,sy,so/2-0.6,spr_wall-1,tab_z0+1))
    spring2=cylz(-sxc,sy,so/2,spr_wall,tab_z0-0.01); S(spring2,cylz(-sxc,sy,so/2-0.6,spr_wall-1,tab_z0+1)); U(spring,spring2)
    # ---------------- add to design ----------------
    R=adsk.core.Matrix3D.create(); R.setToRotation(math.pi/2,V3.create(1,0,0),P3.create(0,0,0))
    out=[]
    def addcomp(name,body,apname):
        for o in [o for o in root.occurrences if o.component.name==name]: o.deleteMe()
        occ=root.occurrences.addNewComponent(adsk.core.Matrix3D.create()); cmp=occ.component; cmp.name=name
        bf=cmp.features.baseFeatures.add(); bf.startEdit()
        try: cmp.bRepBodies.add(body,bf)
        finally: bf.finishEdit()
        bd=cmp.bRepBodies.item(0); bd.name=name
        a=d.appearances.itemByName(apname)
        if a: bd.appearance=a
        new=root.occurrences.addExistingComponent(cmp,R); occ.deleteMe()
        out.append((name,body.lumps.count,round(body.volume*1000,1)))
    addcomp('Base rail lower (2 col)',lo,'Stone gray')
    addcomp('Base rail upper (2 col)',upb,'Stone gray')
    addcomp('Shutter (2 col)',sh,'Lip gold')
    addcomp('Spring 5x15 (buy x2)',spring,'Board red')
    # drop coins onto the shutter
    for o in root.occurrences:
        if o.component.name.startswith('Coin'):
            m_=o.transform2; t=m_.translation; m_.translation=V3.create(t.x,t.y,t.z+(ys-0.5)*MM); o.transform2=m_
    if d.snapshots.hasPendingSnapshot: d.snapshots.add()
    d.activateRootComponent()
    print(out)
    print('shutter closed slot z',round(zs_closed0,2),round(zs_closed0+sw,2),'open',round(zs_closed0-tr,2),'drop opening',round(oz0,2),round(oz0+sw,2),'tab z0',round(tab_z0,2),'spring wall',round(spr_wall,2))
