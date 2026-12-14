import pickle,sys,numpy as np
class Flat:
    pass
D=pickle.load(open('flat3.pkl','rb')); F=D['FL'][sys.argv[1]]
X,V=F.X,F.V; nr,ns,_=V.shape
def pl(P): return float(np.sum(np.linalg.norm(np.diff(P,axis=0),axis=1)))
a=X[:-1,:-1];b=X[:-1,1:];c=X[1:,:-1]
cr=(b[...,0]-a[...,0])*(c[...,1]-a[...,1])-(b[...,1]-a[...,1])*(c[...,0]-a[...,0])
print('orient +%d -%d'%((cr>1e-4).sum(),(cr<-1e-4).sum()))
for k in range(0,nr,3):
    print('t %6.2f row flat %.2f 3D %.2f | col0 step flat %.2f 3D %.2f | colN step flat %.2f 3D %.2f'%(F.ts[k],pl(X[k]),pl(V[k]),
      np.linalg.norm(X[min(k+1,nr-1),0]-X[k,0]),np.linalg.norm(V[min(k+1,nr-1),0]-V[k,0]),np.linalg.norm(X[min(k+1,nr-1),-1]-X[k,-1]),np.linalg.norm(V[min(k+1,nr-1),-1]-V[k,-1])))
