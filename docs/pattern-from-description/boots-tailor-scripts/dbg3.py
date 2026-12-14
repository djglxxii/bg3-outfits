import sys
G={'__name__':'lib'}; exec(open('flat3.py').read(),G); globals().update(G)
name=sys.argv[1]
ts,LO,HI,V=build_sup(name); nr,ns,_=V.shape
# check 3D mesh sanity: row lengths, col lengths
rl=[polylen(V[i]) for i in range(nr)]
print('rows',nr,'row len min/max %.2f %.2f'%(min(rl),max(rl)))
d=np.linalg.norm(np.diff(V,axis=0),axis=2)
print('max col step %.2f at row %d col %d'%(d.max(),*np.unravel_index(d.argmax(),d.shape)))
for k in range(0,nr,max(1,nr//25)):
    print(' t %.2f lo %.3f hi %.3f rowlen %.2f  colstep(max) %.2f  P0 %s Pn %s'%(ts[k],LO[k],HI[k],rl[k],d[min(k,nr-2)].max(),np.round(V[k,0],2),np.round(V[k,-1],2)))
