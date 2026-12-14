exec(open('flatten.py').read())
for name in ('vamp','front','back','counter'):
    ts,IV,V=build(name)
    print(name,'rows',len(ts),'t range %.2f-%.2f'%(ts[0],ts[-1]))
