import pickle
exec(open('flat2.py').read().split("if __name__=='__main__':")[0].replace("print('tK","(lambda *a:None)('tK").replace("print('counter","(lambda *a:None)('counter"))
FL=pickle.load(open('flat2.pkl','rb'))
def q(z): return ((z-32.0)/3.0)**(1/2.2)
zs=np.linspace(32,35,25)
topF=[(t_of_z(z),u_side(t_of_z(z))*q(z)) for z in zs]
topB=[(t_of_z(z),1-(1-u_side(t_of_z(z)))*q(z)) for z in zs]
VLl=[tuple(p) for p in VLt]
CTl=[tuple(p) for p in CTt]
edges={
 'vamp':[('CF',tu_line(0,tT,lambda t:0.0)),('lasting',tu_line(0,tK,lambda t:1.0,90)),('side_lower',tu_line(tK,tJ,u_side,30)),('vamp_line',VLl)],
 'front':[('vamp_line',VLl),('CF',tu_line(tT,tDip,lambda t:0.0)),('top',topF),('side',tu_line(tJ,tTop,u_side,120))],
 'back':[('lasting',tu_line(tK,iLH,lambda t:1.0,30)),('CB',tu_line(iLH,tDip,lambda t:1.0,90)),('top',topB),('side',tu_line(tK,tTop,u_side,150))],
 'counter':[('lasting',tu_line(tCtip,iLH,lambda t:1.0,40)),('CB',tu_line(iLH,tCcb,lambda t:1.0,30)),('top',CTl)]}
out={}
for p,el in edges.items():
    for n,tu in el:
        F=curve(FL[p],tu); P3=curve3(tu); out[(p,n)]=(F,P3)
        print('%-8s %-11s flat %6.2f  on-last %6.2f  ends flat %s -> %s'%(p,n,polylen(F),polylen(P3),np.round(F[0],2),np.round(F[-1],2)))
pickle.dump(out,open('edges2.pkl','wb'))
# seams split: back side at J
F,P3=out[('back','side')]
tu=tu_line(tK,tTop,u_side,150); k=np.argmin([abs(t-tJ) for t,u in tu])
print('back side lower %.2f upper %.2f'%(polylen(F[:k+1]),polylen(F[k:])))
# counter crossing on back side seam & vamp
cross=[(t,u) for t,u in CTl]; i=np.argmin([abs(u-u_side(t)) if u_side(t) is not None else 9 for t,u in cross])
tc=cross[i][0]; print('counter crosses side seam at t=%.2f z=%.2f'%(tc,S(tc,np.array([u_side(tc)]))[0][2]))
