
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

# ==========================================
# APARICION PROGRESIVA DE LOS TERRITORIOS
# ==========================================

country_timings = {
    "Norway": (8, 32),
    "Sweden": (16, 40),
    "Finland": (24, 48),
    "Denmark": (32, 56)
}

for country_name, objects in countries.items():

    start_frame, end_frame = country_timings[country_name]

    animated_materials = {}

    for obj in objects:

        # Materiales independientes por pais

        for slot in obj.material_slots:

            original = slot.material

            if original is None:
                continue

            if original.name not in animated_materials:

                mat = original.copy()
                mat.name = f"{country_name}_{original.name}_Reveal"

                mat.surface_render_method = "DITHERED"

                nodes = mat.node_tree.nodes
                links = mat.node_tree.links

                output = next(
                    node for node in nodes
                    if node.type == "OUTPUT_MATERIAL"
                )

                original_shader = (
                    output.inputs["Surface"].links[0].from_socket
                )

                transparent = nodes.new(
                    "ShaderNodeBsdfTransparent"
                )

                mix = nodes.new("ShaderNodeMixShader")

                links.new(
                    transparent.outputs[0],
                    mix.inputs[1]
                )

                links.new(
                    original_shader,
                    mix.inputs[2]
                )

                links.new(
                    mix.outputs[0],
                    output.inputs["Surface"]
                )

                # Aparicion gradual

                for frame, opacity in [
                    (1, 0.0),
                    (start_frame, 0.0),
                    (start_frame + 8, 0.25),
                    (end_frame - 6, 0.85),
                    (end_frame, 1.0)
                ]:

                    mix.inputs[0].default_value = opacity

                    mix.inputs[0].keyframe_insert(
                        data_path="default_value",
                        frame=frame
                    )

                animated_materials[original.name] = mat

            slot.material = animated_materials[original.name]

        # Altura fija del territorio

        obj.location.z = 0.0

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
curve.bevel_depth = 0.018
curve.bevel_resolution = 3

spline = curve.splines.new("POLY")
spline.points.add(63)

for i, point in enumerate(spline.points):

    t = i / 63

    position = start.lerp(end, t)

    position.x -= math.sin(math.pi * t) * 0.18

    position.z += math.sin(math.pi * t) * 0.45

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

# Ocultar completamente la conexion
# hasta que comience su animacion

for frame, hidden in [
    (1, True),
    (80, True),
    (81, False),
    (180, False)
]:

    connection.hide_render = hidden

    connection.keyframe_insert(
        data_path="hide_render",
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

    ("DENMARK", 6.5, 54.5, 0.17, 60),

    ("NORWAY", 10.5, 63.5, 0.20, 40),

    ("SWEDEN", 15.0, 62.0, 0.20, 48),

    ("FINLAND", 26.0, 64.0, 0.20, 56)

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
camera.data.clip_start = 0.1
camera.data.clip_end = 100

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

# Camara estatica definitiva

camera.location = center + Vector((0, -3, 14))
camera.data.ortho_scale = zoom

aim(camera, center)

create_historical_title(camera)

# Guardar escena

# Guardar escena

scene.render.image_settings.media_type = "IMAGE"
scene.render.image_settings.file_format = "PNG"

scene.frame_set(120)

bpy.ops.wm.save_as_mainfile(
    filepath=str(
        OUTPUT / "scandinavia_v6.blend"
    )
)

# Previews

for frame in [
    15, 25, 35, 45, 55, 70, 120, 180
]:

    scene.frame_set(frame)

    scene.render.filepath = str(
        OUTPUT / f"scandinavia_v6_{frame:03d}.png"
    )

    bpy.ops.render.render(write_still=True)

print("Scandinavia V6 generado correctamente")