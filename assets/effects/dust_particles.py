import bpy
import random


def create_dust_particles(
    count=65,
    frame_end=270,
    seed=42
):

    rng = random.Random(seed)

    collection = bpy.data.collections.new(
        "Ambient dust"
    )

    bpy.context.scene.collection.children.link(
        collection
    )

    # Material luminoso suave

    mat = bpy.data.materials.new("Dust material")
    mat.use_nodes = True

    nodes = mat.node_tree.nodes
    nodes.clear()

    emission = nodes.new("ShaderNodeEmission")

    emission.inputs["Color"].default_value = (
        1.0, 0.85, 0.60, 1
    )

    emission.inputs["Strength"].default_value = 0.65

    output = nodes.new("ShaderNodeOutputMaterial")

    mat.node_tree.links.new(
        emission.outputs[0],
        output.inputs["Surface"]
    )

    # Geometria compartida

    bpy.ops.mesh.primitive_ico_sphere_add(
        subdivisions=1,
        radius=1
    )

    template = bpy.context.object
    mesh = template.data

    mesh.materials.append(mat)

    for index in range(count):

        particle = bpy.data.objects.new(
            f"Dust particle {index:03d}",
            mesh
        )

        collection.objects.link(particle)

        size = rng.uniform(0.006, 0.018)
        particle.scale = (size,) * 3

        x = rng.uniform(-3.0, 0.2)
        y = rng.uniform(0.8, 3.0)
        z = rng.uniform(1.4, 5.0)

        # Posicion inicial

        particle.location = (x, y, z)

        particle.keyframe_insert(
            "location",
            frame=1
        )

        # Desplazamiento intermedio

        particle.location = (
            x + rng.uniform(-0.12, 0.12),
            y + rng.uniform(-0.10, 0.10),
            z + rng.uniform(0.05, 0.18)
        )

        particle.keyframe_insert(
            "location",
            frame=frame_end // 2
        )

        # Posicion final

        particle.location = (
            x + rng.uniform(-0.25, 0.25),
            y + rng.uniform(-0.20, 0.20),
            z + rng.uniform(0.15, 0.35)
        )

        particle.keyframe_insert(
            "location",
            frame=frame_end
        )

    bpy.data.objects.remove(
        template,
        do_unlink=True
    )

    return collection