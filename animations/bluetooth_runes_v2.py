
import bpy
import sys
import math

from pathlib import Path
from mathutils import Vector

ROOT = Path(__file__).resolve().parent.parent

sys.path.insert(0, str(ROOT / "assets" / "characters"))
sys.path.insert(
    0,
    str(ROOT / "assets" / "environments")
)

from studio_environment import create_studio_environment

from viking import material

OUTPUT = ROOT / "episodes" / "001_bluetooth" / "renders"
OUTPUT.mkdir(parents=True, exist_ok=True)

# Limpiar escena
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)

scene = bpy.context.scene

scene.render.engine = "BLENDER_EEVEE"
scene.render.resolution_x = 540
scene.render.resolution_y = 960
scene.render.resolution_percentage = 100

scene.render.fps = 30
scene.frame_start = 1
scene.frame_end = 240


# ==========================================
# MATERIALES
# ==========================================

def emission_material(name, color, strength):

    mat = bpy.data.materials.new(name)
    mat.use_nodes = True

    nodes = mat.node_tree.nodes
    nodes.clear()

    emission = nodes.new("ShaderNodeEmission")
    emission.inputs["Color"].default_value = (*color, 1)
    emission.inputs["Strength"].default_value = strength

    output = nodes.new("ShaderNodeOutputMaterial")

    mat.node_tree.links.new(
        emission.outputs[0],
        output.inputs["Surface"]
    )

    return mat, emission


cyan, cyan_emission = emission_material(
    "Rune cyan",
    (0.04, 0.65, 1),
    1.5
)

ice, ice_emission = emission_material(
    "Rune ice",
    (0.35, 0.80, 1),
    1.5
)

white = material(
    "White text",
    (0.85, 0.92, 1)
)


# ==========================================
# FUNCIONES
# ==========================================

def control(name, location):

    bpy.ops.object.empty_add(location=location)

    obj = bpy.context.object
    obj.name = name

    return obj


def line(name, points, mat, parent, thickness=0.065):

    curve = bpy.data.curves.new(name, type="CURVE")

    curve.dimensions = "3D"
    curve.bevel_depth = thickness
    curve.bevel_resolution = 5
    curve.use_fill_caps = True

    spline = curve.splines.new("POLY")
    spline.points.add(len(points) - 1)

    for point, position in zip(spline.points, points):

        point.co = (*position, 1)

    obj = bpy.data.objects.new(name, curve)

    bpy.context.collection.objects.link(obj)

    obj.parent = parent
    obj.data.materials.append(mat)

    return obj


def text(name, body, location, size, mat, parent=None):

    bpy.ops.object.text_add()

    obj = bpy.context.object
    obj.name = name

    if parent:
        obj.parent = parent

    obj.location = location

    obj.rotation_euler.x = math.radians(90)

    obj.data.body = body
    obj.data.align_x = "CENTER"
    obj.data.align_y = "CENTER"

    obj.data.size = size
    obj.data.extrude = 0.008
    obj.data.bevel_depth = 0.004

    obj.data.materials.append(mat)

    return obj


def scale_key(obj, frame, scale):

    obj.scale = (scale,) * 3
    obj.keyframe_insert("scale", frame=frame)


def location_key(obj, frame, location):

    obj.location = location
    obj.keyframe_insert("location", frame=frame)


def rotation_key(obj, frame, rotation):

    obj.rotation_euler = tuple(
        math.radians(value)
        for value in rotation
    )

    obj.keyframe_insert(
        "rotation_euler",
        frame=frame
    )


# ==========================================
# RUNA HAGALL
# ==========================================

hagall = control(
    "Hagall rune",
    (-1.20, 0, 3.1)
)

h_vertical = line(
    "Hagall vertical",
    [
        (0, 0, -0.90),
        (0, 0, 0.90)
    ],
    cyan,
    hagall
)

line(
    "Hagall diagonal A",
    [
        (-0.45, 0, -0.45),
        (0.45, 0, 0.45)
    ],
    cyan,
    hagall
)

line(
    "Hagall diagonal B",
    [
        (-0.45, 0, 0.45),
        (0.45, 0, -0.45)
    ],
    cyan,
    hagall
)


# ==========================================
# RUNA BJARKAN
# ==========================================

bjarkan = control(
    "Bjarkan rune",
    (1.20, 0, 3.1)
)

line(
    "Bjarkan vertical",
    [
        (0, 0, -0.90),
        (0, 0, 0.90)
    ],
    ice,
    bjarkan
)

line(
    "Bjarkan branches",
    [
        (0, 0, 0.90),
        (0.45, 0, 0.45),
        (0, 0, 0),
        (0.45, 0, -0.45),
        (0, 0, -0.90)
    ],
    ice,
    bjarkan
)


# ==========================================
# TEXTOS
# ==========================================

h_label = text(
    "Hagall label",
    "HAGALL",
    (0, -0.10, -1.30),
    0.30,
    white,
    hagall
)

h_initial = text(
    "H initial",
    "H",
    (0, -0.10, -1.75),
    0.48,
    cyan,
    hagall
)

b_label = text(
    "Bjarkan label",
    "BJARKAN",
    (0, -0.10, -1.30),
    0.30,
    white,
    bjarkan
)

b_initial = text(
    "B initial",
    "B",
    (0, -0.10, -1.75),
    0.48,
    ice,
    bjarkan
)

plus = text(
    "Plus sign",
    "+",
    (0, -0.10, 3.1),
    0.50,
    white
)

title = text(
    "Final title",
    "BLUETOOTH",
    (0, -0.15, 1.25),
    0.48,
    cyan
)


# ==========================================
# ANIMACION DE APARICION
# ==========================================

for obj, delay in [
    (hagall, 1),
    (bjarkan, 25)
]:

    for frame, scale in [
        (1, 0),
        (delay, 0),
        (delay + 20, 1.12),
        (delay + 32, 1)
    ]:

        scale_key(obj, frame, scale)


# Rotacion inicial de las runas
for obj, direction in [
    (hagall, -1),
    (bjarkan, 1)
]:

    for frame, angle in [
        (1, direction * 65),
        (35, direction * 15),
        (65, 0),
        (240, 0)
    ]:

        rotation_key(
            obj, frame, (0, 0, angle)
        )


# Aparicion de nombres e iniciales
for obj, delay in [
    (h_label, 30),
    (h_initial, 45),
    (b_label, 55),
    (b_initial, 70),
    (plus, 65)
]:

    for frame, scale in [
        (1, 0),
        (delay, 0),
        (delay + 15, 1),
        (120, 1),
        (140, 0)
    ]:

        scale_key(obj, frame, scale)


# ==========================================
# FUSION DE LAS RUNAS
# ==========================================

for obj, direction in [
    (hagall, -1),
    (bjarkan, 1)
]:

    for frame, x, z in [
        (1, direction * 1.20, 3.1),
        (90, direction * 1.20, 3.1),
        (120, direction * 1.35, 3.1),
        (160, 0, 3.1),
        (190, 0, 3.25),
        (240, 0, 3.35)
    ]:

        location_key(
            obj, frame, (x, 0, z)
        )

    for frame, scale in [
        (100, 1),
        (160, 1),
        (175, 1.12),
        (195, 1.25),
        (240, 1.40)
    ]:

        scale_key(obj, frame, scale)


# Eliminar la linea vertical duplicada
# cuando ambas runas se superponen

scale_key(h_vertical, 145, 1)
scale_key(h_vertical, 160, 0)


# Unificar el color durante la fusion
color_input = cyan_emission.inputs["Color"]

color_input.default_value = (0.04, 0.65, 1, 1)
color_input.keyframe_insert(
    "default_value", frame=140
)

color_input.default_value = (0.35, 0.80, 1, 1)
color_input.keyframe_insert(
    "default_value", frame=160
)


# Destello al completar el simbolo

for shader in [cyan_emission, ice_emission]:

    strength = shader.inputs["Strength"]

    for frame, value in [
        (1, 1.5),
        (90, 1.5),
        (110, 1.8),
        (120, 2.2),
        (130, 1.8),
        (140, 2.8),
        (150, 3.5),
        (156, 4.2),
        (160, 5.5),
        (168, 3.0),
        (180, 2.0),
        (240, 1.8)
    ]:

        strength.default_value = value

        strength.keyframe_insert(
            "default_value",
            frame=frame
        )

# Titulo final
for frame, scale in [
    (1, 0),
    (170, 0),
    (190, 1.12),
    (205, 1),
    (240, 1)
]:

    scale_key(title, frame, scale)


# ==========================================
# ANILLOS DE ENERGIA
# ==========================================

for index in range(3):

    ring_material, ring_emission = emission_material(
        f"Fusion energy {index}",
        (0.015, 0.40, 1.0),
        1.8
    )

    ring = control(
        f"Energy ring {index}",
        (0, 0, 3.1)
    )

    points = []

    for i in range(129):

        angle = 2 * math.pi * i / 128

        points.append((
            math.cos(angle),
            0,
            math.sin(angle)
        ))

    circle = line(
        f"Energy circle {index}",
        points,
        ring_material,
        ring,
        0.018
    )

    delay = 155 + index * 12
    end = delay + 45

    # Expansion
    for frame, scale in [
        (1, 0.20),
        (delay, 0.20),
        (delay + 10, 0.8),
        (delay + 30, 1.7),
        (end, 2.4)
    ]:

        scale_key(ring, frame, scale)

    # Grosor progresivo
    for frame, thickness in [
        (1, 0),
        (delay, 0),
        (delay + 5, 0.018),
        (delay + 20, 0.012),
        (end, 0)
    ]:

        circle.data.bevel_depth = thickness

        circle.data.keyframe_insert(
            "bevel_depth",
            frame=frame
        )

    # Desvanecimiento luminoso
    strength = ring_emission.inputs["Strength"]

    for frame, value in [
        (1, 0),
        (delay, 0),
        (delay + 5, 2.5),
        (delay + 15, 1.5),
        (delay + 30, 0.5),
        (end, 0)
    ]:

        strength.default_value = value

        strength.keyframe_insert(
            "default_value",
            frame=frame
        )

# ==========================================
# ESCENARIO
# ==========================================

floor_mat = material(
    "Studio floor",
    (0.012, 0.035, 0.085),
    roughness=0.75
)

bpy.ops.mesh.primitive_plane_add(
    size=200,
    location=(0, 0, -0.025)
)

floor_obj = bpy.context.object
floor_obj.data.materials.append(floor_mat)


def aim(obj, target):

    direction = Vector(target) - obj.location

    obj.rotation_euler = direction.to_track_quat(
        "-Z", "Y"
    ).to_euler()


def area_light(name, location, power, color, size):

    bpy.ops.object.light_add(
        type="AREA",
        location=location
    )

    light = bpy.context.object
    light.name = name

    light.data.energy = power
    light.data.color = color
    light.data.size = size

    aim(light, (0, 0, 2.5))


area_light(
    "Key", (-4, -5, 7),
    850, (0.85, 0.95, 1), 5
)

area_light(
    "Rim", (4, 4, 6),
    1000, (0.18, 0.45, 1), 4
)

area_light(
    "Fill", (4, -4, 4),
    350, (0.7, 0.85, 1), 4
)

scene.world.color = (0.012, 0.018, 0.035)


# ==========================================
# CAMARA
# ==========================================

bpy.ops.object.camera_add(
    location=(0, -14, 5)
)

camera = bpy.context.object

camera.data.type = "ORTHO"

scene.camera = camera

aim(camera, (0, 0, 2.7))

for frame, zoom in [
    (1, 8.8),
    (100, 8.8),
    (160, 8.4),
    (240, 7.5)
]:

    camera.data.ortho_scale = zoom

    camera.data.keyframe_insert(
        "ortho_scale", frame=frame
    )

# ==========================================
# TECHNOLOGY STUDIO
# ==========================================

studio = create_studio_environment(
    floor_z=-0.025,
    frame_end=240,
    particle_count=180,
    existing_floor=floor_obj,
    seed=42,
    holograms=False,
    background_halo=True,
    energy_bursts=False,
    circuits=False
)


# ==========================================
# GUARDAR ESCENA
# ==========================================

scene.render.image_settings.media_type = "IMAGE"
scene.render.image_settings.file_format = "PNG"

scene.frame_set(100)

bpy.ops.wm.save_as_mainfile(
    filepath=str(OUTPUT / "bluetooth_runes_v2.blend")
)

for frame in [
    50, 100, 140, 155,
    160, 175, 200, 240
]:

    scene.frame_set(frame)

    scene.render.filepath = str(
        OUTPUT / f"bluetooth_runes_v2_{frame:03d}.png"
    )

    bpy.ops.render.render(write_still=True)

print("Animacion de runas V2 generada correctamente")
