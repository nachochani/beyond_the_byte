import sys
import bpy
import math
from mathutils import Vector
from pathlib import Path

# ==========================================
# CONFIGURACION
# ==========================================

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(
    0,
    str(ROOT / "assets" / "environments")
)

from studio_environment import create_studio_environment
OUTPUT = ROOT / "episodes" / "001_bluetooth" / "renders"
OUTPUT.mkdir(parents=True, exist_ok=True)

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

# ==========================================
# MATERIALES
# ==========================================

def material(name, color, metallic=0,
             roughness=0.4, emission=0):

    mat = bpy.data.materials.new(name)
    mat.use_nodes = True

    nodes = mat.node_tree.nodes
    links = mat.node_tree.links

    nodes.clear()

    bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    output = nodes.new("ShaderNodeOutputMaterial")

    bsdf.inputs["Base Color"].default_value = (*color, 1)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Emission Color"].default_value = (*color, 1)
    bsdf.inputs["Emission Strength"].default_value = emission

    links.new(bsdf.outputs["BSDF"], output.inputs["Surface"])

    return mat


metal = material(
    "Stylized blue body",
    (0.035, 0.20, 0.65),
    metallic=0.15,
    roughness=0.38
)

glass = material(
    "Dark glass",
    (0.008, 0.018, 0.045),
    metallic=0.1,
    roughness=0.28
)

display = material(
    "OLED display",
    (0.012, 0.035, 0.09),
    roughness=0.35,
    emission=0.15
)

black = material(
    "Black details",
    (0.005, 0.008, 0.015),
    roughness=0.3
)

cyan = material(
    "Bluetooth neon",
    (0.015, 0.45, 1),
    roughness=0.25,
    emission=4.5
)

wave_mat = material(
    "Wireless waves",
    (0.015, 0.4, 1),
    emission=1.8
)

floor_mat = material(
    "Studio background",
    (0.012, 0.025, 0.065),
    roughness=0.8
)

# ==========================================
# RECTANGULOS REDONDEADOS
# ==========================================

def rounded_panel(name, width, height, depth,
                  radius, location, mat):

    outline = []

    corners = [
        (width / 2 - radius, height / 2 - radius, 0),
        (-width / 2 + radius, height / 2 - radius, 90),
        (-width / 2 + radius, -height / 2 + radius, 180),
        (width / 2 - radius, -height / 2 + radius, 270)
    ]

    for cx, cz, start in corners:
        for i in range(13):
            angle = math.radians(start + i * 90 / 12)

            x = cx + radius * math.cos(angle)
            z = cz + radius * math.sin(angle)

            outline.append((x, z))

    count = len(outline)

    vertices = [
        (x, y, z)
        for y in [-depth / 2, depth / 2]
        for x, z in outline
    ]

    faces = [
        tuple(range(count)),
        tuple(reversed(range(count, count * 2)))
    ]

    for i in range(count):
        j = (i + 1) % count
        faces.append((j, i, i + count, j + count))

    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], faces)
    mesh.update()

    obj = bpy.data.objects.new(name, mesh)
    scene.collection.objects.link(obj)

    obj.location = location
    obj.data.materials.append(mat)

    bevel = obj.modifiers.new("Soft edges", "BEVEL")
    bevel.width = min(depth * 0.22, 0.045)
    bevel.segments = 4

    obj.modifiers.new("Weighted normals", "WEIGHTED_NORMAL")

    return obj


# ==========================================
# SMARTPHONE
# ==========================================

phone = rounded_panel(
    "Aluminum body",
    2.25, 4.35, 0.25, 0.25,
    (0, 0, 0), metal
)

front = rounded_panel(
    "Front glass",
    2.19, 4.29, 0.045, 0.23,
    (0, -0.135, 0), glass
)

screen = rounded_panel(
    "OLED screen",
    2.06, 4.16, 0.02, 0.21,
    (0, -0.165, 0), display
)

notch = rounded_panel(
    "Front camera island",
    0.48, 0.13, 0.025, 0.06,
    (0, -0.183, 1.88), black
)

power = rounded_panel(
    "Power button",
    0.055, 0.48, 0.14, 0.02,
    (1.13, 0, 0.85), metal
)

volume_up = rounded_panel(
    "Volume up",
    0.055, 0.35, 0.14, 0.02,
    (-1.13, 0, 1.05), metal
)

volume_down = rounded_panel(
    "Volume down",
    0.055, 0.35, 0.14, 0.02,
    (-1.13, 0, 0.60), metal
)

# ==========================================
# SIMBOLO BLUETOOTH
# ==========================================

def line(name, points, mat, thickness=0.065):

    curve = bpy.data.curves.new(name, "CURVE")
    curve.dimensions = "3D"
    curve.bevel_depth = thickness
    curve.bevel_resolution = 6
    curve.use_fill_caps = True

    spline = curve.splines.new("POLY")
    spline.points.add(len(points) - 1)

    for point, coords in zip(spline.points, points):
        point.co = (*coords, 1)

    obj = bpy.data.objects.new(name, curve)
    scene.collection.objects.link(obj)
    obj.data.materials.append(mat)

    return obj


symbol = line(
    "Bluetooth logo",
    [
        (-0.55, 0, 0.55),
        (0.55, 0, -0.55),
        (0, 0, -1.1),
        (0, 0, 1.1),
        (0.55, 0, 0.55),
        (-0.55, 0, -0.55)
    ],
    cyan,
    thickness=0.065
)

symbol.location = (0, -0.27, 0)


# ==========================================
# ANIMACION DEL CELULAR
# ==========================================

bpy.ops.object.empty_add(location=(0, 0, 0))
rig = bpy.context.object
rig.name = "Smartphone rig"

for obj in [
    phone, front, screen, notch,
    power, volume_up, volume_down
]:
    obj.parent = rig

# Animacion del dispositivo
for frame, location, rotation, scale in [
    (1, (0, 0, -0.5), (-8, -18, -30), 0.75),
    (45, (0, 0, 0.2), (-8, -10, -12), 1.0),
    (60, (0, 0, 0.2), (-8, -10, -12), 1.0),
    (120, (-0.6, 1.5, 0), (-8, -18, -35), 0.7),
    (180, (-5, 3, 0), (-8, -25, -45), 0.3)
]:
    rig.location = location

    rig.rotation_euler = tuple(
        math.radians(a) for a in rotation
    )

    rig.scale = (scale,) * 3

    rig.keyframe_insert("location", frame=frame)
    rig.keyframe_insert("rotation_euler", frame=frame)
    rig.keyframe_insert("scale", frame=frame)

# Animacion independiente del simbolo
for frame, location, rotation, scale in [
    (1, (0, -0.27, 0), (0, 0, 0), 1.0),
    (45, (0, -0.27, 0), (0, 0, 0), 1.0),
    (60, (0, -0.27, 0), (0, 0, 0), 1.0),
    (120, (0, -1.8, 0.4), (0, 0, 0), 1.65),
    (180, (0, -2, 0.4), (0, 0, 0), 1.9)
]:
    symbol.location = location

    symbol.rotation_euler = tuple(
        math.radians(a) for a in rotation
    )

    symbol.scale = (scale,) * 3

    symbol.keyframe_insert("location", frame=frame)
    symbol.keyframe_insert("rotation_euler", frame=frame)
    symbol.keyframe_insert("scale", frame=frame)

# Mantener el simbolo unido al celular
# durante los primeros dos segundos
constraint = symbol.constraints.new("CHILD_OF")
constraint.target = rig
constraint.inverse_matrix.identity()

constraint.influence = 1
constraint.keyframe_insert("influence", frame=1)
constraint.keyframe_insert("influence", frame=60)

constraint.influence = 0
constraint.keyframe_insert("influence", frame=120)

# ==========================================
# ONDAS INALAMBRICAS
# ==========================================

for i in range(3):

    points = [
        (
            math.cos(2 * math.pi * j / 128),
            math.sin(2 * math.pi * j / 128),
            0
        )
        for j in range(129)
    ]

    ring = line(
        f"Wireless pulse {i}",
        points,
        wave_mat,
        thickness=0.025
    )

    ring.location.z = -2.35

    start = 1 + i * 30
    end = start + 110

    ring.scale = (0.4, 0.4, 1)
    ring.keyframe_insert("scale", frame=start)

    ring.scale = (3.2, 3.2, 1)
    ring.keyframe_insert("scale", frame=end)

    for frame, thickness in [
        (1, 0),
        (start, 0),
        (start + 15, 0.025),
        (start + 55, 0.018),
        (end, 0)
    ]:
        ring.data.bevel_depth = thickness
        ring.data.keyframe_insert(
            "bevel_depth", frame=frame
        )

# ==========================================
# ESTUDIO
# ==========================================

bpy.ops.mesh.primitive_plane_add(
    size=2000,
    location=(0, 0, -2.65)
)

floor = bpy.context.object
floor.name = "Infinite studio floor"
floor.data.materials.append(floor_mat)

# ==========================================
# ILUMINACION
# ==========================================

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
    light.data.shape = "DISK"
    light.data.size = size

    aim(light, (0, 0, 0))


area_light(
    "Soft key",
    (-5, -6, 7),
    1100,
    (0.85, 0.93, 1),
    6
)

area_light(
    "Blue rim",
    (4, 3, 4),
    1500,
    (0.08, 0.35, 1),
    4
)

area_light(
    "Cyan fill",
    (4, -3, 0),
    450,
    (0.15, 0.8, 1),
    4
)

area_light(
    "Top softbox",
    (0, 0, 8),
    700,
    (0.7, 0.85, 1),
    5
)

scene.world.color = (0.015, 0.025, 0.05)

# ==========================================
# CAMARA
# ==========================================

bpy.ops.object.camera_add(location=(4, -13, 5))

camera = bpy.context.object
scene.camera = camera

camera.data.type = "ORTHO"
camera.data.ortho_scale = 8.2
camera.data.clip_end = 2000

aim(camera, (0, 0, -0.15))

camera.keyframe_insert("location", frame=1)
camera.keyframe_insert("rotation_euler", frame=1)

camera.location = (2.5, -13, 4.5)
aim(camera, (0, 0, -0.15))

camera.keyframe_insert("location", frame=180)
camera.keyframe_insert("rotation_euler", frame=180)

# ==========================================
# TECHNOLOGY STUDIO
# ==========================================

create_studio_environment(
    floor_z=-2.65,
    frame_end=180,
    particle_count=180,
    existing_floor=floor,
    holograms=True,
    background_halo=True,
    energy_bursts=True,
    circuits=False
)

# ==========================================
# GUARDAR Y RENDERIZAR
# ==========================================

scene.render.image_settings.media_type = "IMAGE"
scene.render.image_settings.file_format = "PNG"

scene.frame_set(45)

bpy.ops.wm.save_as_mainfile(
    filepath=str(
        OUTPUT / "bluetooth_intro_v7.blend"
    )
)

for frame in [15, 45, 85, 120, 165, 180]:

    scene.frame_set(frame)

    scene.render.filepath = str(
        OUTPUT / f"preview_v7_{frame:03d}.png"
    )

    bpy.ops.render.render(write_still=True)

    print(
        f"Fotograma {frame} generado correctamente"
    )

print("Previews V7 finalizadas")