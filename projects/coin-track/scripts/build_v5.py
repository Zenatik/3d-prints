import adsk.core, adsk.fusion, math
# coin_track v5: self-contained column module (base, U bodies, spines, rails, crown). Checks print PASS/FAIL.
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
        if x and x.rootComponent.attributes.itemByName('coin_track','v5'):
            doc.activate(); d=x; break
    if d:
        for o in list(d.rootComponent.occurrences): o.deleteMe()
        for i in range(d.userParameters.count-1,-1,-1): d.userParameters.item(i).deleteMe()
    else:
        doc=app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
        d=adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'))
        d.designType=adsk.fusion.DesignTypes.ParametricDesignType
        d.rootComponent.attributes.add('coin_track','v5','scratch')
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
    LO=box(-Xo,Xo,yb,ysp,zbk,zf)
    UP=box(-Xo,Xo,ysp,0,zbk,zf)
    for cx in cxs:
        S(LO,box(cx-pw-c,cx+pw+c,ypk,ysp+1,sb0-c,shoulder+tr+c))
        S(LO,box(cx-tw-c,cx+tw+c,ypk,ysp+1,shoulder,zf+1))
        S(LO,box(cx-L2-m,cx+L2+m,yb-1,ysp+1,cz0,cz1))
        S(UP,box(cx-L2-m,cx+L2+m,ysp-1,-6,cz0,cz1)); S(UP,box(cx-L2,cx+L2,-6.01,1,back,zw))
        S(UP,box(cx-tab_hw-c,cx+tab_hw+c,ysp-1,tab_top+c,tab_z0-c,tab_z0+tab_t+tr+c))
        S(UP,cylz(cx,say,sr,tab_z0,spr_end))
        S(UP,box(cx-sr,cx+sr,ysp-1,say,tab_z0,spr_end))   # open the bore downward so the spring can go in
        for px in (cx-10,cx+10):
            pz=(zbk+sb0)/2
            U(LO,box(px-2,px+2,ysp-0.01,ysp+3,pz-2,pz+2)); S(UP,box(px-2.15,px+2.15,ysp-1,ysp+3.2,pz-2.15,pz+2.15))
    for cx in cxs:   # floor = female seat for the bottom body's male lap
        for xe in (cx-L2,cx+L2): S(UP,prism((xe,0,(back+zw+0.5)/2),'z',cham,zw+0.5-back))
        S(UP,prism((cx,0,back),'x',cham,lane))
    # strips run down into the base: slot per divider line, same male dovetail as the bodies
    for L in lines:
        hw=div/2+lip+dc
        S(UP,box(L-hw,L+hw,-E-0.2,0.01,zw,zr+dc))
        mm_=male(L,-E-0.2,0); I(mm_,box(-Xo,Xo,-E-1,0,0,zt+1)); U(UP,mm_)
        for sx in (-ed,ed):
            if abs(L+sx)<Xo: U(UP,sph(L+sx,-6,zr+0.25,0.6))   # click: 0.35 in, so 0.15 remains with the strip shoved back
    for sx in (1,-1): S(UP,prismy((sx*Xo,-(E+0.2)/2,0),bc,E+0.2))
    U(UP,box(-Xo,Xo,-0.01,skh,zbk,-dc))   # back heel
    gl0=sh_z1-2.0; gap=0.2
    GB=box(cxs[0]-pitch/2+0.3,cxs[-1]+pitch/2-0.3,ys,ys+7.0,gl0-1.8-gap,sh_z1+1.8+gap)
    S(GB,box(cxs[0]-pitch,cxs[-1]+pitch,ys-1,ys+4.0+gap,gl0-gap,sh_z1+gap))
    CO=cylz(0,0,cd/2,back+chd/2-G['coin_t']/2,back+chd/2+G['coin_t']/2)
    mn=G['m_neck']/2; md=G['m_depth']; mz=(-8.0,19.0); c2=dc*R2
    def bow(cx,y0,y1,hw,z0,z1):   # lock-key section: neck on the split plane, 45deg flare both ways
        out=None
        for sy,a,b_ in ((1,ysp,y1),(-1,y0,ysp)):
            w=box(cx-hw-6,cx+hw+6,a,b_,z0,z1)
            for sx in (1,-1): S(w,half((cx+sx*hw,ysp,0),(sx,-sy,0)))
            out=w if out is None else U(out,w)
        return out
    def wedge_x(zc,y0,y1,yn,hw,x0,x1):   # 45deg dovetail running along x; half width hw at y=yn, widening +y
        w=box(x0,x1,y0,y1,zc-hw-6,zc+hw+6)
        S(w,half((0,yn,zc+hw),(0,-1,1))); S(w,half((0,yn,zc-hw),(0,-1,-1))); return w
    # lock comb: one key per lane slides in from the back and ties the base halves
    COMB=box(cxs[0]-6,cxs[-1]+6,ysp-(md-dc),ysp+(md-dc),zbk-1.6,zbk)
    for cx in cxs:
        g_=bow(cx,ysp-md,ysp+md,mn,zbk-1,-1.4); S(UP,g_); S(LO,g_)
        U(LO,sph(cx,ysp-md-0.09,-5,0.6))
        k_=bow(cx,ysp-(md-dc),ysp+(md-dc),mn-c2,zbk-0.01,-1.55); S(k_,sph(cx,ysp-md-0.09,-5,0.65)); U(COMB,k_)
    # dock mount: two dovetail grooves across the bottom face, x-detent dimple per lane
    for zc in mz: S(LO,wedge_x(zc,yb-0.01,yb+md,yb,mn,-Xo-1,Xo+1))
    for cx in cxs: S(LO,sph(cx,yb+md+0.45,mz[0],0.65))
    # ---------------- parts and module assembly ----------------
    P={'body':Ub,'spine':S1,'rail':R1,'crown':CR,'base_lo':LO,'base_up':UP,'shutter':SH,'gangbar':GB,'spring':SP,'coin':CO}
    if COMB: P['comb']=COMB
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
           'shutter':[('shutter%d'%i,0,cx,0) for i,cx in enumerate(cxs)],
           'spring':[('spring%d'%i,0,cx,0) for i,cx in enumerate(cxs)],
           'coin':[('coin%d_%d'%(i,j),0,cx,ys+cd/2+cd*j) for i,cx in enumerate(cxs) for j in range(5*NS)]}
        for k in ('crown','base_up','base_lo','gangbar','comb'):
            if k in P: r[k]=[(k,0,0,0)]
        return r
    def module(dx=0.0,left=True,right=True):   # [(label, key, body)]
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
                if v>1e-3: out.append((items[i][0],items[j][0],round(v,3)))
        return out
    def locked(body,mv,against): m=moved(body,*mv); return any(hits(m,o)>1e-4 for o in against)
    mod=module(); at={l:b for l,k,b in mod}
    def others(label): return [b for l,k,b in mod if l!=label and k!='coin']
    c=clashes(mod); report('static',not c,c)
    bad=[]
    for cx in cxs:   # 3 mm coin swept along the whole column
        sw=box(cx-cd/2,cx+cd/2,ys,T+stub+ch+1,back+chd/2-1.5,back+chd/2+1.5)
        bad+=[(l,cx) for l,k,b in mod if k not in ('shutter','coin','spring') and hits(sw,b)>1e-3]
    report('coin_path',not bad,bad)
    A=module(right=False); Bm=[(l+'_B',k,b) for l,k,b in module(2*Xo,left=False)]
    seam=('seam_spine','spine',moved(P['spine'],Xo))
    c=clashes(A+Bm+[seam]); report('seam',not c,c)
    ups=[b for l,k,b in A+Bm if k=='base_up']
    sl_=[mv for mv in ((0,0.3,0),(0,-0.3,0)) if not locked(seam[2],mv,ups)]
    report('seam_lock',not sl_,sl_)
    wid={}
    for k in ('base_lo','base_up','crown'):
        bb=P[k].boundingBox; wid[k]=round((bb.maxPoint.x-bb.minPoint.x)/MM,3)
    report('width',all(abs(v-N*pitch)<0.01 for v in wid.values()),wid)
    ln={}
    for k in ('spine','rail'):
        bb=P[k].boundingBox; ln[k]=round((bb.maxPoint.y-bb.minPoint.y)/MM,3)
    report('strip_len',all(abs(v-(T+stub+12))<0.01 for v in ln.values()),ln)
    lm={k:b.lumps.count for k,b in P.items() if b.lumps.count!=1}; report('lumps',not lm,lm)
    free=[]
    for l in [l for l,k,b in mod if k in ('spine','rail')]:
        for mv in ((0.25,0,0),(-0.25,0,0),(0,0,0.25),(0,0,-0.25)):
            if not locked(at[l],mv,others(l)): free.append((l,mv))
        for mv in ((0,0.3,0),(0,-0.3,0)):   # along the slide only the base may hold it
            if not locked(at[l],mv,[at['base_up']]): free.append((l,mv))
    if not locked(at['base_lo'],(0,-0.3,0),others('base_lo')): free.append(('base_lo','-y'))
    if 'comb' not in at: free.append(('comb','missing'))
    elif not locked(at['comb'],(0,0,-0.3),[at['base_up'],at['base_lo']]): free.append(('comb','-z'))
    if not locked(at['crown'],(0,0.3,0),[b for l,k,b in mod if k in ('spine','rail')]): free.append(('crown','+y'))
    report('locks',not free,free)
    free=[]   # detents must still hold with the part shoved as far as its clearance lets it go
    strips=[(l,b) for l,k,b in mod if k in ('spine','rail')]
    def back_play(l): return -0.14 if l.startswith('rail') else -0.19   # the heel stops a rail 0.15 back
    for l,b in strips:
        if not locked(moved(b,0,0,back_play(l)),(0,0.3,0),[at['base_up']]): free.append((l,'base click'))
    if not locked(at['crown'],(0,0.3,0),[moved(b,0,0,0.2) for l,b in strips]): free.append(('crown','crown click'))
    for l,k,b in A+Bm:
        if k=='crown' and not locked(b,(0,0.3,0),[moved(seam[2],0,0,0.2)]): free.append((l,'seam crown click'))
    if not locked(at['comb'],(0,0,-0.3),[moved(at['base_lo'],0,-0.2,0)]): free.append(('comb','hanging'))
    report('locks_with_play',not free,free)
    bad=[]   # crown walls at the top face: at least 0.8 mm at the sides and in front
    ytop=T+stub+ch-0.05
    for nm,x_,z_ in [('side',sx*(Xo-d_),back+chd/2) for sx in (1,-1) for d_ in (0.06,0.74)]+[('front',cx,zr-1.0-d_) for cx in cxs for d_ in (0.06,0.74)]:
        pr=sph(x_,ytop,z_,0.03)
        if hits(pr,P['crown'])<0.9*pr.volume*1000: bad.append((nm,round(x_,2),round(z_,2)))
    report('crown_walls',not bad,bad)
    bad=[]   # mount: a dock rail fits both grooves and holds the base down; x-detent dimples exist per lane
    for zc in mz:
        r_=wedge_x(zc,yb,yb+md-dc,yb,mn-c2,-Xo,Xo); U(r_,box(-Xo,Xo,yb-0.2,yb+0.01,zc-mn+c2,zc+mn-c2))
        if hits(r_,at['base_lo'])>1e-3: bad.append((zc,'rail clashes'))
        if not locked(r_,(0,-0.3,0),[at['base_lo']]): bad.append((zc,'not held'))
    for cx in cxs:
        if hits(sph(cx,yb+md+0.1,mz[0],0.05),at['base_lo'])>0: bad.append((cx,'no dimple'))
    report('mount',not bad,bad)
    bad=[]   # assembly sweeps; only detent bumps may touch on the way in
    fixed=[(l,b) for l,k,b in mod if k in ('base_lo','shutter','spring')]
    for step in range(10,0,-1):
        up_=moved(at['base_up'],0,step,0)
        bad+=[('base_up',step,l,round(hits(up_,b),2)) for l,b in fixed if hits(up_,b)>1e-3]
    if 'comb' in at:
        for step in range(15,0,-1):
            k_=moved(at['comb'],0,0.15,-step)
            for l in ('base_lo','base_up'):
                v=hits(k_,at[l])
                if v>(0.15*N if l=='base_lo' else 1e-3): bad.append(('comb',step,l,round(v,2)))
    fx=[b for l,k,b in mod if k in ('body','base_up')]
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
          ('crown','Crown (%d lane)'%N,'Board red'),('base_lo','Base lower (%d lane)'%N,'Stone gray'),
          ('base_up','Base upper (%d lane)'%N,'Stone gray'),('comb','Lock comb (%d lane)'%N,'Lip gold'),('shutter','Shutter','Lip gold'),
          ('spring','Spring 5x15 (buy)','Board red'),('gangbar','Gang bar (%d lane)'%N,'Board red'),('coin','Coin','Coin bronze')]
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
