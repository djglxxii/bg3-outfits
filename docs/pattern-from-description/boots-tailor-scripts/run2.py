import pickle
exec(open('flatten.py').read())
res={}
for name in ('vamp','front','back','counter'):
    ts,IV,V=build(name); nr,ns,_=V.shape
    mask=np.zeros((nr,ns),bool)
    if name=='vamp': mask[:,0]=True; side=0
    if name=='front': mask[(ts>=tT-1e-9)&(ts<=tDip+1e-9),0]=True; side=0
    if name=='back': mask[(ts>=iLH-1e-9)&(ts<=tDip+1e-9),-1]=True; side=1
    if name=='counter': mask[(ts>=iLH-1e-9),-1]=True; side=1
    X,st=flatten(V,dict(mask=mask,side=side))
    # orient: constrained line on x=0, piece at x>0
    if np.median(X[:,:,0])<0: X[:,:,0]*=-1
    res[name]=dict(ts=ts,IV=IV,V=V,X=X)
    print('%-8s strain: mean|%%| %.2f  p95 %.2f  min %.2f max %.2f'%(name,100*np.mean(np.abs(st)),100*np.percentile(np.abs(st),95),100*st.min(),100*st.max()))
pickle.dump(res,open('flat.pkl','wb'))
