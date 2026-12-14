import numpy as np, math
exec(open('model.py').read().replace("if __name__=='__main__':","if False:"))
NR=len(rows); STEP=1.0
U=np.linspace(0,1,NC)
def S(t,u):
    t=float(np.clip(t,0,NR-1)); i=min(int(math.floor(t)),NR-2); f=t-i
    a=np.array([np.interp(u,U,GRID[i][:,k]) for k in range(3)]).T
    b=np.array([np.interp(u,U,GRID[i+1][:,k]) for k in range(3)]).T
    return (1-f)*a+f*b
def row_line(i): return rows[i]['F'],rows[i]['R']
def side_val(i,p):
    F,R=row_line(i); d=R-F
    if np.linalg.norm(d)<1e-9: return -1.0  # degenerate tip row: everything is behind
    n=np.array([-d[1],d[0]]); return float(np.dot(p-F,n))
def u_on_row(i,p):
    # u of side-view point p projected on row i
    P=GRID[i]; xz=P[:,[0,2]]; F,R=row_line(i); d=R-F; L=np.linalg.norm(d)
    if L<1e-9: return 0.0
    w=np.dot(xz-F,d/L); wp=np.dot(p-F,d/L)
    return float(np.interp(wp,w,U))
def locate(p):
    p=np.asarray(p,float)
    for i in range(NR-1):
        a,b=side_val(i,p),side_val(i+1,p)
        if a==0: return float(i),u_on_row(i,p)
        if a*b<=0:
            f=a/(a-b); u=(1-f)*u_on_row(i,p)+f*u_on_row(i+1,p); return i+f,u
    raise ValueError(p)
def t_of_z(z):
    zs=[r['z'] for r in rows if r['tag']=='shaft']; i0=[k for k,r in enumerate(rows) if r['tag']=='shaft'][0]
    zz=[13.0]+zs; tt=[i0-1]+list(range(i0,NR)); return float(np.interp(z,zz,tt))
# side seam u at row t: point with x=5.9
def u_side(t):
    us=np.linspace(0,1,801); P=S(t,us); x=P[:,0]
    if x.min()>5.9: return None
    k=np.argmax(x<=5.9)
    if k==0: return 0.0
    return float(us[k-1]+(us[k]-us[k-1])*(x[k-1]-5.9)/(x[k-1]-x[k]))
tK,uK=locate((5.9,float(zb(5.9))))
tJ,uJ=locate((5.9,9.5))
tT=t_of_z(14.0); tDip=t_of_z(32.0); tTop=float(NR-1)
iLH=[k for k,r in enumerate(rows) if r['tag']=='fan' and r['kind']=='ins'][-1]
print('tK %.3f uK %.3f  tJ %.3f uJ %.3f  tT %.3f tDip %.3f iLH %d'%(tK,uK,tJ,uJ,tT,tDip,iLH))
# vamp line side-view polyline, densified
VL=np.array([(11.5,14.0),(10.6,13.6),(9.3,12.7),(8.0,11.5),(6.9,10.4),(5.9,9.5)])
def dens(P,n=200):
    s=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]); ss=np.linspace(0,s[-1],n)
    return np.c_[np.interp(ss,s,P[:,0]),np.interp(ss,s,P[:,1])]
VLt=np.array([locate(p) for p in dens(VL)[1:-1]])
VLt=np.vstack([[tJ,uJ],VLt[::-1],[tT,0.0]])
def u_vamp(t): return float(np.interp(t,VLt[:,0],VLt[:,1]))
# counter top line
zcb=float(np.interp(6.5,np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(CB[:6],axis=0),axis=1))]),CB[:6,1]))
CT=np.array([(float(xB(zcb)),zcb),(2.5,zcb-0.6),(4.5,9.1),(5.9,8.0),(7.6,6.2),(9.0,4.6),(10.0,float(zb(10.0)))])
CTt=np.array([locate(p) for p in dens(CT)[1:-1]])
tCtip,_=locate(CT[-1]); tCcb,_=locate(CT[0])
CTt=np.vstack([[tCtip,1.0],CTt[::-1],[tCcb,1.0]])
def u_ctr(t): return float(np.interp(t,CTt[:,0],CTt[:,1]))
print('counter: CB z %.2f tCtip %.3f tCcb %.3f'%(zcb,tCtip,tCcb))
def scq(z): return ((max(z,32.0)-32.0)/3.0)**(1/2.2)
def zrow(t):
    P=S(t,np.array([0.0])); return P[0,2]
def tlist(a,b,extra=()):
    ts=sorted(set([a,b]+[float(k) for k in range(int(math.ceil(a)),int(math.floor(b))+1)]+[x for x in extra if a<x<b]))
    # subdivide long gaps
    out=[ts[0]]
    for x in ts[1:]:
        n=int(math.ceil((x-out[-1])/STEP)); out+= [out[-1]+(x-out[-1])*k/n for k in range(1,n+1)]
    return out
def region(name):
    if name=='vamp':
        ts=tlist(0,tT,[tK,tJ])
        def iv(t):
            if t<=tK: return 0.0,1.0
            if t<=tJ: return 0.0,u_side(t)
            return 0.0,u_vamp(t)
    if name=='front':
        ts=tlist(tJ,tTop,[tT,tDip])
        def iv(t):
            us=u_side(t)
            if t<=tT: return u_vamp(t),us
            return us*scq(zrow(t)),us
    if name=='back':
        ts=tlist(tK,tTop,[iLH,tDip])
        def iv(t):
            us=u_side(t); z=zrow(t)
            return us,1-(1-us)*scq(z) if t>=tT else 1.0
    if name=='counter':
        ts=tlist(tCtip,tCcb,[iLH])
        def iv(t): return u_ctr(t),1.0
    return ts,iv
def build(name,ns=31):
    ts,iv=region(name); V=[]; IV=[]
    for t in ts:
        lo,hi=iv(t); lo=min(lo,hi); IV.append((lo,hi))
        V.append(S(t,lo+(hi-lo)*np.linspace(0,1,ns)))
    return np.array(ts),np.array(IV),np.array(V)
def flatten(V,cons_mask,iters=6000):
    nr,ns,_=V.shape; idx=np.arange(nr*ns).reshape(nr,ns); P3=V.reshape(-1,3)
    E=[]
    E+=list(zip(idx[:,:-1].ravel(),idx[:,1:].ravel()))
    E+=list(zip(idx[:-1,:].ravel(),idx[1:,:].ravel()))
    E+=list(zip(idx[:-1,:-1].ravel(),idx[1:,1:].ravel()))
    E+=list(zip(idx[:-1,1:].ravel(),idx[1:,:-1].ravel()))
    E=np.array(E); L0=np.linalg.norm(P3[E[:,0]]-P3[E[:,1]],axis=1)
    # init: rows laid along x by arc from the constrained side
    X=np.zeros((nr,ns,2)); y=0.0
    for r in range(nr):
        a=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(V[r],axis=0),axis=1))])
        X[r,:,0]=a if cons_mask['side']==0 else a[-1]-a
        if r>0: y+=np.linalg.norm(V[r].mean(0)-V[r-1].mean(0))
        X[r,:,1]=y
    X=X.reshape(-1,2)
    cm=cons_mask['mask'].ravel()
    if cons_mask['side']==1: X[:,0]-=X[cm,0].mean() if cm.any() else 0
    deg=np.bincount(E.ravel(),minlength=len(X)).astype(float)
    for it in range(iters):
        d=X[E[:,1]]-X[E[:,0]]; l=np.linalg.norm(d,axis=1)+1e-12
        corr=(d*((l-L0)/l)[:,None])*0.5
        acc=np.zeros_like(X); np.add.at(acc,E[:,0],corr); np.add.at(acc,E[:,1],-corr)
        X+=acc/deg[:,None]*1.6
        if cm.any(): X[cm,0]=0.0
    d=X[E[:,1]]-X[E[:,0]]; l=np.linalg.norm(d,axis=1); m=L0>0.05
    strain=(l[m]-L0[m])/L0[m]
    return X.reshape(nr,ns,2),strain
def polylen(P): return float(np.sum(np.linalg.norm(np.diff(P,axis=0),axis=1)))

def flatten_lm(V,cons_mask,iters=60):
    nr,ns,_=V.shape; idx=np.arange(nr*ns).reshape(nr,ns); P3=V.reshape(-1,3)
    E=[]
    E+=list(zip(idx[:,:-1].ravel(),idx[:,1:].ravel()))
    E+=list(zip(idx[:-1,:].ravel(),idx[1:,:].ravel()))
    E+=list(zip(idx[:-1,:-1].ravel(),idx[1:,1:].ravel()))
    E+=list(zip(idx[:-1,1:].ravel(),idx[1:,:-1].ravel()))
    E=np.array(E); L0=np.linalg.norm(P3[E[:,0]]-P3[E[:,1]],axis=1)
    X0,_=flatten(V,cons_mask,iters=3000)
    X=X0.reshape(-1,2).copy(); n=len(X)
    cm=cons_mask['mask'].ravel()
    free=np.ones((n,2),bool); free[cm,0]=False
    anchor=np.where(cm)[0][0] if cm.any() else 0; free[anchor,1]=False
    if not cm.any(): free[anchor,0]=False
    fidx=np.full((n,2),-1); fidx[free]=np.arange(free.sum())
    w=1.0/np.sqrt(np.maximum(L0,0.2))   # relative-ish weighting
    col=lambda k: (E[:,0]%ns==k)&(E[:,1]%ns==k)
    w=np.where(col(0)|col(ns-1),w*cons_mask.get('bw',4.0),w)
    w=np.where(L0<1e-4,3.0,w)
    lam=1e-3
    def res(X):
        d=X[E[:,1]]-X[E[:,0]]; l=np.linalg.norm(d,axis=1)+1e-12; return w*(l-L0),d,l
    r,d,l=res(X); cost=np.sum(r*r)
    for it in range(iters):
        g=(d/l[:,None])*w[:,None]
        m=free.sum(); J=np.zeros((len(E),m))
        rowsE=np.arange(len(E))
        for k,sgn in ((0,-1.0),(1,1.0)):
            for c in (0,1):
                cols=fidx[E[:,k],c]; ok=cols>=0
                J[rowsE[ok],cols[ok]]+=sgn*g[ok,c]
        A=J.T@J; b=J.T@r
        while True:
            dx=np.linalg.solve(A+lam*np.diag(np.diag(A)+1e-9),-b)
            Xn=X.copy(); Xn[free]+=dx
            rn,dn,ln=res(Xn); cn=np.sum(rn*rn)
            if cn<cost: X,r,d,l,cost=Xn,rn,dn,ln,cn; lam=max(lam/3,1e-7); break
            lam*=5
            if lam>1e6: break
        if lam>1e6: break
    strain=(l-L0)/np.maximum(L0,1e-9); m=L0>0.05
    return X.reshape(nr,ns,2),strain[m]
