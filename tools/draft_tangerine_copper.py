"""Tangerine Tide copper skirt, flat draft 01. Run python tools/draft_tangerine_copper.py.
Patternlib seam lines in mm. Nothing is sewn, simulated or written to the workbench.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import patternlib as pl

BASE = ROOT / "projects/tangerine-tide"
OUT = BASE / "pattern/turnaround"
SPEC = json.loads((BASE / "reference/pack/pieces.json").read_bytes())
BODY = json.loads((OUT / "measurements.json").read_bytes())["torso"]
SECTION = json.loads((BASE / "pattern/body-sections.json").read_bytes())
P = SPEC["pieces"]
S = SPEC["stations"]
WAIST = P["waist"]["targets"]
SK = P["skirt"]["targets"]
DEPTH = SK["return_depth_mm"]
ZIP = P["closure"]["targets"]["teeth_mm"]
TOP, BASELINE = WAIST["top_inside_mm"], WAIST["bottom_inside_mm"]
DROP = SK["drop_below_band_mm"]
HIP = max(v[0] for k, v in BODY.items() if 900 <= int(k) <= 1100)
HEM = HIP + SK["hip_ease_mm"] + SK["hem_extra_over_hip_line_mm"]
LENGTH = math.hypot(DROP, (HEM-BASELINE)/(2*math.pi))
LIN_DROP = P["lining"]["targets"]["drop_mm"]
LIN_HIP = HIP + P["lining"]["targets"]["hip_ease_mm"]
LIN_HEM = LIN_HIP + P["lining"]["targets"]["hem_extra_over_hip_line_mm"]
# True the left and right ends alike. Body section half-width grows under the band.
band_z = np.arange(S["waistband"][1], S["waistband"][0]-.01, -.5)
half = [SECTION["width_x_mm"][SECTION["z_cm"].index(z)]/2 for z in band_z]
BAND = round(float(np.hypot(np.diff(half), 5).sum()), 2)


def mount():
    """Centre of the approved test bridge, projected to the nearest body-tape arc."""
    blob = (BASE.parent/"tangerine-tide-pouch-test/art/mesh/HUM_F.glb").read_bytes()
    size = int.from_bytes(blob[12:16], "little")
    g = json.loads(blob[20:20+size])
    mesh = next(m for m in g["meshes"] if m["name"].endswith("_Mount"))
    a = g["accessors"][mesh["primitives"][0]["attributes"]["POSITION"]]
    v = g["bufferViews"][a["bufferView"]]
    assert a["componentType"] == 5126 and v.get("byteStride", 12) == 12
    offset = 28+size+v.get("byteOffset", 0)+a.get("byteOffset", 0)
    q = np.frombuffer(blob, "<f4", a["count"]*3, offset).reshape(-1, 3)
    centre = (q.min(0)+q.max(0))*500
    radii = SECTION["r_mm"][SECTION["z_cm"].index(116.5)]
    angles = np.radians(SECTION["t_deg"])
    ring = np.c_[np.sin(angles), np.cos(angles)]*np.array(radii)[:, None]
    ring += np.array(SECTION["c0_m"])*1000
    i = np.linalg.norm(ring-[centre[0], -centre[2]], axis=1).argmin()
    dist = pl.perimeter_open(ring[:i+1])
    return dict(test_centre_xyz_mm=centre.astype(float).round(2).tolist(),
                left_from_front_mm=round(dist*733/pl.perimeter(ring), 1))


MOUNT = mount()


def radial(a):
    return np.array([math.sin(a), -math.cos(a)])


def tangent(a):
    return np.array([math.cos(a), math.sin(a)])


def piece(name, top, bottom, left, right, notes, grain=(0, 1)):
    """Boundary from top left down, right across hem, up to waist, then back."""
    pts, edges = [], {}
    # The zip zone is a separate named edge, never a full closed side seam.
    def split(run):
        delta = np.linalg.norm(np.diff(run,axis=0),axis=1)
        arc = np.r_[0,np.cumsum(delta)]
        j = int(np.searchsorted(arc, ZIP))
        q = run[j-1]+(run[j]-run[j-1])*(ZIP-arc[j-1])/delta[j-1]
        return run[:j]+[q]+run[j:],j
    zedge = notes.get("zip_edge")
    if zedge == 'left':
        left,zi = split(left)
    elif zedge == 'right':
        right,zi = split(right)
    for key, run in [('left',left), ('bottom',bottom), ('right',right[::-1]), ('top',top[::-1])]:
        if pts:
            assert np.linalg.norm(prev-run[0]) < .0001
        i = len(pts)
        pts.extend(run[:-1])
        edges[key] = (i,len(pts))
        prev = run[-1]
    if zedge:
        i,j = edges[zedge]
        if zedge=='left':
            edges['zip'] = (i,i+zi)
            edges[zedge] = (i+zi,j)
        else:
            edges['zip'] = (j-zi,j)
            edges[zedge] = (i,j-zi)
    assert np.linalg.norm(prev-pts[0]) < .0001
    edges["top"] = (edges["top"][0], 0)
    return pl.Piece(name, pts, edges, grain, notes)


def fan(name, upper, lower, length, n=0):
    """Open a sector at each radial crease by two parallel 18 mm legs.
    A half intake at each end puts the side seam in a valley. No fold is a cut.
    """
    angle = (lower-upper)/length
    inner = upper/angle
    count = n or 1
    top, hem, lines, faces = [], [], [], []
    shift = np.zeros(2)

    def edge(a):
        return inner*radial(a)+shift, (inner+length)*radial(a)+shift

    def mark(kind, a):
        x,y = edge(a)
        lines.append(dict(kind=kind, line=[x.tolist(),y.tolist()]))

    def leg(a):
        nonlocal shift
        shift += DEPTH*tangent(a)
        x,y = edge(a)
        top.append(x)
        hem.append(y)

    for i in range(count):
        a, b = angle*(i/count-.5), angle*((i+1)/count-.5)
        if not i:
            x,y = edge(a)
            top.append(x)
            hem.append(y)
        if n:
            leg(a)
            mark('placement', a)
        start = len(top)-1
        for t in np.linspace(a,b,12 if n else 65)[1:]:
            x,y = edge(t)
            top.append(x)
            hem.append(y)
        faces.append([start,len(top)-1])
        if n:
            mark('ridge', b)
            leg(b)
            if i+1 < count:
                mark('valley', b)
    info = dict(finished_top_mm=upper, finished_bottom_mm=lower, folds=lines,
                faces_top_left_to_right=faces, returns_mm=n*2*DEPTH,
                slant_mm=length, panel_count=1)
    if n:
        info.update(zip_edge='left' if name=='Front' else 'right',
                    zip_stop_mm=ZIP, stitch_down_mm=20, crease_direction='toward increasing face index')
        # Distances run left to right on the sheet. Each face lands on its own
        # band interval. Both hidden legs stack at a crease, never gather them.
        info['waist_map_mm'] = [
            dict(face=i+1, raw=[DEPTH+i*(upper/n+2*DEPTH), DEPTH+i*(upper/n+2*DEPTH)+upper/n],
                 folded=[i*upper/n,(i+1)*upper/n]) for i in range(n)]
        info['free_ridge_at_zip'] = n if name=='Back' else 0
    return piece(name, top, hem, [top[0],hem[0]], [top[-1],hem[-1]], info,
                 grain=(0,1) if n else (1,0))


def lining_girth(d):
    # Tangent-continuous shaping through high hip. A straight taper cuts through the body.
    slope = (HEM-BASELINE)/DROP
    if d <= 20:
        return BASELINE+slope*d
    knots = [20, 60, 120, 150, 180, LIN_DROP]
    values = [BASELINE+20*slope, 871, 969, 1002, LIN_HIP, LIN_HEM]
    slopes = [slope, 1.75, 1.48, .72, .93, 2.1]
    i = min(len(knots)-2, int(np.searchsorted(knots[1:], d)))
    h = knots[i+1]-knots[i]
    u = (d-knots[i])/h
    return ((1-u)**2*((1+2*u)*values[i]+u*h*slopes[i])
            + u*u*((3-2*u)*values[i+1]+(u-1)*h*slopes[i+1]))


def lining(name, waist):
    # A flared block with the hip shaped into each side, mirrored across grain.
    slant = math.hypot(LIN_DROP,(LIN_HEM-BASELINE)/(2*math.pi))
    a = (LIN_HEM-BASELINE)/2/slant
    r = waist/a

    def arc(d):
        radius = r+slant*d/LIN_DROP
        width = waist+(lining_girth(d)-BASELINE)/2
        return [radius*radial(t) for t in np.linspace(-width/2/radius,width/2/radius,65)]

    rows = [arc(y) for y in range(0,LIN_DROP+1,5)]
    return piece(name, rows[0],rows[-1], [q[0] for q in rows], [q[-1] for q in rows],
                 dict(zip_edge='left' if name=='Lining F' else 'right',
                      zip_stop_mm=ZIP, finished_drop_mm=LIN_DROP, free_hem=True))


def draft():
    # 369 mm and 344 mm front body arcs at lower/upper band edges, plus ease.
    pieces, seams = [], []
    for label,letter,waist,top in [('Front','F',375,350),('Back','B',BASELINE-375,TOP-350)]:
        n = P['skirt']['count'][label.lower()+'_pleats']
        shell = fan(label,waist,waist*HEM/BASELINE,LENGTH,n)
        pieces.append(shell)
        band = fan('Band '+letter,top,waist,BAND)
        facing = fan('Facing '+letter,top,waist,BAND)
        liner = lining('Lining '+letter,waist)
        pieces.extend([band,facing,liner])
        if letter == 'F':
            band.notes['mount'] = MOUNT
        seams.extend([pl.Seam((shell.name,'top'),(band.name,'bottom'),name=letter+' gather by knife folds'),
                      pl.Seam((facing.name,'top'),(band.name,'top'),name=letter+' top turn'),
                      pl.Seam((liner.name,'top'),(facing.name,'bottom'),name=letter+' inner seam')])
    for front,back in [('Front','Back'),('Lining F','Lining B'),('Band F','Band B'),('Facing F','Facing B')]:
        seams.append(pl.Seam((front,'right'),(back,'left'),name=front+' wearer left'))
        if front in ('Front','Lining F'):
            seams.append(pl.Seam((front,'left'),(back,'right'),name=front+' below zip'))
    for panel, lining_name in [('Front','Lining F'), ('Back','Lining B')]:
        seams.append(pl.Seam((panel,'zip'),(lining_name,'zip'),reverse=False,name=panel+' zip tape'))
    # Two layers to the 15 mm front extension. Its root is sewn to the open right band ends.
    for face in ['Band','Facing']:
        tab=pl.band(face+' tab',WAIST['overlap_mm'],BAND)
        pieces.append(tab)
        seams.append(pl.Seam((tab.name,'right'),(face+' F','left'),name=face+' tab root'))
    for k in ('top','bottom','left'):
        seams.append(pl.Seam(('Band tab',k),('Facing tab',k),name='Tab '+k))
    seams.append(pl.Seam(('Band B','right'),('Facing B','right'),name='Rear right finish'))
    return pl.Pattern('Tangerine Tide / copper skirt 01',pieces,seams,dict(
        units='Millimetres at sewing lines. No cut allowances.',
        folds='Internal folds only. Close the returns before joining the 765 mm waist.',
        sides='Front left on sheet = wearer right. Back right on sheet = wearer right.',
        zip='First 150 mm of right seam open for zip. Hook tab above. Keep teeth free.',
        hem='Turn outer hem 12 mm, inner 6 mm. Add turnings for physical cutting.'))


def validate(pat):
    problems,rows=pat.check()
    for s,row in zip(pat.seams,rows):
        p=pat.piece(s.a[0])
        take=p.notes['returns_mm'] if 'knife' in s.name else 0
        error=p.edge_length(s.a[1])-take-pat.piece(s.b[0]).edge_length(s.b[1])
        row.update(intake_mm=take,after_folding_mm=round(error,3))
        assert abs(error)<.1, row
    assert not problems,problems
    for name in ['Front','Back']:
        p=pat.piece(name)
        for l in p.notes['folds']:
            assert abs(pl.perimeter_open(l['line'])-LENGTH)<.001
        top=p.edge_points('top')[::-1]
        for (i,j), span in zip(p.notes['faces_top_left_to_right'],p.notes['waist_map_mm'],strict=True):
            assert abs(pl.perimeter_open(top[i:j+1])-np.diff(span['folded'])[0])<.01
            assert abs(pl.perimeter_open(top[:i+1])-span['raw'][0])<.01
        assert abs(p.edge_length('zip')-ZIP)<.01
    # Check the lining against every 5 mm body sample.
    table=[]
    for d in range(0,LIN_DROP+1,5):
        body=BODY[str(1150-d)][0]
        lining=lining_girth(d)
        outer=BASELINE+(HEM-BASELINE)*d/DROP
        table.append(dict(drop=d,body=body,lining=round(lining,2),pressed=round(outer,2),
                          release_per_fold=round(max(0,lining+8*min(1,max(0,(d-20)/30))-outer)/16,2)))
        assert lining>body and (d>20 or abs(lining-outer)<.001)
    return dict(seams=rows, sections_mm=table, mount=MOUNT,band_seam_mm=BAND,
                max_mismatch_mm=max(abs(x['after_folding_mm']) for x in rows),
                pleat_intake_mm=sum(x['intake_mm'] for x in rows),
                projected_hip_mm=table[36]['pressed'], min_lining_ease_mm=round(min(
                x['lining']-x['body'] for x in table),2))


if __name__=='__main__':
    pat=draft()
    pl.to_json(pat,OUT/'skirt.json')
    check=validate(pl.from_json(OUT/'skirt.json'))
    pl.sheet(pat,OUT/'seams.svg',title='Copper skirt 01 / raw edge lengths before folding (mm)')
    (OUT/'skirt-checks.json').write_text(json.dumps(check,indent=1)+'\n',encoding='utf8')
    print({k:v for k,v in check.items() if k not in ('sections_mm','seams')})
    for q in check['seams']:print(q)

