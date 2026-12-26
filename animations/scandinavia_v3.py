
import bpy
import sys
import math

from pathlib import Path
from mathutils import Vector

ROOT = Path(__file__).resolve().parent.parent

sys.path.insert(
    0, str(ROOT / "assets" / "environments")
)

sys.path.insert(
    0, str(ROOT / "assets" / "characters")
)

from map_generator import create_map, project
from viking import material
from map_environment import (
    create_map_grid,
    create_map_snow,
    create_marker_waves,
    create_map_label,
    create_connection_pulses,
    emission_material,
    create_historical_title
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
scene.frame_end = 180

# Materiales

denmark_mat = material(
    "Denmark",
    (0.32, 0.24, 0.12),
    metallic=0.10,
    roughness=0.65
)

norway_mat = material(
    "Norway",
    (0.20, 0.32, 0.43),
    roughness=0.65
)

neutral_mat = material(
    "Neutral land",
    (0.10, 0.17, 0.24),
    roughness=0.75
)

ocean_mat = material(
    "Ocean",
    (0.008, 0.025, 0.055),
    roughness=0.85
)

# Material luminoso
glow = bpy.data.materials.new("Connection glow")
glow.use_nodes = True

nodes = glow.node_tree.nodes
nodes.clear()

emission = nodes.new("ShaderNodeEmission")
emission.inputs["Color"].default_value = (
    1.0, 0.55, 0.12, 1
)

emission.inputs["Strength"].default_value = 2.0

output = nodes.new("ShaderNodeOutputMaterial")

glow.node_tree.links.new(
    emission.outputs[0],
    output.inputs["Surface"]
)

# Crear mapa
countries = create_map(
    ROOT / "assets" / "maps" / "world.json",
    {
        "Denmark": denmark_mat,
        "Norway": norway_mat,
        "Sweden": neutral_mat,
        "Finland": neutral_mat
    }
)

# Aparicion de los territorios
for index, objects in enumerate(countries.values()):

    delay = index * 5

    for obj in objects:

        for frame, z in [
            (1, -0.35),
            (1 + delay, -0.35),
            (35 + delay, 0)
        ]:

            obj.location.z = z

            obj.keyframe_insert(
                "location", frame=frame
            )

# Oceano
bpy.ops.mesh.primitive_plane_add(
    size=2000,
    location=(0, 0, -0.025)
)

bpy.context.object.data.materials.append(ocean_mat)

create_map_grid(
    size=20,
    spacing=0.65,
    z=0.005
)

# Marcadores geograficos
def marker(name, lon, lat, delay):

    x, y = project(lon, lat)

    bpy.ops.mesh.primitive_uv_sphere_add(
        radius=0.075,
        location=(x, y, 0.28)
    )

    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(glow)

    for frame, scale in [
        (1, 0),
        (delay, 0),
        (delay + 12, 1.3),
        (delay + 20, 1),
        (180, 1)
    ]:

        obj.scale = (scale,) * 3
        obj.keyframe_insert("scale", frame=frame)



# Jelling y sur de Noruega
marker("Denmark marker", 9.42, 55.76, 45)
marker("Norway marker", 10.22, 59.05, 75)

create_marker_waves(
    "Denmark",
    (*project(9.42, 55.76), 0.25),
    delay=45
)

create_marker_waves(
    "Norway",
    (*project(10.22, 59.05), 0.25),
    delay=75
)

# Conexion animada
start = Vector((*project(9.42, 55.76), 0.28))
end = Vector((*project(10.22, 59.05), 0.28))

curve = bpy.data.curves.new(
    "Connection", type="CURVE"
)

curve.dimensions = "3D"
curve.bevel_depth = 0.014
curve.bevel_resolution = 2

spline = curve.splines.new("POLY")
spline.points.add(63)

for i, point in enumerate(spline.points):

    t = i / 63

    position = start.lerp(end, t)

    position.x -= math.sin(math.pi * t) * 0.18

    position.z += math.sin(math.pi * t) * 0.35

    point.co = (*position, 1)

connection = bpy.data.objects.new(
    "Animated connection", curve
)

bpy.context.collection.objects.link(connection)

connection.data.materials.append(glow)

for frame, value in [
    (1, 0),
    (80, 0),
    (120, 1),
    (180, 1)
]:

    curve.bevel_factor_end = value

    curve.keyframe_insert(
        "bevel_factor_end",
        frame=frame
    )

create_connection_pulses(
    connection,
    start_frame=120,
    frame_end=180,
    count=3
)

# Etiquetas geograficas

labels = [

    ("DENMARK", 6.5, 54.5, 0.17, 45),

    ("NORWAY", 10.5, 63.5, 0.20, 55),

    ("SWEDEN", 15.0, 62.0, 0.20, 60),

    ("FINLAND", 26.0, 64.0, 0.20, 65)

]

for name, lon, lat, size, delay in labels:

    x, y = project(lon, lat)

    create_map_label(
        name,
        (x, y, 0.27),
        size=size,
        delay=delay
    )


# Orientacion
def aim(obj, target):

    direction = Vector(target) - obj.location

    obj.rotation_euler = direction.to_track_quat(
        "-Z", "Y"
    ).to_euler()


# Iluminacion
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

    aim(light, (0, 0, 0))


area_light(
    "Key", (-4, -4, 8),
    650, (0.85, 0.93, 1), 6
)

area_light(
    "Rim", (4, 5, 6),
    500, (0.35, 0.55, 1), 5
)

area_light(
    "Fill", (4, -3, 4),
    200, (1.0, 0.85, 0.65), 4
)

scene.world.color = (0.015, 0.025, 0.05)

# Camara
bpy.ops.object.camera_add()

camera = bpy.context.object
camera.data.type = "ORTHO"
camera.data.clip_end = 2000

scene.camera = camera


# Calcular dimensiones del mapa
vertices = [
    vertex.co.copy()
    for objects in countries.values()
    for obj in objects
    for vertex in obj.data.vertices
]

min_x = min(v.x for v in vertices)
max_x = max(v.x for v in vertices)

min_y = min(v.y for v in vertices)
max_y = max(v.y for v in vertices)

center = Vector((
    (min_x + max_x) / 2,
    (min_y + max_y) / 2,
    0
))

map_width = max_x - min_x
map_height = max_y - min_y

aspect = (
    scene.render.resolution_x /
    scene.render.resolution_y
)

zoom = max(
    map_width / aspect,
    map_height
) * 1.30

create_map_snow(
    center=center,
    count=100,
    frame_end=180,
    seed=42
)

# Animacion de camara
for frame, offset, factor in [
    (1, (0, -5, 14), 1.10),
    (60, (0, -4, 14), 1.05),
    (120, (0, -3, 14), 1.00),
    (180, (0, -2, 14), 1.00)
]:

    camera.location = center + Vector(offset)
    camera.data.ortho_scale = zoom * factor

    aim(camera, center)

    camera.keyframe_insert(
        "location", frame=frame
    )

    camera.keyframe_insert(
        "rotation_euler", frame=frame
    )

    camera.data.keyframe_insert(
        "ortho_scale", frame=frame
    )

create_historical_title(camera)

# Guardar escena

scene.render.image_settings.media_type = "IMAGE"
scene.render.image_settings.file_format = "PNG"

scene.frame_set(120)

bpy.ops.wm.save_as_mainfile(
    filepath=str(
        OUTPUT / "scandinavia_v3.blend"
    )
)

# Previews

for frame in [15, 30, 60, 90, 120, 150, 180]:

    scene.frame_set(frame)

    scene.render.filepath = str(
        OUTPUT / f"scandinavia_v3_{frame:03d}.png"
    )

    bpy.ops.render.render(write_still=True)

print("Scandinavia V3 generado correctamente")