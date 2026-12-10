"""Sew approved Might Maiden bodice patterns on the two local MD avatars."""

import argparse
import json
import math
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
MD_ROOT = ROOT / "reference/game/might-maiden/md"
PATTERNS = ROOT / "projects/might-maiden/pattern"
JERSEY = Path("C:/Users/Public/Documents/MarvelousDesigner/New Assets/Fabric/V2_Cut_Sew_Knit_Jersey_1.zfab")
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import mdsew
import patternlib
from draft_might_maiden_upper import draft, piece as draft_piece


ARRANGEMENTS = {
    "Front left": "Body_Front_2_L", "Front right": "Body_Front_2_R",
    "Back left": "Body_Back_2_L", "Back right": "Body_Back_2_R",
    "Sleeve left": "Arm_Outside_2_L", "Sleeve right": "Arm_Outside_2_R",
    "Stand collar": "Neck_Collar",
}


PREPARE = """
import json, os, time
import ApiTypes, pattern_api, utility_api, import_api, export_api, fabric_api

def normal(path):
    return os.path.normcase(os.path.realpath(path))

def load(path):
    option = ApiTypes.ImportZPRJOption()
    option.bAppend = False
    if not import_api.ImportZprj(path, option):
        raise RuntimeError('Could not open ' + path)

def save(path):
    export_api.ExportZPrjW(path, False)
    if not os.path.isfile(path) or not os.path.getsize(path):
        raise RuntimeError('Could not save ' + path)

def export(name):
    option = ApiTypes.ImportExportOption()
    option.bExportGarment = True
    option.bExportAvatar = False
    option.bThin = True
    option.bSingleObject = False
    option.scale = 1.0
    return export_api.ExportOBJ(OUTPUT + '/' + name + '.obj', option)

current = normal(utility_api.GetProjectFilePathW())
owned = current.startswith(normal(MD_ROOT) + os.sep)
empty = not export_api.GetAvatarCount() and not pattern_api.GetPatternCount()
dirty = utility_api.CheckZPRJForUnsavedChanges()
piece_names = [pattern_api.GetPatternPieceName(i) for i in range(pattern_api.GetPatternCount())]
own_incomplete_run = (RECOVER and owned and bool(piece_names) and all(
    name in [p[0] for p in PIECES] or name.startswith(('Stay ', 'Collar ', 'Stand collar')) for name in piece_names
))
if (dirty and not own_incomplete_run) or not (owned or empty):
    raise RuntimeError('Preserve the active Marvelous Designer project before opening Might Maiden: ' + current)
if dirty:
    save(OUTPUT + '/interrupted-' + str(time.time_ns()) + '.zprj')

load(BLANK)
avatar_options = ApiTypes.ImportExportOption()
avatar_options.ImportObjectType = 0
avatar_options.scale = 1000.0
avatar_options.axisX = 0; avatar_options.axisY = 1; avatar_options.axisZ = 2
avatar_options.bAdd = True
avatar_options.bAddArrangementPoints = True
if not import_api.ImportOBJ(AVATAR, avatar_options):
    raise RuntimeError('Could not import the fitting avatar')
arrangements = {a['ArrangementName']: int(a['ArrangementIndex']) for a in pattern_api.GetArrangementList()}
for index, (name, points, position, arrangement, orientation, offset) in enumerate(PIECES):
    pattern_api.CreatePatternWithPoints([tuple(point) for point in points])
    if pattern_api.GetPatternCount() != index + 1:
        raise RuntimeError('Could not create ' + name)
    pattern_api.SetPatternPieceName(index, name)
    pattern_api.SetPatternPiecePos(index, *position)
    pattern_api.SetArrangement(index, arrangements[arrangement])
    if orientation is not None:
        pattern_api.SetArrangementOrientation(index, orientation)
    if offset is not None:
        pattern_api.SetArrangementPosition(index, *offset)
    pattern_api.SetParticleDistanceOfPattern(index, PD)

fabric_api.AddFabric(FABRIC)
fabric_index = next(i for i in range(fabric_api.GetFabricCount(False))
                    if 'jersey' in fabric_api.GetFabricName(i).casefold())
for i in range(pattern_api.GetPatternCount()):
    fabric_api.AssignFabricToPattern(fabric_index, i, 1)

line_lengths = []
for i in range(pattern_api.GetPatternCount()):
    data = json.loads(pattern_api.GetPatternInputInformation(i))
    external = (data.get('Pattern Input Information') or data['Pattern InputInformation'])[0]
    line_lengths.append([round(line['Line length'], 2) for line in external['LineList'][1:]])
if [len(lines) for lines in line_lengths] != LINE_COUNTS:
    raise RuntimeError('Unexpected arrangement lines: ' + str(line_lengths))

def outline_data(index):
    data = json.loads(pattern_api.GetPatternInputInformation(index))
    info = (data.get('Pattern Input Information') or data['Pattern InputInformation'])[0]
    points = [(p['Point positionX'], p['Point positionY']) for p in info['PointList'][1:]]
    measures = [line['Line length'] for line in info['LineList'][1:]]
    return points, measures

def import_strip(name, path):
    index = pattern_api.GetPatternCount()
    option = ApiTypes.ImportExportOption()
    option.ImportObjectType = 2; option.scale = 1000.0; option.bAdd = True
    option.axisX = 0; option.axisY = 1; option.axisZ = 2
    option.bTrace2DPatternsUVMap = True
    import_api.ImportOBJ(path, option)
    if pattern_api.GetPatternCount() != index + 1:
        raise RuntimeError('Could not place ' + name)
    pattern_api.SetPatternPieceName(index, name)
    pattern_api.SetParticleDistanceOfPattern(index, PD)
    return (index,) + outline_data(index)

fixture_log = []
all_seams = list(SEAMS)
for name, panel, path, width in FIXTURES:
    index, points, measures = import_strip(name, path)
    pattern_api.SetPatternFreeze(index, True)
    long_edges = [j for j, length in enumerate(measures) if abs(length - width) < 8]
    if len(long_edges) != 2:
        raise RuntimeError('Did not find the two long edges of ' + name + ': ' + str(measures))
    top_line = max(long_edges, key=lambda j: (points[j][1] + points[(j + 1) % len(points)][1]) * .5)
    along = points[(top_line + 1) % len(points)][0] > points[top_line][0]
    body_index, body_line, centre_to_side = WAISTS[panel]
    all_seams.append((body_index, body_line, index, top_line, along == centre_to_side))
    fixture_log.append(dict(name=name, points=points, lengths=measures, top_line=top_line,
                            along=along, centre_to_side=centre_to_side))

collar_log = []
collar_joins = {}
for name, panel, path, width, target in COLLAR_STRIPS:
    index, points, measures = import_strip(name, path)
    fabric_api.AssignFabricToPattern(fabric_index, index, 1)
    long_edges = [j for j, length in enumerate(measures) if abs(length - width) < 10]
    short_edges = [j for j in range(len(measures)) if j not in long_edges]
    horizontal = lambda j: (points[j][1] + points[(j + 1) % len(points)][1]) * .5
    vertical = lambda j: (points[j][0] + points[(j + 1) % len(points)][0]) * .5
    if len(long_edges) != 2 or len(short_edges) != 2:
        raise RuntimeError('Could not locate the edges of ' + name + ': ' + str(measures))
    base = min(long_edges, key=horizontal)
    centre, side = sorted(short_edges, key=vertical)
    increasing = lambda j, axis: points[(j + 1) % len(points)][axis] > points[j][axis]
    fit_index, fit_line, centre_to_side = NECKS[panel]
    all_seams.append((fit_index, fit_line, index, base, increasing(base, 0) == centre_to_side))
    pattern_api.SetWidthShrinkagePercentage(index, 100 * target / measures[base])
    collar_joins[panel] = index, centre, side, increasing(centre, 1), increasing(side, 1)
    collar_log.append(dict(name=name, points=points, lengths=measures, base=base, target=target))

if collar_joins:
    for a, b, end, direction in (
        ('Front left', 'Back left', 2, 4), ('Front right', 'Back right', 2, 4),
        ('Front left', 'Front right', 1, 3), ('Back left', 'Back right', 1, 3),
    ):
        p, q = collar_joins[a], collar_joins[b]
        all_seams.append((p[0], p[end], q[0], q[end], p[direction] == q[direction]))

if TAPERED:
    path, outline, landmarks, base_length = TAPERED
    index, points, measures = import_strip('Collar stand', path)
    fabric_api.AssignFabricToPattern(fabric_index, index, 1)
    pattern_api.SetPatternStrengthen(index, True)
    # Restore the collar's developed width and height if the tracer scaled the placed piece.
    # The outline has one lower edge for each neckline panel and two centre-back zip edges.
    point_min = [min(p[axis] for p in points) for axis in (0, 1)]
    point_span = [max(p[axis] for p in points) - point_min[axis] for axis in (0, 1)]
    draft_min = [min(p[axis] for p in outline) for axis in (0, 1)]
    draft_span = [max(p[axis] for p in outline) - draft_min[axis] for axis in (0, 1)]
    scale = [draft_span[axis] / point_span[axis] for axis in (0, 1)]
    normalized = [[(p[axis] - point_min[axis]) * scale[axis] + draft_min[axis] for axis in (0, 1)] for p in points]
    def native_corner(target):
        ds = [sum((a - b)**2 for a, b in zip(q, target)) for q in normalized]
        i = min(range(len(ds)), key=ds.__getitem__)
        if ds[i] > 16:
            raise RuntimeError('Collar landmark not traced: ' + str((target, normalized)))
        return i
    corners = [native_corner(target) for target in landmarks]
    if len(set(corners)) != len(landmarks):
        raise RuntimeError('Collar landmarks collapsed when traced')
    # Tracing can promote the adjacent sample on each side of a notch to a
    # separate corner. Keep the seven sewing landmarks and remove only those
    # extra points, so every torso neckline edge has one full facing edge.
    extras = sorted(set(range(len(points))) - set(corners), reverse=True)
    for corner in extras:
        pattern_api.DeletePoint(index, corner)
    if extras:
        points, measures = outline_data(index)
        normalized = [[(p[axis] - point_min[axis]) * scale[axis] + draft_min[axis] for axis in (0, 1)] for p in points]
        corners = [native_corner(target) for target in landmarks]
    def ordered_line(start, end):
        a, b = corners[start], corners[end]
        if (a + 1) % len(points) == b:
            return a, True
        if (b + 1) % len(points) == a:
            return b, False
        raise RuntimeError('Collar edge is split: ' + str(dict(corners=corners, points=normalized, lengths=measures)))
    for k, panel in enumerate(('Back left', 'Front left', 'Front right', 'Back right')):
        line, forward = ordered_line(k, k + 1)
        fit_index, fit_line, centre_to_side = NECKS[panel]
        all_seams.append((fit_index, fit_line, index, line, (forward == (k in (0, 2))) == centre_to_side))
    a, heading_a = ordered_line(0, 5)
    b, heading_b = ordered_line(4, 6)
    all_seams.append((index, a, index, b, heading_a == heading_b))
    pattern_api.SetWidthShrinkagePercentage(index, 100 * scale[0])
    pattern_api.SetHeightShrinkagePercentage(index, 100 * scale[1])
    collar_log.append(dict(name='Collar stand', points=points, lengths=measures, landmarks=corners,
                           draft_base_mm=base_length, restore_scale=scale))

status = [pattern_api.AddSeamlinePairGroup(a, la, b, lb, True, same) for a, la, b, lb, same in all_seams]
groups = pattern_api.GetSeamlinePairGroupCount()
if groups != len(all_seams):
    raise RuntimeError('Expected ' + str(len(all_seams)) + ' sewing groups, got ' + str(groups) + ': ' + str(status))

save(OUTPUT + '/sewn.zprj')
files = {'placed': export('placed')}
timings = {}
previous = 0
utility_api.SetSimulationQuality(0, 0)
for frame in FRAMES:
    start = time.monotonic()
    utility_api.Simulate(frame - previous)
    previous = frame
    timings[str(frame)] = round(time.monotonic() - start, 2)
    files[str(frame)] = export('drape-' + str(frame))
if FRAMES:
    save(OUTPUT + '/draped.zprj')
result = dict(piece_count=pattern_api.GetPatternCount(), sewn_groups=groups, seam_status=status,
              line_lengths=line_lengths, fixtures=fixture_log, collar=collar_log, files=files, seconds=timings)
"""


def avatar_points(avatar):
    vertices, faces = [], []
    for line in avatar.read_text(encoding="ascii").splitlines():
        if line.startswith("v "):
            vertices.append(tuple(map(float, line.split()[1:])))
        elif line.startswith("f "):
            faces.append(tuple(int(i) - 1 for i in line.split()[1:]))
    return vertices, faces


def tapered_collar(pattern, directory, notch):
    """Develop one tapered stand flat, then arrange the cut on an open fitting cone."""
    sides = ("Back left", "Front left", "Front right", "Back right")
    lengths = np.array([pattern.piece(side).edge_length("neck") for side in sides])
    height, taper = 35.0, .925
    length = float(lengths.sum())
    radius = height / (1 - taper)
    bounds = np.r_[0., np.cumsum(lengths)]
    stations = np.concatenate([np.linspace(a, b, 24, endpoint=False) for a, b in zip(bounds, bounds[1:])] + [bounds[-1:]])
    alpha = (stations - length / 2) / radius
    # MD's tracer needs a corner at each seam mark. The shallow indent lies in
    # the lower seam, with the remaining two edges at the centre-back opening.
    inset = np.zeros(len(stations))
    inset[[24, 48, 72]] = notch
    bottom = np.c_[np.sin(alpha) * (radius - inset), radius - np.cos(alpha) * (radius - inset)]
    upper = np.c_[np.sin(alpha) * (radius - height), radius - np.cos(alpha) * (radius - height)]
    outline = np.concatenate((bottom, upper[::-1]))
    corners = np.vstack((bottom[::24], upper[0], upper[-1]))

    angles = np.interp(stations, bounds, np.linspace(math.pi - .09, -math.pi + .09, 5))
    z = 1.546 - .009 * np.cos(angles)
    lower_3d = np.c_[.082 * np.sin(angles), z + inset / 1000, -.025 + .070 * np.cos(angles)]
    upper_3d = np.c_[.064 * np.sin(angles), z + height / 1000, -.019 + .063 * np.cos(angles)]
    path = directory / "collar-stand-placement.obj"
    points = np.vstack((lower_3d, upper_3d))
    uv = np.vstack((bottom, upper)) / 1000
    lines = ["o Collar_stand"]
    lines.extend(f"v {x:.8f} {y:.8f} {z:.8f}" for x, y, z in points)
    lines.extend(f"vt {u:.8f} {v:.8f}" for u, v in uv)
    n = len(stations)
    for a in range(1, n):
        b, c, d = a + 1, a + 1 + n, a + n
        lines.extend((f"f {a}/{a} {c}/{c} {b}/{b}", f"f {a}/{a} {d}/{d} {c}/{c}"))
    path.write_text("\n".join(lines) + "\n", encoding="ascii")
    return path.as_posix(), outline.tolist(), corners.tolist(), length


def shaped_strips(avatar, directory, height, low, high, prefix, radii_limit, clearance):
    """Place already-cut flat strips on a convex section for MD import."""
    vertices, faces = avatar_points(avatar)
    section = patternlib.slice_points(vertices, faces, height, axis=1)
    hull = patternlib.hull(section[abs(section[:, 0]) < radii_limit])
    centre = (hull.min(axis=0) + hull.max(axis=0)) / 2
    hull -= centre
    edge = np.roll(hull, -1, axis=0) - hull

    def point(theta):
        ray = np.array((math.sin(theta), math.cos(theta)))
        cross = ray[0] * edge[:, 1] - ray[1] * edge[:, 0]
        good = abs(cross) > 1e-10
        radial = (hull[good, 0] * edge[good, 1] - hull[good, 1] * edge[good, 0]) / cross[good]
        along = (hull[good, 0] * ray[1] - hull[good, 1] * ray[0]) / cross[good]
        return centre + (max(radial[(along >= 0) & (along <= 1)]) + clearance) * ray

    fixtures = []
    for panel, start, end in (("Front left", 0, 90), ("Back left", 180, 90),
                              ("Front right", 0, -90), ("Back right", -180, -90)):
        rim = np.array([point(math.radians(theta)) for theta in np.linspace(start, end, 25)])
        arc = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(rim, axis=0), axis=1))]
        path = directory / f"{prefix.lower()}-{panel.lower().replace(' ', '-')}.obj"
        name = f"{prefix} {panel}"
        width = high - low
        lines = [f"o {name}"]
        for y in (low, high):
            lines.extend(f"v {x:.7f} {y:.7f} {z:.7f}" for x, z in rim)
        for v in (0, width):
            lines.extend(f"vt {s:.7f} {v:.7f}" for s in arc)
        n = len(rim)
        for i in range(1, n):
            a, b, c, d = i, i + 1, n + i + 1, n + i
            triangles = [(a, b, c), (a, c, d)]
            if end < start:
                triangles = [t[::-1] for t in triangles]
            lines.extend("f " + " ".join(f"{j}/{j}" for j in t) for t in triangles)
        path.write_text("\n".join(lines) + "\n", encoding="ascii")
        fixtures.append((name, panel, path.as_posix(), float(arc[-1] * 1000)))
    return fixtures


def split_sleeve_placement(pattern):
    """Cut each approved sleeve on its grain line so its halves start on opposite sides of the arm."""
    pieces, partners, top_seams = [], {}, []
    for sleeve in pattern.pieces:
        if not sleeve.name.startswith("Sleeve "):
            pieces.append(sleeve)
            continue
        cuff = sleeve.edge_points("cuff")
        for face in ("front", "back"):
            name = f"{sleeve.name} {face}"
            cap_key, inner_key = f"cap {face}", f"inner {face}"
            cap, inner = sleeve.edge_points(cap_key), sleeve.edge_points(inner_key)
            join = (0, 0)
            if cap[-1][0] == 0:
                edges = [("cuff", [join, cuff[-1]]), (inner_key, inner),
                         (cap_key, cap), ("grain", [cap[-1], join])]
            else:
                edges = [("cuff", [cuff[0], join]), ("grain", [join, cap[0]]),
                         (cap_key, cap), (inner_key, inner)]
            pieces.append(draft_piece(name, edges))
            partners[sleeve.name, cap_key] = (name, cap_key)
            partners[sleeve.name, inner_key] = (name, inner_key)
        top_seams.append(patternlib.Seam((f"{sleeve.name} front", "grain"),
                                         (f"{sleeve.name} back", "grain"), name="Sleeve placement join"))
    seams = [patternlib.Seam(partners.get(s.a, s.a), partners.get(s.b, s.b), s.reverse, s.name)
             for s in pattern.seams]
    return patternlib.Pattern(pattern.name, pieces, seams + top_seams)


def plan(pattern, collar_arrangement, place_collar, sleeve_offset, split_sleeves):
    if split_sleeves:
        pattern = split_sleeve_placement(pattern)
    native_pieces = [p for p in pattern.pieces if not (place_collar and p.name == "Stand collar")]
    order = {p.name: i for i, p in enumerate(native_pieces)}
    line_counts, pieces, lines = [], [], {}
    for i, piece in enumerate(native_pieces):
        corners = piece.corners()
        first = corners[0]
        order_on_edge = list(range(first, len(piece.points))) + list(range(first))
        for name, (start, _) in piece.edges.items():
            lines[piece.name, name] = corners.index(start)
        line_counts.append(len(corners))
        # The approved collar strip folds inward, leaving 35 mm standing. MD
        # simulates that worn outer face; the inward return follows it later.
        height_scale = .5 if piece.name == "Stand collar" else 1
        points = [(round(piece.points[j][0], 5), round(piece.points[j][1] * height_scale, 5), 0 if j in corners else 2)
                  for j in order_on_edge]
        if piece.name.startswith("Sleeve ") and split_sleeves:
            _, side, face = piece.name.split()
            arrangement = f"Arm_{face.title()}_2_{side[0].upper()}"
        else:
            arrangement = collar_arrangement if piece.name == "Stand collar" else ARRANGEMENTS[piece.name]
        offset = sleeve_offset if piece.name.startswith("Sleeve ") else None
        pieces.append((piece.name, points, (i * 320, 0), arrangement, None, offset))
    seams = [(order[s.a[0]], lines[s.a], order[s.b[0]], lines[s.b], not s.reverse)
             for s in pattern.seams if s.a[0] in order and s.b[0] in order]
    waists = {piece.name: (order[piece.name], lines[piece.name, "waist"],
                          abs(piece.edge_points("waist")[0][0]) < 1e-6)
              for piece in pattern.pieces if "waist" in piece.edges}
    necks = {piece.name: (order[piece.name], lines[piece.name, "neck"],
                          abs(piece.edge_points("neck")[0][0]) < 1e-6)
             for piece in native_pieces if "neck" in piece.edges}
    return pieces, seams, line_counts, waists, necks


def run_fit(fit, frames, particle_distance, recover, trial, anchor, collar_arrangement, place_collar, sleeve_offset,
            split_sleeves, side_intake, tapered, notch):
    avatar = MD_ROOT / fit / "avatar.obj"
    directory = avatar.parent / trial if trial else avatar.parent
    directory.mkdir(parents=True, exist_ok=True)
    if side_intake:
        measurements = json.loads((PATTERNS / "measurements.json").read_text(encoding="utf-8"))
        pattern = draft(measurements["fit"][fit], fit, side_intake)
        problems, _ = pattern.check()
        if problems:
            raise ValueError(problems)
        patternlib.to_json(pattern, directory / "pattern.json")
    else:
        pattern = patternlib.from_json(PATTERNS / f"{fit}-upper.json")
    pieces, seams, line_counts, waists, necks = plan(pattern, collar_arrangement, place_collar or tapered, sleeve_offset,
                                                   split_sleeves)
    fixtures = shaped_strips(avatar, directory, 1.200, 1.178, 1.200, "Stay", .205, .004) if anchor else []
    collar = ([(name, panel, path, width, pattern.piece(panel).edge_length("neck"))
               for name, panel, path, width in shaped_strips(avatar, directory, 1.555, 1.550, 1.585, "Collar", .08, .012)]
              if place_collar else [])
    settings = mdsew.md_vars(MD_ROOT=MD_ROOT.as_posix(), BLANK=(MD_ROOT / "blank.zprj").as_posix(),
                            AVATAR=avatar.as_posix(), OUTPUT=directory.as_posix(),
                            FABRIC=JERSEY.as_posix(), PIECES=pieces, SEAMS=seams, LINE_COUNTS=line_counts,
                            PD=particle_distance, FRAMES=frames, RECOVER=recover, FIXTURES=fixtures, WAISTS=waists,
                            COLLAR_STRIPS=collar, NECKS=necks,
                            TAPERED=tapered_collar(pattern, directory, notch) if tapered else None)
    result = mdsew.md(settings + PREPARE, timeout=300)
    (directory / "md-run.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    if result.get("error"):
        raise RuntimeError(result["error"])
    run = result["result"]
    print(f"OUT {fit}: {run['sewn_groups']} sewings; frame steps {run['seconds']}; {directory}", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fit", choices=("standard", "fuller", "both"))
    parser.add_argument("--frames", default="100,300,600", help="comma-separated frame checkpoints, empty to place only")
    parser.add_argument("--particle-distance", type=float, default=8)
    parser.add_argument("--recover", action="store_true", help="preserve and close an interrupted Might Maiden trial")
    parser.add_argument("--anchor", action="store_true", help="hold the bodice at its lower shell seam while draping")
    parser.add_argument("--collar-arrangement", default="Neck_Front", choices=("Neck_Front", "Neck_Collar"))
    parser.add_argument("--place-collar", action="store_true", help="arrange the folded collar in four sewn sections")
    parser.add_argument("--tapered-collar", action="store_true", help="arrange one continuous tapered stand collar")
    parser.add_argument("--collar-notch", type=float, default=1.4, help="millimetres at the three neckline seam marks")
    parser.add_argument("--sleeve-offset", type=int, nargs=3, metavar=("X", "Y", "Z"),
                        help="native MD curved arrangement offsets for the sleeves")
    parser.add_argument("--split-sleeves", action="store_true", help="test native two-sided placement of the sleeve")
    parser.add_argument("--side-intake", type=float, nargs=2, metavar=("STANDARD", "FULLER"), default=(0, 0),
                        help="take in fullness at each torso side seam in mm for a fitting trial")
    parser.add_argument("--trial", default="", help="write to a separate trial folder for each fit")
    options = parser.parse_args()
    frames = [int(n) for n in options.frames.split(",") if n]
    if frames != sorted(set(frames)) or any(n < 1 for n in frames):
        parser.error("frame checkpoints must be increasing positive integers")
    if options.trial and (Path(options.trial).name != options.trial or not options.trial.startswith("run-")):
        parser.error("a trial is a single folder name starting with run-")
    if options.place_collar and options.tapered_collar:
        parser.error("choose only one collar placement route")
    for fit in (("standard", "fuller") if options.fit == "both" else (options.fit,)):
        run_fit(fit, frames, options.particle_distance, options.recover, options.trial, options.anchor,
                options.collar_arrangement, options.place_collar, options.sleeve_offset, options.split_sleeves,
                options.side_intake[fit == "fuller"], options.tapered_collar, options.collar_notch)
