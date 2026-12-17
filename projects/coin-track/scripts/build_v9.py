import adsk.core, adsk.fusion, math
# coin_track v9: base = lower (solid up to the top behind the coin slot) + ONE front lid over the blade/spring; blade and spring drop in open, lid drops on and slides onto hooks; handle 12 mm clear of the coins. Checks print PASS/FAIL.
# Track space (mm): x across, y up the column, z depth (U back face z=0, front +z). World = rotate +90 deg about X.
MM=0.1; R2=math.sqrt(2)
P3=adsk.core.Point3D; V3=adsk.core.Vector3D
N=2; NS=2                                   # lanes, U modules stacked
PR=[('coin_d',33,'coin diameter'),('coin_t',2.5,'display coin thickness'),('coin_t_max',3.0,'thickest coin accepted'),
    ('clr_d',1.0,'lane width clearance'),('clr_t',0.5,'channel depth clearance'),('coins_per_mod',5,'coins per U module'),
    ('div',2.4,'divider between lanes (body edge walls are div/2 so bodies tile side by side)'),('back',3.0,'U back wall'),
    ('face_t',2.4,'face plate thickness'),('lip',4.0,'face lip over channel each side'),
    ('dt_neck',0.8,'dovetail straight neck above wall front'),('dt_flare',1.2,'45deg dovetail flare per side'),('dt_clr',0.15,'dovetail slide clearance (normal)'),
    ('raise_h',4.5,'mullion / rail front above wall front'),('raise_w',3.2,'mullion half width'),('cham',0.8,'coin-entry chamfer on U/stub top inside edges'),
    ('stub',12.0,'U-profile stub height on crown'),('back_ch',2.0,'45deg chamfer on body back edges (rail back lip seats in it)'),
    ('sock_h',12.0,'base back heel height'),('rail_w',4.8,'rail width beyond body edge'),
('crown_h',12.0,'crown height above stub'),
    ('strip_embed',12.0,'how far spines/rails run down into the base'),('det_x',2.0,'base detent offset from a divider line'),('det_crown_x',1.2,'crown detent offset from a divider line'),
    ('m_neck',1.8,'mount / lock dovetail neck'),('m_depth',1.5,'mount / lock dovetail depth (45 deg)')]
def run(_context: str):
    app=adsk.core.Application.get()
    d=None
    for i in range(app.documents.count):
        doc=app.documents.item(i)
        x=adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'))
        if x and x.rootComponent.attributes.itemByName('coin_track','v9'):
            doc.activate(); d=x; break
    if d:
        for o in list(d.rootComponent.occurrences): o.deleteMe()
        for i in range(d.userParameters.count-1,-1,-1): d.userParameters.item(i).deleteMe()
    else:
        doc=app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
        d=adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'))
        d.designType=adsk.fusion.DesignTypes.ParametricDesignType
        d.rootComponent.attributes.add('coin_track','v9','scratch')
    root=d.rootComponent; up=d.userParameters
    for n,v,c in PR: up.add(n,adsk.core.ValueInput.createByString(('%g'%v)+('' if n=='coins_per_mod' else ' mm')),'' if n=='coins_per_mod' else 'mm',c)
    G={n:v for n,v,c in PR}
    cd=G['coin_d']; lane=cd+G['clr_d']; L2=lane/2; div=G['div']; back=G['back']
    chd=G['coin_t_max']+G['clr_t']; zw=back+chd; ft=G['face_t']; zfF=zw+ft; lip=G['lip']
    zr=zw+G['raise_h']; rw=G['raise_w']; cham=G['cham']; stub=G['stub']; ch=G['crown_h']
    bc=G['back_ch']; skh=G['sock_h']
    w0=div/2; zn=zw+G['dt_neck']; wt=w0+G['dt_flare']; zt=zn+G['dt_flare']; dc=G['dt_clr']
    H=G['coins_per_mod']*cd+1; T=NS*H
    pitch=lane+div; cxs=[(i-(N-1)/2)*pitch for i in range(N)]; bxs=[(cxs[i]+cxs[i+1])/2 for i in range(N-1)]
    Xin=N*L2+(N-1)*div/2; Xo=Xin+div/2; Xr=Xo+G['rail_w'];     # body width = N*pitch exactly
    txs=bxs
    E=G['strip_embed']; ed=G['det_x']; lines=bxs+[-Xo,Xo]; ec=G['det_crown_x']   # edges behave exactly like dividers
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
    def cyly(x,z,r,y0,y1): return tb.createCylinderOrCone(P3.create(x*MM,y0*MM,z*MM),r*MM,P3.create(x*MM,y1*MM,z*MM),r*MM)
    def prismy(c,s,ln): q=s*R2; return obox(c,(1/R2,0,1/R2),(-1/R2,0,1/R2),q,q,ln)
    def male(tx,y0,y1,c=0.0,ztop=None):   # 45deg dovetail (c>0 -> dilated female cavity)
        zz=(zt if ztop is None else ztop)
        m=box(tx-wt-c-1,tx+wt+c+1,y0,y1,zw-0.01-(1 if c else 0),zz+(0.2 if c else 0))
        for s_ in (1,-1): S(m,half((tx+s_*(w0+c/R2),0,zn-c/R2),(s_,0,-1)))
        if c: U(m,box(tx-w0-c,tx+w0+c,y0,y1,zw-1,zn))
        return m
    def ushape(y0,y1,top_cham=False,bot_male=False):
        u=box(-Xo,Xo,y0,y1,0,zw)
        for cx in cxs: S(u,box(cx-L2,cx+L2,y0-1,y1+1,back,zw+1))
        for tx in txs: U(u,male(tx,y0,y1))
        for sx in (1,-1):   # edge HALF dovetail: two bodies butted = one full male; the spine clamps them together
            hm=male(sx*Xo,y0,y1); I(hm,box(min(sx*Xo,0),max(sx*Xo,0),y0-1,y1+1,-1,zt+1)); U(u,hm)
            S(u,prismy((sx*Xo,(y0+y1)/2,0),bc,y1-y0+2))
        if top_cham:
            for cx in cxs:
                for xe in (cx-L2,cx+L2): S(u,prism((xe,y1,(back+zw+0.5)/2),'z',cham,zw+0.5-back))
                S(u,prism((cx,y1,back),'x',cham,lane))
        if bot_male:   # 45deg male lap below the bottom: fills the lower module's female chamfer, channel faces stay flush
            mc=cham-0.15
            for cx in cxs:
                for xe,sx in ((cx-L2,-1),(cx+L2,1)):
                    p=prism((xe,y0,(back+zw)/2),'z',mc,zw-back); I(p,box(min(xe,xe+sx*cham),max(xe,xe+sx*cham),y0-cham,y0,back,zw)); U(u,p)
                p=prism((cx,y0,back),'x',mc,lane); I(p,box(cx-L2,cx+L2,y0-cham,y0,back-cham,back)); U(u,p)
        return u
    def spine(y0,y1,tx=0.0):
        f=box(tx-div/2-lip,tx+div/2+lip,y0,y1,zw,zfF)
        U(f,box(tx-rw,tx+rw,y0,y1,zw,zr))
        for s_ in (1,-1):   # 45deg wing bevel: no flat overhang when printed face-down
            wg=box(min(tx+s_*rw,tx+s_*(div/2+lip)),max(tx+s_*rw,tx+s_*(div/2+lip)),y0,y1,zw,zr); S(wg,half((tx+s_*rw,0,zr),(s_,0,1))); U(f,wg)
        return S(f,male(tx,y0-1,y1+1,dc))
    def rail(y0,y1):   # right border: solid stand-in for the neighbour's half dovetail + hook under the body's half
        f=box(Xin-lip,Xr,y0,y1,zw,zfF); U(f,box(Xo-rw,Xr,y0,y1,zw,zr)); U(f,box(Xo+dc,Xr,y0,y1,0,zw+0.01))
        wg=box(Xin-lip,Xo-rw,y0,y1,zw,zr); S(wg,half((Xo-rw,0,zr),(-1,0,1))); U(f,wg)
        lp=box(Xo-bc,Xo+dc+0.01,y0,y1,0,bc); S(lp,half((Xo-bc+dc*R2,0,0),(-1,0,1))); U(f,lp)   # back lip in the body's back chamfer
        cv=male(Xo,y0-1,y1+1,dc); I(cv,box(Xo-wt-5,Xo+dc,y0-2,y1+2,-2,zt+2)); S(f,cv)
        return f
    def dimples(f,xc,y0,y1):   # base (front) and crown (cavity) clicks, at both ends so a turned rail still clicks
        for yd in (y0+6,y1-6):
            for sx in (-ed,ed): S(f,sph(xc+sx,yd,zr+0.25,0.65))
            for sx in (-ec,ec): S(f,sph(xc+sx,yd,zt-0.04,0.65))
        return f
    Ub=ushape(0,H,top_cham=True,bot_male=True)
    S1=dimples(spine(-E,T+stub),0,-E,T+stub); R1=dimples(rail(-E,T+stub),Xo,-E,T+stub)   # one-piece, slide down from the top before the crown
    # crown
    y0=T+stub; y1=y0+ch
    CR=box(-Xo,Xo,y0,y1,0,zr); U(CR,ushape(T,y0,bot_male=True))
    for cx in cxs:
        fn=box(cx-L2-0.4,cx+L2+0.4,y0-0.01,y1+1,back-2,zw+2.5)
        S(fn,half((0,y0,back),(0,-2/ch,-1))); S(fn,half((0,y0,zw),(0,-2.5/ch,1)))
        S(fn,half((cx+L2,y0,0),(1,-0.4/ch,0))); S(fn,half((cx-L2,y0,0),(-1,-0.4/ch,0)))
        S(CR,fn)
    S(CR,prism((0,y1,zr),'x',1.0,2*Xo+2))
    for L in lines:
        for sx in (-ec,ec):
            if abs(L+sx)<Xo: U(CR,sph(L+sx,T+6,zt-0.04,0.6))
    # ---------------- base (one piece): closed blade tunnel, pull handle slot on top, end caps from the back ----------------
    yb=-30.0; zbk=-15.0; zf=27.0; gt=-2.4; bt=2.4; bb=gt-bt; ysp=gt
    bw=2.5; ptn=2.7; tf=-5.0; bf=-10.2; sya=-7.5; zbr=1.6; zst=8.8; zbf=23.7; bz0=1.8; pz0=18.2; pz1=20.2; bz1=pz1; plz0=9.0; plz1=10.2; trv=5.2
    slh=2.2; slz0=pz0-0.2; slz1=pz1+trv+0.2
    lh=0.9; la=1.2; ll=3.0; ld=3.4; lugx=9.0; lugzF=14.0; lugzB=-10.0   # drop-and-slide hooks: lug on the lower, dovetail slot + entry pocket in the lid
    mn=G['m_neck']/2; md=G['m_depth']; mz=(-8.0,19.0); c2=dc*R2
    cz0=back-0.3; cz1=zw+0.3
    capy=(-16.5,-25.0); zge=25.5; zbc=22.0
    def wedge_x(zc,y0,y1,yn,hw,x0,x1):   # 45deg dovetail along x, widening +y
        w=box(x0,x1,y0,y1,zc-hw-6,zc+hw+6)
        S(w,half((0,yn,zc+hw),(0,-1,1))); S(w,half((0,yn,zc-hw),(0,-1,-1))); return w
    def zgroove(sx,yc,z0,z1,hw,xdepth):   # 45deg dovetail running front to back in the side face x=sx*Xo
        xf=sx*Xo; w=box(min(xf,xf-sx*xdepth),max(xf,xf-sx*xdepth),yc-hw-8,yc+hw+8,z0,z1)
        S(w,half((xf,yc+hw,0),(sx,1,0))); S(w,half((xf,yc-hw,0),(sx,-1,0))); return w
    BA=box(-Xo,Xo,yb,0,zbk,zf); U(BA,box(-Xo,Xo,-0.01,skh,zbk,-dc))   # back heel
    for cx in cxs:
        S(BA,box(cx-L2,cx+L2,yb-1,-6,cz0,cz1)); S(BA,box(cx-L2,cx+L2,-6.01,1,back,zw))
        for xe in (cx-L2,cx+L2): S(BA,prism((xe,0,(back+zw+0.5)/2),'z',cham,zw+0.5-back))
        S(BA,prism((cx,0,back),'x',cham,lane))
        S(BA,box(cx-ptn,cx+ptn,tf,ysp,zbr,zst))               # blade tunnel, open at the split plane (lid is its roof)
        S(BA,box(cx-ptn,cx+ptn,bf,ysp,zst-0.01,zbf))          # spring bore under the blade, closed at the front
        S(BA,box(cx-slh,cx+slh,ysp-0.01,1,slz0,slz1))         # handle slot through the lid, closed at both ends
    for L in lines:   # strips run down into the base
        hw=div/2+lip+dc
        S(BA,box(L-hw,L+hw,-E-0.2,0.01,zw,zr+dc))
        mm_=male(L,-E-0.2,0); I(mm_,box(-Xo,Xo,-E-1,0,0,zt+1)); U(BA,mm_)
        for sx in (-ed,ed):
            if abs(L+sx)<Xo: U(BA,sph(L+sx,-6,zr+0.25,0.6))
    for sx in (1,-1): S(BA,prismy((sx*Xo,-(E+0.2)/2,0),bc,E+0.2))
    for zc in mz: S(BA,wedge_x(zc,yb-0.01,yb+md,yb,mn,-Xo-1,Xo+1))   # dock mount
    for cx in cxs: S(BA,sph(cx,yb+md+0.45,mz[0],0.65))
    for sx in (1,-1):   # front-to-back grooves for the end caps, blind at the front, click bump in each floor
        for yc in capy:
            S(BA,zgroove(sx,yc,zbk-1,zge,mn,md+0.5)); U(BA,sph(sx*(Xo-md-0.09),yc,zbc,0.6))
    def base_cap(sx):
        f=box(min(sx*Xo,sx*Xr),max(sx*Xo,sx*Xr),yb,0,zbk,zf); U(f,box(min(sx*Xo,sx*Xr),max(sx*Xo,sx*Xr),-0.01,skh,zbk,-dc))
        S(f,box(min(sx*(Xo-0.01),sx*(Xr+1)),max(sx*(Xo-0.01),sx*(Xr+1)),-E-0.2,skh+1,-dc,zr+dc))   # rail recess
        for yc in capy:
            m_=zgroove(sx,yc,zbk,zge-0.1,mn-c2,md-dc)   # male = groove inset 0.15 normal
            I(m_,box(min(sx*Xo,sx*(Xo-md+dc)),max(sx*Xo,sx*(Xo-md+dc)),yc-9,yc+9,zbk-1,zge)); S(m_,sph(sx*(Xo-md-0.09),yc,zbc,0.65)); U(f,m_)
        return f
    CAPR=base_cap(1); CAPL=base_cap(-1)
    xp=(Xo+dc+Xr)/2
    def crown_cap(sx):
        yc0=T+stub; yc1=yc0+ch
        f=box(min(sx*Xo,sx*Xr),max(sx*Xo,sx*Xr),yc0,yc1,0,zr); S(f,prism((sx*(Xo+Xr)/2,yc1,zr),'x',1.0,12))
        U(f,box(sx*xp-1.1,sx*xp+1.1,yc0-4.6,yc0+0.01,2.1,4.9)); U(f,sph(sx*(xp+0.85),yc0-3,3.5,0.6))
        return f
    CCR=crown_cap(1); CCL=crown_cap(-1)
    def sockets(f,x_,y0,y1):   # rail ends: socket + dimple for the crown cap peg, both ends
        for ye,sg in ((y1,-1),(y0,1)):
            S(f,box(x_-1.2,x_+1.2,min(ye,ye+sg*5),max(ye,ye+sg*5),2.0,5.0)); S(f,sph(x_+0.85,ye+sg*3,3.5,0.65))
        return f
    R1=sockets(R1,xp,-E,T+stub)
    # split the base at the blade top: lower holds tunnel, bore and strips; lid is the flat roof (front and back pieces)
    BIG=lambda y0,y1: box(-Xo-1,Xo+1,y0,y1,-60,60)
    LO=I(tb.copy(BA),BIG(yb-1,ysp)); LID=I(tb.copy(BA),BIG(ysp,skh+1))
    def lugshape(xc,z0,z1,c=0.0,ytop=None):   # 45deg dovetail along z, widening upward from the lower's top face
        w=box(xc-la-lh-c*3-1,xc+la+lh+c*3+1,ysp-0.01-(1 if c else 0),(ysp+lh+c) if ytop is None else ytop,z0,z1)
        S(w,half((xc+la+c*R2,ysp,0),(1,-1,0))); S(w,half((xc-la-c*R2,ysp,0),(-1,-1,0))); return w
    lugs=[(cx+sx*lugx,zl) for cx in cxs for sx in (1,-1) for zl in (lugzF,)]
    for xc,zl in lugs:
        U(LO,lugshape(xc,zl,zl+ll))
        S(LID,lugshape(xc,zl-0.1,zl+ll+0.1,dc))                                   # dovetail slot, holds the lid after the slide
        S(LID,box(xc-la-lh-0.3,xc+la+lh+0.3,ysp-0.01,ysp+lh+dc,zl+ll+0.1,zl+ll+0.1+ld+0.5))   # entry pocket: the lid drops here, then slides forward
    LIDB=I(tb.copy(LID),BIG(ysp-1,skh+1)); LIDB=I(LIDB,box(-Xo-1,Xo+1,ysp-1,skh+1,-60,zw-0.02))
    for L in lines: U(LIDB,I(tb.copy(LID),box(L-3.0,L+3.0,ysp-1,skh+1,zw-0.03,zr+dc-0.02)))
    LIDF=S(tb.copy(LID),LIDB)
    for L in lines: S(LIDF,box(L-2.8,L+2.8,ysp-1,skh+1,zw,zt+ld+0.2))   # clears the strip male dovetail while the lid sits ld behind its final place
    LO=U(LO,LIDB)   # v9: the back part of the top is simply part of the lower
    for cx in cxs: S(LO,box(cx-ptn,cx+ptn,ysp-0.01,1,zbr,back+0.01))   # blade window: bar drops straight in, nothing above it behind the coin slot
    BA=U(tb.copy(LO),LIDF)   # fused, for measuring only
    # blade: bar across the coin slot, spring seat plate hanging below it, neck through the lid slot, grip fin on top
    BL=box(-bw,bw,bb,gt,bz0,bz1); U(BL,box(-bw,bw,-9.8,bb+0.01,plz0,plz1))
    U(BL,box(-2.0,2.0,gt-0.05,7.0,pz0,pz1))
    SP=cylz(0,sya,2.5,plz1,zbf-0.2); S(SP,cylz(0,sya,1.9,plz1-1,zbf+1))
    CO=cylz(0,0,cd/2,back+chd/2-G['coin_t']/2,back+chd/2+G['coin_t']/2)
    # ---------------- parts and module assembly ----------------
    P={'body':Ub,'spine':S1,'rail':R1,'crown':CR,'lo':LO,'lidF':LIDF,'base':BA,'blade':BL,'spring':SP,'coin':CO}
    for k,v in (('capR',CAPR),('capL',CAPL),('ccapR',CCR),('ccapL',CCL)):
        if v: P[k]=v
    def tm(rz,dx,dy,dz=0.0):
        mm=adsk.core.Matrix3D.create()
        if rz:
            r=adsk.core.Matrix3D.create(); r.setToRotation(math.pi,V3.create(0,0,1),P3.create(0,0,0)); mm.transformBy(r)
        t=adsk.core.Matrix3D.create(); t.translation=V3.create(dx*MM,dy*MM,dz*MM); mm.transformBy(t); return mm
    def moved(b,dx=0.0,dy=0.0,dz=0.0,rz=0): c=tb.copy(b); tb.transform(c,tm(rz,dx,dy,dz)); return c
    rbb=R1.boundingBox; rdy=(rbb.minPoint.y+rbb.maxPoint.y)/MM     # left rail = right rail turned end for end
    def placements(left=True,right=True):   # key -> [(label, rz, dx, dy)]
        r={'body':[('body%d'%k,0,0,k*H) for k in range(NS)],
           'spine':[('spine%d'%i,0,bx,0) for i,bx in enumerate(bxs)],
           'rail':([('railR',0,0,0)] if right else [])+([('railL',1,0,rdy)] if left else []),
           'blade':[('blade%d'%i,0,cx,0) for i,cx in enumerate(cxs)],
           'spring':[('spring%d'%i,0,cx,0) for i,cx in enumerate(cxs)],
           'coin':[('coin%d_%d'%(i,j),0,cx,gt+cd/2+cd*j) for i,cx in enumerate(cxs) for j in range(5*NS)]}
        for k in ('crown','lo','lidF'): r[k]=[(k,0,0,0)]
        for k,on in (('capR',right),('ccapR',right),('capL',left),('ccapL',left)):
            if k in P: r[k]=[(k,0,0,0)] if on else []
        return r
    def module(dx=0.0,left=True,right=True):
        return [(l,k,moved(P[k],x+dx,y,0,rz)) for k,ins in placements(left,right).items() for l,rz,x,y in ins]
    # ---------------- checks ----------------
    def report(name,ok,detail=''): print(('PASS ' if ok else 'FAIL ')+name+('' if ok else ' '+str(detail)))
    def ov(a,b):
        A=a.boundingBox; Bb=b.boundingBox
        return all(getattr(A.minPoint,q)<getattr(Bb.maxPoint,q)-1e-6 and getattr(Bb.minPoint,q)<getattr(A.maxPoint,q)-1e-6 for q in 'xyz')
    def hits(a,b):
        if not ov(a,b): return 0.0
        x=tb.copy(a); assert tb.booleanOperation(x,b,B.IntersectionBooleanType); return x.volume*1000
    def clashes(items):
        out=[]
        for i in range(len(items)):
            for j in range(i+1,len(items)):
                v=hits(items[i][2],items[j][2])
                if v>1e-3:
                    x=tb.copy(items[i][2]); tb.booleanOperation(x,items[j][2],B.IntersectionBooleanType); q=x.boundingBox
                    out.append((items[i][0],items[j][0],round(v,3),'x%.1f..%.1f y%.1f..%.1f z%.1f..%.1f'%(q.minPoint.x/MM,q.maxPoint.x/MM,q.minPoint.y/MM,q.maxPoint.y/MM,q.minPoint.z/MM,q.maxPoint.z/MM)))
        return out
    def locked(body,mv,against): m=moved(body,*mv); return any(hits(m,o)>1e-4 for o in against)
    def xext(b): bb=b.boundingBox; return (bb.minPoint.x/MM, bb.maxPoint.x/MM)
    mod=module(); at={l:b for l,k,b in mod}; at['base']=P['base']
    def others(label): return [b for l,k,b in mod if l!=label and k!='coin']
    c=clashes(mod); report('static',not c,c[:10])
    zc0=back+chd/2-1.5; zc1=back+chd/2+1.5
    bad=[]
    for i,cx in enumerate(cxs):
        sw=box(cx-cd/2,cx+cd/2,gt,T+stub+ch+1,zc0,zc1)      # column above the closed blade
        bad+=[(l,cx) for l,k,b in mod if k not in ('blade','coin') and hits(sw,b)>1e-3]
        sw=box(cx-cd/2,cx+cd/2,yb-1,T+stub+ch+1,zc0,zc1)    # blade pulled all the way: clear to the bottom exit
        bad+=[(l,'open') for l,k,b in mod if k not in ('blade','coin') and hits(sw,b)>1e-3]
        if hits(sw,moved(at['blade%d'%i],0,0,trv))>1e-3: bad.append(('blade%d'%i,'still in path'))
        if hits(sw,at['blade%d'%i])<1e-3: bad.append(('blade%d'%i,'closed blade not under coin'))
        if not locked(at['coin%d_0'%i],(0,-0.2,0),[at['blade%d'%i]]): bad.append((cx,'coin not on blade'))
    report('coin_path',not bad,bad[:10])
    report('coin_level',abs(gt)<=2.5 and 10*cd+gt<=T, (gt,10*cd+gt,T))
    A=module(right=False); Bm=[(l+'_B',k,b) for l,k,b in module(2*Xo,left=False)]
    seam=('seam_spine','spine',moved(P['spine'],Xo))
    c=clashes(A+Bm+[seam]); report('seam',not c,c[:10])
    ups=[b for l,k,b in A+Bm if k in ('lo','lidF')]
    sl_=[mv for mv in ((0,0.3,0),(0,-0.3,0)) if not locked(seam[2],mv,ups)]
    report('seam_lock',not sl_,sl_)
    wid={k:round(xext(P[k])[1]-xext(P[k])[0],3) for k in ('base','crown')}
    report('width',all(abs(v-N*pitch)<0.01 for v in wid.values()),wid)
    fl_={}
    for nm,keys in (('base',('base','capR','capL')),('crown',('crown','ccapR','ccapL'))):
        have=[P[k] for k in keys if k in P]
        fl_[nm]=(round(min(xext(b)[0] for b in have),3),round(max(xext(b)[1] for b in have),3))
    report('flush',all(abs(a+Xr)<0.01 and abs(b-Xr)<0.01 for a,b in fl_.values()),fl_)
    ln={k:round((P[k].boundingBox.maxPoint.y-P[k].boundingBox.minPoint.y)/MM,3) for k in ('spine','rail')}
    report('strip_len',all(abs(v-(T+stub+E))<0.01 for v in ln.values()),ln)
    lm={k:(b.lumps.count,[(round(l.volume*1000,1),round(l.boundingBox.minPoint.x/MM),round(l.boundingBox.maxPoint.x/MM),round(l.boundingBox.minPoint.y/MM),round(l.boundingBox.maxPoint.y/MM),round(l.boundingBox.minPoint.z/MM),round(l.boundingBox.maxPoint.z/MM)) for l in b.lumps]) for k,b in P.items() if b.lumps.count!=1}; report('lumps',not lm,lm)
    free=[]
    strips=[(l,b) for l,k,b in mod if k in ('spine','rail')]
    for l,b in strips:
        for mv in ((0.25,0,0),(-0.25,0,0),(0,0,0.25),(0,0,-0.25)):
            if not locked(b,mv,others(l)): free.append((l,mv))
        for mv in ((0,0.3,0),(0,-0.3,0)):
            if not locked(b,mv,[at['base']]): free.append((l,mv))
    if not locked(at['crown'],(0,0.3,0),[b for l,b in strips]): free.append(('crown','+y'))
    for i in range(N):
        g=at['blade%d'%i]
        for nm,mv in (('+y',(0,0.4,0)),('-y',(0,-0.3,0)),('+x',(0.3,0,0)),('-x',(-0.3,0,0)),('closed stop',(0,0,-0.3)),('open stop',(0,0,trv+0.3))):
            if not locked(g,mv,[at['base']]): free.append(('blade%d'%i,nm))
    for ln_ in ('lidF',):
        for nm,mv,ag in (('+y',(0,0.3,0),[at['lo']]),('-y',(0,-0.3,0),[at['lo']]),('+x',(0.3,0,0),[at['lo']]),('-x',(-0.3,0,0),[at['lo']]),
                         ('+z',(0,0,0.25),[at['lo']]),('-z',(0,0,-0.25),[at['lo']]+[b for l,b in strips])):
            if not locked(at[ln_],mv,ag): free.append((ln_,nm))
    for s_,sx in (('R',1),('L',-1)):
        if 'cap'+s_ not in at: free.append(('cap'+s_,'missing')); continue
        for mv in ((sx*0.25,0,0),(0,0.25,0),(0,-0.25,0),(0,0,0.25)):
            if not locked(at['cap'+s_],mv,[at['base']]): free.append(('cap'+s_,mv))
        if not locked(at['cap'+s_],(0,0,-0.25),[at['base'],at['rail'+s_]]): free.append(('cap'+s_,'back'))
        for mv in ((0.2,0,0),(-0.2,0,0),(0,0,0.2),(0,0,-0.2),(0,0.3,0),(0,-0.2,0)):
            if not locked(at['ccap'+s_],mv,[at['rail'+s_],at['crown']]): free.append(('ccap'+s_,mv))
    report('locks',not free,free[:12])
    free=[]   # still held with the part shoved as far as its clearance lets it go
    def back_play(l): return -0.14 if l.startswith('rail') else -0.19
    for l,b in strips:
        if not locked(moved(b,0,0,back_play(l)),(0,0.3,0),[at['base']]): free.append((l,'base click'))
    if not locked(at['crown'],(0,0.3,0),[moved(b,0,0,0.2) for l,b in strips]): free.append(('crown','crown click'))
    for l,k,b in A+Bm:
        if k=='crown' and not locked(b,(0,0.3,0),[moved(seam[2],0,0,0.2)]): free.append((l,'seam crown click'))
    for i in range(N):
        for off in ((0,0.14,0),(0.2,0,0),(-0.2,0,0)):
            if not locked(moved(at['blade%d'%i],*off),(0,0,-0.25),[at['base']]): free.append(('blade%d'%i,'stop',off))
    for s_,sx in (('R',1),('L',-1)):
        if 'cap'+s_ not in at: free.append(('cap'+s_,'missing')); continue
        for mv in ((0,0,-0.3),(0,0,0.3)):
            if not locked(moved(at['cap'+s_],sx*0.2,0,0),mv,[at['base']]): free.append(('cap'+s_,'click',mv))
        for off in (0.09,-0.09):
            if not locked(moved(at['ccap'+s_],off,0,0),(0,0.3,0),[at['rail'+s_]]): free.append(('ccap'+s_,'lift',off))
    report('locks_with_play',not free,free[:12])
    bad=[]
    ytop=T+stub+ch-0.05
    for nm,x_,z_ in [('side',sx*(Xo-d_),back+chd/2) for sx in (1,-1) for d_ in (0.06,0.74)]+[('front',cx,zr-1.0-d_) for cx in cxs for d_ in (0.06,0.74)]:
        pr=sph(x_,ytop,z_,0.03)
        if hits(pr,P['crown'])<0.9*pr.volume*1000: bad.append((nm,round(x_,2),round(z_,2)))
    report('crown_walls',not bad,bad)
    bad=[]
    for zc in mz:
        r_=wedge_x(zc,yb,yb+md-dc,yb,mn-c2,-Xo,Xo); U(r_,box(-Xo,Xo,yb-0.2,yb+0.01,zc-mn+c2,zc+mn-c2))
        if hits(r_,at['base'])>1e-3: bad.append((zc,'rail clashes'))
        if not locked(r_,(0,-0.3,0),[at['base']]): bad.append((zc,'not held'))
    for cx in cxs:
        if hits(sph(cx,yb+md+0.1,mz[0],0.05),at['base'])>0: bad.append((cx,'no dimple'))
    report('mount',not bad,bad)
    bad=[]   # lid roof, slot end wall, bore front wall, floor under the bore
    for cx in cxs:
        for nm,x_,y_,z_ in (('lid roof',cx+2.0,-1.2,12.0),('lid slot end wall',cx,-1.2,26.3),('slot side wall',cx+slh+0.5,-1.2,22.0),('bore front wall',cx,sya,25.5),('floor under bore',cx,-11.5,15.0)):
            pr=sph(x_,y_,z_,0.03)
            if hits(pr,P['base'])<0.9*pr.volume*1000: bad.append((nm,round(x_,2),round(y_,2),round(z_,2)))
    report('tunnel_walls',not bad,bad)
    bad=[]   # assembly: spring and blade drop into the lower from above, lid drops on, caps from the back, rails, crown caps
    for i,cx in enumerate(cxs):
        for st in (30,20,12,6,3,1,0):
            v=hits(moved(P['spring'],cx,st,0),at['lo'])
            if v>1e-3: bad.append(('spring',st,round(v,3)))
        for st in (30,20,12,6,3,1,0):
            v=hits(moved(P['blade'],cx,st,0),at['lo'])+hits(moved(P['blade'],cx,st,0),at['spring%d'%i])
            if v>1e-3: bad.append(('blade',st,round(v,3)))
    for key in ('lidF',):   # lid drops into its entry pockets, then slides forward onto the hooks
        for st in (12,6,3,1,0):
            v=hits(moved(P[key],0,st,-ld),at['lo'])+sum(hits(moved(P[key],0,st,-ld),at['blade%d'%i]) for i in range(N))
            if v>1e-3:
                x_=tb.copy(moved(P[key],0,st,-ld)); tb.booleanOperation(x_,at['lo'],B.IntersectionBooleanType); q_=x_.boundingBox
                bad.append((key,'drop',st,round(v,3),'x%.1f..%.1f y%.1f..%.1f z%.1f..%.1f'%(q_.minPoint.x/MM,q_.maxPoint.x/MM,q_.minPoint.y/MM,q_.maxPoint.y/MM,q_.minPoint.z/MM,q_.maxPoint.z/MM)))
        for dz in (-3.0,-2.0,-1.0,-0.4,0.0):
            v=hits(moved(P[key],0,0,dz),at['lo'])+sum(hits(moved(P[key],0,0,dz),at['blade%d'%i]) for i in range(N))
            if v>1e-3: bad.append((key,'slide',dz,round(v,3)))
    for s_ in 'RL':
        if 'cap'+s_ not in at: bad.append(('cap'+s_,'missing')); continue
        for step in (45,30,18,10,4,1):
            v=hits(moved(at['cap'+s_],(1 if s_=='R' else -1)*0.2,0,-step),at['base'])   # floats out as far as its play allows
            if v>0.2: bad.append(('cap'+s_,step,round(v,2)))
        for step in (3,8,40):
            v=hits(moved(at['rail'+s_],0,step,back_play('rail')),at['cap'+s_])
            if v>1e-3: bad.append(('rail into cap'+s_,step,round(v,2)))
        for step in (5,3,1):
            v=hits(moved(at['ccap'+s_],0,step,0),at['rail'+s_])
            if v>0.15: bad.append(('ccap'+s_,step,round(v,2)))
    fx=[b for l,k,b in mod if k in ('body','lo','lidF')]
    for l,b in strips:
        for step in (3,8,40,170,340):
            v=sum(hits(moved(b,0,step,back_play(l)),o) for o in fx)
            if v>0.2: bad.append((l,step,round(v,3)))
    fl=[moved(b,0,0,0.2) for l,b in strips]+[b for l,k,b in mod if k=='body']
    for step in (2,5,8,11,14):
        v=sum(hits(moved(at['crown'],0,step,0),o) for o in fl)
        if v>0.12*len(lines): bad.append(('crown',step,round(v,3)))
    report('assembly',not bad,bad[:12])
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
    show=[('body','U body (%d lane)'%N,'Stone gray'),('spine','Spine','Lip gold'),('rail','Rail','Board red'),
          ('crown','Crown (%d lane)'%N,'Board red'),('lo','Base lower (%d lane)'%N,'Stone gray'),('lidF','Base lid (%d lane)'%N,'Stone gray'),('blade','Blade + handle','Lip gold'),
          ('capR','Base cap R','Board red'),('capL','Base cap L','Board red'),('ccapR','Crown cap R','Board red'),('ccapL','Crown cap L','Board red'),
          ('spring','Spring 5x13.5 (buy)','Board red'),('coin','Coin','Coin bronze')]
    pl=placements()
    for key,name,ap in show:
        if key not in P: continue
        b=P[key]; ins=[(rz,x,y) for l,rz,x,y in pl[key]]
        if not ins: continue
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
    print('Xo',Xo,'Xr',Xr,'overall width',2*Xr,'H',H,'stack top',T+stub+ch)
