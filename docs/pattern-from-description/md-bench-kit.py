"""Bench kit: helpers written by the first machinist on this bench, for making up a pattern in Marvelous Designer.
Plain Python, no extra libraries. Load inside the program with:  g = {}; exec(open(path).read(), g)
Sections: outlines (mirror, cut on fold, mm), figure and garment slices, export, inside-the-figure test,
settling, finding a drafted point on the draped garment, stretch."""
import math, os

# ---- outlines: points are (x_cm, y_cm, type, label); type 0 corner, 2 curve point ----
def mir(p, tag="'"):
    return (-p[0],p[1],p[2],(p[3]+tag) if p[3] else "")
def full_from_half(half, start_label):
    first, last = half[0], half[-1]
    mid = half[1:-1]
    loop = [first] + mid + [last] + [mir(p) for p in reversed(mid)]
    i = [p[3] for p in loop].index(start_label)
    return loop[i:]+loop[:i]
def mirrored_ccw(pts):
    m=[mir(p,"m") for p in pts]
    return [m[0]] + list(reversed(m[1:]))
def to_mm(pts, ox=0.0, oy=0.0):
    return [(round(p[0]*10+ox,4), round(p[1]*10+oy,4), p[2]) for p in pts]

# ---- reading an OBJ and slicing it at a height (y up) ----

def load_obj(path, scale=1.0):
    V=[];F=[];groups=[];cur=None
    with open(path) as f:
        for line in f:
            if line.startswith('v '):
                p=line.split(); V.append((float(p[1])*scale,float(p[2])*scale,float(p[3])*scale))
            elif line.startswith('f '):
                idx=[int(t.split('/')[0]) for t in line.split()[1:]]
                idx=[i-1 if i>0 else len(V)+i for i in idx]
                for k in range(1,len(idx)-1): F.append((idx[0],idx[k],idx[k+1])); groups.append(cur)
            elif line.startswith('o ') or line.startswith('g '):
                cur=line.split(None,1)[1].strip() if len(line.split())>1 else None
    return V,F,groups
def slice_y(V,F,h):
    segs=[]
    for a,b,c in F:
        pts=[]
        for i,j in ((a,b),(b,c),(c,a)):
            ya=V[i][1]-h; yb=V[j][1]-h
            if (ya<0)!=(yb<0):
                t=ya/(ya-yb)
                pts.append((V[i][0]+t*(V[j][0]-V[i][0]), V[i][2]+t*(V[j][2]-V[i][2])))
        if len(pts)==2: segs.append(tuple(pts))
    return segs
def loops(segs,tol=1e-6):
    # cluster segments into connected components by shared endpoints (rounded)
    key=lambda p:(round(p[0],4),round(p[1],4))
    parent={}
    def find(x):
        while parent.setdefault(x,x)!=x:
            parent[x]=parent[parent[x]]; x=parent[x]
        return x
    for s in segs:
        a,b=find(key(s[0])),find(key(s[1]))
        if a!=b: parent[a]=b
    comp={}
    for s in segs:
        comp.setdefault(find(key(s[0])),[]).append(s)
    return list(comp.values())
def hull(points):
    pts=sorted(set(points))
    if len(pts)<3: return pts
    def cr(o,a,b): return (a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0])
    lo=[];up=[]
    for p in pts:
        while len(lo)>=2 and cr(lo[-2],lo[-1],p)<=0: lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up)>=2 and cr(up[-2],up[-1],p)<=0: up.pop()
        up.append(p)
    return lo[:-1]+up[:-1]
def perim(poly):
    return sum(math.hypot(poly[(i+1)%len(poly)][0]-poly[i][0],poly[(i+1)%len(poly)][1]-poly[i][1]) for i in range(len(poly)))
def comp_info(c):
    pts=[p for s in c for p in s]
    xs=[p[0] for p in pts]; zs=[p[1] for p in pts]
    L=sum(math.hypot(s[1][0]-s[0][0],s[1][1]-s[0][1]) for s in c)
    return {"xmin":min(xs),"xmax":max(xs),"zmin":min(zs),"zmax":max(zs),"len":L,"hull":perim(hull(pts)),"cx":sum(xs)/len(xs)}

# ---- exporting the garment from the program, and reading it by piece ----
def export_garment(workroom, tag, scale=1.0):
    """Export the garment alone, each piece its own object, to a new file in <workroom>/probe. scale 1.0 = mm, 0.001 = metres.
    Runs inside the program only."""
    import export_api, ApiTypes
    d = workroom + "/probe"
    os.makedirs(d, exist_ok=True)
    k = 0
    while os.path.exists(f"{d}/{tag}_{k}.obj"): k += 1
    p = f"{d}/{tag}_{k}.obj"
    op = ApiTypes.ImportExportOption()
    op.bExportGarment = True; op.bExportAvatar = False
    op.bSingleObject = False; op.bThin = True
    op.scale = scale; op.axisX = 0; op.axisY = 1; op.axisZ = 2
    op.bInvertX = False; op.bInvertY = False; op.bInvertZ = False
    r = export_api.ExportOBJ(p, op)
    return p, r
def read_objects(p):
    V=[]; objs={}; cur="?"
    for line in open(p):
        if line.startswith("v "):
            a=line.split(); V.append((float(a[1]),float(a[2]),float(a[3])))
        elif line.startswith("o ") or line.startswith("g "):
            cur=line.split(None,1)[1].strip()
            objs.setdefault(cur,{"v":set(),"f":[]})
        elif line.startswith("f "):
            idx=[int(t.split("/")[0]) for t in line.split()[1:]]
            idx=[i-1 if i>0 else len(V)+i for i in idx]
            o=objs.setdefault(cur,{"v":set(),"f":[]})
            o["f"].append(idx); o["v"].update(idx)
    return V, objs
def bbox(V, ids):
    xs=[V[i][0] for i in ids]; ys=[V[i][1] for i in ids]; zs=[V[i][2] for i in ids]
    return [round(min(xs)),round(max(xs)),round(min(ys)),round(max(ys)),round(min(zs)),round(max(zs))]

# ---- is a garment point inside the figure? MILLIMETRES ONLY (slices are cached every 5 mm):
#      FV, FF = the figure from load_obj(path, scale=1000); p = a garment vertex in mm ----

_cache={}
def slice_at(FV,FF,h,slice_y=slice_y):
    k=int(round(h/5.0))
    if k not in _cache: _cache[k]=slice_y(FV,FF,k*5.0+0.013)
    return _cache[k]
def inside(FV,FF,p,slice_y=slice_y):
    segs=slice_at(FV,FF,p[1],slice_y)
    x,z=p[0],p[2]; c=0
    for (a,b) in segs:
        if (a[1]>z)!=(b[1]>z):
            xi=a[0]+(z-a[1])*(b[0]-a[0])/(b[1]-a[1])
            if xi>x: c+=1
    return c%2==1

# ---- has it stopped moving? compare two exports' vertex lists ----

def disp(Va,Vb):
    if len(Va)!=len(Vb): return None
    ds=sorted(math.dist(a,b) for a,b in zip(Va,Vb))
    n=len(ds)
    return {"max":round(ds[-1],2),"p99":round(ds[int(0.99*n)],2),"p90":round(ds[int(0.9*n)],2),"median":round(ds[n//2],2)}

# ---- finding drafted points on the draped garment ----
def load(p, extreme):
    """Read an exported garment with its vt (the piece's own 2D mm, centred on its bounding box). extreme: for each
    piece name, the largest x and largest y (mm) among the points it was drafted with, WITHOUT any layout offset;
    gives each piece cx, cy so that drafted (x, y) = vt + (cx, cy)."""
    V=[];VT=[];cur=None;objs={}
    for line in open(p):
        if line.startswith("v "): V.append(tuple(map(float,line.split()[1:4])))
        elif line.startswith("vt "): VT.append(tuple(map(float,line.split()[1:3])))
        elif line.startswith(("o ","g ")):
            cur=line.split(None,1)[1].strip(); objs.setdefault(cur,{"f":[],"vuv":{}})
        elif line.startswith("f "):
            tri=[]
            for t in line.split()[1:]:
                a=t.split("/"); vi=int(a[0])-1; ti=int(a[1])-1
                tri.append(vi); objs[cur]["vuv"][vi]=VT[ti]
            objs[cur]["f"].append(tri)
    for k,o in objs.items():
        us=[uv[0] for uv in o["vuv"].values()]; vs=[uv[1] for uv in o["vuv"].values()]
        o["umax"]=max(us); o["vmax"]=max(vs)
        if k in extreme:
            o["cx"]=extreme[k][0]-o["umax"]; o["cy"]=extreme[k][1]-o["vmax"]
    return V,objs
def locate(V,objs,name,x,y):
    """The 3D point nearest drafted point (x, y) mm of a piece, and the snap distance in mm. Always print the distance."""
    o=objs[name]; u=x-o["cx"]; v=y-o["cy"]
    best=min(o["vuv"].items(), key=lambda kv:(kv[1][0]-u)**2+(kv[1][1]-v)**2)
    d=math.hypot(best[1][0]-u,best[1][1]-v)
    return V[best[0]], d
def normal_sign(V,objs,name,axis_fn):
    # mean of dot(face normal, outward radial direction)
    s=0;n=0
    for a,b,c in objs[name]["f"]:
        A,B,C=V[a],V[b],V[c]
        u=(B[0]-A[0],B[1]-A[1],B[2]-A[2]); w=(C[0]-A[0],C[1]-A[1],C[2]-A[2])
        nx=u[1]*w[2]-u[2]*w[1]; ny=u[2]*w[0]-u[0]*w[2]; nz=u[0]*w[1]-u[1]*w[0]
        L=math.sqrt(nx*nx+ny*ny+nz*nz) or 1
        cen=((A[0]+B[0]+C[0])/3,(A[1]+B[1]+C[1])/3,(A[2]+B[2]+C[2])/3)
        r=axis_fn(cen)
        rl=math.sqrt(sum(t*t for t in r)) or 1
        s+=(nx*r[0]+ny*r[1]+nz*r[2])/(L*rl); n+=1
    return s/n

# ---- stretch per triangle: 3D length against pattern length, across (u) and along (v) the grain.
#      MILLIMETRES ONLY: use an export at scale 1.0, read with load(). 1.00 = unstretched ----

def tri_strain(V,o):
    out=[]
    for a,b,c in o["f"]:
        ua,ub,uc=o["vuv"][a],o["vuv"][b],o["vuv"][c]
        d1=(ub[0]-ua[0],ub[1]-ua[1]); d2=(uc[0]-ua[0],uc[1]-ua[1])
        det=d1[0]*d2[1]-d1[1]*d2[0]
        if abs(det)<1e-9: continue
        inv=((d2[1]/det,-d2[0]/det),(-d1[1]/det,d1[0]/det))
        E1=[V[b][i]-V[a][i] for i in range(3)]; E2=[V[c][i]-V[a][i] for i in range(3)]
        Fu=[E1[i]*inv[0][0]+E2[i]*inv[1][0] for i in range(3)]
        Fv=[E1[i]*inv[0][1]+E2[i]*inv[1][1] for i in range(3)]
        su=math.sqrt(sum(t*t for t in Fu)); sv=math.sqrt(sum(t*t for t in Fv))
        cu=((ua[0]+ub[0]+uc[0])/3+o["cx"],(ua[1]+ub[1]+uc[1])/3+o["cy"])
        area=abs(det)/2
        out.append((cu,su,sv,area))
    return out
def region_stats(rows,pred):
    sel=[r for r in rows if pred(r[0])]
    if not sel: return None
    A=sum(r[3] for r in sel)
    mu=sum(r[1]*r[3] for r in sel)/A; mv=sum(r[2]*r[3] for r in sel)/A
    su=sorted(r[1] for r in sel); sv=sorted(r[2] for r in sel)
    n=len(sel)
    return {"weft%":round((mu-1)*100,1),"warp%":round((mv-1)*100,1),"weft_p5..p95%":[round((su[int(.05*n)]-1)*100,1),round((su[int(.95*n)-1]-1)*100,1)],
            "warp_p5..p95%":[round((sv[int(.05*n)]-1)*100,1),round((sv[int(.95*n)-1]-1)*100,1)],"n":n}
