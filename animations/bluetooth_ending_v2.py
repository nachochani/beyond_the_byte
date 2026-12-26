
import bpy
import sys
import math

from pathlib import Path
from mathutils import Vector

ROOT = Path(__file__).resolve().parent.parent

sys.path.insert(0, str(ROOT / "assets" / "characters"))
sys.path.insert(0, str(ROOT / "assets" / "props"))
sys.path.insert(
    0,
    str(ROOT / "assets" / "environments")
)

from studio_environment import create_studio_environment

from viking import material

from electronic_devices import (
    create_phone,
    create_headphones,
    control
)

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
scene.frame_end = 210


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
    "Wireless signal",
    (0.015, 0.15, 0.65),
    0.85
)

pulse_mat, pulse_emission = emission_material(
    "Wireless data pulse",
    (0.35, 0.85, 1.0),
    4.0
)

phone_logo_mat, _ = emission_material(
    "Phone Bluetooth display",
    (0.015, 0.45, 1.0),
    2.5
)

symbol_mat, symbol_emission = emission_material(
    "Bluetooth symbol",
    (0.15, 0.75, 1),
    1.8
)


# ==========================================
# FUNCIONES
# ==========================================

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


def line(name, points, thickness, mat, parent=None):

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

    obj.data.materials.append(mat)

    if parent:
        obj.parent = parent

    return obj


def create_symbol(name, mat, parent=None):

    root = control(name)

    if parent:
        root.parent = parent

    line(
        "Bluetooth vertical",
        [(0, 0, -0.75), (0, 0, 0.75)],
        0.055, mat, root
    )

    line(
        "Bluetooth upper",
        [
            (-0.42, 0, -0.42),
            (0.38, 0, 0.38),
            (0, 0, 0.75)
        ],
        0.055, mat, root
    )

    line(
        "Bluetooth lower",
        [
            (-0.42, 0, 0.42),
            (0.38, 0, -0.38),
            (0, 0, -0.75)
        ],
        0.055, mat, root
    )

    return root


# ==========================================
# DISPOSITIVOS
# ==========================================

phone = create_phone()
headphones = create_headphones()

phone.location = (-1.05, 0, 2.40)
headphones.location = (1.05, 0, 2.10)

# Simbolo en la pantalla del celular
phone_logo = create_symbol(
    "Phone Bluetooth",
    phone_logo_mat,
    phone
)

phone_logo.location = (0, -0.15, 0)
phone_logo.scale = (0.65,) * 3


# Aparicion de los dispositivos
for obj, delay, size in [
    (phone, 1, 1.05),
    (headphones, 20, 1.05)
]:

    for frame, scale in [
        (1, 0),
        (delay, 0),
        (delay + 25, size * 1.10),
        (delay + 40, size)
    ]:

        scale_key(obj, frame, scale)


# Movimiento de flotacion
for frame in range(1, 211, 7):

    phone_z = 2.40 + math.sin(frame * 0.045) * 0.10

    headphones_z = 2.10 + math.sin(
        frame * 0.045 + 1.5
    ) * 0.10

    location_key(
        phone,
        frame,
        (-1.05, 0, phone_z)
    )

    location_key(
        headphones,
        frame,
        (1.05, 0, headphones_z)
    )


# Rotacion suave
for frame, angle in [
    (1, -25),
    (60, -12),
    (120, 8),
    (210, -8)
]:

    rotation_key(
        phone,
        frame,
        (0, -8, angle)
    )

    rotation_key(
        headphones,
        frame,
        (0, 0, -angle)
    )


# ==========================================
# CONEXION INALAMBRICA DINAMICA
# ==========================================

def wireless_point(t):

    # Borde derecho del telefono
    start = phone.matrix_world @ Vector(
        (0.55, -0.12, 0.15)
    )

    # Auricular izquierdo
    end = headphones.matrix_world @ Vector(
        (-0.77, -0.30, 0.30)
    )

    point = start.lerp(end, t)

    # Curvatura de la conexion
    point.z += math.sin(math.pi * t) * 0.45

    return point


scene.frame_set(50)

points = [
    wireless_point(i / 64)
    for i in range(65)
]

connection = line(
    "Wireless connection",
    points,
    0.016,
    cyan
)

# Actualizar la geometria de la conexion
# siguiendo el movimiento de los dispositivos

spline = connection.data.splines[0]

for frame in range(50, 211):

    scene.frame_set(frame)

    for i, point in enumerate(spline.points):

        position = wireless_point(i / 64)

        point.co = (*position, 1)

        point.keyframe_insert(
            "co",
            frame=frame
        )


# Aparicion progresiva de la conexion

for frame, value in [
    (1, 0),
    (50, 0),
    (85, 1),
    (210, 1)
]:

    connection.data.bevel_factor_end = value

    connection.data.keyframe_insert(
        "bevel_factor_end",
        frame=frame
    )


# Pulsos de informacion

for index in range(3):

    bpy.ops.mesh.primitive_uv_sphere_add(
        radius=0.075
    )

    pulse = bpy.context.object
    pulse.name = f"Wireless pulse {index}"
    pulse.data.materials.append(pulse_mat)

    start_frame = 85 + index * 15

    for frame in range(1, 211):

        scene.frame_set(frame)

        if frame < start_frame:

            pulse.scale = (0, 0, 0)

        else:

            t = ((frame - start_frame) % 45) / 44

            pulse.location = wireless_point(t)

            size = math.sin(math.pi * t)

            pulse.scale = (size,) * 3

        pulse.keyframe_insert(
            "location",
            frame=frame
        )

        pulse.keyframe_insert(
            "scale",
            frame=frame
        )

# ==========================================
# SIMBOLO FINAL
# ==========================================

symbol = create_symbol(
    "Final Bluetooth",
    symbol_mat
)

symbol.location = (0, -0.25, 4.35)

for frame, scale in [
    (1, 0),
    (90, 0),
    (115, 0.95),
    (130, 0.80),
    (170, 1.05),
    (210, 1.20)
]:

    scale_key(symbol, frame, scale)


# Transicion de cian a dorado
color = symbol_emission.inputs["Color"]

for frame, value in [
    (1, (0.15, 0.75, 1, 1)),
    (140, (0.15, 0.75, 1, 1)),
    (180, (1, 0.58, 0.12, 1)),
    (210, (1, 0.75, 0.30, 1))
]:

    color.default_value = value

    color.keyframe_insert(
        "default_value", frame=frame
    )


# ==========================================
# ONDAS DE ENERGIA
# ==========================================

for index in range(3):

    ring = control(f"Signal ring {index}")
    ring.location = (0, 0, 0.05)

    points = []

    for i in range(97):

        angle = 2 * math.pi * i / 96

        points.append((
            math.cos(angle),
            math.sin(angle),
            0
        ))

    line(
        "Signal circle",
        points,
        0.018,
        cyan,
        ring
    )

    delay = 30 + index * 20

    scale_key(ring, 1, 0)
    scale_key(ring, delay, 0)

    for start in range(delay, 211, 60):

        scale_key(ring, start, 0)
        scale_key(ring, start + 1, 0.35)
        scale_key(ring, start + 55, 2.65)
        scale_key(ring, start + 59, 0)


# ==========================================
# ESCENARIO
# ==========================================

floor = material(
    "Studio floor",
    (0.012, 0.035, 0.085),
    roughness=0.75
)

bpy.ops.mesh.primitive_plane_add(
    size=200,
    location=(0, 0, -0.025)
)

floor_obj = bpy.context.object
floor_obj.data.materials.append(floor)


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
    location=(0, -14, 5.5)
)

camera = bpy.context.object
camera.data.type = "ORTHO"

scene.camera = camera

aim(camera, (0, 0, 2.6))

for frame, zoom in [
    (1, 9.8),
    (90, 9.4),
    (150, 9.0),
    (210, 8.6)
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
    frame_end=210,
    particle_count=180,
    existing_floor=floor_obj,
    seed=42,
    holograms=False,
    background_halo=True,
    energy_bursts=False,
    circuits=False
)

# ==========================================
# TRANSICION AMBIENTAL A DORADO
# ==========================================

for light_name, final_color in [
    ("Studio background blue", (1.0, 0.38, 0.06)),
    ("Studio background cyan", (1.0, 0.65, 0.18)),
    ("Atmospheric blue halo", (1.0, 0.48, 0.08))
]:

    light = studio.objects.get(light_name)

    if light is None:
        continue

    original_color = tuple(light.data.color)

    for frame, value in [
        (1, original_color),
        (140, original_color),
        (190, final_color),
        (210, final_color)
    ]:

        light.data.color = value

        light.data.keyframe_insert(
            "color",
            frame=frame
        )


# Transicion de las particulas ambientales

for material_name, final_color in [
    ("Particle blue", (0.85, 0.32, 0.05, 1)),
    ("Particle cyan", (1.0, 0.65, 0.18, 1)),
    ("Particle white", (1.0, 0.85, 0.50, 1))
]:

    mat = bpy.data.materials.get(material_name)

    if mat is None:
        continue

    shader = next(
        (
            node for node in mat.node_tree.nodes
            if node.type == "EMISSION"
        ),
        None
    )

    if shader is None:
        continue

    color_input = shader.inputs["Color"]
    original_color = tuple(color_input.default_value)

    for frame, value in [
        (1, original_color),
        (140, original_color),
        (190, final_color),
        (210, final_color)
    ]:

        color_input.default_value = value

        color_input.keyframe_insert(
            "default_value",
            frame=frame
        )


# Transicion de las conexiones y pulsos

for shader, final_color in [
    (cyan_emission, (0.85, 0.38, 0.05, 1)),
    (pulse_emission, (1.0, 0.80, 0.35, 1))
]:

    color_input = shader.inputs["Color"]
    original_color = tuple(color_input.default_value)

    for frame, value in [
        (1, original_color),
        (140, original_color),
        (190, final_color),
        (210, final_color)
    ]:

        color_input.default_value = value

        color_input.keyframe_insert(
            "default_value",
            frame=frame
        )


# ==========================================
# GUARDAR ESCENA
# ==========================================

scene.render.image_settings.media_type = "IMAGE"
scene.render.image_settings.file_format = "PNG"

scene.frame_set(150)

bpy.ops.wm.save_as_mainfile(
    filepath=str(OUTPUT / "bluetooth_ending_v2.blend")
)

for frame in [
    110, 160, 210
]:

    scene.frame_set(frame)

    scene.render.filepath = str(
        OUTPUT / f"bluetooth_ending_v2_{frame:03d}.png"
    )

    bpy.ops.render.render(write_still=True)

print("Animacion final V2 generada correctamente")