
import bpy
import math
from mathutils import Vector
from pathlib import Path

# ==========================================
# CONFIGURACION
# ==========================================

ROOT = Path(__file__).resolve().parent.parent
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
    "Blue aluminum",
    (0.055, 0.19, 0.38),
    metallic=0.8,
    roughness=0.26
)

glass = material(
    "Dark glass",
    (0.008, 0.018, 0.045),
    metallic=0.25,
    roughness=0.17
)

display = material(
    "OLED display",
    (0.012, 0.045, 0.12),
    roughness=0.25,
    emission=0.2
)

black = material(
    "Black details",
    (0.005, 0.008, 0.015),
    roughness=0.3
)

cyan = material(
    "Bluetooth neon",
    (0.015, 0.65, 1),
    roughness=0.25,
    emission=3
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
        (-0.55, -0.65, 0.55),
        (0.55, -0.65, -0.55),
        (0, -0.65, -1.1),
        (0, -0.65, 1.1),
        (0.55, -0.65, 0.55),
        (-0.55, -0.65, -0.55)
    ],
    cyan,
    thickness=0.065
)

# ==========================================
# ANIMACION DEL CELULAR
# ==========================================

bpy.ops.object.empty_add(location=(0, 0, 0))
rig = bpy.context.object
rig.name = "Smartphone rig"

for obj in [
    phone, front, screen, notch,
    power, volume_up, volume_down, symbol
]:
    obj.parent = rig

for frame, height, tilt, rotation in [
    (1, 0.05, -12, -20),
    (90, 0.30, -8, -5),
    (180, 0.05, -12, -20)
]:
    rig.location.z = height

    rig.rotation_euler = (
        math.radians(-8),
        math.radians(tilt),
        math.radians(rotation)
    )

    rig.keyframe_insert("location", frame=frame)
    rig.keyframe_insert("rotation_euler", frame=frame)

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
# GUARDAR Y RENDERIZAR
# ==========================================

scene.frame_set(90)

scene.render.image_settings.file_format = "PNG"
scene.render.filepath = str(OUTPUT / "preview_v2.png")

bpy.ops.wm.save_as_mainfile(
    filepath=str(OUTPUT / "bluetooth_intro_v2.blend")
)

bpy.ops.render.render(write_still=True)

print("Preview V2 generada correctamente")
