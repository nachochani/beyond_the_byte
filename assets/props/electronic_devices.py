
import bpy
import math

from viking import material


def control(name):

    bpy.ops.object.empty_add(location=(0, 0, 0))

    obj = bpy.context.object
    obj.name = name

    return obj


def box(name, location, dimensions, mat, root, bevel=0.08):

    bpy.ops.mesh.primitive_cube_add(location=location)

    obj = bpy.context.object
    obj.name = name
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


def create_phone():

    root = control("Smartphone")

    body = material(
        "Phone body", (0.06, 0.19, 0.38), 0.45
    )

    screen = material(
        "Phone screen",
        (0.003, 0.008, 0.020),
        metallic=0.0,
        roughness=0.35
    )

    black = material(
        "Phone black", (0.008, 0.012, 0.018)
    )

    box(
        "Phone body",
        (0, 0, 0),
        (1.15, 0.18, 2.20),
        body, root, 0.085
    )

    box(
        "Phone display",
        (0, -0.10, 0),
        (1.04, 0.035, 2.06),
        screen, root, 0.016
    )

    box(
        "Phone camera",
        (0, -0.125, 0.87),
        (0.30, 0.025, 0.09),
        black, root, 0.012
    )

    return root


def create_laptop():

    root = control("Laptop")

    metal = material(
        "Laptop metal", (0.42, 0.48, 0.58), 0.55
    )

    screen = material(
        "Laptop display",
        (0.003, 0.008, 0.020),
        metallic=0.0,
        roughness=0.35
    )

    dark = material(
        "Laptop keyboard", (0.025, 0.035, 0.05)
    )

    box(
        "Laptop base",
        (0, 0, 0),
        (2.0, 1.35, 0.13),
        metal, root, 0.06
    )

    box(
        "Laptop lid",
        (0, 0.61, 0.72),
        (2.0, 0.12, 1.40),
        metal, root, 0.055
    )

    box(
        "Laptop screen",
        (0, 0.54, 0.72),
        (1.82, 0.035, 1.22),
        screen, root, 0.016
    )

    for row in range(4):

        for column in range(12):

            box(
                "Laptop key",
                (
                    -0.82 + column * 0.145,
                    0.05 + row * 0.12,
                    0.085
                ),
                (0.12, 0.095, 0.035),
                dark, root, 0.012
            )

    box(
        "Trackpad",
        (0, -0.38, 0.075),
        (0.65, 0.35, 0.02),
        dark, root, 0.009
    )

    return root


def create_headphones():

    root = control("Headphones")

    plastic = material(
        "Headphones blue", (0.05, 0.18, 0.38)
    )

    cushion = material(
        "Headphones cushion", (0.025, 0.035, 0.05)
    )

    # Diadema
    curve = bpy.data.curves.new(
        "Headband", type="CURVE"
    )

    curve.dimensions = "3D"
    curve.bevel_depth = 0.11
    curve.bevel_resolution = 5

    spline = curve.splines.new("POLY")
    spline.points.add(63)

    for i, point in enumerate(spline.points):

        angle = math.pi * i / 63

        point.co = (
            0.77 * math.cos(angle),
            0,
            0.25 + 0.90 * math.sin(angle),
            1
        )

    band = bpy.data.objects.new("Headband", curve)

    bpy.context.collection.objects.link(band)

    band.parent = root
    band.data.materials.append(plastic)

    # Auriculares laterales
    for side in [-1, 1]:

        box(
            "Ear cup",
            (side * 0.77, 0, 0),
            (0.40, 0.60, 0.83),
            plastic, root, 0.19
        )

        box(
            "Ear cushion",
            (side * 0.55, 0, 0),
            (0.22, 0.54, 0.72),
            cushion, root, 0.10
        )

    return root
