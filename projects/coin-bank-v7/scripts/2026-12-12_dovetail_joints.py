import adsk.core, adsk.fusion, math
# coin bank v7: replace glue/peg joints with 45deg sliding dovetails (2026-12-12)
MM=0.1; R2=math.sqrt(2); P3=adsk.core.Point3D; V3=adsk.core.Vector3D
CLR=0.2
COMMIT=True
def run(_c):
    app=adsk.core.Application.get(); d=adsk.fusion.Design.cast(app.activeProduct); root=d.rootComponent
    assert app.activeDocument.name=='coin bank v7 - v6 cartridges'
    tb=adsk.fusion.TemporaryBRepManager.get(); B=adsk.fusion.BooleanTypes
    def U(a,b): tb.booleanOperation(a,b,B.UnionBooleanType); return a
    def S(a,b): tb.booleanOperation(a,b,B.DifferenceBooleanType); return a
    def obox(c,l,w,L,W,H): return tb.createBox(adsk.core.OrientedBoundingBox3D.create(P3.create(*(v*MM for v in c)),V3.create(*l),V3.create(*w),L*MM,W*MM,H*MM))
    def box(x0,x1,y0,y1,z0,z1): return obox(((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),(1,0,0),(0,1,0),x1-x0,y1-y0,z1-z0)
    def half(p0,n,hh=600,lx=1200):
        L=math.sqrt(sum(v*v for v in n)); n=[v/L for v in n]
        ax=(0,0,1) if abs(n[2])<0.9 else (1,0,0)
        la=(n[1]*ax[2]-n[2]*ax[1],n[2]*ax[0]-n[0]*ax[2],n[0]*ax[1]-n[1]*ax[0]); l=math.sqrt(sum(v*v for v in la)); la=[v/l for v in la]
        w=(n[1]*la[2]-n[2]*la[1],n[2]*la[0]-n[0]*la[2],n[0]*la[1]-n[1]*la[0])
        return obox([p0[i]+n[i]*hh/2 for i in range(3)],la,w,lx,lx,hh)
    def prism(poly,ax,w0,w1,off=0.0):   # convex polygon (u,v) on axes ax=('y','z','x') extruded along ax[2]
        def p3(u,v,w):
            q={'x':0.0,'y':0.0,'z':0.0}; q[ax[0]]=u; q[ax[1]]=v; q[ax[2]]=w; return (q['x'],q['y'],q['z'])
        us=[p[0] for p in poly]; vs=[p[1] for p in poly]; m=abs(off)+2
        a=p3(min(us)-m,min(vs)-m,w0); b=p3(max(us)+m,max(vs)+m,w1)
        bx=box(min(a[0],b[0]),max(a[0],b[0]),min(a[1],b[1]),max(a[1],b[1]),min(a[2],b[2]),max(a[2],b[2]))
        cu=sum(us)/len(us); cv=sum(vs)/len(vs)
        for i in range(len(poly)):
            (u0,v0),(u1,v1)=poly[i],poly[(i+1)%len(poly)]
            nu,nv=(v1-v0),-(u1-u0); L=math.hypot(nu,nv); nu/=L; nv/=L
            if (u0-cu)*nu+(v0-cv)*nv<0: nu,nv=-nu,-nv
            S(bx,half(p3(u0+nu*off,v0+nv*off,(w0+w1)/2),p3(nu,nv,0)))
        return bx
    bod={}
    for b in root.bRepBodies:
        for k in ('Plinth','Run block','Door frame','Deck L','Deck R','Spine','Back facade','Roof','Front facade','Vault drawer'):
            if b.name.startswith(k) and b.isVisible: bod[k]=b
    NEW={k:tb.copy(bod[k]) for k in ('Plinth','Run block','Door frame','Deck L','Deck R','Spine','Back facade')}
    v0={k:NEW[k].volume*1000 for k in NEW}
    P,RB,DF,DL,DR,SP,BF=[NEW[k] for k in ('Plinth','Run block','Door frame','Deck L','Deck R','Spine','Back facade')]
    # ---- 1. plinth <-> run block: sliding dovetail along x at y=+-44 (run block slides in from the back) ----
    dv=[(-1.5,60.6),(-3.0,62.1),(0.0,65.1),(3.0,62.1),(1.5,60.6)]
    for yc in (44.0,-44.0):
        S(P,box(-119.5,136.0,yc-3.6,yc+3.6,60.6,64.6))               # old V ridge off
        U(RB,box(-119.5,134.6,yc-3.6,yc+3.6,60.6,64.3))             # old V groove filled
        poly=[(u+yc,v) for u,v in dv]
        U(P,prism(poly,('y','z','x'),-112.0,134.6)); U(P,box(-112.0,134.6,yc-1.5,yc+1.5,59.6,60.7))
        S(RB,prism(poly,('y','z','x'),-112.0,141.0,CLR))
    # ---- 2. door frame: pegs -> vertical dovetail rails, slides down into plinth + run block front ----
    dd=[(-1.5,-120.0),(-3.5,-118.0),(0.0,-114.5),(3.5,-118.0),(1.5,-120.0)]
    for yc in (39.5,-39.5):
        for z0,z1,tgt in ((22.2,27.6,P),(87.2,92.6,RB)):
            S(DF,box(-120.0,-112.0,yc-2.7,yc+2.7,z0,z1))              # old peg off
            U(tgt,box(-120.0,-112.8,yc-2.6,yc+2.6,z0,z1))             # old socket filled
        poly=[(u+yc,v) for u,v in dd]
        for z0,z1 in ((18.5,58.5),(76.5,100.5)):
            U(DF,prism(poly,('y','x','z'),z0,z1)); U(DF,box(-120.6,-119.95,yc-1.5,yc+1.5,z0,z1))
        fem=prism(poly,('y','x','z'),17.5,112.0,CLR)
        S(P,tb.copy(fem)); S(RB,fem)
    # ---- 3. decks: V-notch edges, run block lips (deck slides in from the back along x) ----
    b=1.2; z0=104.8; X0,X1=-113.0,134.6
    for deck,edges in ((DL,((-36.8,1),(-7.6,-1))),(DR,((36.8,-1),(7.6,1)))):
        for e,dn in edges:
            S(deck,prism([(e-dn*0.5,z0-0.5),(e+dn*b,z0+b),(e-dn*0.5,z0+2*b+0.5)],('y','z','x'),-121.0,136.0))
            y_a,y_b=e-dn*0.2,e-dn*(2.0 if abs(e)>20 else 1.8)
            U(RB,box(X0,X1,min(y_a,y_b),max(y_a,y_b),z0-0.3,z0+2*b))
            U(RB,prism([(e-dn*1.0,z0-1.0),(e+dn*b,z0+b),(e-dn*1.0,z0+2*b+1.0)],('y','z','x'),X0,X1,-CLR))
    # ---- 4. spine back end: male dovetail (mirror of the front) + matching female in the back facade ----
    m=prism([(-2.0,134.6),(-4.5,137.1),(4.5,137.1),(2.0,134.6)],('y','x','z'),110.0,212.7)
    S(m,half((134.4,0,110.0),(1,0,-1)))
    U(SP,m); U(SP,box(134.3,134.65,-2.0,2.0,110.0,212.7))
    S(BF,prism([(-2.3,134.6),(-5.0,137.3),(-1.5,140.8),(1.5,140.8),(5.0,137.3),(2.3,134.6)],('y','x','z'),15.0,213.5))
    S(BF,box(134.5,134.7,-2.3,2.3,15.0,213.5))
    # ---- checks on temp bodies before committing ----
    def iv(a,b_):
        x=tb.copy(a); tb.booleanOperation(x,b_,B.IntersectionBooleanType); return round(x.volume*1000,3)
    pairs=[('Plinth','Run block'),('Run block','Deck L'),('Run block','Deck R'),('Door frame','Plinth'),('Door frame','Run block'),
           ('Spine','Back facade'),('Spine','Roof'),('Spine','Deck L'),('Spine','Deck R'),('Back facade','Run block'),('Back facade','Plinth'),
           ('Run block','Spine'),('Run block','Front facade'),('Plinth','Vault drawer'),('Run block','Vault drawer'),('Door frame','Front facade')]
    get=lambda k: tb.copy(NEW[k] if k in NEW else bod[k])
    res=[]
    for a,b_ in pairs:
        before=iv(tb.copy(bod[a]),tb.copy(bod[b_])); after=iv(get(a),get(b_)); res.append((a,b_,before,after))
    print('CLASH before->after (mm3):'); [print('  %-12s x %-12s %8.3f -> %8.3f'%r) for r in res]
    # U-frames / H modules vs new run block & decks
    occ_hits=[]
    for o in root.occurrences:
        if not (o.name.startswith('v6 U-frame') or o.name.startswith('v6 H module')): continue
        for bb_ in o.bRepBodies:
            for k in ('Run block','Deck L','Deck R'):
                v=iv(get(k),tb.copy(bb_))
                if v>0.01: occ_hits.append((o.name,k,v))
    print('occurrence hits',occ_hits[:10])
    def lock(k,other,dx,dy,dz):
        t=get(k); mm=adsk.core.Matrix3D.create(); mm.translation=V3.create(dx*MM,dy*MM,dz*MM); tb.transform(t,mm)
        return 'blocked' if iv(t,get(other))>0.05 else 'FREE'
    print('LOCK run block +z0.5 vs plinth:',lock('Run block','Plinth',0,0,0.5),'| deck L +z0.5 vs run block:',lock('Deck L','Run block',0,0,0.5),
          '| deck R +z0.5:',lock('Deck R','Run block',0,0,0.5),'| door frame -x0.5 vs plinth:',lock('Door frame','Plinth',-0.5,0,0),
          '| back facade +x0.5 vs spine:',lock('Back facade','Spine',0.5,0,0))
    for k in NEW: print('  %-12s vol %9.0f -> %9.0f lumps %d'%(k,v0[k],NEW[k].volume*1000,NEW[k].lumps.count))
    bad=[r for r in res if r[3]>0.01] + occ_hits
    if bad: raise Exception('clashes remain, not committing: %s'%bad)
    if not COMMIT: return
    # ---- commit: new base feature with replacement bodies, remove the originals ----
    bf=root.features.baseFeatures.add(); bf.name='v7 dovetail joints 2026-12-12'
    bf.startEdit()
    try:
        for k,nb in NEW.items(): root.bRepBodies.add(nb,bf)
    finally: bf.finishEdit()
    made=[x for x in bf.bodies]
    out=[]
    for k in NEW:
        ob=bod[k]; nm=ob.name; ap=ob.appearance
        nb=min(made,key=lambda x: abs(x.volume*1000-NEW[k].volume*1000)); made.remove(nb)
        root.features.removeFeatures.add(ob)
        nb.name=nm
        try: nb.appearance=ap
        except: pass
        out.append((k,nb.name,round(nb.volume*1000)))
    d.activateRootComponent()
    print('replaced',out,'timeline',d.timeline.count)
