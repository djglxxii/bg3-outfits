import numpy as np, math
np.set_printoptions(precision=2, suppress=True)
def L(p): p=np.asarray(p,float); return float(np.sum(np.linalg.norm(np.diff(p,axis=0),axis=1)))
def bez(P0,P1,P2,P3,n=60):
    t=np.linspace(0,1,n)[:,None]; P=[np.array(x,float) for x in (P0,P1,P2,P3)]
    return (1-t)**3*P[0]+3*(1-t)**2*t*P[1]+3*(1-t)*t**2*P[2]+t**3*P[3]
def circ(c1,r1,c2,r2,pick):
    c1=np.array(c1,float);c2=np.array(c2,float);d=np.linalg.norm(c2-c1)
    a=(r1*r1-r2*r2+d*d)/(2*d);h=math.sqrt(max(r1*r1-a*a,0));m=c1+a*(c2-c1)/d
    perp=np.array([-(c2-c1)[1],(c2-c1)[0]])/d
    s=[m+h*perp,m-h*perp]; return max(s,key=pick)

# ---- leg transform barefoot -> boot (world) ----
th=math.asin(3.5/17.9); c,s=math.cos(th),math.sin(th)
def rear(xf,zf):
    vx,vz=xf-17.9,zf; return (17.9-17.9+ (17.9*c) + vx*c+vz*s - 0.0, 1.0 + (-vx*s+vz*c))
heel=rear(0,0); off=heel[0]
ank=rear(4.6,8.0)
print('theta deg',math.degrees(th),'heel',heel,'ankle',(ank[0]-off,ank[1]))
dx=ank[0]-off-4.6; dz=ank[1]-8.0
print('leg shift dx %.2f dz %.2f'%(dx,dz))
crease=rear(10.0,8.5); print('crease',(crease[0]-off,crease[1]))
inst=rear(13.6,6.4); print('instep top',(inst[0]-off,inst[1]))

# ---- CF profile (world x fwd of inside heel back, z above floor) ----
CF=np.array([(26.5,2.3),(26.45,2.9),(26.3,3.35),(26.0,3.75),(25.5,3.98),(24.8,4.07),(22.0,4.3),(19.8,4.6),(18.4,5.3),(16.5,6.75),(14.6,8.4),(13.3,9.75),(12.3,11.2),(11.75,12.6),(11.6,14.0)])
seg=np.linalg.norm(np.diff(CF,axis=0),axis=1); sc=np.concatenate([[0],np.cumsum(seg)])
for p,sv in zip(CF,sc): print('CF',p,'s=%.2f'%sv)
Lcf=sc[-1]
st={x:sv for (x,z),sv in zip(CF,sc)}

# ---- shaft cone ----
G0,G1,z0,z1=32.0,39.0,14.0,35.0
slen=math.hypot(12.3-11.6,z1-z0)
r0,r1=G0/2/math.pi,G1/2/math.pi; k=(r1-r0)/slen; rho0=r0/k
alpha=G0/(4*rho0)
print('cone slant %.3f rho0 %.2f alpha %.5f'%(slen,rho0,alpha))
def side(rho,yref): return np.array([rho*math.sin(alpha), yref-rho0+rho*math.cos(alpha)])
dipz=32.0; s_dip=(dipz-z0)*slen/(z1-z0)

# FRONT (y=0 at CF bottom T)
F14=side(rho0,0.0); Ftop=side(rho0+slen,0.0)
u=np.array([-math.sin(alpha),-math.cos(alpha)])
tJ=4.56; Jf=F14+tJ*u
print('front side@14',F14,'top',Ftop,'J',Jf,'|TJ| %.3f'%np.linalg.norm(Jf))
def front_lower(p1x,p2):
    return bez((0,0),(p1x,0),p2,Jf)
fl=front_lower(3.0,(5.75,-2.75))
cf_top=np.array([0,s_dip])
def scallop(a,b,n=12,pw=2.2):
    xs=np.linspace(0,b[0],n); return np.array([(x, a[1]+(b[1]-a[1])*(x/b[0])**pw) for x in xs])
ftop=scallop(cf_top,Ftop)
print('front: lower edge len %.2f chord %.2f'%(L(fl),np.linalg.norm(Jf)))
print('front side edge J->top %.2f'%np.linalg.norm(Ftop-Jf))
print('front scallop half len %.2f, CF len %.2f'%(L(ftop),s_dip))

# VAMP (v=0 toe feather point, CF straight)
sball=st[18.4]; sinst=st[14.6]
Bf=np.array([7.05,sball]); T=np.array([0,Lcf])
If=circ(Bf,6.26,(0,sinst),7.7,lambda p:p[0])
K=circ(If,6.75,T,12.5,lambda p:p[0])
J=circ(K,5.29,T,np.linalg.norm(Jf),lambda p:p[1])
print('stations ball %.2f instep %.2f T %.2f'%(sball,sinst,Lcf))
print('If',If,'K',K,'J',J)
# top edge matched to front lower edge length
target=L(fl)
best=None
for d in np.linspace(0.5,4.5,401):
    ang=math.radians(32)
    P2=J-d*np.array([math.cos(ang),math.sin(ang)])
    cur=bez(T,(T[0]+3.0,T[1]),P2,J)
    e=abs(L(cur)-target)
    if best is None or e<best[0]: best=(e,d,cur,P2)
vt=best[2]; print('vamp top len %.3f vs front %.3f (d=%.2f P2=%s)'%(L(vt),target,best[1],best[3]))
toe=[(0,0),(1.6,0.2),(2.9,0.8),(3.75,1.75),(4.25,3.0),(5.15,4.5),(5.9,5.85),(6.4,8.1),(7.05,sball)]
toe=[(x,y) for x,y in toe]
# replace station values for x=24.8,22,19.8
toe[4]=(4.25,st[24.8]); toe[6]=(5.9,st[22.0]); toe[7]=(6.4,st[19.8])
waist=[tuple(Bf),(7.2,(Bf[1]+If[1])/2),tuple(If)]
wing=[tuple(If),tuple((If+K)/2+np.array([0.25,-0.25])),tuple(K)]
vamp_right=toe+waist[1:]+wing[1:]+[tuple(J)]+[tuple(p) for p in vt[::-1][1:]]
print('vamp toe->ball flat %.2f'%L(toe))
print('vamp ball->If %.2f, If->K %.2f, K->J %.2f'%(L(waist),L(wing),np.linalg.norm(J-K)))
print('vamp right half outline:')
for p in toe+waist[1:]+wing[1:]+[tuple(J)]: print('  (%.2f, %.2f)'%p)
print('  top edge pts:',[ (round(p[0],2),round(p[1],2)) for p in vt[::-1][::10]], (0,round(Lcf,2)))

# BACK
cb=np.array([(0.5,4.5),(0.12,5.2),(0.0,6.5),(0.05,8.0),(0.2,10.0),(0.3,14.0)])
cbs=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(cb,axis=0),axis=1))]); y14=cbs[-1]
cbtop=y14+s_dip
print('back CB: y at z14 %.3f, CB top %.2f'%(y14,cbtop))
B14=side(rho0,y14); Btop=side(rho0+slen,y14)
# side seam lower: z, halfwidth(back arc), seam 3D half-width
ss=[(14,8.0,4.5),(11,7.95,4.15),(9.5,7.85,3.8),(8.5,7.75,3.5),(7.0,7.6,3.2),(5.5,7.3,3.1),(4.3,7.0,2.95)]
pts=[B14]; prev=ss[0]
for row in ss[1:]:
    l3=math.hypot(prev[0]-row[0],prev[2]-row[2]); dxp=row[1]-pts[-1][0]
    pts.append(np.array([row[1],pts[-1][1]-math.sqrt(l3*l3-dxp*dxp)])); prev=row
print('back side points (z, flat):')
for row,p in zip(ss,pts): print('  z=%.1f (%.2f, %.2f)'%(row[0],p[0],p[1]))
Jb=pts[2]; Kb=pts[-1]
print('back lower side J->K flat %.2f ; vamp K->J %.2f'%(L(pts[2:]),np.linalg.norm(J-K)))
print('back side J->top flat %.2f ; front J->top %.2f'%(L([Jb,B14,Btop]),np.linalg.norm(Ftop-Jf)))
bbot=bez((0,0),(2.5,0),(Kb[0]-2.0,Kb[1]+0.15),Kb)
print('back bottom edge %.2f (3D feather half 7.0)'%L(bbot), [tuple(np.round(p,2)) for p in bbot[::12]])
btop=scallop(np.array([0,cbtop]),Btop)
print('back top', Btop, 'scallop len %.2f'%L(btop))
print('front top pts',[tuple(np.round(p,2)) for p in ftop[::2]])
print('back top pts',[tuple(np.round(p,2)) for p in btop[::2]])
print('front lower pts',[tuple(np.round(p,2)) for p in fl[::10]],tuple(np.round(fl[-1],2)))
# girths
for z in (14,17.25,20,25,30,32,35):
    G=G0+(G1-G0)*(z-z0)/(z1-z0); print('shaft z=%.2f barefoot %.2f G=%.2f'%(z,z-dz,G))
