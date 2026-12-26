import bpy
import random


def create_cloud_material():

    mat = bpy.data.materials.new(
        "Nordic cloud material"
    )

    mat.use_nodes = True

    nodes = mat.node_tree.nodes
    links = mat.node_tree.links

    nodes.clear()

    emission = nodes.new(
        "ShaderNodeEmission"
    )

    emission.inputs["Color"].default_value = (
        0.65, 0.73, 0.85, 1
    )

    emission.inputs["Strength"].default_value = 0.65

    output = nodes.new(
        "ShaderNodeOutputMaterial"
    )

    links.new(
        emission.outputs[0],
        output.inputs["Surface"]
    )

    return mat


def create_clouds(
    frame_end=180,
    seed=42
):

    rng = random.Random(seed)

    mat = create_cloud_material()

    positions = [
        (-9, 30, 13),
        (7, 34, 11),
        (0, 40, 17)
    ]

    clouds = []

    for index, position in enumerate(positions):

        root = bpy.data.objects.new(
            f"Nordic cloud {index}",
            None
        )

        bpy.context.collection.objects.link(root)

        for part in range(4):

            bpy.ops.mesh.primitive_ico_sphere_add(
                subdivisions=2,
                radius=1,
                location=(
                    (part - 1.5) * 1.4,
                    rng.uniform(-0.3, 0.3),
                    rng.uniform(-0.1, 0.25)
                )
            )

            obj = bpy.context.object

            obj.name = f"Cloud {index} part {part}"

            obj.scale = (
                rng.uniform(1.4, 2.1),
                rng.uniform(0.65, 1.0),
                rng.uniform(0.25, 0.45)
            )

            obj.data.materials.append(mat)
            obj.parent = root

            for polygon in obj.data.polygons:
                polygon.use_smooth = True

        root.location = position

        root.keyframe_insert(
            "location",
            frame=1
        )

        root.location.x += 0.65

        root.keyframe_insert(
            "location",
            frame=frame_end
        )

        clouds.append(root)

    return clouds