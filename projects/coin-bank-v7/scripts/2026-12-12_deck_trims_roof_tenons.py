import adsk.core, adsk.fusion, math
# coin bank v7: deck end footers (trim over the door-frame dovetail) + roof/spine tenon slots (2026-12-12)
MM=0.1; P3=adsk.core.Point3D; V3=adsk.core.Vector3D
COMMIT=True
def run(_c):
    app=adsk.core.Application.get(); d=adsk.fusion.Design.cast(app.activeProduct); root=d.rootComponent
    assert app.activeDocument.name=='coin bank v7 - v6 cartridges'
    tb=adsk.fusion.TemporaryBRepManager.get(); B=adsk.fusion.BooleanTypes
    def U(a,b): tb.booleanOperation(a,b,B.UnionBooleanType); return a
    def S(a,b): tb.booleanOperation(a,b,B.DifferenceBooleanType); return a
    def obox(c,l,w,L,W,H): return tb.createBox(adsk.core.OrientedBoundingBox3D.create(P3.create(*(v*MM for v in c)),V3.create(*l),V3.create(*w),L*MM,W*MM,H*MM))
    def box(x0,x1,y0,y1,z0,z1): return obox(((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),(1,0,0),(0,1,0),abs(x1-x0),abs(y1-y0),abs(z1-z0))
    def bx(x0,x1,y0,y1,z0,z1): return box(min(x0,x1),max(x0,x1),min(y0,y1),max(y0,y1),min(z0,z1),max(z0,z1))
    def half(p0,n,hh=600,lx=1200):
        L=math.sqrt(sum(v*v for v in n)); n=[v/L for v in n]
        ax=(0,0,1) if abs(n[2])<0.9 else (1,0,0)
        la=(n[1]*ax[2]-n[2]*ax[1],n[2]*ax[0]-n[0]*ax[2],n[0]*ax[1]-n[1]*ax[0]); l=math.sqrt(sum(v*v for v in la)); la=[v/l for v in la]
        w=(n[1]*la[2]-n[2]*la[1],n[2]*la[0]-n[0]*la[2],n[0]*la[1]-n[1]*la[0])
        return obox([p0[i]+n[i]*hh/2 for i in range(3)],la,w,lx,lx,hh)
    bod={}
    for b in root.bRepBodies:
        for k in ('Run block','Deck L','Deck R','Spine','Roof','Front facade','Back facade','Door frame','Top cap L','Top cap R','Plinth'):
            if b.name.startswith(k): bod[k]=b
    NEW={k:tb.copy(bod[k]) for k in ('Deck L','Deck R','Spine','Roof')}
    v0={k:bod[k].volume*1000 for k in NEW}
    # ---- deck end footers: trim strip over the run block top at both ends, notched underneath to ride over the edge lip ----
    FT=109.6
    for k,s in (('Deck L',-1),('Deck R',1)):
        for x0,x1,inner in ((-119.7,-112.7,1),(127.3,134.3,-1)):
            f=bx(x0,x1,s*35.0,s*47.0,104.9,FT)
            S(f,bx(x0-1,x1+1,s*35.4,s*39.0,104.0,108.0))                       # clears the run block lip while sliding
            S(f,half((0,s*45.5,FT),(0,s,1)))                                    # 45deg chamfer, outer top edge
            xe=x1 if inner>0 else x0
            S(f,half((xe-inner*1.0,0,FT),(inner,0,1)))                          # 45deg chamfer, edge facing the cartridges
            U(NEW[k],f)
    # ---- roof pegs -> tenons; spine holes -> slots ----
    RF,SP=NEW['Roof'],NEW['Spine']
    for xc in (-95.0,106.6):
        S(RF,box(xc-2.3,xc+2.3,-2.3,2.3,211.5,216.95))                          # old r1.5 peg off
        t=box(xc-8.0,xc+8.0,-2.0,2.0,213.0,217.05)
        for sy in (1,-1): S(t,half((0,sy*1.2,213.0),(0,sy,-1)))                 # 0.8 lead-in chamfers
        for sx in (1,-1): S(t,half((xc+sx*7.2,0,213.0),(sx,0,-1)))
        U(RF,t)
        S(SP,box(xc-8.2,xc+8.2,-2.2,2.2,212.3,218.0))                          # slot (0.2 clr), covers the old r1.7 hole
    # ---- checks ----
    def iv(a,b_):
        x=tb.copy(a); tb.booleanOperation(x,b_,B.IntersectionBooleanType); return round(x.volume*1000,3)
    get=lambda k: tb.copy(NEW[k] if k in NEW else bod[k])
    res=[]
    for a in ('Deck L','Deck R'):
        for b_ in ('Run block','Front facade','Back facade','Door frame','Spine','Roof','Plinth'): res.append((a,b_,iv(get(a),get(b_))))
    for a,b_ in (('Spine','Roof'),('Roof','Front facade'),('Roof','Back facade'),('Roof','Top cap L'),('Roof','Top cap R'),('Spine','Run block'),('Spine','Back facade'),('Spine','Front facade')):
        res.append((a,b_,iv(get(a),get(b_))))
    for o in root.occurrences:
        if o.name.startswith(('v6 U-frame','v6 H module','v6 Push bar')):
            for bb_ in o.bRepBodies:
                for k in ('Deck L','Deck R','Roof'):
                    v=iv(get(k),tb.copy(bb_))
                    if v>0.01: res.append((k,o.name,v))
    bad=[r for r in res if r[2]>0.01]
    print('clashes:',bad if bad else 'none')
    # slide path: deck coming in from the back along the run block lips
    path=[]
    for k in ('Deck L','Deck R'):
        for dx in (3,20,80,160,240,260):
            t=get(k); m=adsk.core.Matrix3D.create(); m.translation=V3.create(dx*MM,0,0); tb.transform(t,m)
            path.append((k,dx,iv(t,get('Run block'))))
    print('slide-in path (deck shifted +x) vs run block:',path)
    def lock(k,o,dx,dy,dz):
        t=get(k); m=adsk.core.Matrix3D.create(); m.translation=V3.create(dx*MM,dy*MM,dz*MM); tb.transform(t,m); return 'blocked' if iv(t,get(o))>0.05 else 'FREE'
    print('roof slides +x0.5 vs spine:',lock('Roof','Spine',0.5,0,0),'| +y0.5:',lock('Roof','Spine',0,0.5,0))
    for k in NEW: print('  %-8s vol %9.0f -> %9.0f lumps %d'%(k,v0[k],NEW[k].volume*1000,NEW[k].lumps.count))
    if bad or [p for p in path if p[2]>0.01]: raise Exception('not committing')
    if not COMMIT: return
    bf=[f for f in root.features.baseFeatures if f.name=='v7 dovetail joints 2026-12-12'][0]
    names={k:bod[k].name for k in NEW}; aps={k:bod[k].appearance for k in NEW}; vis={k:bod[k].isVisible for k in NEW}
    cy=lambda b_: (b_.boundingBox.minPoint.y+b_.boundingBox.maxPoint.y)/2
    def score(x,k,vol): return abs(x.volume*1000-vol)+(1e6 if abs(cy(x)-cy(NEW[k]))>1.0 else 0)
    bf.startEdit()
    try:
        inbf=list(bf.bodies)
        for k in ('Deck L','Deck R','Spine'):
            ob=min(inbf,key=lambda x: score(x,k,v0[k])); inbf.remove(ob)
            bf.updateBody(ob,NEW[k])
        root.bRepBodies.add(NEW['Roof'],bf)
    finally: bf.finishEdit()
    bbs=list(bf.bodies); out=[]
    for k in NEW:
        nb=min(bbs,key=lambda x: score(x,k,NEW[k].volume*1000)); bbs.remove(nb)
        if k=='Roof':
            mine=[x for x in bf.bodies]
            old=[x for x in root.bRepBodies if x.name.startswith('Roof') and all(x!=y for y in mine)][0]
            root.features.removeFeatures.add(old)
        nb.name=names[k]
        try: nb.appearance=aps[k]
        except: pass
        nb.isLightBulbOn=vis[k]
        out.append((nb.name,round(nb.volume*1000)))
    d.activateRootComponent()
    print('committed',out,'timeline',d.timeline.count)
