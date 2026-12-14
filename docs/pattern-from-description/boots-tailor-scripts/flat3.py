import numpy as np, math, pickle, time, sys
exec(open('model.py').read().replace("if __name__=='__main__':","if False:"))
fsrc=open('flatten.py').read()
exec(fsrc.split("tK,uK=locate")[0])          # S, locate, t_of_z, u_side, dens...
fl2=open('flat2.py').read()
exec("def _x():pass\n"+fl2[fl2.index("def solve("):fl2.index("if __name__=='__main__':")])  # solve, Flat, curve, curve3, tu_line
def dens(P,n=200):
    s=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]); ss=np.linspace(0,s[-1],n)
    return np.c_[np.interp(ss,s,P[:,0]),np.interp(ss,s,P[:,1])]
def polylen(P): return float(np.sum(np.linalg.norm(np.diff(np.asarray(P),axis=0),axis=1)))
T=(12.15,11.0); J=(5.9,8.9)
VL=np.array([T,(11.0,10.9),(9.5,10.45),(8.0,9.8),(6.9,9.3),J])
tK,uK=locate((5.9,float(zb(5.9)))); tJ,uJ=locate(J); tT,_=locate(T)
tDip=t_of_z(32.0); tTop=float(NR-1)
iLH=[k for k,r in enumerate(rows) if r['tag']=='fan' and r['kind']=='ins'][-1]
VLt=np.array([locate(p) for p in dens(VL)[1:-1]]); VLt=np.vstack([[tT,0.0],VLt,[tJ,uJ]])
assert np.all(np.diff(VLt[:,0])>0), VLt[:,0]
def u_vamp(t): return float(np.interp(t,VLt[:,0],VLt[:,1]))
zcb=float(np.interp(6.5,np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(CB[:6],axis=0),axis=1))]),CB[:6,1]))
CT=np.array([(float(xB(zcb)),zcb),(2.0,9.8),(4.0,8.2),(5.9,6.6),(7.5,5.2),(9.0,4.2),(10.0,float(zb(10.0)))])
CTt=np.array([locate(p) for p in dens(CT)[1:-1]]); tCtip,_=locate(CT[-1]); tCcb,_=locate(CT[0])
CTt=np.vstack([[tCtip,1.0],CTt[::-1],[tCcb,1.0]]); assert np.all(np.diff(CTt[:,0])>0)
def u_ctr(t): return float(np.interp(t,CTt[:,0],CTt[:,1]))
STEP=1.0; MG=0.08
def tlist(a,b,extra=()):
    ts=sorted(set([a,b]+[float(k) for k in range(int(math.ceil(a)),int(math.floor(b))+1)]+[x for x in extra if a<x<b]))
    out=[ts[0]]
    for x in ts[1:]:
        n=max(1,int(math.ceil((x-out[-1])/STEP-1e-9))); out+=[out[-1]+(x-out[-1])*k/n for k in range(1,n+1)]
    return np.array(out)
def sup(name):
    if name=='vamp':
        ts=tlist(0,tJ,[tK,tT])
        def iv(t):
            hi=1.0 if t<=tK else u_side(t); lo=0.0 if t<=tT else max(0.0,u_vamp(t)-MG); return min(lo,hi-0.02),hi
    if name=='front':
        ts=tlist(tT,tTop,[tJ,tDip])
        def iv(t):
            us=u_side(t); hi=min(us,u_vamp(t)+MG) if t<=tJ else us; return 0.0,hi
    if name=='back':
        ts=tlist(tK,tTop,[iLH,tDip,tJ])
        def iv(t): us=u_side(t); return min(us,1-0.06),1.0
    if name=='counter':
        ts=tlist(tCtip,tCcb,[iLH])
        def iv(t): return max(0.0,min(u_ctr(t)-MG,1-0.06)),1.0
    return ts,iv
def build_sup(name,ns=21):
    ts,iv=sup(name); LO=[];HI=[];V=[]
    for t in ts:
        lo,hi=iv(t); LO.append(lo);HI.append(hi); V.append(S(t,lo+(hi-lo)*np.linspace(0,1,ns)))
    return ts,np.array(LO),np.array(HI),np.array(V)
q=lambda z: ((z-32.0)/3.0)**(1/2.2)
zs=np.linspace(32,35,25)
EDGES={
 'vamp':[('CF',lambda:tu_line(0,tT,lambda t:0.0)),('lasting',lambda:tu_line(0,tK,lambda t:1.0,90)),('side_lower',lambda:tu_line(tK,tJ,u_side,30)),('vamp_line',lambda:[tuple(p) for p in VLt])],
 'front':[('vamp_line',lambda:[tuple(p) for p in VLt]),('CF',lambda:tu_line(tT,tDip,lambda t:0.0)),('top',lambda:[(t_of_z(z),u_side(t_of_z(z))*q(z)) for z in zs]),('side',lambda:tu_line(tJ,tTop,u_side,120))],
 'back':[('lasting',lambda:tu_line(tK,iLH,lambda t:1.0,30)),('CB',lambda:tu_line(iLH,tDip,lambda t:1.0,90)),('top',lambda:[(t_of_z(z),1-(1-u_side(t_of_z(z)))*q(z)) for z in zs]),('side',lambda:tu_line(tK,tTop,u_side,150))],
 'counter':[('lasting',lambda:tu_line(tCtip,iLH,lambda t:1.0,40)),('CB',lambda:tu_line(iLH,tCcb,lambda t:1.0,30)),('top',lambda:[tuple(p) for p in CTt])]}
if __name__=='__main__':
    print('tK %.2f tT %.2f tJ %.2f iLH %d tCtip %.2f tCcb %.2f zcb %.2f'%(tK,tT,tJ,iLH,tCtip,tCcb,zcb))
    out={}
    for name in ('vamp','front','back','counter'):
        t0=time.time(); ts,LO,HI,V=build_sup(name); nr,ns,_=V.shape
        mask=np.zeros((nr,ns),bool); w=dict(row=1.0,col=1.0,diag=1.0,col0=6.0,colN=2.0,side=0)
        if name=='vamp': mask[ts<=tT+1e-9,0]=True; w['rowmul']=np.where(ts<=28.5,3.0,1.0)
        if name=='front': mask[ts>=tT-1e-9,0]=True; w['colN']=3.0
        if name=='back': mask[ts>=iLH-1e-9,-1]=True; w.update(side=1,col0=4.0,colN=1.0,row=1.0); w['rowmul']=np.where(ts<=66,4.0,1.5)
        if name=='counter': mask[ts>=iLH-1e-9,-1]=True; w.update(side=1,col0=1.0)
        X=solve(V,mask,w); F=Flat(ts,LO,HI,V,X); out[name]=F
        print(name,'%.0fs'%(time.time()-t0))
    ED={}
    for p,el in EDGES.items():
        for n,f in el:
            tu=f(); Fp=curve(out[p],tu); P3=curve3(tu); ED[(p,n)]=(Fp,P3)
            print('%-8s %-11s flat %6.2f  on-last %6.2f'%(p,n,polylen(Fp),polylen(P3)))
    pickle.dump(dict(FL=out,ED=ED),open('flat3.pkl','wb'))
