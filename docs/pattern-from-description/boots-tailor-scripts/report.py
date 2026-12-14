import pickle
def polylen(P): return float(np.sum(np.linalg.norm(np.diff(P,axis=0),axis=1)))
exec(open('flatten.py').read().split("tK,uK=locate")[0])
exec("tK,uK=locate"+open('flatten.py').read().split("tK,uK=locate")[1].split("def scq")[0].replace("print(","(lambda *a:None)("))
import numpy as np
res=pickle.load(open('flat.pkl','rb'))
def seg(name,col,t0,t1):
    r=res[name]; ts=r['ts']; m=(ts>=t0-1e-9)&(ts<=t1+1e-9)
    return r['X'][m,col,:],r['V'][m,col,:]
def edge(name,col,t0,t1):
    F,V3=seg(name,col,t0,t1); return F,polylen(F),polylen(V3)
E={}
E['vamp.CF']=edge('vamp',0,0,tT)
E['vamp.lasting']=edge('vamp',-1,0,tK)
E['vamp.side_lower']=edge('vamp',-1,tK,tJ)
E['vamp.vamp_line']=edge('vamp',-1,tJ,tT)
E['front.vamp_line']=edge('front',0,tJ,tT)
E['front.CF']=edge('front',0,tT,tDip)
E['front.top']=edge('front',0,tDip,108)
E['front.side']=edge('front',-1,tJ,108)
E['back.side_lower']=edge('back',0,tK,tJ)
E['back.side_upper']=edge('back',0,tJ,108)
E['back.lasting']=edge('back',-1,tK,iLH)
E['back.CB']=edge('back',-1,iLH,tDip)
E['back.top']=edge('back',-1,tDip,108)
E['counter.top']=edge('counter',0,tCtip,tCcb)
E['counter.lasting']=edge('counter',-1,tCtip,iLH)
E['counter.CB']=edge('counter',-1,iLH,tCcb)
for k,(F,lf,l3) in E.items(): print('%-18s flat %6.2f   on-last %6.2f'%(k,lf,l3))
pickle.dump({k:v[0] for k,v in E.items()},open('edges.pkl','wb'))
# piece extents
for n in res:
    X=res[n]['X'].reshape(-1,2); print(n,'x %.2f..%.2f y %.2f..%.2f'%(X[:,0].min(),X[:,0].max(),X[:,1].min(),X[:,1].max()))
