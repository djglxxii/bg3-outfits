import pickle
exec(open('flat2.py').read().split("if __name__=='__main__':")[0].replace("print('tK","(lambda *a:None)('tK").replace("print('counter","(lambda *a:None)('counter"))
FL=pickle.load(open('flat2.pkl','rb')); ED=pickle.load(open('edges2.pkl','rb'))
# fold check
for n,F in FL.items():
    X=F.X; a=X[:-1,:-1];b=X[:-1,1:];c=X[1:,:-1]
    cr=(b[...,0]-a[...,0])*(c[...,1]-a[...,1])-(b[...,1]-a[...,1])*(c[...,0]-a[...,0])
    big=np.abs(cr)>1e-3
    print(n,'tri orientation +:%d -:%d'%((cr[big]>0).sum(),(cr[big]<0).sum()))
def rs(P,step=1.6):
    P=np.asarray(P); s=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))])
    n=max(2,int(round(s[-1]/step))+1); ss=np.linspace(0,s[-1],n)
    return np.c_[np.interp(ss,s,P[:,0]),np.interp(ss,s,P[:,1])]
def fmt(P): return ' '.join('(%.1f, %.1f)'%(x+0.0,y+0.0) for x,y in P)
shift={'vamp':0.0}
for piece,order in {'vamp':[('CF',0),('lasting',0),('side_lower',0),('vamp_line',0)],
                    'front':[('CF',0),('top',0),('side',1),('vamp_line',0)],
                    'back':[('CB',0),('top',0),('side',1),('lasting',0)],
                    'counter':[('CB',0),('top',1),('lasting',0)]}.items():
    allp=np.vstack([ED[(piece,n)][0] for n,_ in order]); y0=allp[:,1].min()
    print('==',piece,'(y shifted by %.2f)'%-y0)
    for n,rev in order:
        P=ED[(piece,n)][0].copy(); P[:,1]-=y0
        if rev: P=P[::-1]
        print(' %-10s len %.2f : %s'%(n,polylen(P),fmt(rs(P))))
