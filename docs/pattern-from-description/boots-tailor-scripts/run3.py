import pickle,time
exec(open('flatten.py').read())
res={}
for name in ('vamp','front','back','counter'):
    t0=time.time()
    ts,IV,V=build(name,ns=21); nr,ns,_=V.shape
    mask=np.zeros((nr,ns),bool)
    if name=='vamp': mask[:,0]=True; side=0
    if name=='front': mask[(ts>=tT-1e-9)&(ts<=tDip+1e-9),0]=True; side=0
    if name=='back': mask[(ts>=iLH-1e-9)&(ts<=tDip+1e-9),-1]=True; side=1
    if name=='counter': mask[(ts>=iLH-1e-9),-1]=True; side=1
    X,st=flatten_lm(V,dict(mask=mask,side=side))
    if np.median(X[:,:,0])<0: X[:,:,0]*=-1
    res[name]=dict(ts=ts,IV=IV,V=V,X=X)
    print('%-8s n=%d strain: mean|%%| %.2f p95 %.2f min %.1f max %.1f  (%.0fs)'%(name,nr*ns,100*np.mean(np.abs(st)),100*np.percentile(np.abs(st),95),100*st.min(),100*st.max(),time.time()-t0))
pickle.dump(res,open('flat.pkl','wb'))
