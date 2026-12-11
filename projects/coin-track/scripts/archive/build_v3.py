import adsk.core, adsk.fusion, math
# coin_track v3: N-lane U bodies + staggered slide-on faces + side rails + N-lane base cartridge + crown.
# Track space (mm): x across, y up the column, z depth (U back face z=0, front +z). World = rotate +90 deg about X.
MM=0.1; R2=math.sqrt(2)
P3=adsk.core.Point3D; V3=adsk.core.Vector3D
N=2; NS=2                                   # lanes, U modules stacked
PR=[('coin_d',33,'coin diameter'),('coin_t',2.5,'display coin thickness'),('coin_t_max',3.0,'thickest coin accepted'),
    ('clr_d',1.0,'lane width clearance'),('clr_t',0.5,'channel depth clearance'),('coins_per_mod',5,'coins per U module'),
    ('div',1.6,'divider between lanes'),('side',2.4,'outer U wall'),('back',3.0,'U back wall'),
    ('face_t',2.4,'face plate thickness'),('lip',4.0,'face lip over channel each side'),
    ('dt_h',1.5,'45deg half-dovetail ridge projection'),('dt_za',2.0,'ridge flank start z on U'),('dt_clr',0.2,'dovetail slide clearance'),
    ('skirt',1.6,'face/rail skirt thickness outside ridge'),('hook_zb',0.8,'face hook bottom z'),
    ('tongue_h',1.0,'divider tongue into face groove'),('cham',0.8,'coin-entry chamfer on U/stub top inside edges'),
    ('stub',12.0,'U-profile stub height on base and crown'),('rail_t',2.4,'rail front plate'),('rail_over',3.0,'rail overlap onto face front'),
    ('rail_extra',3.0,'rail body beyond hook'),('win_bar',3.0,'face window end bar'),('crown_h',12.0,'crown height above stub')]
def run(_context: str):
    app=adsk.core.Application.get()
    d=adsk.fusion.Design.cast(app.activeProduct)
    if d and any(o.component.name.startswith('U body') for o in d.rootComponent.occurrences) and not any(o.component.name=='Track' for o in d.rootComponent.occurrences):
        for o in list(d.rootComponent.occurrences): o.deleteMe()     # rebuild in place (v3 doc only)
        for i in range(d.userParameters.count-1,-1,-1): d.userParameters.item(i).deleteMe()
    else:
        doc=app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
        d=adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'))
        d.designType=adsk.fusion.DesignTypes.ParametricDesignType
    root=d.rootComponent; up=d.userParameters
    for n,v,c in PR: up.add(n,adsk.core.ValueInput.createByString(('%g'%v)+('' if n=='coins_per_mod' else ' mm')),'' if n=='coins_per_mod' else 'mm',c)
    G={n:v for n,v,c in PR}
    cd=G['coin_d']; lane=cd+G['clr_d']; L2=lane/2; div=G['div']; side=G['side']; back=G['back']
    chd=G['coin_t_max']+G['clr_t']; zw=back+chd; ft=G['face_t']; zfF=zw+ft; lip=G['lip']
    h=G['dt_h']; za=G['dt_za']; clr=G['dt_clr']; sk=G['skirt']; zb=G['hook_zb']; th=G['tongue_h']; cham=G['cham']
    stub=G['stub']; rt=G['rail_t']; ro=G['rail_over']; rx=G['rail_extra']; ch=G['crown_h']
    H=G['coins_per_mod']*cd+1; T=NS*H
    pitch=lane+div; cxs=[(i-(N-1)/2)*pitch for i in range(N)]; bxs=[(cxs[i]+cxs[i+1])/2 for i in range(N-1)]
    Xo=N*L2+(N-1)*div/2+side; Xf=Xo+h+clr+sk; zAF=zfF-(zw-za); Xr=Xf+h+clr+sk+rx; XB=Xr
    tb=adsk.fusion.TemporaryBRepManager.get(); B=adsk.fusion.BooleanTypes
    def obox(c,l,w,L,W,Hh): return tb.createBox(adsk.core.OrientedBoundingBox3D.create(P3.create(*(v*MM for v in c)),V3.create(*l),V3.create(*w),L*MM,W*MM,Hh*MM))
    def box(x0,x1,y0,y1,z0,z1): return obox(((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),(1,0,0),(0,1,0),x1-x0,y1-y0,z1-z0)
    def cylz(x,y,r,z0,z1): return tb.createCylinderOrCone(P3.create(x*MM,y*MM,z0*MM),r*MM,P3.create(x*MM,y*MM,z1*MM),r*MM)
    def sph(x,y,z,r): return tb.createSphere(P3.create(x*MM,y*MM,z*MM),r*MM)
    def U(a,b): tb.booleanOperation(a,b,B.UnionBooleanType); return a
    def S(a,b): tb.booleanOperation(a,b,B.DifferenceBooleanType); return a
    def I(a,b): tb.booleanOperation(a,b,B.IntersectionBooleanType); return a
    def prism(c,axis,s,ln):   # 45deg square prism on an edge line -> chamfer legs s
        q=s*R2
        if axis=='z': return obox(c,(1/R2,1/R2,0),(-1/R2,1/R2,0),q,q,ln)
        return obox(c,(0,1/R2,1/R2),(0,-1/R2,1/R2),q,q,ln)   # axis x
    def half(p0,n,hh=400,lx=900):
        Ln=math.sqrt(sum(v*v for v in n)); n=[v/Ln for v in n]
        ax=(0,0,1) if abs(n[2])<0.9 else (1,0,0)
        la=(n[1]*ax[2]-n[2]*ax[1], n[2]*ax[0]-n[0]*ax[2], n[0]*ax[1]-n[1]*ax[0]); Ll=math.sqrt(sum(v*v for v in la)); la=[v/Ll for v in la]
        w=(n[1]*la[2]-n[2]*la[1], n[2]*la[0]-n[0]*la[2], n[0]*la[1]-n[1]*la[0])
        return obox([p0[i]+n[i]*hh/2 for i in range(3)],la,w,lx,lx,hh)
    def ridge(Xb,zA,zT,y0,y1,s):
        b=box(Xb,Xb+h,y0,y1,zA,zT) if s>0 else box(-Xb-h,-Xb,y0,y1,zA,zT)
        return S(b,half((s*Xb,0,zA),(s,0,-1)))
    def ridge_dil(Xb,zA,zT,y0,y1,s):
        b=box(Xb-6,Xb+h+clr,y0-1,y1+1,zA-6,zT) if s>0 else box(-Xb-h-clr,-Xb+6,y0-1,y1+1,zA-6,zT)
        return S(b,half((s*(Xb+clr/R2),0,zA-clr/R2),(s,0,-1)))
    def ushape(y0,y1,top_cham=False,bump=False):   # U profile section: back, walls, dividers, ridges, tongues
        u=box(-Xo,Xo,y0,y1,0,zw)
        for cx in cxs: S(u,box(cx-L2,cx+L2,y0-1,y1+1,back,zw+1))
        for s in (1,-1): U(u,ridge(Xo,za,zw,y0,y1,s))
        for bx in bxs: U(u,box(bx-div/2,bx+div/2,y0,y1,zw-0.01,zw+th))
        if top_cham:
            for cx in cxs:
                for xe in (cx-L2,cx+L2): S(u,prism((xe,y1,(back+zw+0.5)/2),'z',cham,zw+0.5-back))
                S(u,prism((cx,y1,back),'x',cham,lane))
        if bump:
            for s in (1,-1): U(u,sph(s*(Xo+h-0.25),(y0+y1)/2,5.0,0.6))
        return u
    def face(y0,y1,dimple):
        f=box(-Xf,Xf,y0,y1,zw,zfF)
        for s in (1,-1):
            k=box(Xo+clr,Xf,y0,y1,zb,zw) if s>0 else box(-Xf,-Xo-clr,y0,y1,zb,zw)
            S(k,ridge_dil(Xo,za,zw,y0,y1,s)); U(f,k); U(f,ridge(Xf,zAF,zfF,y0,y1,s))
        for cx in cxs: S(f,box(cx-L2+lip,cx+L2-lip,y0+G['win_bar'],y1-G['win_bar'],zb-1,zfF+1))
        for bx in bxs: S(f,box(bx-div/2-clr,bx+div/2+clr,y0-1,y1+1,zw-1,zw+th+clr))
        for ye in (y0,y1):
            S(f,prism((0,ye,zw),'x',0.6,2*Xo))
            S(f,prism((0,ye,zfF),'x',0.5,2*(Xf+h)+2))
        if dimple:
            for s in (1,-1): S(f,sph(s*(Xo+h-0.25),y0+stub/2,5.0,0.65))
        return f
    def rail(y0,y1):
        r=box(Xf+clr,Xr,y0,y1,0,zfF); S(r,ridge_dil(Xf,zAF,zfF,y0,y1,1)); U(r,box(Xf-ro,Xr,y0,y1,zfF,zfF+rt))
        for ye in (y0,y1): S(r,prism(((Xf-ro+Xr)/2,ye,zfF+rt),'x',0.5,Xr-Xf+ro+2))
        return r
    # ---------------- parts ----------------
    Ub=ushape(0,H,top_cham=True)
    FE=face(-stub,H/2,True)               # end face: bottom as-is, top = rotated 180 about z
    FF=face(H/2,3*H/2,False)              # full face (NS-1 of them)
    RE=rail(-stub,H)                      # rail end segment (NS=2 -> 4 of them)
    # crown
    y0=T+stub; y1=y0+ch
    CR=box(-XB,XB,y0,y1,0,zfF+rt); U(CR,ushape(T,y0,bump=True))
    for cx in cxs:
        fn=box(cx-L2-0.5,cx+L2+0.5,y0-0.01,y1+1,back-2,zw+3.5)
        S(fn,half((0,y0,back),(0,-2/ch,-1))); S(fn,half((0,y0,zw),(0,-3.5/ch,1)))
        S(fn,half((cx+L2,y0,0),(1,-0.5/ch,0))); S(fn,half((cx-L2,y0,0),(-1,-0.5/ch,0)))
        S(CR,fn)
    S(CR,prism((0,y1,zfF+rt),'x',2.0,2*XB+2))
    # ---------------- base cartridge (N lanes, one shutter + spring each, one gang bar) ----------------
    ys=-20.0; st=2.5; tr=5.0; c=0.2; zbk=-15.0; zf=27.0; btn=6.0; yb=-30.0; so=5.0; sl=15.0
    m=0.3; cz0=back-m; cz1=zw+m; ysp=ys+c; ysb=ys-st; ypk=ysb-c
    pw=16.0; sb0=cz0-0.5; shoulder=zf-2.0-tr-0.2; tw=9.8; sh_z1=zf+btn
    say=ys+3.0; sr=so/2+0.2; tab_z0=cz1+1.2; tab_t=2.0; tab_hw=2.25; tab_top=say+so/2
    spr_end=tab_z0+tab_t+(sl-1.0); assert spr_end<=zf-1.5
    SH=box(-pw,pw,ysb,ys,sb0,shoulder)
    U(SH,box(-tw,tw,ysb,ys,shoulder-0.01,sh_z1)); U(SH,box(-tw,tw,ys-0.01,ys+4.0,sh_z1-2.0,sh_z1))
    U(SH,box(-tab_hw,tab_hw,ys-0.01,tab_top,tab_z0,tab_z0+tab_t))
    SP=cylz(0,say,so/2,tab_z0+tab_t+0.01,spr_end-0.01); S(SP,cylz(0,say,so/2-0.6,tab_z0,spr_end+1))
    LO=box(-XB,XB,yb,ysp,zbk,zf)
    UP=box(-XB,XB,ysp,-stub,zbk,zf); U(UP,box(-XB,XB,-stub-0.01,0,zbk,0))
    for cx in cxs:
        S(LO,box(cx-pw-c,cx+pw+c,ypk,ysp+1,sb0-c,shoulder+tr+c))
        S(LO,box(cx-tw-c,cx+tw+c,ypk,ysp+1,shoulder,zf+1))
        S(LO,box(cx-L2-m,cx+L2+m,yb-1,ysp+1,cz0,cz1))
        S(UP,box(cx-L2-m,cx+L2+m,ysp-1,-stub,cz0,cz1))
        S(UP,box(cx-tab_hw-c,cx+tab_hw+c,ysp-1,tab_top+c,tab_z0-c,tab_z0+tab_t+tr+c))
        S(UP,cylz(cx,say,sr,tab_z0,spr_end))
        for px in (cx-10,cx+10):
            pz=(zbk+sb0)/2
            U(LO,box(px-2,px+2,ysp-0.01,ysp+3,pz-2,pz+2)); S(UP,box(px-2.15,px+2.15,ysp-1,ysp+3.2,pz-2.15,pz+2.15))
    U(UP,ushape(-stub,0,top_cham=True,bump=True))
    gl0=sh_z1-2.0; gap=0.2
    GB=box(cxs[0]-pitch/2+0.3,cxs[-1]+pitch/2-0.3,ys,ys+7.0,gl0-1.8-gap,sh_z1+1.8+gap)
    S(GB,box(cxs[0]-pitch,cxs[-1]+pitch,ys-1,ys+4.0+gap,gl0-gap,sh_z1+gap))
    CO=cylz(0,0,cd/2,back+chd/2-G['coin_t']/2,back+chd/2+G['coin_t']/2)
    # ---------------- instances (rot180z, dx, dy) in track space ----------------
    parts=[('U body (%d lane)'%N,Ub,'Stone gray',[(0,0,k*H) for k in range(NS)]),
           ('Face end (%d lane)'%N,FE,'Lip gold',[(0,0,0),(1,0,T)]),
           ('Face full (%d lane)'%N,FF,'Lip gold',[(0,0,k*H) for k in range(NS-1)]),
           ('Rail end',RE,'Board red',[(0,0,0),(0,0,H+stub),(1,0,H-stub),(1,0,T)]),
           ('Crown (%d lane)'%N,CR,'Board red',[(0,0,0)]),
           ('Base lower (%d lane)'%N,LO,'Stone gray',[(0,0,0)]),
           ('Base upper (%d lane)'%N,UP,'Stone gray',[(0,0,0)]),
           ('Shutter',SH,'Lip gold',[(0,cx,0) for cx in cxs]),
           ('Spring 5x15 (buy)',SP,'Board red',[(0,cx,0) for cx in cxs]),
           ('Gang bar (%d lane)'%N,GB,'Board red',[(0,0,0)]),
           ('Coin',CO,'Coin bronze',[(0,cx,ys+cd/2+cd*k) for cx in cxs for k in range(2*NS)])]
    def tm(rz,dx,dy):
        mm=adsk.core.Matrix3D.create()
        if rz:
            r=adsk.core.Matrix3D.create(); r.setToRotation(math.pi,V3.create(0,0,1),P3.create(0,0,0)); mm.transformBy(r)
        t=adsk.core.Matrix3D.create(); t.translation=V3.create(dx*MM,dy*MM,0); mm.transformBy(t); return mm
    # ---------------- checks ----------------
    inst=[]
    for name,b,ap,ins in parts:
        for k,(rz,dx,dy) in enumerate(ins):
            cb=tb.copy(b); tb.transform(cb,tm(rz,dx,dy)); inst.append(('%s #%d'%(name,k+1),cb))
    def ov(a,b):
        A=a.boundingBox; Bb=b.boundingBox
        return all(getattr(A.minPoint,q)<getattr(Bb.maxPoint,q)-1e-6 and getattr(Bb.minPoint,q)<getattr(A.maxPoint,q)-1e-6 for q in 'xyz')
    clash=[]
    for i in range(len(inst)):
        for j in range(i+1,len(inst)):
            a,b=inst[i][1],inst[j][1]
            if not ov(a,b): continue
            x=tb.copy(a)
            try: tb.booleanOperation(x,b,B.IntersectionBooleanType)
            except: clash.append((inst[i][0],inst[j][0],'boolfail')); continue
            v=x.volume*1000
            if v>1e-3: clash.append((inst[i][0],inst[j][0],round(v,3)))
    print('CLASHES',clash)
    for cx in cxs:   # 3 mm coin swept along the whole column (shutter excluded)
        sw=box(cx-cd/2,cx+cd/2,ys,y1+1,back+chd/2-1.5,back+chd/2+1.5)
        hits=[]
        for nm,bd in inst:
            if nm.startswith(('Shutter','Coin','Spring')) or not ov(sw,bd): continue
            x=tb.copy(sw); tb.booleanOperation(x,bd,B.IntersectionBooleanType)
            if x.volume*1000>1e-3: hits.append((nm,round(x.volume*1000,2)))
        print('coin path lane',cx,hits)
    # ---------------- appearances + add to design ----------------
    lib=[app.materialLibraries.item(i) for i in range(app.materialLibraries.count) if 'Appearance' in app.materialLibraries.item(i).name][0]
    src=[lib.appearances.item(i) for i in range(lib.appearances.count) if 'Plastic' in lib.appearances.item(i).name and 'Matte' in lib.appearances.item(i).name][0]
    cols={'Stone gray':(150,148,140),'Lip gold':(212,170,60),'Board red':(140,30,30),'Coin bronze':(176,110,50)}
    for nm,(r_,g_,b_) in cols.items():
        a=d.appearances.itemByName(nm) or d.appearances.addByCopy(src,nm)
        for k in range(a.appearanceProperties.count):
            p=adsk.core.ColorProperty.cast(a.appearanceProperties.item(k))
            if p and p.name in ('Color','Diffuse'): p.value=adsk.core.Color.create(r_,g_,b_,255)
    R=adsk.core.Matrix3D.create(); R.setToRotation(math.pi/2,V3.create(1,0,0),P3.create(0,0,0))
    rep=[]
    for name,b,ap,ins in parts:
        occ=root.occurrences.addNewComponent(adsk.core.Matrix3D.create()); cmp=occ.component; cmp.name=name
        bf=cmp.features.baseFeatures.add(); bf.startEdit()
        try: cmp.bRepBodies.add(b,bf)
        finally: bf.finishEdit()
        bd=cmp.bRepBodies.item(0); bd.name=name; bd.appearance=d.appearances.itemByName(ap)
        for rz,dx,dy in ins:
            mm=tm(rz,dx,dy); mm.transformBy(R); root.occurrences.addExistingComponent(cmp,mm)
        occ.deleteMe()
        rep.append((name,len(ins),b.lumps.count,round(b.volume*1000/1000*1.24,1)))
    if d.snapshots.hasPendingSnapshot: d.snapshots.add()
    d.activateRootComponent()
    app.activeViewport.fit()
    print('parts (name, qty, lumps, g each @100%)',rep)
    print('Xo',Xo,'Xf',Xf,'Xr',Xr,'overall width',2*Xr,'H',H,'stack top',y1)
