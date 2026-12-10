"""Export the two fitted Might Maiden avatars in Marvelous Designer's frame."""

from pathlib import Path

import bpy


ROOT = Path(__file__).resolve().parents[1]
GAME = ROOT / "reference/game"
WORK = GAME / "workbench"
OUT = GAME / "might-maiden/md"
HEAD = GAME / "vanilla/monocles/heads/HUM_F_NKD_Head_B/HUM_F_NKD_Head_B.gltf"


def avatar(fit):
    bpy.ops.wm.open_mainfile(filepath=str(WORK / f"might-maiden-reference-{fit}.blend"))
    body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(HEAD))
    imported = set(bpy.data.objects) - before
    head = next(o for o in imported if o.type == "MESH" and o.name == "HUM_F_NKD_Head_B_Mesh")
    directory = OUT / fit
    directory.mkdir(parents=True, exist_ok=True)
    vertices = []
    triangles = []
    for obj in (body, head):
        start = len(vertices) + 1
        obj.data.calc_loop_triangles()
        vertices.extend(obj.matrix_world @ v.co for v in obj.data.vertices)
        triangles.extend(tuple(start + i for i in reversed(t.vertices)) for t in obj.data.loop_triangles)
    path = directory / "avatar.obj"
    with path.open("w", encoding="ascii", newline="\n") as output:
        output.write("o Might_Maiden_avatar\n")
        for vertex in vertices:
            output.write(f"v {vertex.x:.7f} {vertex.z:.7f} {vertex.y:.7f}\n")
        for a, b, c in triangles:
            output.write(f"f {a} {b} {c}\n")
    print(f"OUT {fit}: {len(vertices)} vertices and {len(triangles)} triangles at {path}")


if __name__ == "__main__":
    for fit in ("standard", "fuller"):
        avatar(fit)
