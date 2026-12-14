import numpy as np, math
# ---------- profiles (world: x fwd of inside heel back, z above floor; cm) ----------
CF=np.array([(26.5,2.3),(26.45,2.9),(26.3,3.35),(26.0,3.75),(25.5,3.98),(24.8,4.07),(22.0,4.3),(19.8,4.5),
             (18.4,4.95),(16.5,6.55),(14.6,8.4),(13.2,9.75),(12.15,11.0),(12.3,35.0)])
CB=np.array([(0.5,4.5),(0.12,5.2),(0.0,6.5),(0.05,8.0),(0.2,10.0),(0.3,14.0),(-0.6,35.0)])
WB=np.array([(0.5,0),(0.7,1.2),(1.3,2.0),(2.3,2.6),(3.5,2.8),(5.9,2.85),(8,2.7),(10,2.65),(12.3,2.7),(14,2.85),(14.6,2.95),(16,3.3),(17.6,3.75),
             (19.5,3.8),(21,3.7),(23.5,3.25),(24.8,2.75),(25.2,2.5),(25.8,1.95),(26.1,1.5),(26.35,0.9),(26.5,0)])
def zb(x):
    x=np.asarray(x,float); u=np.clip((x-4)/13.6,0,1); ss=3*u*u-2*u**3
    z=1.0+3.5*(1-ss)
    t=np.clip((x-21.5)/5.0,0,1); return np.where(x>21.5,1.0+1.3*t*t,z)
def wb(x): return np.interp(x,WB[:,0],WB[:,1])
def zt(x):  # CF top for x>=14.6
    p=CF[:11][::-1]; return np.interp(x,p[:,0],p[:,1])
def xF(z):  # shaft front above the throat point T
    p=CF[-2:]; return np.interp(z,p[:,1],p[:,0])
def xB(z): return np.interp(z,CB[:,1],CB[:,0])
def seg_inter(P,d,poly):
    best=None
    for a,b in zip(poly[:-1],poly[1:]):
        M=np.array([d,a-b]).T
        if abs(np.linalg.det(M))<1e-12: continue
        tau,s=np.linalg.solve(M,a-P)
        if -1e-9<=s<=1+1e-9 and tau>0:
            if best is None or tau<best: best=tau
    return best
PIV=np.array([14.6,13.0])
psiLH=math.degrees(math.atan2(PIV[0]-0.5,PIV[1]-4.5))
def bottom_poly():
    xs=np.linspace(0.5,26.5,400); return np.c_[xs,zb(xs)]
BOT=bottom_poly()
def Ecap(u,af,ab):
    out=np.ones_like(u)
    m=u<af; out[m]=np.sqrt(np.clip(1-(1-u[m]/af)**2,0,None))
    m=u>1-ab; out[m]=np.sqrt(np.clip(1-(1-(1-u[m])/ab)**2,0,None))
    return out
def E(u,p):
    if isinstance(p,tuple) and len(p)==3: return Ecap(u,p[1],p[2])
    pf,pb=p if isinstance(p,tuple) else (p,p)
    v=2*u-1; out=np.empty_like(u)
    m=v<0; out[m]=np.clip(1-np.abs(v[m])**pf,0,None)**(1/pf); out[~m]=np.clip(1-np.abs(v[~m])**pb,0,None)**(1/pb)
    return out
NW=241
def row_curve(row,amp):
    F,R,kind,p,wbR=row['F'],row['R'],row['kind'],row['p'],row['wb']
    c=np.linalg.norm(R-F)
    if c<1e-6: return np.tile([F[0],0.0,F[1]],(NW,1))
    d=(R-F)/c
    u=0.5-0.5*np.cos(np.linspace(0,math.pi,NW))
    y=amp*E(u,p)
    if kind=='ins':
        g=wbR*np.clip(u,0,1)**2; k=6.0
        y=(y**k+g**k)**(1/k)
    xz=F[None,:]+np.outer(u*c,d)
    return np.c_[xz[:,0],y,xz[:,1]]
def girth(row,amp):
    P=row_curve(row,amp); a=np.sum(np.linalg.norm(np.diff(P,axis=0),axis=1))
    return 2*a+(2*row['wb'] if row['kind']=='ins' else 0)
def solve_amp(row,G):
    lo,hi=0.01,20
    for _ in range(60):
        m=(lo+hi)/2
        if girth(row,m)<G: lo=m
        else: hi=m
    return (lo+hi)/2
rows=[]
# forefoot vertical rows
xs=[26.5]+list(np.linspace(26.45,24.8,6))+list(np.linspace(24.3,14.6,22))
for x in xs:
    rows.append(dict(F=np.array([x,float(zt(x))]),R=np.array([x,float(zb(x))]),kind='ins',p=(2.0,4.0),wb=float(wb(x)),tag='fore',x=x))
# fan rows
psis=list(np.linspace(0,psiLH,22))[1:]+list(np.linspace(psiLH,90,16))[1:]
for ps in psis:
    d=np.array([-math.sin(math.radians(ps)),-math.cos(math.radians(ps))])
    tf=seg_inter(PIV,d,CF); F=PIV+tf*d
    if ps<=psiLH+1e-9:
        tr=seg_inter(PIV,d,BOT); R=PIV+tr*d; kind='ins'; w=float(wb(R[0]))
    else:
        tr=seg_inter(PIV,d,CB[:6]); R=PIV+tr*d; kind='cb'; w=0.0
    c_=np.linalg.norm(R-F)
    if ps<=psiLH: p=(2.0,4.0)
    else: p=None
    rowp=dict(c=c_)
    rows.append(dict(F=F,R=R,kind=kind,p=p,wb=w,tag='fan',psi=ps,c=c_))
# shaft rows
for z in np.linspace(13.0,35.0,45)[1:]:
    rows.append(dict(F=np.array([float(xF(z)),z]),R=np.array([float(xB(z)),z]),kind='cb',p=2.0,wb=0.0,tag='shaft',z=z))
# fix fan psi=90 row coincide with z=13 shaft? (fan last row is psi=90 -> z=13 plane) ok
# girth targets
def Gshaft(z): return 32.0+7.0*np.clip((z-14.0)/21.0,0,1)
ins_fan=[r for r in rows if r['tag']=='fan' and r['kind']=='ins']
c0=np.linalg.norm(rows[len(xs)-1]['R']-rows[len(xs)-1]['F']); c1=np.linalg.norm(ins_fan[-1]['R']-ins_fan[-1]['F'])
for r in rows:
    if r['tag']=='fore':
        x=r['x']
        # ball 22.3 at 18.4, instep 22.0 at 14.6 ; toe: amplitude follows wb+0.25 scaled
        r['amp']=None
    elif r['tag']=='fan' and r['kind']=='ins':
        pass
    elif r['tag']=='fan':
        r['G']=32.5-0.5*(r['psi']-psiLH)/(90-psiLH)
    else: r['G']=Gshaft(r['z'])
def capfor(r,amp):
    c=r['c']; f=np.clip((r['psi']-psiLH)/(90-psiLH),0,1)
    ab=(1-f**2)*min(0.5,1.15*amp/c)+f**2*0.5
    return ('cap',0.5,ab)
for r in rows:
    if r['tag']=='fan' and r['kind']=='cb': r['p']=capfor(r,3.0)
for r in rows:
    if 'G' in r and np.linalg.norm(r['R']-r['F'])>1e-6: r['amp']=solve_amp(r,r['G'])
lh=[r for r in rows if r['tag']=='fan' and r['kind']=='cb'][0]
# long heel row is last ins fan row: give it the 32.5 target too
lhr=ins_fan[-1]; lhr['G']=32.5; lhr['amp']=solve_amp(lhr,32.5)
# forefoot: amp = k*(wb+e) with k tuned so ball=22.3 ; instep row target 22.0
fore=[r for r in rows if r['tag']=='fore']
def ff_amp(r,k): return k*(r['wb']+0.6)
ball=min(fore,key=lambda r:abs(r['x']-18.3))
lo,hi=0.3,3
for _ in range(50):
    m=(lo+hi)/2
    if girth(ball,ff_amp(ball,m))<22.3: lo=m
    else: hi=m
kball=(lo+hi)/2
inst=fore[-1]; ainst=solve_amp(inst,22.0); kinst=ainst/(inst['wb']+0.6)
for r in fore:
    x=r['x']; k=kball if x>=18.3 else kinst+(kball-kinst)*(x-14.6)/(18.3-14.6)
    r['amp']=ff_amp(r,k); r['G']=girth(r,r['amp'])
a0=fore[-1]['amp']; a1=lhr['amp']
shaft13=[r for r in rows if r['tag']=='fan' and r['kind']=='cb'][-1]
kn=[(psiLH,a1),(63.0,3.0),(70.0,3.15),(80.0,3.75),(90.0,shaft13['amp'])]
for r in rows:
    if r['tag']=='fan' and r['kind']=='cb' and r is not shaft13:
        a=float(np.interp(r['psi'],[k[0] for k in kn],[k[1] for k in kn])); r['p']=capfor(r,a)
        if girth(r,a)<32.2: a=solve_amp(r,32.2); r['p']=capfor(r,a)
        r['amp']=a; r['G']=girth(r,r['amp'])
for r in ins_fan[:-1]:
    f=r['psi']/psiLH; r['amp']=a0+(a1-a0)*f; r['G']=girth(r,r['amp'])
NC=41
def grid():
    Gd=[]
    for r in rows:
        P=row_curve(r,r['amp']); s=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))])
        su=np.linspace(0,s[-1],NC); Gd.append(np.c_[[np.interp(su,s,P[:,k]) for k in range(3)]].T)
    return np.array(Gd)
GRID=grid()
if __name__=='__main__':
    print('psi long heel %.1f'%psiLH)
    for i,r in enumerate(rows):
        tag=r['tag']; key=('x=%.2f'%r['x']) if tag=='fore' else (('psi=%.1f'%r['psi']) if tag=='fan' else 'z=%.2f'%r['z'])
        print(i,tag,key,r['kind'],'F',np.round(r['F'],2),'R',np.round(r['R'],2),'amp %.2f girth %.2f maxY %.2f'%(r['amp'],r['G'],GRID[i][:,1].max()))

def probe():
    P=GRID.reshape(-1,3)
    def mx(x0,x1,z0,z1):
        m=(P[:,0]>=x0)&(P[:,0]<=x1)&(P[:,2]>=z0)&(P[:,2]<=z1); return P[m,1].max() if m.any() else None
    print('heel half-width x1.5-3 z5.5-7.5: %.2f'%mx(1.5,3.0,5.5,7.5))
    print('heel half-width x0.5-1.5 z5.5-7.5: %.2f'%mx(0.5,1.5,5.5,7.5))
    print('below-ankle side x5-7 z6-9: %.2f'%mx(5,7,6,9))
    print('ankle x5-7 z10-13: %.2f'%mx(5,7,10,13))
    print('waist x9-11 z3-5: %.2f'%mx(9,11,3,5))
