# Blender Geometry Nodes & Modifier Triangle Cost: Measure Real Export Triangles

A minimal Blender 4.2 LTS Python script (`count_export_triangles.py`) that prints per-object source mesh triangles, evaluated mesh triangles, depsgraph instance counts, instance triangles, and total real geometry triangles to stdout as CSV.

## Measured Example (Blender 4.2.3 LTS)

Measured in Blender 4.2.3 LTS across four test objects:

| Object | Source Tris | Evaluated Mesh Tris | Instances | Instance Tris Total | Real Geometry Tris | Notes |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| `A_GN_Instances` | 0 | 0 | 25 | 2,000 | 2,000 | Source mesh has 25 vertices |
| `B_SubsurfCube` | 12 | 768 | 0 | 0 | 768 | Subdivision Surface |
| `C_MirrorHalf` | 12 | 24 | 0 | 0 | 24 | Mirror |
| `D_ArrayCone` | 22 | 154 | 0 | 0 | 154 | Array |

## Why Source Mesh Counts Miss Real Geometry

Reading `obj.data.polygons` only inspects the un-evaluated source mesh datablock:

- **Geometry Nodes instances (`A_GN_Instances`)**: Source triangles are `0` (25 source vertices) and even `to_mesh()` reports `0` evaluated mesh triangles because unrealized instances live in `depsgraph.object_instances` rather than the evaluated mesh component. Counting instances reveals 25 instances totaling 2,000 triangles.
- **Subdivision Surface (`B_SubsurfCube`)**: The base cube holds 12 triangles in `obj.data`, while the evaluated mesh expands to 768 triangles.
- **Mirror (`C_MirrorHalf`)**: The base mesh holds 12 triangles, while the evaluated mesh doubles to 24 triangles.
- **Array (`D_ArrayCone`)**: The base cone holds 22 triangles, while the evaluated mesh expands to 154 triangles.

If you rely on source datablock counts alone, Geometry Nodes instances and constructive modifiers can hide the real triangle cost before export.

## How to Run the Script

Run headless with Blender 4.2 LTS (verified in 4.2.3 LTS):

```bash
blender -b file.blend --python count_export_triangles.py
```

The script prints CSV rows to stdout with this header:

```text
object,type,source_triangles,evaluated_mesh_triangles,instance_count,instance_triangles,real_triangles
```

It does not modify the `.blend` file, write files to disk, or make network requests.

## How to Check This by Hand in Blender

If you do not want to run a script, you can inspect the evaluated counts manually inside Blender 4.2:

1. Enable **Viewport Overlays > Statistics** to view evaluated triangle totals in the 3D Viewport.
2. Duplicate the object you want to inspect so you do not overwrite your working setup.
3. For Geometry Nodes setups that output instances, add a **Realize Instances** node on the duplicate (or apply the Geometry Nodes modifier after realizing) and apply constructive modifiers (**Subdivision Surface**, **Mirror**, **Array**) on the duplicate to see the resulting mesh triangle count.
4. Delete the temporary duplicate when finished.

## Limits of This Script

- **Counts only**: it does not bake Geometry Nodes, apply modifiers, enforce triangle budgets, build LODs, export FBX/glTF/VRM files, or check platform limits.
- **Non-mesh instances**: only depsgraph instances whose evaluated `object.data` is a `Mesh` datablock contribute to `instance_triangles`.
- **Single scene**: iterates `bpy.context.scene.objects` in the active scene using the evaluated dependency graph.
- **Blender version**: written for Blender 4.2 LTS (example numbers measured in 4.2.3 LTS).

## Paid Tools by the Same Shop (Preflight Lab)

If you need workflow tools beyond counting, Preflight Lab publishes three paid Blender 4.2 LTS add-ons on itch.io:

- **GN Bake & Export ($19)** — Realizes Geometry Nodes on a `_BAKE` copy, measures triangles, supports an optional Decimate budget/cap, builds LODs, and exports FBX or glTF GLB. Does not bake textures; shape-key and armature-bound meshes are skipped with a reason.  
  https://preflightlab3d.itch.io/gn-bake-export?utm_source=github&utm_medium=readme&utm_campaign=gn-triangle-cost-20261216
- **VRM Platform Preflight ($19)** — Check-only validator for cluster VRM 1.0 limits (triangulated triangles, materials, submeshes, nodes, textures). Does not fix models and does not count spring-bones, colliders, or constraints.  
  https://preflightlab3d.itch.io/vrm-platform-preflight?utm_source=github&utm_medium=readme&utm_campaign=gn-triangle-cost-20261216
- **Anime Hair Budget ($25)** — Guide-curve hair tool with a live triangle budget and FBX/GLB export only (Long 9,876 / Twintails 9,816 triangles measured in Blender 4.2.3 LTS). No direct VRM export and no rigging, SpringBone, or physics.  
  https://preflightlab3d.itch.io/anime-hair-budget?utm_source=github&utm_medium=readme&utm_campaign=gn-triangle-cost-20261216

## AI Disclosure

Code written with AI assistance under human direction.
