import pickle,numpy as np
res=pickle.load(open('flat.pkl','rb'))
def pl(P): return float(np.sum(np.linalg.norm(np.diff(P,axis=0),axis=1)))
for n in ('front','vamp','back'):
    r=res[n]; print(n)
    for k in range(0,len(r['ts']),max(1,len(r['ts'])//14)):
        print('  t=%6.2f row flat %6.2f 3D %6.2f   col0 x %.2f'%(r['ts'][k],pl(r['X'][k]),pl(r['V'][k]),r['X'][k,0,0]))
    # vertical columns
    for c in (0,10,20):
        print('  col %d flat %.2f 3D %.2f'%(c,pl(r['X'][:,c]),pl(r['V'][:,c])))
