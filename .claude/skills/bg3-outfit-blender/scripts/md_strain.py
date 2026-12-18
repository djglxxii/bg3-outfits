"""How far each piece of a Marvelous Designer drape is stretched against its flat pattern, read from an exported OBJ.

Usage (system Python): python md_strain.py drape.obj [more.obj ...] [--by-height] [--scale Satin=52.49,34.544 ...]
The OBJ is MD's own export (one group per piece, texture coordinates kept, any unit scale: positions are taken as
metres if the model is under 10 units tall, else millimetres). Each piece's texture coordinates are its flat
pattern, scaled per fabric file: mm per texture unit across (u) and along (v). MD's scale differs between u and v and
between fabric files; read it from pattern_api.GetBoundingBoxOfPattern(i) against the texture range (md-bench-book,
Dojo run 3). Defaults are V2_Woven_Satin_1 and V2_Woven_Memory_1.
Reports the area-weighted mean and 90th percentile stretch across (u) and along (v), and with --by-height the same
per 2 cm band of height. A garment that rides up on a figure shows as stretch: tension pulls it onto the shortest
path (Dojo dress bench test, 2026-12-16: docs/pattern-from-description/dojo-dress-bench-test-1.md)."""
import sys
import numpy as np

SCALE = {"Satin": (52.49, 34.544), "Memory": (55.46, 50.12)}


def load(path):
    V, T, rows, grp, mat = [], [], {}, None, None
    for line in open(path, encoding="utf8", errors="replace"):
        if line.startswith("v "):
            V.append([float(x) for x in line.split()[1:4]])
        elif line.startswith("vt "):
            T.append([float(x) for x in line.split()[1:3]])
        elif line.startswith("g ") or line.startswith("o "):
            grp = line.split()[1]
        elif line.startswith("usemtl"):
            mat = next((k for k in SCALE if k in line), mat)
        elif line.startswith("f "):
            ids = [t.split("/") for t in line.split()[1:]]
            rows.setdefault(grp, []).append(([int(a[0]) - 1 for a in ids], [int(a[1]) - 1 for a in ids], mat))
    V = np.array(V)
    if np.ptp(V[:, 1]) < 10:
        V = V * 1000
    return V, np.array(T), rows


def strain(V, T, faces):
    out = []
    for vi, ti, m in faces:
        su, sv = SCALE.get(m, SCALE["Satin"])
        for k in range(1, len(vi) - 1):
            a, b, c = vi[0], vi[k], vi[k + 1]
            d1 = (T[ti[k]] - T[ti[0]]) * [su, sv]
            d2 = (T[ti[k + 1]] - T[ti[0]]) * [su, sv]
            det = d1[0] * d2[1] - d1[1] * d2[0]
            if abs(det) < 1e-6:
                continue
            e1, e2 = V[b] - V[a], V[c] - V[a]
            fu = (e1 * d2[1] - e2 * d1[1]) / det
            fv = (-e1 * d2[0] + e2 * d1[0]) / det
            out.append((np.linalg.norm(fu), np.linalg.norm(fv), abs(det) / 2, (V[a][1] + V[b][1] + V[c][1]) / 3))
    return np.array(out)


def summary(s):
    w = s[:, 2]
    pct = lambda x: x * 100 - 100
    return (f"across {pct(np.average(s[:, 0], weights=w)):+.1f}% (p90 {pct(np.percentile(s[:, 0], 90)):+.1f})  "
            f"along {pct(np.average(s[:, 1], weights=w)):+.1f}% (p90 {pct(np.percentile(s[:, 1], 90)):+.1f})")


def main(argv):
    by_height = "--by-height" in argv
    paths = []
    it = iter(argv)
    for a in it:
        if a == "--scale":
            name, val = next(it).split("=")
            SCALE[name] = tuple(float(x) for x in val.split(","))
        elif not a.startswith("--"):
            paths.append(a)
    for p in paths:
        print(p)
        V, T, rows = load(p)
        for g, faces in rows.items():
            s = strain(V, T, faces)
            if not len(s):
                continue
            print(f"  {g:14s} {summary(s)}")
            if by_height:
                band = np.round(s[:, 3] / 20) * 2
                for h in np.unique(band):
                    print(f"    {h:5.0f} cm  {summary(s[band == h])}")


if __name__ == "__main__":
    main(sys.argv[1:])
