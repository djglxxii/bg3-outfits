"""Draft Might Maiden's stretch-knit upper bodice for the first MD pattern review."""

import json
import math
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "projects/might-maiden/pattern"
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import patternlib as pl


def bezier(a, b, c, d, segments=18):
    return [tuple(sum(w * p[axis] for w, p in zip(weights, (a, b, c, d))) for axis in (0, 1))
            for i in range(segments + 1)
            for t in (i / segments,)
            for weights in (((1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t ** 2, t ** 3),)]


def fit_parameter(function, wanted, low, high):
    if not function(low) <= wanted <= function(high):
        raise ValueError(f"Cannot match {wanted:.1f} mm between {function(low):.1f} and {function(high):.1f} mm")
    for _ in range(32):
        middle = (low + high) / 2
        if function(middle) < wanted:
            low = middle
        else:
            high = middle
    return (low + high) / 2


def piece(name, edges):
    points, names = [], {}
    for edge, curve in edges:
        names[edge] = (len(points), len(points) + len(curve) - 1)
        points.extend(curve[:-1])
    names = {key: (start, end % len(points)) for key, (start, end) in names.items()}
    return pl.Piece(name, points, names)


def reflect(part, name):
    n = len(part.points)
    return pl.Piece(name, [(-x, y) for x, y in reversed(part.points)],
                    {edge: (n - 1 - end, n - 1 - start) for edge, (start, end) in part.edges.items()})


def side_curve(waist, bust, arm, height):
    lower = bezier((waist, 0), (waist + 4, 44), (bust - 8, 95), (bust, 0.77 * height))
    upper = bezier(lower[-1], (bust + 3, 0.85 * height), (arm + 1, 0.94 * height), (arm, height))
    return lower + upper[1:]


def draft(data, fit, side_intake=0):
    torso = data["torso_girth_mm"]
    arm = data["arm_girth_mm"]
    shoulder = (data["shoulder_half_span_mm"] + 14, (data["shoulder_world_z_m"] - 1.200) * 1000)
    neck_half_width = torso["neckline"] * .222
    neck_side = (neck_half_width, 328)
    centre_front_top, centre_back = (0, 314), (0, 349)
    chest_w, chest_h = 87.5, 35.0
    centre_cut = 253.0
    oval = [(chest_w * math.sin(math.pi * i / 28), centre_cut + chest_h * math.cos(math.pi * i / 28))
            for i in range(29)]
    oval[0], oval[-1] = (0, centre_cut + chest_h), (0, centre_cut - chest_h)
    front_waist = (torso["waist_join"] / 4) * .978 + 3
    back_waist = (torso["waist_join"] / 4) * .978 - 3
    front_arm = torso["top_of_chest"] * .246
    back_arm = front_arm + back_waist - front_waist
    front_bust = torso["bust"] * .24 + 3 - side_intake
    front_height = 143.0
    front_side = side_curve(front_waist, front_bust, front_arm, front_height)
    back_height = front_height
    back_side = [(x + back_waist - front_waist, y) for x, y in front_side]
    front_hole = bezier(front_side[-1], (front_arm - 48, front_height + 14), (shoulder[0] - 26, 252), shoulder)
    back_hole = bezier(back_side[-1], (back_arm - 44, back_height + 14), (shoulder[0] - 24, 251), shoulder)
    front_neck = bezier(neck_side, (70, 320), (32, 314), centre_front_top)
    back_neck = bezier(neck_side, (69, 345), (32, 349), centre_back)

    front = piece("Front left", [("waist", [(0, 0), front_side[0]]), ("side", front_side),
                                ("armhole", front_hole), ("shoulder", [shoulder, neck_side]),
                                ("neck", front_neck), ("front upper", [centre_front_top, oval[0]]),
                                ("window", oval), ("front lower", [oval[-1], (0, 0)])])
    back = piece("Back left", [("waist", [(0, 0), back_side[0]]), ("side", back_side),
                              ("armhole", back_hole), ("shoulder", [shoulder, neck_side]),
                              ("neck", back_neck), ("back zip", [centre_back, (0, 0)])])

    top = (0, data["sleeve_axis_mm"] + 5)
    upper = .485 * arm["upper_arm"]
    elbow = .49 * arm["elbow"]
    cuff = .492 * arm["under_gauntlet"]

    def cap(width, height, bias):
        return bezier((width, height), (width * .65, height + 7), (width * (0.36 + bias), top[1]), top)

    # Both sides of the tube close at an equal underarm length. Allow a few
    # millimetres of stretch at the front sleeve head while sewing.
    crown_height = fit_parameter(
        lambda rise: pl.perimeter_open(cap(upper, top[1] - rise, -.02)),
        back.edge_length("armhole"), 0.5, 190,
    )
    sleeve_bottom = top[1] - crown_height
    front_cap = cap(upper, sleeve_bottom, .06)
    back_cap = cap(upper, sleeve_bottom, -.02)
    tube = bezier((cuff, 0), (elbow, .27 * sleeve_bottom), (upper - 3, .75 * sleeve_bottom), (upper, sleeve_bottom))
    sleeve = piece("Sleeve left", [("cuff", [(-cuff, 0), (cuff, 0)]), ("inner front", tube),
                                  ("cap front", front_cap), ("cap back", [(-x, y) for x, y in reversed(back_cap)]),
                                  ("inner back", [(-x, y) for x, y in reversed(tube)])])
    left_neck, rear_neck = front.edge_length("neck"), back.edge_length("neck")
    neck_runs = (0, rear_neck, rear_neck + left_neck, rear_neck + 2 * left_neck, 2 * (rear_neck + left_neck))
    collar = piece("Stand collar", [(edge, [(a, 0), (b, 0)]) for edge, a, b in zip(
        ("back left", "front left", "front right", "back right"), neck_runs, neck_runs[1:]
    )] + [("zip end right", [(neck_runs[-1], 0), (neck_runs[-1], 70)]),
          ("inside return", [(neck_runs[-1], 70), (0, 70)]), ("zip end left", [(0, 70), (0, 0)])])

    pairs = []
    for side in ("left", "right"):
        f, b, s = (f"{name} {side}" for name in ("Front", "Back", "Sleeve"))
        difference = sleeve.edge_length("cap front") - front.edge_length("armhole")
        front_fit = f"Front armhole {side}, {difference:+.1f} mm ease"
        pairs.extend([pl.Seam((f, "side"), (b, "side"), reverse=False, name=f"Side {side}"),
                      pl.Seam((f, "shoulder"), (b, "shoulder"), reverse=False, name=f"Shoulder {side}"),
                      pl.Seam((f, "armhole"), (s, "cap front"), reverse=False, name=front_fit),
                      pl.Seam((b, "armhole"), (s, "cap back"), name=f"Back armhole {side}"),
                      pl.Seam((s, "inner front"), (s, "inner back"), name=f"Sleeve underarm {side}"),
                      pl.Seam((f, "neck"), ("Stand collar", f"front {side}"), reverse=False, name=f"Front collar {side}"),
                      pl.Seam((b, "neck"), ("Stand collar", f"back {side}"), name=f"Back collar {side}")])
    for edge in ("front upper", "front lower"):
        pairs.append(pl.Seam(("Front left", edge), ("Front right", edge), name=edge.capitalize()))
    pairs.append(pl.Seam(("Back left", "back zip"), ("Back right", "back zip"), name="Centre back, closed zip for drape"))
    pairs.append(pl.Seam(("Stand collar", "zip end right"), ("Stand collar", "zip end left"),
                         name="Collar ends, closed zip for drape"))
    if abs(difference) > 5:
        raise ValueError(f"Front sleeve cap would need {difference:+.1f} mm of ease")

    # The back is viewed from behind in MD. The sleeve's outer arrangement also
    # reverses which edge faces forward. Mirror their layouts and invert the
    # applicable seam directions so the drafted endpoints keep their partners.
    mirrored_in_md = {"Back left", "Back right", "Sleeve left", "Sleeve right"}
    pairs = [pl.Seam(s.a, s.b, s.reverse ^ ((s.a[0] in mirrored_in_md) != (s.b[0] in mirrored_in_md)), s.name)
             for s in pairs]
    return pl.Pattern(f"Might Maiden • {fit.title()} upper draft", [front, reflect(back, "Back left"),
                      reflect(sleeve, "Sleeve left"), collar, reflect(front, "Front right"),
                      pl.Piece("Back right", back.points, back.edges), pl.Piece("Sleeve right", sleeve.points, sleeve.edges)], pairs,
                      {"Draft": "Body Type 1 measurements, stretch knit and set-in sleeve",
                       "Collar": "Fold to 35 mm; external edges of the inner layer are finished after drape",
                       "Chest": "175 × 70 mm initial opening; stabilise and bind the cut edge",
                       "Waist": "Marry the draped top to the Aerobics-derived brief at the fitted waist seam"})


if __name__ == "__main__":
    report = json.loads((OUT / "measurements.json").read_text(encoding="utf-8"))
    for fit, measurements in report["fit"].items():
        pattern = draft(measurements, fit)
        problems, _ = pattern.check()
        if problems:
            raise ValueError(problems)
        pl.to_json(pattern, OUT / f"{fit}-upper.json")
        pl.sheet(pattern, OUT / f"{fit}-upper.svg")
        print(f"{fit}: {len(pattern.pieces)} pieces, {len(pattern.seams)} checked seam pairs")
