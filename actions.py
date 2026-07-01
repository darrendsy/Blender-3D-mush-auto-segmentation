import random

import bpy


def assignMaterials(mesh, k, idx):
    """Assigns a random colored material for each found segment"""

    if len(idx) != len(mesh.polygons):
        raise ValueError(
            f"Cluster assignments length ({len(idx)}) does not match "
            f"polygon count ({len(mesh.polygons)})"
        )

    # clear all existing materials
    mesh.materials.clear()

    for i in range(k):
        material = bpy.data.materials.new(''.join(['mat', mesh.name, str(i)]))
        material.diffuse_color = (random.random(), random.random(),
                                  random.random(), 1.0)
        mesh.materials.append(material)

    for i, cluster_id in enumerate(idx):
        if cluster_id < 0 or cluster_id >= k:
            raise ValueError(
                f"Cluster assignment {cluster_id} for polygon {i} is outside "
                f"valid range [0, {k})"
            )
        mesh.polygons[i].material_index = cluster_id
