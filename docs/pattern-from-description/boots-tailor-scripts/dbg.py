import numpy as np
exec(open('flat2.py').read().split("if __name__=='__main__':")[0].replace("print(","(lambda *a,**k:None)("))
ts,LO,HI,V=build_sup('vamp'); nr,ns,_=V.shape
print('rows',nr,'CF 3D len',polylen(V[:,0]),'col last',polylen(V[:,-1]))
# check col0 3D points are on CF (y=0)
print('max |y| col0',np.abs(V[:,0,1]).max())
d=np.linalg.norm(np.diff(V[:,0],axis=0),axis=1); print('CF seg min/max',d.min(),d.max())
import pickle
F=pickle.load(open('flat2.pkl','rb'))['vamp']; X=F.X
idx=np.arange(nr*ns).reshape(nr,ns)
def st(a,b):
    P3=V.reshape(-1,3); P2=X.reshape(-1,2); L0=np.linalg.norm(P3[a]-P3[b],axis=1); l=np.linalg.norm(P2[a]-P2[b],axis=1); return L0,l
for name,(a,b) in {'rows':(idx[:,:-1].ravel(),idx[:,1:].ravel()),'cols':(idx[:-1,1:-1].ravel(),idx[1:,1:-1].ravel()),'CF':(idx[:-1,0],idx[1:,0]),'feather':(idx[:-1,-1],idx[1:,-1])}.items():
    L0,l=st(a,b); print(name,'sum3D %.2f sumflat %.2f'%(L0.sum(),l.sum()))
# angle check: in 3D, angle between CF tangent and first row segment at a few rows
for k in (10,30,50):
    t3=V[k+1,0]-V[k-1,0]; r3=V[k,1]-V[k,0]
    t2=X[k+1,0]-X[k-1,0]; r2=X[k,1]-X[k,0]
    a3=np.degrees(np.arccos(np.dot(t3,r3)/np.linalg.norm(t3)/np.linalg.norm(r3))); a2=np.degrees(np.arccos(np.dot(t2,r2)/np.linalg.norm(t2)/np.linalg.norm(r2)))
    print('row',k,'angle CF-row 3D %.1f flat %.1f'%(a3,a2))
