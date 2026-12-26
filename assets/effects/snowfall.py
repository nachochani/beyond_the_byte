import bpy
import random
import math


def create_snowfall(
    count=250,
    frame_end=180,
    seed=42,
    bounds_x=(-7, 7),
    bounds_y=(-6, 15),
    bounds_z=(0.1, 9)
):

    rng = random.Random(seed)

    collection = bpy.data.collections.new(
        "Nordic snowfall"
    )

    bpy.context.scene.collection.children.link(
        collection
    )

    # Material compartido

    mat = bpy.data.materials.new(
        "Snowflake material"
    )

    mat.use_nodes = True

    nodes = mat.node_tree.nodes
    nodes.clear()

    emission = nodes.new(
        "ShaderNodeEmission"
    )

    emission.inputs["Color"].default_value = (
        0.85, 0.93, 1.0, 1
    )

    emission.inputs["Strength"].default_value = 0.8

    output = nodes.new(
        "ShaderNodeOutputMaterial"
    )

    mat.node_tree.links.new(
        emission.outputs[0],
        output.inputs["Surface"]
    )

    # Una sola geometria compartida

    bpy.ops.mesh.primitive_ico_sphere_add(
        subdivisions=1,
        radius=1
    )

    template = bpy.context.object
    mesh = template.data

    mesh.materials.append(mat)

    bpy.data.objects.remove(
        template,
        do_unlink=True
    )

    # Generar copos

    for index in range(count):

        flake = bpy.data.objects.new(
            f"Snowflake {index:03d}",
            mesh
        )

        collection.objects.link(flake)

        x = rng.uniform(*bounds_x)
        y = rng.uniform(*bounds_y)
        z = rng.uniform(*bounds_z)

        size = rng.uniform(0.012, 0.035)

        speed = rng.uniform(0.012, 0.035)
        drift = rng.uniform(0.003, 0.012)
        phase = rng.uniform(0, math.tau)

        height = bounds_z[1] - bounds_z[0]

        flake.scale = (size,) * 3

        previous_z = None

        for frame in range(1, frame_end + 1):

            t = frame - 1

            current_z = bounds_z[0] + (
                (z - bounds_z[0] - speed * t)
                % height
            )

            current_x = (
                x
                + drift * t
                + math.sin(t * 0.04 + phase) * 0.12
            )

            flake.location = (
                current_x,
                y,
                current_z
            )

            flake.keyframe_insert(
                "location",
                frame=frame
            )

            # Desvanecer cerca del suelo y del
            # limite superior antes de reaparecer

            fade_bottom = min(
                1.0,
                (current_z - bounds_z[0]) / 0.30
            )

            fade_top = min(
                1.0,
                (bounds_z[1] - current_z) / 0.30
            )

            fade = max(
                0.0,
                min(fade_bottom, fade_top)
            )

            # Evitar saltos visibles al reiniciar

            if previous_z is not None:

                if current_z > previous_z + height / 2:
                    fade = 0.0

            flake.scale = (size * fade,) * 3

            flake.keyframe_insert(
                "scale",
                frame=frame
            )

            previous_z = current_z

    return collection