import adsk.core, adsk.fusion, math
MM=0.1
P3=adsk.core.Point3D; V3=adsk.core.Vector3D
# Per-column top cap. Built in track space with the top seam at y=0 (placed at y = stack height).
TP={'tc_h':('12 mm','top cap height above the top seam'),
    'tc_funnel':('2.5 mm','entry funnel chamfer (front/back, 45 deg)'),
    'tc_xch':('0.8 mm','entry chamfer on the side walls (45 deg)'),
    'tc_front_ch':('3 mm','45 deg chamfer on the cap front-top edge'),
    'tc_hook':('6 mm','rear lip drop behind the backboard'),
    'tc_clr':('0.2 mm','cap clearance to backboard')}
def run(_context: str):
    app=adsk.core.Application.get(); d=adsk.fusion.Design.cast(app.activeProduct)
    assert app.activeDocument.name.startswith('coin_track')
    root=d.rootComponent; up=d.userParameters
    for n,(e,c) in TP.items():
        if not up.itemByName(n): up.add(n,adsk.core.ValueInput.createByString(e),'mm',c)
    g=lambda n: up.itemByName(n).value/MM
    W=g('trk_w'); D=g('trk_d'); wall=g('wall'); back=g('back'); L=g('trk_L')
    chd=g('coin_t_max')+g('clr_t'); ch0=back; ch1=back+chd; xi=W/2-wall
    stop=g('strip_top'); zt=D+stop; tn=math.tan(up.itemByName('dt_ang').value)
    gm,gd,bt=g('grv_mouth'),g('grv_d'),g('board_t')
    hc=g('tc_h'); fch=g('tc_funnel'); xch=g('tc_xch'); fr=g('tc_front_ch'); hk=g('tc_hook'); c=g('tc_clr')
    tb=adsk.fusion.TemporaryBRepManager.get(); B=adsk.fusion.BooleanTypes
    def box(x0,x1,y0,y1,z0,z1):
        return tb.createBox(adsk.core.OrientedBoundingBox3D.create(P3.create((x0+x1)/2*MM,(y0+y1)/2*MM,(z0+z1)/2*MM),V3.create(1,0,0),V3.create(0,1,0),(x1-x0)*MM,(y1-y0)*MM,(z1-z0)*MM))
    def half(p0,n,h=200,lx=400):
        Ln=math.sqrt(sum(v*v for v in n)); n=[v/Ln for v in n]
        ax=(0,0,1) if abs(n[2])<0.9 else (1,0,0)
        la=(n[1]*ax[2]-n[2]*ax[1], n[2]*ax[0]-n[0]*ax[2], n[0]*ax[1]-n[1]*ax[0])
        Ll=math.sqrt(sum(v*v for v in la)); la=[v/Ll for v in la]
        w=(n[1]*la[2]-n[2]*la[1], n[2]*la[0]-n[0]*la[2], n[0]*la[1]-n[1]*la[0])
        Lw=math.sqrt(sum(v*v for v in w)); w=[v/Lw for v in w]
        cen=[p0[i]+n[i]*h/2 for i in range(3)]
        return tb.createBox(adsk.core.OrientedBoundingBox3D.create(P3.create(*(v*MM for v in cen)),V3.create(*la),V3.create(*w),lx*MM,lx*MM,h*MM))
    def S(a,b): tb.booleanOperation(a,b,B.DifferenceBooleanType)
    def U(a,b): tb.booleanOperation(a,b,B.UnionBooleanType)
    def I(a,b): tb.booleanOperation(a,b,B.IntersectionBooleanType)
    hW=W/2
    cap=box(-hW,hW,-D-1,hc,0.0,zt)
    # rests on the top track's 45 deg lap (z<=D): remove y < -z
    r=half((0,0,0),(0,-1,-1)); I(r,box(-hW-1,hW+1,-50,50,-1,D)); S(cap,r)
    # over the strip tops (z>=D): remove y < z - zt
    r=half((0,0,zt),(0,-1,1)); I(r,box(-hW-1,hW+1,-50,50,-1,zt+1)); S(cap,r)   # bottom = max(-z, z-zt): clears strip tops
    # back groove (rides the backboard rib) - same profile as the track groove
    gw=gm+gd*tn
    grv=box(-gw,gw,-50,50,-1,gd)
    for s in (-1,1):
        cut=half((s*gm,0,0),(s*1,0,-math.tan(math.atan2(gw-gm,gd))))  # keep the flare: remove outside the flank
        I(cut,box(-50,50,-50,50,-1,gd)); S(grv,cut)
    S(cap,grv)
    # coin channel + entry funnel
    hx=xi; S(cap,box(-hx,hx,-D-2,hc+1,ch0,ch1))
    fun=box(-hx-xch,hx+xch,hc-fch-xch,hc+1,ch0-fch,ch1+fch)
    for p0,n in (((0,hc,ch0-fch),(0,-1,-1)),((0,hc,ch1+fch),(0,-1,1)),((hx+xch,hc,0),(1,-1,0)),((-hx-xch,hc,0),(-1,-1,0))):
        S(fun,half(p0,n))
    S(cap,fun)
    # front-top chamfer
    S(cap,half((0,hc,zt-fr),(0,1,1)))
    # rear lip over the backboard top edge
    lip=box(-hW,hW,c,hc,-bt-c-1.6,0.01)
    U(lip,box(-hW,hW,c-hk,c+0.01,-bt-c-1.6,-bt-c))
    U(cap,lip)
    # ---------------- add to design ----------------
    R=adsk.core.Matrix3D.create(); R.setToRotation(math.pi/2,V3.create(1,0,0),P3.create(0,0,0))
    ytop=2*L
    def M(x):
        mm=adsk.core.Matrix3D.create(); t=adsk.core.Matrix3D.create(); t.translation=V3.create(x*MM,ytop*MM,0); mm.transformBy(t); mm.transformBy(R); return mm
    for o in [o for o in root.occurrences if o.component.name=='Top cap (1 col)']: o.deleteMe()
    occ=root.occurrences.addNewComponent(adsk.core.Matrix3D.create()); cmp=occ.component; cmp.name='Top cap (1 col)'
    bf=cmp.features.baseFeatures.add(); bf.startEdit()
    try: cmp.bRepBodies.add(cap,bf)
    finally: bf.finishEdit()
    bd=cmp.bRepBodies.item(0); bd.name='Top cap'
    a=d.appearances.itemByName('Stone gray')
    if a: bd.appearance=a
    for x in (-hW,hW): root.occurrences.addExistingComponent(cmp,M(x))
    occ.deleteMe()
    if d.snapshots.hasPendingSnapshot: d.snapshots.add()
    d.activateRootComponent()
    print('cap lumps',cap.lumps.count,'vol mm3',round(cap.volume*1000,1))
