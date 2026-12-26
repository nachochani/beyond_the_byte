import bpy
import random


def material(name, color):

    mat = bpy.data.materials.get(name)

    if mat is not None:
        return mat

    mat = bpy.data.materials.new(name)
    mat.use_nodes = True

    nodes = mat.node_tree.nodes
    nodes.clear()

    shader = nodes.new("ShaderNodeBsdfPrincipled")

    shader.inputs["Base Color"].default_value = (
        *color, 1
    )

    shader.inputs["Roughness"].default_value = 0.9

    output = nodes.new("ShaderNodeOutputMaterial")

    mat.node_tree.links.new(
        shader.outputs["BSDF"],
        output.inputs["Surface"]
    )

    return mat


def create_pine(
    name,
    position=(0, 0, 0),
    height=3.0,
    snow=True,
    seed=42
):

    rng = random.Random(seed)

    bark = material(
        "Nordic bark",
        (0.12, 0.065, 0.035)
    )

    leaves = material(
        "Nordic pine",
        (0.025, 0.14, 0.10)
    )

    snow_mat = material(
        "Nordic snow",
        (0.80, 0.88, 0.95)
    )

    root = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(root)

    # Tronco

    bpy.ops.mesh.primitive_cylinder_add(
        vertices=8,
        radius=height * 0.055,
        depth=height * 0.85,
        location=(0, 0, height * 0.425)
    )

    trunk = bpy.context.object
    trunk.name = name + " trunk"
    trunk.data.materials.append(bark)
    trunk.parent = root

    # Capas de follaje

    for index in range(4):

        radius = height * (
            0.32 - index * 0.055
        )

        depth = height * 0.42

        z = height * (
            0.35 + index * 0.145
        )

        angle = rng.uniform(0, 1)

        bpy.ops.mesh.primitive_cone_add(
            vertices=9,
            radius1=radius,
            radius2=0,
            depth=depth,
            location=(0, 0, z),
            rotation=(0, 0, angle)
        )

        foliage = bpy.context.object
        foliage.name = f"{name} foliage {index}"
        foliage.data.materials.append(leaves)
        foliage.parent = root

        if snow:

            bpy.ops.mesh.primitive_cone_add(
                vertices=9,
                radius1=radius * 0.76,
                radius2=0,
                depth=depth * 0.78,
                location=(
                    0,
                    0,
                    z + depth * 0.14
                ),
                rotation=(0, 0, angle)
            )

            snow_cap = bpy.context.object

            snow_cap.name = (
                f"{name} snow {index}"
            )

            snow_cap.data.materials.append(
                snow_mat
            )

            snow_cap.parent = root

    root.location = position

    return root