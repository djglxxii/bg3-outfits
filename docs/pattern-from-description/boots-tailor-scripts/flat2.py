import numpy as np, math, pickle, time
src=open('flatten.py').read()
exec(src.split("def region(name):")[0])
def polylen(P): return float(np.sum(np.linalg.norm(np.diff(np.asarray(P),axis=0),axis=1)))
MG=0.08
def u_vext(t): return u_vamp(t) if t<=tT else 0.0
def sup(name):
    if name=='vamp':
        ts=tlist(0,tT+1.0,[tK,tJ,tT])
        def iv(t):
            hv=1.0 if t<=tK else u_side(t)
            return 0.0, (hv if t<tJ else min(hv,u_vext(t)+MG))
    if name=='front':
        ts=tlist(tJ,tTop,[tT,tDip])
        def iv(t):
            us=u_side(t); return max(0.0,min(us-MG,u_vext(t)-MG)),us
    if name=='back':
        ts=tlist(tK,tTop,[iLH,tDip])
        def iv(t):
            us=u_side(t); return min(us,1-0.06),1.0
    if name=='counter':
        ts=tlist(tCtip,tCcb,[iLH])
        def iv(t): return max(0.0,min(u_ctr(t)-MG,1-0.06)),1.0
    return ts,iv
def build_sup(name,ns=21):
    ts,iv=sup(name); LO=[];HI=[];V=[]
    for t in ts:
        lo,hi=iv(t); LO.append(lo);HI.append(hi); V.append(S(t,lo+(hi-lo)*np.linspace(0,1,ns)))
    return np.array(ts),np.array(LO),np.array(HI),np.array(V)
def solve(V,mask,wts,iters=80):
    nr,ns,_=V.shape; idx=np.arange(nr*ns).reshape(nr,ns); P3=V.reshape(-1,3)
    groups=[('row',idx[:,:-1],idx[:,1:]),('col',idx[:-1,:],idx[1:,:]),('diag',idx[:-1,:-1],idx[1:,1:]),('diag',idx[:-1,1:],idx[1:,:-1])]
    E=[];W=[]
    for g,a,b in groups:
        e=np.c_[a.ravel(),b.ravel()]; E.append(e)
        w=np.full(len(e),wts[g]); 
        if g=='row' and 'rowmul' in wts: w=w*np.repeat(wts['rowmul'],ns-1)
        if g=='col':
            cc=a.ravel()%ns
            w[cc==0]*=wts.get('col0',1.0); w[cc==ns-1]*=wts.get('colN',1.0)
        W.append(w)
    E=np.vstack(E); W=np.concatenate(W)
    L0=np.linalg.norm(P3[E[:,0]]-P3[E[:,1]],axis=1)
    W=W/np.sqrt(np.maximum(L0,0.2))
    # init: rows by arc, stacked
    X=np.zeros((nr,ns,2)); y=0.0; side=wts['side']
    for r in range(nr):
        a=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(V[r],axis=0),axis=1))])
        X[r,:,0]=a if side==0 else a[-1]-a
        if r>0: y+=np.linalg.norm(V[r].mean(0)-V[r-1].mean(0))
        X[r,:,1]=y
    X=X.reshape(-1,2); n=len(X); cm=mask.ravel()
    free=np.ones((n,2),bool); free[cm,0]=False
    if cm.any(): X[cm,0]=0; anchor=np.where(cm)[0][0]
    else: anchor=0; free[0,0]=False
    free[anchor,1]=False
    fidx=np.full((n,2),-1); fidx[free]=np.arange(free.sum())
    def res(X):
        d=X[E[:,1]]-X[E[:,0]]; l=np.linalg.norm(d,axis=1)+1e-12; return W*(l-L0),d,l
    r,d,l=res(X); cost=np.sum(r*r); lam=1e-2
    for it in range(iters):
        g=(d/l[:,None])*W[:,None]; m=free.sum(); J=np.zeros((len(E),m)); re=np.arange(len(E))
        for k,sg in ((0,-1.0),(1,1.0)):
            for c in (0,1):
                cols=fidx[E[:,k],c]; ok=cols>=0; J[re[ok],cols[ok]]+=sg*g[ok,c]
        A=J.T@J; b=J.T@r
        while True:
            dx=np.linalg.solve(A+lam*np.diag(np.diag(A)+1e-9),-b); Xn=X.copy(); Xn[free]+=dx
            rn,dn,ln=res(Xn); cn=np.sum(rn*rn)
            if cn<cost: X,r,d,l,cost=Xn,rn,dn,ln,cn; lam=max(lam/3,1e-8); break
            lam*=5
            if lam>1e7: break
        if lam>1e7: break
    X=X.reshape(nr,ns,2)
    if np.median(X[:,:,0])<0: X[:,:,0]*=-1
    return X
class Flat:
    def __init__(s,ts,LO,HI,V,X): s.ts,s.LO,s.HI,s.V,s.X=ts,LO,HI,V,X; s.ns=V.shape[1]
    def at(s,t,u):
        ts=s.ts; i=int(np.clip(np.searchsorted(ts,t)-1,0,len(ts)-2)); f=(t-ts[i])/(ts[i+1]-ts[i]); f=min(max(f,0),1)
        out=[]
        for k in (i,i+1):
            sv=(u-s.LO[k])/max(s.HI[k]-s.LO[k],1e-9); sv=min(max(sv,0),1)
            ss=np.linspace(0,1,s.ns); out.append(np.array([np.interp(sv,ss,s.X[k][:,c]) for c in (0,1)]))
        return (1-f)*out[0]+f*out[1]
def curve(F,tu): return np.array([F.at(t,u) for t,u in tu])
def curve3(tu): return np.array([S(t,np.array([u]))[0] for t,u in tu])
def tu_line(t0,t1,ufun,n=60): ts=np.linspace(t0,t1,n); return [(t,ufun(t)) for t in ts]
if __name__=='__main__':
    W={'vamp':dict(row=1.0,col=1.0,diag=1.0,col0=6.0,colN=2.0,side=0),
       'front':dict(row=1.0,col=1.0,diag=1.0,col0=1.0,colN=3.0,side=0),
       'back':dict(row=1.0,col=1.0,diag=1.0,col0=3.0,colN=3.0,side=1),
       'counter':dict(row=1.0,col=1.0,diag=1.0,col0=1.0,colN=2.0,side=1)}
    out={}
    for name in ('vamp','front','back','counter'):
        t0=time.time(); ts,LO,HI,V=build_sup(name); nr,ns,_=V.shape
        mask=np.zeros((nr,ns),bool)
        if name=='vamp': mask[:,0]=True
        if name=='front': mask[(ts>=tT-1e-9)&(ts<=tTop),0]=True
        if name=='back': mask[(ts>=iLH-1e-9),-1]=True
        if name=='counter': mask[(ts>=iLH-1e-9),-1]=True
        X=solve(V,mask,W[name]); out[name]=Flat(ts,LO,HI,V,X); print(name,'%.0fs'%(time.time()-t0))
    pickle.dump(out,open('flat2.pkl','wb'))
