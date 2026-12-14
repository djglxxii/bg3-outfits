import numpy as np, sys, time
VLsrc=sys.argv[1]
src=open('flat2.py').read().split("if __name__=='__main__':")[0].replace("print('tK","(lambda *a:None)('tK").replace("print('counter","(lambda *a:None)('counter")
src=src.replace("VL=np.array([(11.5,14.0),(10.6,13.6),(9.3,12.7),(8.0,11.5),(6.9,10.4),(5.9,9.5)])","VL=np.array(%s)"%VLsrc)
src=src.replace("tJ,uJ=locate((5.9,9.5))","tJ,uJ=locate(tuple(VL[-1]))")
src=src.replace("tT=t_of_z(14.0)","tT=locate(tuple(VL[0]))[0]")
exec(src)
for name in ('vamp','front'):
    t0=time.time(); ts,LO,HI,V=build_sup(name); nr,ns,_=V.shape
    mask=np.zeros((nr,ns),bool)
    if name=='vamp': mask[:,0]=True; w=dict(row=1.0,col=1.0,diag=1.0,col0=6.0,colN=1.0,side=0)
    else: mask[(ts>=tT-1e-9),0]=True; w=dict(row=1.0,col=1.0,diag=1.0,col0=6.0,colN=3.0,side=0)
    X=solve(V,mask,w,iters=60)
    m=ts<=tT+1e-9 if name=='vamp' else ts>=tT-1e-9
    print(name,'CF flat %.2f 3D %.2f'%(polylen(X[m,0]),polylen(V[m,0])),'(%.0fs)'%(time.time()-t0))
