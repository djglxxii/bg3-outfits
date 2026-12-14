import pickle,numpy as np
exec(open('flat2.py').read().split("if __name__=='__main__':")[0].replace("print(","(lambda *a,**k:None)("))
FL=pickle.load(open('flat2.pkl','rb')); F=FL['vamp']
def pl(P): return float(np.sum(np.linalg.norm(np.diff(P,axis=0),axis=1)))
cf3=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(F.V[:,0],axis=0),axis=1))])
for k in range(0,len(F.ts),6):
    print('t %6.2f  CF y flat %6.2f  3D %6.2f   row flat %6.2f 3D %6.2f  rowend flat %s'%(F.ts[k],F.X[k,0,1],cf3[k],pl(F.X[k]),pl(F.V[k]),np.round(F.X[k,-1],2)))
