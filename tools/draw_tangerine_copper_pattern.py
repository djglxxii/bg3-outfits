"""Plot the flat pattern in the style of the original Tangerine Tide pattern sheet.
Run after draft_tangerine_copper.py. One millimetre per final pixel.
"""
from pathlib import Path
import json
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'.claude/skills/bg3-outfit-blender/scripts'))
import patternlib as pl

out = ROOT/'projects/tangerine-tide/pattern/turnaround'
pat = pl.from_json(out/'skirt.json')
check = json.loads((out/'skirt-checks.json').read_bytes())
ink, muted, paper = '#142d47', '#465f70', '#fffcf6'
rust, teal, berry = '#a33f16', '#067972', '#9a2559'
S = 2
im = Image.new('RGB',(2000*S,1400*S),paper)
d = ImageDraw.Draw(im)


def pt(a):
    return tuple(np.rint(np.array(a)*S).astype(int))


def text(x,y,value,size=22,c=ink,face='segoeui',anchor='lm'):
    f=ImageFont.truetype(face+'.ttf',size*S)
    d.text(pt((x,y)),value,font=f,fill=c,anchor=anchor)


def line(points,c=ink,width=2):
    d.line([pt(q) for q in points],fill=c,width=round(S*width),joint='curve')


def rect(x,y,w,h,c):
    d.rectangle([pt((x,y)),pt((x+w,y+h))],fill=c)


def dash(points,c):
    a,b=points
    v=b-a
    for t in np.arange(0,1,.042):
        line([a+t*v,a+min(t+.021,1)*v],c,1.7)


def tag(x,y,value):
    text(x,y,value,20,muted,'segoeuib')


def panel(name,cx,y0,fill):
    p=pat.piece(name)
    xy=np.array(p.points)
    def to_screen(q):
        return (np.asarray(q)-[np.mean([xy[:,0].min(),xy[:,0].max()]),xy[:,1].max()])*[1,-1]+[cx,y0]
    q=to_screen(xy)
    d.polygon(list(map(pt,q)),fill=fill)
    if 'folds' in p.notes and p.notes['folds']:
        f=p.notes['folds']
        # Alternate the exposed faces and the two concealed return legs.
        z=[np.array([q[0],q[1]])]+[to_screen(l['line']) for l in f]
        z.append(np.array([q[p.edges['top'][0]],q[p.edges['bottom'][1]]]))
        n=0
        for j,(a,b) in enumerate(zip(z,z[1:])):
            if j%3!=1:
                d.polygon(list(map(pt,[*a,*b[::-1]])),fill='#f6c099')
            else:
                n+=1
                pos=(a[0]+b[0])*.21+(a[1]+b[1])*.29
                text(*pos,str(n),21,rust,'segoeuib','mm')
                if n==(len(p.notes['faces_top_left_to_right'])+1)//2:
                    line([pos+[0,26],pos+[0,78]],ink,1.5)
                    line([pos+[-5,34],pos+[0,26],pos+[5,34]],ink,1.5)
        for mark in f:
            a,b=to_screen(mark['line'])
            if mark['kind']=='ridge':
                line([a,b],rust,2.2)
                if name!='Back' or mark!=f[-1]:
                    line([a,a+(b-a)*20/np.linalg.norm(b-a)],ink,4)
            elif mark['kind']=='valley':
                dash((a,b),teal)
            else:
                line([a,b],'#b58563',1)
    line([*q,q[0]],ink,2)
    if 'zip' in p.edges:
        x=to_screen(p.edge_points('zip'))
        line(x,berry,5)
        a=x[-1] if p.notes['zip_edge']=='left' else x[0]
        d.ellipse([pt(a-5),pt(a+5)],fill=berry)
    if name.startswith('Lining'):
        text(cx,y0+150,'FRONT' if name.endswith('F') else 'BACK',20,teal,'segoeuib','mm')
        line([[cx,y0+175],[cx,y0+230]],teal,1.5)
        line([[cx-5,y0+183],[cx,y0+175],[cx+5,y0+183]],teal)
    if name=='Band F':
        a=to_screen(p.edge_points('top'))[::-1]
        b=to_screen(p.edge_points('bottom'))
        m=(a+b)/2
        arc=np.r_[0,np.cumsum(np.linalg.norm(np.diff(m,axis=0),axis=1))]
        t=arc[-1]/2+check['mount']['left_from_front_mm']
        def loc(u):
            return np.array([np.interp(u,arc,k) for k in m.T])
        line([loc(v) for v in np.linspace(t-50,t+50,30)],teal,7)
        a=loc(t)
        d.ellipse([pt(a-5),pt(a+5)],fill=ink)


rect(0,0,2000,146,ink)
text(58,53,'Tangerine Tide',54,paper,'georgiab')
text(60,112,'PLEATED MINI SKIRT     /     FLAT PATTERN     /     BODY TYPE 1',21,'#ffd4ab','segoeuib')
text(1940,57,'01    /    FITTING DRAFT',24,paper,'segoeuib','rm')
text(1940,108,'Sewing lines in mm   ·   No seam or hem allowances',22,'#dfebf0','segoeui','rm')
for x,title,details in [(60,'A    Front shell','7 faces     /     627 flat   −   252 in folds   =   375 at waist'),
                        (1030,'B    Back shell','9 faces     /     714 flat   −   324 in folds   =   390 at waist')]:
    text(x,196,title,32,ink,'segoeuib')
    text(x,241,details,23,muted)
panel('Front',504,291,'#ffead8')
panel('Back',1485,280,'#ffead8')
for x,c,label in [(60,rust,'Outer crease'),(393,teal,'Inner crease'),(715,berry,'150 mm zip tape'),(1110,ink,'20 mm stitched down'),(1570,'#f6c099','18 mm return leg')]:
    if c==teal:
        for a in range(0,52,14):
            line([(x+a,670),(x+a+8,670)],c,3)
    else:
        line([(x,670),(x+54,670)],c,10 if x==1570 else 4)
    text(x+72,669,label,22)
line([(60,715),(1940,715)],'#c9c8be')
text(60,763,'C    Lining',32,ink,'segoeuib')
text(60,805,'Two smooth panels   /   20 mm above the outer hem',22,muted)
panel('Lining F',335,855,'#d9eee9')
panel('Lining B',943,855,'#d9eee9')
line([(1268,750),(1268,1168)],'#c9c8be')
text(1315,763,'D    Waistband and facing',31,ink,'segoeuib')
text(1315,805,'One outer and one facing per shape',22,muted)
panel('Band F',1510,849,'#ffe3be')
panel('Band B',1510,966,'#ffe3be')
text(1723,874,'Front',23,ink,'segoeuib')
text(1723,905,'350 to 375',21,muted)
text(1723,986,'Back',23,ink,'segoeuib')
text(1723,1017,'351 to 390',21,muted)
panel('Band tab',1330,1086,'#ffe3be')
panel('Facing tab',1360,1086,'#ffe3be')
text(1390,1100,'Hook extension   /   two layers, 15 mm',21)
text(1315,1154,'Teal mark   /   left pouch mount on the outer only',21,teal,'segoeuib')
rect(0,1204,2000,196,'#f1eee5')
for x,note,value in [(60,'Finished top','701 mm'),(385,'Flat hip estimate','1,062 mm'),(720,'Finished hem','1,186 mm'),(1070,'Vertical drop','255 mm')]:
    tag(x,1252,note.upper())
    text(x,1300,value,34,ink,'segoeuib')
line([(1520,1287),(1620,1287)],ink,4)
for x in [1520,1570,1620]:
    line([(x,1278),(x,1296)],ink,3)
text(1644,1287,'100 mm scale',22)
text(60,1361,'Face up   /   Front left and back right on the sheet meet at the wearer’s right side. Press each ridge toward the next numbered face.',22,muted)
im.resize((2000,1400),Image.Resampling.LANCZOS).save(out/'skirt-pattern.png')

