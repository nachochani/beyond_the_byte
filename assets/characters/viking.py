
import bpy
import math
from mathutils import Vector


def material(name, color, metallic=0, roughness=0.5):

    mat = bpy.data.materials.new(name)
    mat.use_nodes = True

    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()

    bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    output = nodes.new("ShaderNodeOutputMaterial")

    bsdf.inputs["Base Color"].default_value = (*color, 1)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness

    links.new(bsdf.outputs["BSDF"], output.inputs["Surface"])

    return mat


def create_viking(name="Harald"):

    # Materiales
    skin = material("Skin", (0.76, 0.43, 0.25))
    hair = material("Hair", (0.24, 0.10, 0.035))
    cloth = material("Blue tunic", (0.035, 0.16, 0.42))
    cape = material("Red cape", (0.48, 0.035, 0.045))
    leather = material("Leather", (0.12, 0.055, 0.025))
    fur = material("Fur", (0.42, 0.31, 0.20))
    gold = material("Gold", (0.85, 0.49, 0.08), 0.45)
    black = material("Eyes", (0.008, 0.012, 0.018))
    white = material("Eye highlights", (0.95, 0.95, 0.95))

    # Control general
    bpy.ops.object.empty_add(location=(0, 0, 0))
    rig = bpy.context.object
    rig.name = name

    def sphere(label, location, scale, mat, parent=None):

        bpy.ops.mesh.primitive_uv_sphere_add(
            segments=32,
            ring_count=16,
            location=location
        )

        obj = bpy.context.object
        obj.name = label
        obj.scale = scale
        obj.data.materials.append(mat)

        for polygon in obj.data.polygons:
            polygon.use_smooth = True

        obj.parent = parent if parent else rig

        return obj

    def box(label, location, dimensions, mat, bevel=0.08):

        bpy.ops.mesh.primitive_cube_add(location=location)

        obj = bpy.context.object
        obj.name = label
        obj.dimensions = dimensions

        bpy.ops.object.transform_apply(
            location=False,
            rotation=False,
            scale=True
        )

        modifier = obj.modifiers.new("Rounded edges", "BEVEL")
        modifier.width = bevel
        modifier.segments = 5

        obj.modifiers.new("Normals", "WEIGHTED_NORMAL")
        obj.data.materials.append(mat)
        obj.parent = rig

        return obj

    # Capa
    cloak = sphere(
        "Cape",
        (0, 0.42, 1.65),
        (0.85, 0.20, 1.25),
        cape
    )

    cloak.rotation_euler.x = math.radians(-8)

    # Piernas y botas
    for side in [-1, 1]:

        sphere(
            "Leg",
            (side * 0.29, 0, 0.63),
            (0.25, 0.25, 0.60),
            leather
        )

        box(
            "Boot",
            (side * 0.29, -0.12, 0.22),
            (0.52, 0.76, 0.44),
            leather,
            0.13
        )

    # Torso
    sphere(
        "Torso",
        (0, 0, 1.72),
        (0.72, 0.43, 0.85),
        cloth
    )

    # Cinturon
    sphere(
        "Belt",
        (0, 0, 1.23),
        (0.63, 0.44, 0.12),
        leather
    )

    box(
        "Belt buckle",
        (0, -0.44, 1.23),
        (0.28, 0.10, 0.24),
        gold,
        0.04
    )

    # Brazos
    for side in [-1, 1]:

        arm = sphere(
            "Arm",
            (side * 0.79, 0, 1.72),
            (0.24, 0.25, 0.60),
            cloth
        )

        arm.rotation_euler.y = math.radians(side * -15)

        sphere(
            "Hand",
            (side * 0.93, -0.02, 1.16),
            (0.19, 0.19, 0.22),
            skin
        )

        sphere(
            "Fur shoulder",
            (side * 0.55, 0, 2.22),
            (0.43, 0.42, 0.23),
            fur
        )

        sphere(
            "Gold brooch",
            (side * 0.43, -0.39, 2.19),
            (0.12, 0.055, 0.12),
            gold
        )

    # Cuello
    sphere(
        "Neck",
        (0, 0, 2.48),
        (0.28, 0.26, 0.28),
        skin
    )

    # Cabeza
    sphere(
        "Hair base",
        (0, 0.10, 3.12),
        (0.76, 0.61, 0.84),
        hair
    )

    sphere(
        "Face",
        (0, -0.12, 3.12),
        (0.65, 0.56, 0.72),
        skin
    )

    # Orejas
    for side in [-1, 1]:

        sphere(
            "Ear",
            (side * 0.65, -0.05, 3.13),
            (0.13, 0.16, 0.21),
            skin
        )

    # Ojos y cejas
    for side in [-1, 1]:

        sphere(
            "Eye",
            (side * 0.25, -0.638, 3.25),
            (0.095, 0.055, 0.12),
            black
        )

        sphere(
            "Eye highlight",
            (side * 0.25 - 0.025, -0.685, 3.29),
            (0.026, 0.018, 0.026),
            white
        )

        brow = sphere(
            "Eyebrow",
            (side * 0.25, -0.62, 3.43),
            (0.17, 0.055, 0.055),
            hair
        )

        brow.rotation_euler.y = math.radians(side * 8)

    # Nariz
    sphere(
        "Nose",
        (0, -0.69, 3.10),
        (0.13, 0.16, 0.17),
        skin
    )

    # Barba
    sphere(
        "Beard",
        (0, -0.34, 2.78),
        (0.60, 0.44, 0.49),
        hair
    )

    for side in [-1, 1]:

        moustache = sphere(
            "Moustache",
            (side * 0.15, -0.75, 2.98),
            (0.22, 0.10, 0.09),
            hair
        )

        moustache.rotation_euler.y = math.radians(side * -12)

    # Boca
    sphere(
        "Mouth",
        (0, -0.767, 2.87),
        (0.12, 0.025, 0.025),
        leather
    )

    # Corona
    bpy.ops.mesh.primitive_torus_add(
        major_radius=0.65,
        minor_radius=0.065,
        location=(0, 0, 3.67)
    )

    crown = bpy.context.object
    crown.name = "Golden crown"
    crown.data.materials.append(gold)
    crown.parent = rig

    for i in range(8):

        angle = 2 * math.pi * i / 8

        x = 0.65 * math.cos(angle)
        y = 0.65 * math.sin(angle)

        bpy.ops.mesh.primitive_cone_add(
            vertices=24,
            radius1=0.15,
            radius2=0.025,
            depth=0.32,
            location=(x, y, 3.82)
        )

        point = bpy.context.object
        point.name = "Crown point"
        point.data.materials.append(gold)
        point.parent = rig

        sphere(
            "Crown ornament",
            (x, y, 3.99),
            (0.055, 0.055, 0.055),
            gold
        )

    return rig
