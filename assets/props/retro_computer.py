
import bpy

from viking import material


def create_retro_computer(name="Retro computer"):

    beige = material("CRT beige", (0.63, 0.56, 0.43))
    dark = material("CRT dark", (0.035, 0.045, 0.05))
    screen = material("CRT screen", (0.025, 0.12, 0.15))
    keys = material("Keyboard keys", (0.76, 0.72, 0.62))
    wood = material("Desk wood", (0.24, 0.13, 0.065))
    green = material("Power LED", (0.05, 0.85, 0.18))

    bpy.ops.object.empty_add(location=(0, 0, 0))

    root = bpy.context.object
    root.name = name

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
        modifier.segments = 4

        obj.modifiers.new("Normals", "WEIGHTED_NORMAL")
        obj.data.materials.append(mat)
        obj.parent = root

        return obj

    # Escritorio
    box(
        "Desk surface",
        (0, 0, 1.35),
        (2.9, 1.65, 0.16),
        wood,
        0.06
    )

    for x in [-1.25, 1.25]:
        for y in [-0.60, 0.60]:

            box(
                "Desk leg",
                (x, y, 0.65),
                (0.16, 0.16, 1.30),
                wood
            )

    # Gabinete horizontal
    box(
        "Desktop case",
        (0, 0.20, 1.60),
        (1.48, 1.10, 0.34),
        beige,
        0.07
    )

    box(
        "Floppy drive",
        (-0.28, -0.36, 1.65),
        (0.48, 0.04, 0.055),
        dark,
        0.01
    )

    box(
        "Power LED",
        (0.54, -0.36, 1.62),
        (0.07, 0.04, 0.035),
        green,
        0.01
    )

    # Base del monitor
    box(
        "Monitor stand",
        (0, 0.20, 1.83),
        (0.85, 0.75, 0.12),
        beige
    )

    # Monitor CRT
    box(
        "CRT body",
        (0, 0.28, 2.43),
        (1.48, 1.20, 1.12),
        beige,
        0.15
    )

    box(
        "CRT bezel",
        (0, -0.34, 2.43),
        (1.28, 0.10, 0.93),
        dark,
        0.09
    )

    box(
        "CRT display",
        (0, -0.40, 2.43),
        (1.14, 0.08, 0.79),
        screen,
        0.08
    )

    # Teclado
    box(
        "Keyboard",
        (-0.15, -0.59, 1.49),
        (1.38, 0.40, 0.10),
        beige,
        0.04
    )

    for row in range(4):
        for column in range(12):

            box(
                "Key",
                (
                    -0.75 + column * 0.105,
                    -0.73 + row * 0.085,
                    1.56
                ),
                (0.085, 0.065, 0.035),
                keys,
                0.012
            )

    # Mouse
    box(
        "Mouse",
        (0.98, -0.60, 1.50),
        (0.25, 0.36, 0.14),
        beige,
        0.065
    )

    return root
