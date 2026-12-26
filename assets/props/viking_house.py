import bpy
import math

from pine_tree import material


def create_box(
    name,
    location,
    dimensions,
    mat,
    parent,
    rotation=(0, 0, 0)
):

    bpy.ops.mesh.primitive_cube_add(
        size=1,
        location=location
    )

    obj = bpy.context.object
    obj.name = name
    obj.dimensions = dimensions

    bpy.ops.object.transform_apply(
        location=False,
        rotation=False,
        scale=True
    )

    obj.rotation_euler = rotation
    obj.data.materials.append(mat)
    obj.parent = parent

    return obj


def create_viking_house(
    name,
    position=(0, 0, 0),
    scale=1.0,
    rotation=0
):

    root = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(root)

    wood = material(
        "Viking timber V4",
        (0.16, 0.075, 0.035)
    )

    dark_wood = material(
        "Viking dark timber V4",
        (0.065, 0.030, 0.015)
    )

    light_wood = material(
        "Viking carved timber V4",
        (0.32, 0.17, 0.075)
    )

    roof_mat = material(
        "Viking roof V4",
        (0.095, 0.055, 0.030)
    )

    snow = material(
        "Nordic snow",
        (0.80, 0.88, 0.95)
    )

    # Dimensiones

    width = 2.8
    length = 5.2
    wall_height = 1.5
    roof_height = 2.0

    ridge_z = wall_height + roof_height

    roof_angle = math.atan2(
        roof_height,
        width / 2
    )

    roof_length = math.hypot(
        width / 2,
        roof_height
    )

    # ======================================
    # PAREDES
    # ======================================

    create_box(
        name + " walls",
        (0, 0, wall_height / 2),
        (width, length, wall_height),
        wood,
        root
    )

    # Tablas horizontales

    for side in [-1, 1]:

        for index in range(6):

            create_box(
                name + " wall plank",
                (
                    side * (width / 2 + 0.015),
                    0,
                    0.15 + index * 0.24
                ),
                (0.06, length, 0.025),
                dark_wood,
                root
            )

    # Vigas estructurales laterales

    for side in [-1, 1]:

        for y in [-2.4, -1.2, 0, 1.2, 2.4]:

            create_box(
                name + " side beam",
                (
                    side * (width / 2 + 0.04),
                    y,
                    wall_height / 2
                ),
                (0.15, 0.18, wall_height),
                dark_wood,
                root
            )

    # ======================================
    # FACHADA
    # ======================================

    front_y = -length / 2

    for x in [-1.3, -0.65, 0.65, 1.3]:

        create_box(
            name + " front beam",
            (x, front_y - 0.04, 0.75),
            (0.14, 0.16, 1.5),
            dark_wood,
            root
        )

    # Puerta de madera

    create_box(
        name + " door",
        (0, front_y - 0.10, 0.65),
        (0.85, 0.12, 1.30),
        dark_wood,
        root
    )

    for x in [-0.28, 0, 0.28]:

        create_box(
            name + " door plank",
            (x, front_y - 0.18, 0.65),
            (0.24, 0.04, 1.22),
            wood,
            root
        )

    # Marco de la entrada

    for x in [-0.49, 0.49]:

        create_box(
            name + " door frame",
            (x, front_y - 0.19, 0.72),
            (0.15, 0.16, 1.44),
            light_wood,
            root
        )

    create_box(
        name + " door lintel",
        (0, front_y - 0.19, 1.43),
        (1.12, 0.18, 0.18),
        light_wood,
        root
    )

    # ======================================
    # FRONTONES TRIANGULARES
    # ======================================

    vertices = [
        (-width / 2, -length / 2, wall_height),
        (width / 2, -length / 2, wall_height),
        (0, -length / 2, ridge_z),

        (-width / 2, length / 2, wall_height),
        (width / 2, length / 2, wall_height),
        (0, length / 2, ridge_z)
    ]

    faces = [
        (0, 1, 2),
        (3, 5, 4),
        (0, 2, 5, 3),
        (1, 4, 5, 2),
        (0, 3, 4, 1)
    ]

    mesh = bpy.data.meshes.new(
        name + " gables"
    )

    mesh.from_pydata(vertices, [], faces)
    mesh.update()

    gables = bpy.data.objects.new(
        name + " gables",
        mesh
    )

    bpy.context.collection.objects.link(gables)

    gables.data.materials.append(wood)
    gables.parent = root

    # ======================================
    # TECHO PRONUNCIADO
    # ======================================

    for side in [-1, 1]:

        angle = side * roof_angle

        create_box(
            name + " roof",
            (
                side * width / 4,
                0,
                wall_height + roof_height / 2
            ),
            (
                roof_length + 0.40,
                length + 0.50,
                0.18
            ),
            roof_mat,
            root,
            rotation=(0, angle, 0)
        )

        create_box(
            name + " roof snow",
            (
                side * (
                    width / 4
                    + math.sin(roof_angle) * 0.15
                ),
                0,
                wall_height
                + roof_height / 2
                + math.cos(roof_angle) * 0.15
            ),
            (
                roof_length + 0.32,
                length + 0.42,
                0.13
            ),
            snow,
            root,
            rotation=(0, angle, 0)
        )

    # ======================================
    # VIGAS CRUZADAS VIKINGAS
    # ======================================

    for y in [
        -length / 2 - 0.28,
        length / 2 + 0.28
    ]:

        for side in [-1, 1]:

            create_box(
                name + " crossed roof beam",
                (
                    side * 0.53,
                    y,
                    ridge_z - 0.68
                ),
                (roof_length + 1.15, 0.18, 0.18),
                dark_wood,
                root,
                rotation=(
                    0,
                    side * roof_angle,
                    0
                )
            )

    # Viga superior

    create_box(
        name + " ridge",
        (0, 0, ridge_z + 0.10),
        (0.20, length + 0.75, 0.20),
        dark_wood,
        root
    )

    # Transformaciones finales

    root.location = position
    root.scale = (scale,) * 3
    root.rotation_euler.z = math.radians(rotation)

    return root