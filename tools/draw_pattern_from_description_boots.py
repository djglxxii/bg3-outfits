"""Draw the tailor's flat boot pieces (docs/pattern-from-description/boots-pattern.md) to scale, as a PNG."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont
V=[(0,0.1),(1.2,0.0),(2.7,0.6),(4.0,1.4),(5.1,2.6),(5.9,4.0),(6.5,5.5),(6.9,7.0),(7.2,8.6),(7.6,10.1),(7.8,11.7),(8.0,13.3),(8.4,14.8),(8.9,16.2),(9.7,17.6),(10.7,18.9),(9.6,19.7),(8.7,20.6),(8.2,21.3),(7.3,22.6),(5.8,22.8),(4.3,23.2),(2.7,23.3),(1.2,22.6),(0,21.8)]
F=[(0,5.0),(1.5,4.8),(3.0,4.3),(4.4,3.5),(5.5,2.4),(6.4,1.2),(7.4,0),(7.6,1.6),(7.8,3.2),(8.1,6.4),(8.4,9.6),(8.6,12.8),(8.9,16.0),(9.2,19.2),(9.4,22.4),(9.7,25.7),(8.2,24.9),(6.6,24.2),(5.0,23.7),(3.4,23.3),(1.7,23.1),(0,23.0)]
B=[(0,0.6),(1.7,0.8),(3.4,0.9),(5.1,0.7),(6.1,0),(6.6,1.5),(7.0,2.7),(7.6,4.0),(7.8,5.5),(8.0,7.1),(8.1,8.7),(8.3,11.8),(8.5,15.0),(8.7,18.2),(9.0,21.3),(9.2,24.5),(9.5,27.6),(9.8,30.8),(8.3,30.0),(6.7,29.3),(5.1,28.8),(3.4,28.4),(1.7,28.2),(0,28.2)]
C=[(0,3.7),(1.6,3.8),(3.2,3.9),(4.7,3.7),(6.1,2.9),(7.4,2.0),(8.7,1.1),(9.9,0),(9.6,1.5),(9.1,3.0),(8.5,4.5),(7.8,5.9),(6.9,7.2),(5.8,8.4),(4.6,9.3),(3.1,9.8),(1.6,10.2),(0,10.2)]
xs=[0.5,0.7,1.3,2.3,3.5,5.0,7.2,10.0,12.3,14.6,16.0,17.6,19.5,21.0,22.5,23.5,24.8,25.5,26.1,26.4,26.5]
ws=[0,1.2,2.0,2.6,2.8,2.83,2.76,2.65,2.7,2.95,3.3,3.75,3.8,3.7,3.43,3.25,2.75,2.23,1.5,0.9,0]
S=list(zip(ws,xs)); R=[(0,0),(1.1,0),(1.1,15),(0,15)]
k=18; W,H=2000,780; im=Image.new("RGB",(W,H),"white"); d=ImageDraw.Draw(im)
f=ImageFont.truetype("arial.ttf",19); fb=ImageFont.truetype("arialbd.ttf",24)
d.text((W/2,24),"Western boot, Body Type 1: the tailor's flat pieces (finished size, one boot)",font=fb,fill="black",anchor="mm")
base=H-140; ox=40
for name,P,note in [("Vamp",V,"toe at the bottom"),("Shaft front",F,"vamp seam at the bottom"),("Shaft back",B,"heel at the bottom"),("Outside counter",C,"laid over the heel"),("Insole",S,"heel at the bottom"),("Pull strap x2",R,"")]:
    P=np.array(P,float); w=P[:,0].max(); cx=ox+w*k
    full=np.vstack([P,np.c_[-P[::-1,0],P[::-1,1]]])
    d.polygon([(cx+x*k,base-y*k) for x,y in full],fill="#d9b98a",outline="#4a2f14",width=3)
    for y in np.arange(P[:,1].min(),P[:,1].max(),0.8): d.line([(cx,base-y*k),(cx,base-(y+0.4)*k)],fill="#4a2f14",width=1)
    d.multiline_text((cx,base+16),f"{name}\n{2*w:.1f} x {np.ptp(P[:,1]):.1f} cm\n{note}",font=f,fill="black",anchor="ma",align="center")
    ox+=2*w*k+60
d.line([(40,H-22),(40+10*k,H-22)],fill="black",width=4); d.text((40+10*k+10,H-22),"10 cm",font=f,fill="black",anchor="lm")
im.save("docs/pattern-from-description/boots-pattern.png")
