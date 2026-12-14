import pickle
exec(open('flat2.py').read().split("if __name__=='__main__':")[0].replace("print('tK","(lambda *a:None)('tK").replace("print('counter","(lambda *a:None)('counter"))
FL=pickle.load(open('flat2.pkl','rb'))
def rowlen_flat(F,t):
    lo=F.LO; i=int(np.argmin(np.abs(F.ts-t))); return polylen(F.X[i]),polylen(F.V[i]),F.ts[i]
def zt_(z): return t_of_z(z)
print('girths (3D model = finished inside) and from flats')
for z in (14.0,17.25,20.0,25.0,30.0,32.0,35.0):
    t=t_of_z(z); us=u_side(t)
    a=polylen(S(t,np.linspace(0,us,200))); b=polylen(S(t,np.linspace(us,1,200)))
    fF=FL['front'].at; 
    # flat: map row via Flat.at
    pf=np.array([FL['front'].at(t,u) for u in np.linspace(0,us,80)]); pb=np.array([FL['back'].at(t,u) for u in np.linspace(us,1,80)])
    print(' z=%.2f (barefoot %.2f): 3D girth %.2f [front half %.2f back half %.2f]  flat girth %.2f'%(z,z-3.45,2*(a+b),a,b,2*(polylen(pf)+polylen(pb))))
for lab,i in (('ball x=18.3',[k for k,r in enumerate(rows) if r['tag']=='fore' and abs(r['x']-18.3)<0.05][0]),('instep x=14.6',[k for k,r in enumerate(rows) if r['tag']=='fore' and abs(r['x']-14.6)<0.01][0]),('long heel',iLH)):
    r=rows[i]; up=polylen(GRID[i]); 
    pv=np.array([FL['vamp'].at(i,u) for u in np.linspace(0,1,80)]) if i<=tK else None
    print(' %s: 3D girth %.2f (upper half %.2f, bottom %.2f) flat upper half %s; max half-width %.2f'%(lab,r['G'],up,2*r['wb'],'%.2f'%polylen(pv) if pv is not None else '-',GRID[i][:,1].max()))
# long heel flat: vamp part + back part along LH row
i=iLH; us=u_side(i)
pv=np.array([FL['vamp'].at(i,u) for u in np.linspace(0,us,80)]); pb=np.array([FL['back'].at(i,u) for u in np.linspace(us,1,80)])
print(' long heel flat: 2*(%.2f+%.2f)=%.2f'%(polylen(pv),polylen(pb),2*(polylen(pv)+polylen(pb))))
# counter crossing distance along back side from K
tc=49.52; uc=u_side(tc)
tu=tu_line(tK,tc,u_side,60); print('counter top meets side seam %.2f along seam from K (3D %.2f)'%(polylen(curve(FL['back'],tu)),polylen(curve3(tu))))
tu=tu_line(tK,tJ,u_side,60); print('J notch %.2f from K on back (3D %.2f)'%(polylen(curve(FL['back'],tu)),polylen(curve3(tu))))
# counter tip along vamp lasting from K
tu=tu_line(tCtip,tK,lambda t:1.0,60); print('counter tip on vamp lasting edge %.2f fwd of K (flat), 3D %.2f'%(polylen(curve(FL['vamp'],tu)),polylen(curve3(tu))))
# points: K and J flat on each piece
for p in ('vamp','back'):
    print(p,'K',np.round(FL[p].at(tK,uK),2),'J',np.round(FL[p].at(tJ,uJ),2))
print('front J',np.round(FL['front'].at(tJ,uJ),2))
# toe puff: vamp CF at 6.5 from toe -> t
cf=np.array([FL['vamp'].at(t,0.0) for t in np.linspace(0,tT,400)]); 
# insole developed length, welt length
xs=np.linspace(0.5,26.5,2000); zz=zb(xs); print('insole developed length %.2f'%polylen(np.c_[xs,zz]))
w=wb(xs); m=xs>=7.2; P=np.c_[xs[m],w[m],zz[m]]; print('feather breast->toe one side %.2f'%polylen(P))
m=xs<=7.2; P=np.c_[xs[m],w[m],zz[m]]; print('feather heel back->breast one side %.2f'%polylen(P))
print('zb at 7.2 %.2f; wb at 7.2 %.2f'%(zb(7.2),wb(7.2)))
for x in (0.5,0.7,1.3,2.3,3.5,5.0,7.2,10,12.3,14.6,16,17.6,19.5,21,22.5,23.5,24.8,25.5,26.1,26.35,26.5): print('  x %.1f wb %.2f zb %.2f'%(x,wb(x),zb(x)))
