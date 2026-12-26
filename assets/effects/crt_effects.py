import bpy
import math


def animate_crt(
    computer,
    start_frame=1,
    power_on_frame=30,
    frame_end=270
):

    # Buscar la pantalla dentro de la computadora

    display = next(
        (
            obj for obj in computer.children
            if obj.name.startswith("CRT display")
        ),
        None
    )

    if display is None:
        raise RuntimeError("CRT display not found")

    # Material independiente para la pantalla

    mat = bpy.data.materials.new("Animated CRT screen")
    mat.use_nodes = True

    nodes = mat.node_tree.nodes
    nodes.clear()

    shader = nodes.new("ShaderNodeBsdfPrincipled")
    output = nodes.new("ShaderNodeOutputMaterial")

    mat.node_tree.links.new(
        shader.outputs["BSDF"],
        output.inputs["Surface"]
    )

    shader.inputs["Base Color"].default_value = (
        0.005, 0.012, 0.015, 1
    )

    shader.inputs["Roughness"].default_value = 0.35

    shader.inputs["Emission Color"].default_value = (
        0.025, 0.32, 0.16, 1
    )

    display.data.materials.clear()
    display.data.materials.append(mat)

    # Encendido progresivo

    for frame, strength in [
        (start_frame, 0),
        (power_on_frame, 0),
        (power_on_frame + 5, 1.8),
        (power_on_frame + 12, 0.35),
        (power_on_frame + 20, 0.65),
        (frame_end, 0.65)
    ]:

        shader.inputs[
            "Emission Strength"
        ].default_value = strength

        shader.inputs[
            "Emission Strength"
        ].keyframe_insert(
            data_path="default_value",
            frame=frame
        )

    # Material del texto

    text_mat = bpy.data.materials.new("CRT terminal text")
    text_mat.use_nodes = True

    nodes = text_mat.node_tree.nodes
    nodes.clear()

    emission = nodes.new("ShaderNodeEmission")

    emission.inputs["Color"].default_value = (
        0.25, 1.0, 0.48, 1
    )

    emission.inputs["Strength"].default_value = 1.5

    output = nodes.new("ShaderNodeOutputMaterial")

    text_mat.node_tree.links.new(
        emission.outputs[0],
        output.inputs["Surface"]
    )

    # Terminal retro

    lines = [
        "SYSTEM READY",
        "WIRELESS LINK",
        "PROJECT: BT",
        "> CONNECTED"
    ]

    for index, body in enumerate(lines):

        bpy.ops.object.text_add()

        obj = bpy.context.object
        obj.name = f"CRT terminal line {index}"

        obj.parent = computer

        obj.location = (
            -0.43,
            -0.455,
            2.68 - index * 0.15
        )

        obj.rotation_euler = (
            math.radians(90), 0, 0
        )

        obj.data.body = body
        obj.data.size = 0.09
        obj.data.align_x = "LEFT"

        obj.data.materials.append(text_mat)

        delay = power_on_frame + 25 + index * 15

        for frame, scale in [
            (start_frame, 0),
            (delay - 1, 0),
            (delay, 1),
            (frame_end, 1)
        ]:

            obj.scale = (scale,) * 3

            obj.keyframe_insert(
                "scale",
                frame=frame
            )