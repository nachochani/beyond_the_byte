
import bpy
import math

from viking import material


def create_engineer(name="Engineer"):

    # Materiales
    skin = material("Engineer skin", (0.76, 0.43, 0.25))
    hair = material("Engineer hair", (0.075, 0.045, 0.025))
    shirt = material("Engineer shirt", (0.22, 0.48, 0.65))
    pants = material("Engineer pants", (0.045, 0.065, 0.10))
    tie = material("Engineer tie", (0.45, 0.035, 0.055))
    black = material("Engineer black", (0.008, 0.012, 0.018))
    white = material("Engineer white", (0.95, 0.95, 0.95))
    leather = material("Engineer leather", (0.055, 0.035, 0.025))

    bpy.ops.object.empty_add(location=(0, 0, 0))

    root = bpy.context.object
    root.name = name

    def sphere(label, location, scale, mat):

        bpy.ops.mesh.primitive_uv_sphere_add(
            segments=32,
            ring_count=16,
            location=location
        )

        obj = bpy.context.object
        obj.name = label
        obj.scale = scale
        obj.data.materials.append(mat)
        obj.parent = root

        for polygon in obj.data.polygons:
            polygon.use_smooth = True

        return obj

    def box(label, location, dimensions, mat, bevel=0.05):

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
        obj.parent = root

        return obj

    # Piernas y zapatos
    for side in [-1, 1]:

        sphere(
            "Leg",
            (side * 0.28, 0, 0.63),
            (0.23, 0.23, 0.60),
            pants
        )

        box(
            "Shoe",
            (side * 0.28, -0.13, 0.19),
            (0.47, 0.70, 0.35),
            leather,
            0.12
        )

    # Torso
    sphere(
        "Torso",
        (0, 0, 1.72),
        (0.65, 0.40, 0.83),
        shirt
    )

    # Cinturon
    sphere(
        "Belt",
        (0, 0, 1.23),
        (0.55, 0.41, 0.09),
        leather
    )

    # Corbata
    box(
        "Tie knot",
        (0, -0.37, 2.24),
        (0.17, 0.12, 0.17),
        tie
    )

    box(
        "Tie",
        (0, -0.41, 1.91),
        (0.14, 0.08, 0.54),
        tie
    )

    # Cuello de camisa
    for side in [-1, 1]:

        collar = box(
            "Collar",
            (side * 0.15, -0.29, 2.30),
            (0.25, 0.22, 0.09),
            white
        )

        collar.rotation_euler.y = math.radians(side * 20)

    # Brazos
    for side in [-1, 1]:

        arm = sphere(
            "Arm",
            (side * 0.79, 0, 1.72),
            (0.22, 0.23, 0.60),
            shirt
        )

        arm.rotation_euler.y = math.radians(side * -15)

        sphere(
            "Hand",
            (side * 0.93, -0.02, 1.16),
            (0.18, 0.18, 0.22),
            skin
        )

    # Cuello
    sphere(
        "Neck",
        (0, 0, 2.48),
        (0.25, 0.24, 0.28),
        skin
    )

    # Cabeza y cabello
    sphere(
        "Hair base",
        (0, 0.10, 3.14),
        (0.69, 0.59, 0.76),
        hair
    )

    sphere(
        "Face",
        (0, -0.12, 3.10),
        (0.62, 0.55, 0.70),
        skin
    )

    sphere(
        "Hair base top",
        (0, 0.02, 3.66),
        (0.65, 0.52, 0.27),
        hair
    )

    # Orejas, ojos y cejas
    for side in [-1, 1]:

        sphere(
            "Ear",
            (side * 0.62, -0.04, 3.13),
            (0.13, 0.15, 0.20),
            skin
        )

        sphere(
            "Eye",
            (side * 0.24, -0.638, 3.25),
            (0.085, 0.05, 0.11),
            black
        )

        sphere(
            "Eye highlight",
            (side * 0.24 - 0.02, -0.682, 3.28),
            (0.024, 0.018, 0.024),
            white
        )

        sphere(
            "Eyebrow",
            (side * 0.24, -0.61, 3.43),
            (0.15, 0.045, 0.045),
            hair
        )

    # Nariz y boca
    sphere(
        "Nose",
        (0, -0.68, 3.09),
        (0.12, 0.15, 0.16),
        skin
    )

    sphere(
        "Mouth",
        (0, -0.635, 2.87),
        (0.12, 0.035, 0.025),
        leather
    )

    # Marcos de anteojos
    for side in [-1, 1]:

        bpy.ops.mesh.primitive_torus_add(
            major_radius=0.19,
            minor_radius=0.025,
            location=(side * 0.24, -0.72, 3.25),
            rotation=(math.radians(90), 0, 0)
        )

        glasses = bpy.context.object
        glasses.name = "Glasses frame"
        glasses.scale = (1.05, 0.85, 1)
        glasses.data.materials.append(black)
        glasses.parent = root

        box(
            "Glasses temple",
            (side * 0.46, -0.43, 3.25),
            (0.045, 0.56, 0.045),
            black,
            0.015
        )

    box(
        "Glasses bridge",
        (0, -0.72, 3.25),
        (0.13, 0.045, 0.045),
        black,
        0.015
    )

    return root
