"""Read worn views from the 1672 x 941 source, using refpack_trace's colour-run approach.
Run after tools/measure_tangerine_redo.py. No generation or modification of images.
"""
import json
from pathlib import Path

import numpy as np
from PIL import Image

base = Path(__file__).resolve().parents[1]/"projects/tangerine-tide"
out = base/"pattern/turnaround"
body = json.loads((out/"measurements.json").read_bytes())
source = base/"reference/source/copper-haired-adventurer-turnaround.png"
rgb = np.array(Image.open(source).convert("RGB"), dtype=int)
assert rgb.shape == (941, 1672, 3)
r, g, b = rgb.transpose(2, 0, 1)
blue = (b-r > 15) & (b-g > 5)
orange = (r-g > 36) & (g-b > 14) & (b < 95)
dark = (r < 165) & (g < 110) & (b < 85)
# x sampling column, torso centre at hip, ankle centre, shoulder and floor rows
views = dict(front=(144, 144, 126, 157, 428), right=(564, 568, 561, 157, 426),
             back=(962, 964, 944, 157, 426), left=(1356, 1370, 1372, 157, 426))
traces = {}
for name, (x, cx, ax, shoulder, floor) in views.items():
    scale = body["bones"]["Shoulder_L"][2]/(floor-shoulder)

    def height(y):
        return round(float((floor-y)*scale), 1)

    ys = np.where(blue[166:214, x-2:x+3].sum(axis=1) >= 3)[0]+166
    runs = np.split(ys, np.where(np.diff(ys)>1)[0]+1)
    bands = [[height(run[-1]+1), height(run[0])] for run in runs if len(run) >= 2]
    skirt = orange[206:264, cx-14:cx+15]
    start = np.where(skirt.sum(axis=1) >= 10)[0][0]+206
    # Shaded legs can be as dark as leather. Detect a coherent edge across
    # the garment instead of the last dark pixel. Left view includes pouch.
    def changes(lo, hi, centre, half):
        q = rgb[lo:hi, centre-half:centre+half]
        return np.abs(np.diff(q, axis=0)).mean(axis=(1, 2))

    edge = 256 + changes(255, 269, cx, 25).argmax()
    rim = 349 + np.where(changes(348, 362, ax, 15) > 12)[0][0]
    assert len(bands) == 4
    widths = {}
    for y in (218, 230, 244, 259):
        columns = np.where((orange | dark)[y, cx-50:cx+51])[0]
        widths[y] = [height(y), round(float(np.ptp(columns)+1)*scale, 1)]
    traces[name] = dict(mm_per_pixel=round(scale, 3), blue_top_to_bottom=bands,
                        waist_top=height(start), hem=height(edge),
                        boot_peak=height(rim), silhouette_height_span=widths)
# Landmark estimates in front view. Neck tip and cuffs use blue pixels.
front = traces["front"]
mm = front["mm_per_pixel"]
cuffs = np.where(blue[157, 90:200])[0]+90
front["sleeve_along_arm"] = round(float((cuffs[-1]+1-cuffs[0])*mm/2
                                         - abs(body["bones"]["Shoulder_L"][0])), 1)
front["v_outer_tip"] = round(float((428-141-np.where(blue[140:163, 144])[0][-1])*mm), 1)
front["rings_by_eye"] = [round((428-y)*mm, 1) for y in (223, 244)]
for name, view in traces.items():
    view["registration"] = views[name]
record = dict(source=source.name, units="mm, source row keys in pixels",
              registration="sample x, hip x, ankle x, shoulder y, floor y. Shoulder joint to sole scaled to HUM_F. Width includes visible accessories.",
              views=traces)
(out/"source-traces.json").write_text(json.dumps(record, indent=1)+"\\n", encoding="utf8")
for name, v in traces.items():
    print(name, v["waist_top"], v["hem"], v["boot_peak"])
print(front["sleeve_along_arm"], front["v_outer_tip"], front["rings_by_eye"])

# Width/depth comparison, body sections centred independently at each row.
svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="960" height="560" viewBox="0 0 960 560">',
       '<rect width="960" height="560" fill="#fcfaf6"/>',
       '<g font-family="Segoe UI, sans-serif" fill="#213653">']


def label(x, y, text, size=15, colour="#213653"):
    svg.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{colour}">{text}</text>')


label(35, 42, "Tangerine Tide   /   Skirt fitting", 26)
label(35, 74, "Blue shows the body. Orange shows the span of the worn skirt in the turnaround.", 17)
for centre, name, dim in [(265, "front", 1), (720, "right", 2)]:
    label(centre-75, 120, "Front width" if dim == 1 else "Side depth", 19)
    for i, (z, width) in enumerate(traces[name]["silhouette_height_span"].values()):
        tape = body["torso"][str(round(z/5)*5)][dim]
        y = 170+i*85
        label(centre-130, y-10, f"{z/10:.1f} cm above sole    {tape:.0f} / {width:.0f} mm")
        for w, colour, h in [(width, "#d87235", 22), (tape, "#234778", 14)]:
            svg.append(f'<rect x="{centre-w*.44}" y="{y-h/2+14}" width="{w*.88}" height="{h}" rx="3" fill="{colour}"/>')
label(35, 507, "The side view uses the hip without the pouch. Each span is centred independently.", 15)
label(35, 531, "The extra depth below the seat includes hanging fabric. It does not measure clearance at a single point.", 15)
svg.append('</g></svg>')
(out/"skirt-spans.svg").write_text("\n".join(svg), encoding="utf8")

