"""Count source, evaluated mesh, and instance triangles for every object in the current Blender scene.

Usage:
    blender -b file.blend --python count_export_triangles.py

Scope and limits:
    - Counts only.
    - Does not modify the scene, write files, or use the network.
    - Does not bake geometry, enforce triangle budgets, generate LODs,
      export models, or check platform limits.
    - Written for Blender 4.2 LTS.

AI disclosure:
    Code written with AI assistance under human direction.
"""

import csv
import sys
import bpy


def count_mesh_triangles(mesh) -> int:
    """Return triangulated triangle count for a Mesh datablock."""
    if mesh is None:
        return 0
    return sum(len(poly.vertices) - 2 for poly in mesh.polygons if len(poly.vertices) >= 3)


def count_source_triangles(obj) -> int:
    """Return triangle count from the object's original Mesh datablock, or 0."""
    if obj.type != "MESH" or obj.data is None:
        return 0
    return count_mesh_triangles(obj.data)


def count_evaluated_mesh_triangles(obj, depsgraph) -> int:
    """Return triangulated count of the evaluated mesh via to_mesh(), clearing it in finally."""
    if obj.type not in {"MESH", "CURVE", "FONT", "SURFACE", "META"}:
        return 0  # Claude correction: avoid to_mesh() errors on camera/light
    obj_eval = obj.evaluated_get(depsgraph)
    if obj_eval is None:
        return 0
    try:
        eval_mesh = obj_eval.to_mesh()
        if eval_mesh is None:
            return 0
        return count_mesh_triangles(eval_mesh)
    except RuntimeError:
        return 0
    finally:
        obj_eval.to_mesh_clear()


def collect_instance_stats(depsgraph):
    """Aggregate depsgraph instance counts and mesh triangles by original owner object name."""
    instance_counts = {}
    instance_triangles = {}

    for inst in depsgraph.object_instances:
        if not inst.is_instance:
            continue

        owner = inst.parent if inst.parent is not None else inst.object
        if owner is None:
            continue
        owner_orig = owner.original if owner.original is not None else owner
        owner_name = owner_orig.name

        instance_counts[owner_name] = instance_counts.get(owner_name, 0) + 1

        inst_obj = inst.object
        if inst_obj is not None and isinstance(inst_obj.data, bpy.types.Mesh):
            tris = count_mesh_triangles(inst_obj.data)
            instance_triangles[owner_name] = instance_triangles.get(owner_name, 0) + tris

    return instance_counts, instance_triangles


def main() -> None:
    scene = bpy.context.scene
    depsgraph = bpy.context.evaluated_depsgraph_get()
    instance_counts, instance_triangles = collect_instance_stats(depsgraph)

    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(
        [
            "object",
            "type",
            "source_triangles",
            "evaluated_mesh_triangles",
            "instance_count",
            "instance_triangles",
            "real_triangles",
        ]
    )

    for obj in scene.objects:
        src_tris = count_source_triangles(obj)
        eval_tris = count_evaluated_mesh_triangles(obj, depsgraph)
        inst_count = instance_counts.get(obj.name, 0)
        inst_tris = instance_triangles.get(obj.name, 0)
        real_tris = eval_tris + inst_tris

        writer.writerow(
            [
                obj.name,
                obj.type,
                src_tris,
                eval_tris,
                inst_count,
                inst_tris,
                real_tris,
            ]
        )


if __name__ == "__main__":
    main()
