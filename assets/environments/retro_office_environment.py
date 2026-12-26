import bpy
import math
import random

from mathutils import Vector
from viking import material


def create_retro_office_environment(seed=42):

    rng = random.Random(seed)

    collection = bpy.data.collections.new(
        "Retro Office Environment"
    )

    bpy.context.scene.collection.children.link(
        collection
    )

    # Materiales

    wall = material(
        "Office wall",
        (0.52, 0.45, 0.34),
        roughness=0.85
    )

    floor = material(
        "Office floor",
        (0.22, 0.17, 0.12),
        roughness=0.75
    )

    wood = material(
        "Office furniture",
        (0.30, 0.16, 0.075),
        roughness=0.55
    )

    dark_wood = material(
        "Dark wood",
        (0.14, 0.075, 0.035)
    )

    cream = material(
        "Office cream",
        (0.78, 0.73, 0.60)
    )

    glass = material(
        "Window blue",
        (0.28, 0.53, 0.72),
        roughness=0.25
    )

    paper = material(
        "Office paper",
        (0.88, 0.84, 0.72)
    )

    dark = material(
        "Office dark",
        (0.045, 0.045, 0.04)
    )

    book_materials = [
        material("Binder red", (0.42, 0.08, 0.055)),
        material("Binder blue", (0.055, 0.16, 0.32)),
        material("Binder green", (0.08, 0.25, 0.16)),
        material("Binder beige", (0.55, 0.44, 0.28))
    ]

    def move_to_collection(obj):

        for col in list(obj.users_collection):
            col.objects.unlink(obj)

        collection.objects.link(obj)

        return obj

    def box(name, location, dimensions, mat,
            bevel=0.025):

        bpy.ops.mesh.primitive_cube_add(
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

        if bevel > 0:

            mod = obj.modifiers.new(
                "Rounded edges", "BEVEL"
            )

            mod.width = bevel
            mod.segments = 3

            obj.modifiers.new(
                "Normals", "WEIGHTED_NORMAL"
            )

        obj.data.materials.append(mat)

        return move_to_collection(obj)

    def text(name, body, location, size, mat):

        bpy.ops.object.text_add(
            location=location,
            rotation=(math.radians(90), 0, 0)
        )

        obj = bpy.context.object
        obj.name = name
        obj.data.body = body
        obj.data.size = size
        obj.data.align_x = "CENTER"
        obj.data.align_y = "CENTER"
        obj.data.materials.append(mat)

        return move_to_collection(obj)

    # ==========================================
    # ESTRUCTURA DE LA OFICINA
    # ==========================================

    box(
        "Office floor",
        (0, 0, -0.12),
        (30, 30, 0.20),
        floor,
        0
    )

    box(
        "Back wall",
        (0, 3.5, 4),
        (14, 0.20, 8),
        wall
    )

    box(
        "Left wall",
        (-5, 0, 4),
        (0.20, 7, 8),
        wall
    )

    box(
        "Back baseboard",
        (0, 3.35, 0.14),
        (14, 0.10, 0.28),
        dark_wood
    )

    # ==========================================
    # VENTANA
    # ==========================================

    window_x = -2.05
    window_z = 3.85

    box(
        "Window frame",
        (window_x, 3.34, window_z),
        (2.35, 0.18, 2.35),
        cream
    )

    box(
        "Window glass",
        (window_x, 3.22, window_z),
        (2.10, 0.06, 2.10),
        glass
    )

    box(
        "Window vertical frame",
        (window_x, 3.15, window_z),
        (0.09, 0.12, 2.10),
        cream
    )

    box(
        "Window horizontal frame",
        (window_x, 3.15, window_z),
        (2.10, 0.12, 0.09),
        cream
    )

    box(
        "Window sill",
        (window_x, 3.10, 2.65),
        (2.55, 0.45, 0.13),
        wood
    )

    # ==========================================
    # ESTANTERIA
    # ==========================================

    shelf_x = 2.25
    shelf_y = 2.80

    box(
        "Bookshelf back",
        (shelf_x, 3.22, 1.90),
        (1.65, 0.12, 3.80),
        dark_wood
    )

    for x in [-0.80, 0.80]:

        box(
            "Bookshelf side",
            (shelf_x + x, shelf_y, 1.90),
            (0.12, 0.85, 3.80),
            wood
        )

    for level in range(5):

        z = 0.10 + level * 0.90

        box(
            "Shelf board",
            (shelf_x, shelf_y, z),
            (1.65, 0.85, 0.12),
            wood
        )

    # Carpetas y manuales

    for level in range(4):

        base_z = 0.16 + level * 0.90

        for index in range(6):

            height = rng.uniform(0.42, 0.68)
            x = shelf_x - 0.58 + index * 0.23

            box(
                "Office binder",
                (x, shelf_y - 0.06,
                 base_z + height / 2),
                (0.19, 0.48, height),
                rng.choice(book_materials),
                0.015
            )

            box(
                "Binder label",
                (x, shelf_y - 0.31,
                 base_z + height * 0.72),
                (0.12, 0.015, 0.14),
                paper,
                0.005
            )

    # ==========================================
    # CALENDARIO
    # ==========================================

    box(
        "Calendar backing",
        (0.55, 3.30, 3.50),
        (0.80, 0.10, 1.0),
        dark_wood
    )

    box(
        "Calendar paper",
        (0.55, 3.23, 3.50),
        (0.72, 0.035, 0.92),
        paper
    )

    text(
        "Calendar year",
        "1996",
        (0.55, 3.20, 3.80),
        0.20,
        dark
    )

    for row in range(5):

        for column in range(7):

            box(
                "Calendar day",
                (
                    0.28 + column * 0.09,
                    3.20,
                    3.56 - row * 0.09
                ),
                (0.055, 0.012, 0.045),
                cream,
                0
            )

    # ==========================================
    # RELOJ DE PARED
    # ==========================================

    clock_x = 0.65
    clock_y = 3.25
    clock_z = 5.05

    # Marco y esfera

    for name, radius, depth, y, mat in [
        ("Clock frame", 0.43, 0.12, clock_y, dark_wood),
        ("Clock face", 0.38, 0.04, clock_y - 0.08, paper)
    ]:

        bpy.ops.mesh.primitive_cylinder_add(
            vertices=64,
            radius=radius,
            depth=depth,
            location=(clock_x, y, clock_z),
            rotation=(math.radians(90), 0, 0)
        )

        obj = bpy.context.object
        obj.name = name
        obj.data.materials.append(mat)

        move_to_collection(obj)

    # Marcas de las horas

    for index in range(12):

        angle = index * math.pi / 6

        tick = box(
            "Clock hour mark",
            (
                clock_x + math.sin(angle) * 0.32,
                clock_y - 0.115,
                clock_z + math.cos(angle) * 0.32
            ),
            (0.022, 0.015, 0.055),
            dark,
            0.004
        )

        tick.rotation_euler.y = angle

    # Agujas

    for name, length, angle in [
        ("Hour hand", 0.17, -55),
        ("Minute hand", 0.27, 60)
    ]:

        angle = math.radians(angle)

        hand = box(
            name,
            (
                clock_x + math.sin(angle) * length / 2,
                clock_y - 0.14,
                clock_z + math.cos(angle) * length / 2
            ),
            (0.025, 0.025, length),
            dark,
            0.005
        )

        hand.rotation_euler.y = angle

    # ==========================================
    # POSTER INFORMATICO
    # ==========================================

    poster_mat = material(
        "Poster navy",
        (0.035, 0.10, 0.19)
    )

    poster_ink = material(
        "Poster ink",
        (0.55, 0.78, 0.83)
    )

    box(
        "Technology poster frame",
        (-2.05, 3.30, 5.85),
        (1.90, 0.10, 0.90),
        dark_wood
    )

    box(
        "Technology poster",
        (-2.05, 3.23, 5.85),
        (1.78, 0.035, 0.78),
        poster_mat
    )

    text(
        "Poster title",
        "THE FUTURE",
        (-2.05, 3.20, 5.99),
        0.20,
        poster_ink
    )

    text(
        "Poster subtitle",
        "IS WIRELESS",
        (-2.05, 3.20, 5.71),
        0.17,
        poster_ink
    )

    # ==========================================
    # SEGUNDERO ANIMADO
    # ==========================================

    red = material(
        "Clock second hand",
        (0.55, 0.045, 0.025)
    )

    bpy.ops.object.empty_add(
        location=(
            clock_x,
            clock_y - 0.17,
            clock_z
        )
    )

    second_pivot = bpy.context.object
    second_pivot.name = "Clock second hand pivot"

    move_to_collection(second_pivot)

    second_hand = box(
        "Clock second hand",
        (0, 0, 0),
        (0.012, 0.015, 0.32),
        red,
        0.003
    )

    second_hand.parent = second_pivot
    second_hand.location = (0, 0, 0.13)

    # Avanzar 6 grados por segundo

    for second in range(10):

        frame = 1 + second * 30

        second_pivot.rotation_euler.y = math.radians(
            120 + second * 6
        )

        second_pivot.keyframe_insert(
            "rotation_euler",
            frame=frame
        )

        if frame > 1:

            second_pivot.rotation_euler.y = math.radians(
                120 + (second - 1) * 6
            )

            second_pivot.keyframe_insert(
                "rotation_euler",
                frame=frame - 1
            )

    return collection