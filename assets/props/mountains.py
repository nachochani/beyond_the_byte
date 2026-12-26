import bpy
import math
import random

from pine_tree import material


def create_mountain(
    name,
    position,
    radius=5,
    height=6,
    color=(0.20, 0.32, 0.45),
    seed=42
):

    rng = random.Random(seed)

    rock = material(
        name + " rock",
        color
    )

    snow = material(
        "Mountain snow",
        (0.72, 0.82, 0.92)
    )

    vertices = []
    faces = []

    segments = 10

    peak_x = rng.uniform(-0.6, 0.6)
    peak_y = rng.uniform(-0.6, 0.6)

    levels = [
        (0.0, 1.0),
        (0.35, 0.68),
        (0.70, 0.30)
    ]

    for elevation, scale in levels:

        for index in range(segments):

            angle = math.tau * index / segments

            r = (
                radius
                * scale
                * rng.uniform(0.80, 1.15)
            )

            vertices.append((
                math.cos(angle) * r
                + peak_x * elevation,

                math.sin(angle) * r
                + peak_y * elevation,

                height * elevation
                + rng.uniform(-0.15, 0.15)
            ))

    vertices.append((
        peak_x,
        peak_y,
        height
    ))

    peak = len(vertices) - 1

    for level in range(2):

        for index in range(segments):

            a = level * segments + index

            b = (
                level * segments
                + (index + 1) % segments
            )

            c = b + segments
            d = a + segments

            faces.append((a, b, c))
            faces.append((a, c, d))

    for index in range(segments):

        a = 2 * segments + index

        b = (
            2 * segments
            + (index + 1) % segments
        )

        faces.append((a, b, peak))

    mesh = bpy.data.meshes.new(name)

    mesh.from_pydata(
        vertices,
        [],
        faces
    )

    mesh.update()

    obj = bpy.data.objects.new(
        name,
        mesh
    )

    bpy.context.collection.objects.link(obj)

    obj.location = position

    mesh.materials.append(rock)
    mesh.materials.append(snow)

    for polygon in mesh.polygons:

        average_z = sum(
            vertices[i][2]
            for i in polygon.vertices
        ) / len(polygon.vertices)

        if average_z > height * 0.65:
            polygon.material_index = 1

    return obj


def create_mountain_range(seed=42):

    rng = random.Random(seed)

    mountains = []

    layers = [
        (32, (0.32, 0.43, 0.56)),
        (23, (0.18, 0.29, 0.40))
    ]

    for layer, (y, color) in enumerate(layers):

        for index, x in enumerate(
            range(-24, 25, 6)
        ):

            mountain = create_mountain(
                name=f"Mountain {layer}_{index}",
                position=(
                    x,
                    y + rng.uniform(-2, 2),
                    -0.4
                ),
                radius=rng.uniform(4.5, 7),
                height=rng.uniform(5.5, 10),
                color=color,
                seed=seed + layer * 100 + index
            )

            mountains.append(mountain)

    return mountains