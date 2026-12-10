"""Build the two local Might Maiden HUM_F fitting references from vanilla.

In Blender:
    tools/bin/blender.cmd -b --python-exit-code 1 --python tools/fit_might_maiden_bodies.py

Use fuller_world_point() independently to carry fitted cloth in the HUM_F
rest frame. Its input and result are world coordinates in metres, +Y forward.
"""

from pathlib import Path


SOLE_Z = -0.00675709
BODY_NAMES = ("HUM_F_NKD_Body_A_Mesh", "HUM_F_NKD_Body_A_Mesh_LOD1")


def ramp(low, high, value):
    """A compact smoothstep with zero slope at either boundary."""
    t = min(1.0, max(0.0, (value - low) / (high - low)))
    return t * t * (3.0 - 2.0 * t)


def fuller_world_point(point):
    """Return the fuller fit of one standard-frame point as an (x, y, z) tuple."""
    x, y, z = point
    h = z - SOLE_Z
    ax = abs(x)

    # Hold the inner thighs and bring the outside up from the knee to the hip.
    # The first control is above the highest edge that crosses the .58 m section.
    knee_taper = 0.600
    outside = ramp(0.024, 0.150, ax)
    hip_rise = ramp(0.84, 1.01, h)
    pelvis = ramp(knee_taper, 0.812, h) * (1.0 - ramp(1.082, 1.215, h))
    pelvis_outer = 1.0 - ramp(0.215, 0.365, ax)
    pelvis_dx = (0.0185 + 0.0040 * hip_rise) * pelvis * outside * pelvis_outer

    # Front thigh and back thigh taper separately. The posterior upper blend
    # carries the oval seat, while the front dies into the lower abdomen.
    fore_thigh = ramp(knee_taper, 0.81, h) * (1.0 - ramp(0.864, 1.02, h))
    rear_thigh = ramp(knee_taper, 0.81, h) * (1.0 - ramp(0.865, 0.995, h))
    seat = ramp(0.875, 1.01, h) * (1.0 - ramp(1.082, 1.195, h))
    front_span = ramp(0.035, 0.090, ax) * (1.0 - ramp(0.140, 0.220, ax))
    back_span = ramp(0.030, 0.075, ax) * (1.0 - ramp(0.120, 0.210, ax))
    seat_span = (0.40 + 0.60 * ramp(0.0, 0.052, ax)) * pelvis_outer
    pelvis_dy = (
        0.0140 * fore_thigh * front_span * ramp(-0.006, 0.072, y)
        - (0.0125 * rear_thigh * back_span + 0.0130 * seat * seat_span) * ramp(0.005, 0.095, -y)
    )

    # The extra bust width is on the front of the rib cage. The anterior
    # window starts 1.4 mm in front of the furthest-forward shoulder join.
    # At the sternum the height cap drops below the inner neckline seam.
    upper_bust = ramp(0.022, 0.059, ax)
    bust = ramp(1.284, 1.377, h) * (
        1.0 - ramp(1.386 + 0.012 * upper_bust, 1.414 + 0.031 * upper_bust, h)
    )
    bust_outer = 1.0 - ramp(0.135, 0.245, ax)
    bust_width = 0.027 + 0.0035 * ramp(1.379, 1.398, h)
    bust_dx = bust_width * bust * ramp(0.057, 0.081, y) * ramp(0.028, 0.116, ax) * bust_outer
    bust_dy = 0.018 * bust * ramp(0.057, 0.143, y) * (0.16 + 0.84 * ramp(0.021, 0.055, ax))
    bust_dy *= 1.0 - ramp(0.103, 0.158, ax)

    direction = -1.0 if x < 0.0 else 1.0
    return (x + direction * (pelvis_dx + bust_dx), y + pelvis_dy + bust_dy, z)


def save_references():
    import shutil

    import bpy
    from mathutils import Matrix, Vector

    root = Path(__file__).resolve().parents[1]
    source = root / "reference/game/bodies/HUM_F/HUM_F_reference.blend"
    workbench = root / "reference/game/workbench"
    standard = workbench / "might-maiden-reference-standard.blend"
    fuller = workbench / "might-maiden-reference-fuller.blend"
    bpy.ops.wm.open_mainfile(filepath=str(source))

    for name in BODY_NAMES:
        body = bpy.data.objects[name]
        mesh = body.data
        if body.matrix_world != Matrix.Identity(4) or mesh.shape_keys is not None:
            raise RuntimeError(f"{name} no longer has the expected vanilla bind coordinates")
        points = [tuple(vertex.co) for vertex in mesh.vertices]
        new_points = [fuller_world_point(point) for point in points]
        # Carry Larian's split normals through the same deformation. The
        # surface normal transforms by the inverse transpose of its Jacobian.
        normal_frames = {}
        step = 0.00001
        for index, (point, result) in enumerate(zip(points, new_points)):
            if point == result:
                continue
            x, y, z = point
            xy_derivatives = []
            for dx, dy, dz in ((step, 0.0, 0.0), (0.0, step, 0.0), (0.0, 0.0, step)):
                upper = fuller_world_point((x + dx, y + dy, z + dz))
                lower = fuller_world_point((x - dx, y - dy, z - dz))
                xy_derivatives.append([(upper[i] - lower[i]) / (2.0 * step) for i in (0, 1)])
            jacobian = Matrix((
                tuple(pair[0] for pair in xy_derivatives),
                tuple(pair[1] for pair in xy_derivatives),
                (0.0, 0.0, 1.0),
            ))
            if jacobian.determinant() <= 0.0:
                raise RuntimeError(f"The deformation folds at {name} vertex {index}")
            normal_frames[index] = jacobian.inverted().transposed()
        normals = []
        for loop, corner_normal in zip(mesh.loops, mesh.corner_normals):
            normal = corner_normal.vector
            frame = normal_frames.get(loop.vertex_index)
            normals.append(normal if frame is None else (frame @ normal).normalized())
        for vertex, point in zip(mesh.vertices, new_points):
            vertex.co = Vector(point)
        mesh.update()
        mesh.normals_split_custom_set(normals)

    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(fuller), relative_remap=False, compress=True)
    shutil.copyfile(source, standard)


if __name__ == "__main__":
    save_references()
