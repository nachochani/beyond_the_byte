import bpy
import math
import random

from mathutils import Vector


# ==========================================
# MATERIALES
# ==========================================

def emission_material(name, color, strength=1):

    mat = bpy.data.materials.new(name)
    mat.use_nodes = True

    nodes = mat.node_tree.nodes
    links = mat.node_tree.links

    nodes.clear()

    emission = nodes.new("ShaderNodeEmission")
    emission.inputs["Color"].default_value = (*color, 1)
    emission.inputs["Strength"].default_value = strength

    output = nodes.new("ShaderNodeOutputMaterial")

    links.new(
        emission.outputs[0],
        output.inputs["Surface"]
    )

    return mat


# ==========================================
# LINEAS
# ==========================================

def create_line(name, points, mat, thickness=0.005):

    curve = bpy.data.curves.new(name, "CURVE")
    curve.dimensions = "3D"
    curve.bevel_depth = thickness
    curve.bevel_resolution = 1

    spline = curve.splines.new("POLY")
    spline.points.add(len(points) - 1)

    for point, position in zip(spline.points, points):

        point.co = (*position, 1)

    obj = bpy.data.objects.new(name, curve)

    bpy.context.collection.objects.link(obj)

    obj.data.materials.append(mat)

    return obj


# ==========================================
# CUADRICULA CARTOGRAFICA
# ==========================================

def create_map_grid(
    size=20,
    spacing=0.65,
    z=0.005
):

    mat = emission_material(
        "Cartographic grid",
        (0.045, 0.12, 0.22),
        0.45
    )

    count = int(size / spacing / 2)

    for index in range(-count, count + 1):

        p = index * spacing

        create_line(
            "Grid longitude",
            [
                (p, -size / 2, z),
                (p, size / 2, z)
            ],
            mat,
            0.002
        )

        create_line(
            "Grid latitude",
            [
                (-size / 2, p, z),
                (size / 2, p, z)
            ],
            mat,
            0.002
        )

# ==========================================
# NIEVE LIGERA
# ==========================================

def create_map_snow(
    center=(0, 0, 0),
    count=100,
    frame_end=180,
    seed=42
):

    rng = random.Random(seed)

    mat = emission_material(
        "Map snow",
        (0.65, 0.80, 0.95),
        0.65
    )

    bpy.ops.mesh.primitive_ico_sphere_add(
        subdivisions=1,
        radius=1
    )

    template = bpy.context.object

    mesh = template.data
    mesh.materials.append(mat)

    for index in range(count):

        obj = bpy.data.objects.new(
            f"Map snow {index:03d}",
            mesh
        )

        bpy.context.collection.objects.link(obj)

        size = rng.uniform(0.008, 0.025)

        obj.scale = (size,) * 3

        x = center[0] + rng.uniform(-4.5, 4.5)
        y = center[1] + rng.uniform(-6, 6)
        z = rng.uniform(0.6, 3.0)

        obj.location = (x, y, z)

        obj.keyframe_insert(
            "location",
            frame=1
        )

        obj.location = (
            x + rng.uniform(0.2, 0.6),
            y - rng.uniform(0.7, 1.5),
            max(0.35, z - rng.uniform(0.1, 0.5))
        )

        obj.keyframe_insert(
            "location",
            frame=frame_end
        )

    bpy.data.objects.remove(
        template,
        do_unlink=True
    )


# ==========================================
# ONDAS DE LOS MARCADORES
# ==========================================

def create_marker_waves(
    name,
    position,
    delay,
    frame_end=180
):

    mat = emission_material(
        name + " wave material",
        (1.0, 0.48, 0.08),
        1.2
    )

    for index in range(3):

        points = []

        for step in range(65):

            angle = 2 * math.pi * step / 64

            points.append((
                math.cos(angle),
                math.sin(angle),
                0
            ))

        ring = create_line(
            name + f" wave {index}",
            points,
            mat,
            0.012
        )

        ring.location = position

        start = delay + index * 25
        end = start + 45

        if end > frame_end:
            end = frame_end

        for frame, scale in [
            (1, 0.08),
            (start, 0.08),
            (end, 0.42)
        ]:

            ring.scale = (scale,) * 3

            ring.keyframe_insert(
                "scale",
                frame=frame
            )

        for frame, depth in [
            (1, 0),
            (start, 0),
            (start + 5, 0.018),
            (end, 0)
        ]:

            ring.data.bevel_depth = depth

            ring.data.keyframe_insert(
                "bevel_depth",
                frame=frame
            )


# ==========================================
# ETIQUETAS GEOGRAFICAS
# ==========================================

def create_map_label(
    name,
    position,
    size=0.18,
    delay=50
):

    mat = emission_material(
        name + " label material",
        (0.78, 0.87, 0.95),
        0.8
    )

    curve = bpy.data.curves.new(
        name + " label",
        type="FONT"
    )

    curve.body = name
    curve.align_x = "CENTER"
    curve.align_y = "CENTER"
    curve.size = size
    curve.extrude = 0.001

    obj = bpy.data.objects.new(
        name + " label",
        curve
    )

    bpy.context.collection.objects.link(obj)

    obj.location = position
    obj.data.materials.append(mat)

    for frame, scale in [
        (1, 0),
        (delay, 0),
        (delay + 15, 1)
    ]:

        obj.scale = (scale,) * 3

        obj.keyframe_insert(
            "scale",
            frame=frame
        )

    return obj

# ==========================================
# PULSOS DE CONEXION
# ==========================================

def create_connection_pulses(
    connection,
    start_frame=120,
    frame_end=180,
    count=3
):

    mat = emission_material(
        "Golden connection pulse",
        (1.0, 0.82, 0.45),
        3.0
    )

    spline = connection.data.splines[0]

    points = [
        Vector(point.co[:3])
        for point in spline.points
    ]

    for index in range(count):

        start = start_frame + index * 12
        end = start + 30

        bpy.ops.mesh.primitive_ico_sphere_add(
            subdivisions=2,
            radius=0.045
        )

        pulse = bpy.context.object

        pulse.name = f"Golden pulse {index}"

        pulse.data.materials.append(mat)

        # Movimiento sobre la trayectoria

        for step, position in enumerate(points):

            t = step / (len(points) - 1)

            frame = start + t * (end - start)

            pulse.location = (
                connection.matrix_world @ position
            )

            pulse.keyframe_insert(
                "location",
                frame=frame
            )

        # Aparicion y desaparicion

        for frame, scale in [
            (1, 0),
            (start, 0),
            (start + 3, 1),
            (end - 3, 1),
            (end, 0)
        ]:

            pulse.scale = (scale,) * 3

            pulse.keyframe_insert(
                "scale",
                frame=frame
            )

# ==========================================
# TITULO HISTORICO
# ==========================================

def create_historical_title(camera):

    mat = emission_material(
        "Historical title gold",
        (0.90, 0.65, 0.30),
        1.3
    )

    elements = [

        ("10TH", 0.095, 0.365, 12),

        ("CENTURY", 0.045, 0.305, 22)

    ]

    for name, size, y, delay in elements:

        curve = bpy.data.curves.new(
            name + " title",
            type="FONT"
        )

        curve.body = name
        curve.align_x = "CENTER"
        curve.align_y = "CENTER"
        curve.size = size
        curve.extrude = 0

        obj = bpy.data.objects.new(
            name + " title",
            curve
        )

        bpy.context.collection.objects.link(obj)

        obj.data.materials.append(mat)

        obj.parent = camera

        obj.location = (0, y, -2)

        # Adaptar el titulo al zoom ortografico

        for axis in range(2):

            driver = obj.driver_add(
                "location", axis
            ).driver

            variable = driver.variables.new()
            variable.name = "zoom"
            variable.type = "SINGLE_PROP"

            variable.targets[0].id_type = "CAMERA"
            variable.targets[0].id = camera.data

            variable.targets[0].data_path = (
                "ortho_scale"
            )

            factor = 0 if axis == 0 else y

            driver.expression = f"zoom * {factor}"

        # Control de aparicion

        obj["reveal"] = 0.0

        for frame, value in [
            (1, 0),
            (delay, 0),
            (delay + 15, 1.08),
            (delay + 22, 1)
        ]:

            obj["reveal"] = value

            obj.keyframe_insert(
                data_path='["reveal"]',
                frame=frame
            )

        # Escala relativa a la camara

        for axis in range(3):

            driver = obj.driver_add(
                "scale", axis
            ).driver

            zoom = driver.variables.new()
            zoom.name = "zoom"
            zoom.type = "SINGLE_PROP"

            zoom.targets[0].id_type = "CAMERA"
            zoom.targets[0].id = camera.data
            zoom.targets[0].data_path = "ortho_scale"

            reveal = driver.variables.new()
            reveal.name = "reveal"
            reveal.type = "SINGLE_PROP"

            reveal.targets[0].id = obj

            reveal.targets[0].data_path = (
                '["reveal"]'
            )

            driver.expression = "zoom * reveal"