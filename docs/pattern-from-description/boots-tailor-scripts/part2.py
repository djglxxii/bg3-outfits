exec(open('draft.py').read().split("# BACK")[0].replace("print(","(lambda *a,**k:None)("))
import numpy as np, math
def ang(a,b):
    a=np.asarray(a,float);b=np.asarray(b,float)
    return math.degrees(math.acos(np.dot(a,b)/np.linalg.norm(a)/np.linalg.norm(b)))
# retune: front lower edge and vamp top to equal length ~9.20
fl=bez((0,0),(2.6,0),(5.9,-2.6),Jf)
target=L(fl)
best=None
for d in np.linspace(0.3,6,600):
  for a in (28,30,32,34):
    P2=J-d*np.array([math.cos(math.radians(a)),math.sin(math.radians(a))])
    cur=bez(T,(T[0]+3.0,T[1]),P2,J); e=abs(L(cur)-target)
    if best is None or e<best[0]: best=(e,d,a,cur)
vt=best[3]
print('front lower %.3f vamp top %.3f (d %.2f a %d)'%(target,L(vt),best[1],best[2]))
print('front lower pts',[tuple(np.round(p,2)) for p in fl[::10]],tuple(np.round(fl[-1],2)))
print('vamp top pts T->J',[tuple(np.round(p,2)) for p in vt[::10]],tuple(np.round(vt[-1],2)))
# corner angles
print('front corner at J: %.1f deg'%ang(Ftop-Jf, fl[-2]-fl[-1]))
print('vamp corner at J: %.1f deg'%ang(vt[-2]-vt[-1], K-J))
print('vamp corner at K: %.1f deg'%ang(J-K, If-K))
# BACK
cb=np.array([(0.5,4.5),(0.12,5.2),(0.0,6.5),(0.05,8.0),(0.2,10.0),(0.3,14.0)])
cbs=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(cb,axis=0),axis=1))])
for p,sv in zip(cb,cbs): print('CB',p,'y=%.2f'%sv)
y14=cbs[-1]
B14=side(rho0,y14); Btop=side(rho0+slen,y14)
ss=[(14,8.0,4.5),(11,7.95,4.15),(9.5,7.85,3.8),(8.5,7.75,3.5),(7.0,7.6,3.2),(5.5,7.3,3.1),(4.3,7.0,2.95)]
pts=[B14]; prev=ss[0]
for row in ss[1:]:
    l3=math.hypot(prev[0]-row[0],prev[2]-row[2]); dxp=row[1]-pts[-1][0]
    pts.append(np.array([row[1],pts[-1][1]-math.sqrt(l3*l3-dxp*dxp)])); prev=row
Jb,Kb=pts[2],pts[-1]
# map vamp into back frame: vamp K->J onto back Kb->Jb (vamp on the far side)
def mapper(Ps):
    a0,a1=K,J; b0,b1=Kb,Jb
    va=(a1-a0)/np.linalg.norm(a1-a0); vb=(b1-b0)/np.linalg.norm(b1-b0)
    ca=math.atan2(va[1],va[0]); cbn=math.atan2(vb[1],vb[0])
    out=[]
    for P in Ps:
        d=np.asarray(P,float)-a0; r=cbn-ca
        R=np.array([[math.cos(r),-math.sin(r)],[math.sin(r),math.cos(r)]])
        q=R@d
        # reflect across the seam line if needed so vamp lies outside (x larger)
        out.append(b0+q)
    return np.array(out)
mv=mapper([If,K,J,T])
print('vamp in back frame If,K,J,T',mv)
# need vamp on the outer side: If mapped should have x > Kb.x
if mv[0][0]<Kb[0]:
    # mirror the vamp first
    def mapper2(Ps): return mapper([np.array([-p[0],p[1]]) if False else p for p in Ps])
print()
# counter: tip on vamp feather 4.3 from K toward If
dirKI=(If-K)/np.linalg.norm(If-K)
tipV=K+4.3*dirKI
sideV=K+3.6*(J-K)/np.linalg.norm(J-K)
mtip=mapper([tipV])[0]
# side seam point on back at 3.6 above K along the back side edge
def along(poly,dist):
    acc=0
    for a,b in zip(poly[:-1],poly[1:]):
        l=np.linalg.norm(b-a)
        if acc+l>=dist: return a+(b-a)*(dist-acc)/l
        acc+=l
rev=pts[::-1]
sideB=along(rev,3.6)
print('counter: tip(back frame)',mtip,'side seam cross',sideB)
# counter outline in back frame
ctop=bez((0,6.5),(3.0,6.5),(sideB[0]-1.6,sideB[1]+1.6),sideB,40)
t2=bez(sideB,sideB+np.array([1.2,-1.2]),mtip+np.array([-1.4,0.9]),mtip,40)
bbot=bez((0,0),(2.5,0),(Kb[0]-2.0,Kb[1]+0.15),Kb,40)
cbotV=np.array([Kb,mtip])
print('counter top len %.2f + %.2f; bottom %.2f + %.2f'%(L(ctop),L(t2),L(bbot),L(cbotV)))
print('counter top pts',[tuple(np.round(p,2)) for p in np.vstack([ctop[::8],t2[::8],[mtip]])])
print('back bottom pts',[tuple(np.round(p,2)) for p in bbot[::8]],tuple(np.round(Kb,2)))
# long heel estimate: back (0,0) -> side seam at z~7.5 ; vamp: that seam point -> CF at s(12.3)=17.97
pB=along(rev,np.interp(7.5,[4.3,5.5,7.0,8.5],[0,1.209,1.209+1.503,1.209+1.503+1.530]))
dK=np.interp(7.5,[4.3,5.5,7.0,8.5],[0,1.209,1.209+1.503,1.209+1.503+1.530])
pV=K+dK*(J-K)/np.linalg.norm(J-K)
lh=np.linalg.norm(pB)+np.linalg.norm(pV-np.array([0,17.97]))
print('long heel half %.2f -> girth %.2f (+~3%% for the curved path: %.2f)'%(lh,2*lh,2*lh*1.03))
