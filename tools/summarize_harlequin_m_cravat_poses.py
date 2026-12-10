"""Summarise the cravat's lines of tools/check_harlequin_m_poses.py (item=top) for the Harlequin BT2 MD cravat
(2026-12-09): per pose set (rest, synthetic, each rig's loops), the cravat against the waistcoat, shirt, collar,
buttons and body, and the cravat with itself: poses with any crossing, the most pairs, the worst depth and where.

  python tools/summarize_harlequin_m_cravat_poses.py <folder with audit-poses-*.json> [<baseline folder>]
"""
import json
import sys
from pathlib import Path

KEYS = [("waistcoat", "Waistcoat x Cravat"), ("shirt", "Shirt x Cravat"), ("collar", "Collar x Cravat"),
        ("buttons", "Buttons x Cravat")]


def read(folder):
    out = {}
    for f in sorted(Path(folder).glob("audit-poses-*.json")):
        d = json.loads(f.read_text(encoding="utf-8"))
        for name, r in d["poses"].items():
            out[name] = r
    return out


def group(name):
    if name == "rest":
        return "rest"
    if ":" in name:
        rig, rest = name.split(":", 1)
        return f"{rig}:{rest.split('-')[0]}"
    return "synthetic"


def summary(poses):
    rows = {}
    for name, r in poses.items():
        g = group(name)
        for label, key in KEYS + [("body", None), ("self", None)]:
            if label == "body":
                v = r["body_x"].get("Cravat")
            elif label == "self":
                v = r["self_x"].get("Cravat")
                v = (v[0], None, v[1]) if v else None
            else:
                v = r["pieces_x"].get(key)
            row = rows.setdefault((g, label), dict(poses=0, hit=0, max_pairs=0, worst_mm=0.0, where=None, pose=None))
            row["poses"] += 1
            if v:
                row["hit"] += 1
                row["max_pairs"] = max(row["max_pairs"], v[0])
                d = v[1] or 0.0
                if d >= row["worst_mm"]:
                    row["worst_mm"], row["where"], row["pose"] = d, v[2][0][0] if v[2] else None, name
    return rows


def main():
    a = summary(read(sys.argv[1]))
    b = summary(read(sys.argv[2])) if len(sys.argv) > 2 else None
    print(f"{'set':24s} {'pair':10s} | {'poses hit':>9s} {'pairs':>6s} {'worst mm':>8s}  where (rest x,y,z), pose" + (" || baseline" if b else ""))
    for k in sorted(a):
        r = a[k]
        line = f"{k[0]:24s} {k[1]:10s} | {r['hit']:>3d}/{r['poses']:<5d} {r['max_pairs']:>6d} {r['worst_mm']:>8.1f}  {r['where']} {r['pose']}"
        if b and k in b:
            s = b[k]
            line += f" || {s['hit']:>3d}/{s['poses']:<3d} {s['max_pairs']:>6d} {s['worst_mm']:>6.1f} {s['where']} {s['pose']}"
        print(line)
    if len(sys.argv) > 3:
        Path(sys.argv[3]).write_text(json.dumps({"new": {f"{g}|{p}": v for (g, p), v in a.items()},
                                                  "baseline": {f"{g}|{p}": v for (g, p), v in (b or {}).items()}},
                                                 indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
