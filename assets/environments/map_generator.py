
import bpy
import json
import math

from mathutils import Vector
from mathutils.geometry import tessellate_polygon


def project(lon, lat):

    x = (lon - 15) * math.cos(math.radians(60))
    y = lat - 62

    return x * 0.32, y * 0.32


def create_land(name, coordinates, mat, height=0.20):

    points = [
        Vector((*project(lon, lat), 0))
        for lon, lat in coordinates[:-1]
    ]

    if len(points) < 3:
        return None

    n = len(points)

    vertices = [
        (p.x, p.y, 0) for p in points
    ] + [
        (p.x, p.y, height) for p in points
    ]

    faces = []

    # Superficie superior
    triangles = tessellate_polygon([points])

    for triangle in triangles:

        # Compatibilidad entre versiones de Blender
        indices = []

        for p in triangle:

            if isinstance(p, int):
                indices.append(p)
            else:
                indices.append(
                    min(
                        range(n),
                        key=lambda i: (points[i] - p).length
                    )
                )

        faces.append(tuple(i + n for i in indices))
        faces.append(tuple(reversed(indices)))

    # Paredes laterales
    for i in range(n):

        j = (i + 1) % n

        faces.append(
            (i, j, j + n, i + n)
        )

    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], faces)
    mesh.update()

    obj = bpy.data.objects.new(name, mesh)

    bpy.context.collection.objects.link(obj)

    obj.data.materials.append(mat)

    bevel = obj.modifiers.new("Rounded edges", "BEVEL")
    bevel.width = 0.025
    bevel.segments = 3

    obj.modifiers.new("Normals", "WEIGHTED_NORMAL")

    return obj


def create_map(filepath, materials):

    with open(filepath, encoding="utf-8") as file:
        data = json.load(file)

    countries = {}

    for feature in data["features"]:

        name = feature["properties"].get("ADMIN")

        if name not in materials:
            continue

        geometry = feature["geometry"]

        if geometry["type"] == "Polygon":
            polygons = [geometry["coordinates"]]

        elif geometry["type"] == "MultiPolygon":
            polygons = geometry["coordinates"]

        else:
            continue

        countries[name] = []

        for polygon in polygons:

            ring = polygon[0]

            # Excluir territorios alejados
            if not all(
                0 <= p[0] <= 35 and
                53 <= p[1] <= 72
                for p in ring
            ):
                continue

            obj = create_land(
                name,
                ring,
                materials[name]
            )

            if obj:
                countries[name].append(obj)

    return countries
