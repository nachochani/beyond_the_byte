
import bpy
import math
from mathutils import Vector
from pathlib import Path

# CONFIGURACION
ROOT = Path(__file__).resolve().parent.parent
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

# MATERIALES

def material(name, color, metallic=0, roughness=0.4, emission=0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True

    nodes = mat.node_tree.nodes
    links = mat.node_tree.links

    # Eliminar los nodos existentes
    nodes.clear()

    # Crear los nodos manualmente
    bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    output = nodes.new("ShaderNodeOutputMaterial")

    # Configurar el material
    bsdf.inputs["Base Color"].default_value = (*color, 1)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Emission Color"].default_value = (*color, 1)
    bsdf.inputs["Emission Strength"].default_value = emission

    # Conectar el material a la salida
    links.new(bsdf.outputs["BSDF"], output.inputs["Surface"])

    return mat


body_mat = material("Phone body", (0.035, 0.12, 0.28), 0.3)
screen_mat = material("Screen", (0.015, 0.035, 0.09))
cyan_mat = material("Cyan", (0.02, 0.7, 1), emission=1.5)
floor_mat = material("Background", (0.025, 0.065, 0.14))

# OBJETOS REDONDEADOS
def rounded_box(name, location, dimensions, mat, bevel):
    bpy.ops.mesh.primitive_cube_add(location=location)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = dimensions

    bpy.ops.object.transform_apply(
        location=False, rotation=False, scale=True
    )

    modifier = obj.modifiers.new("Rounded edges", "BEVEL")
    modifier.width = bevel
    modifier.segments = 8

    obj.modifiers.new("Normals", "WEIGHTED_NORMAL")
    obj.data.materials.append(mat)

    return obj

# CELULAR
phone = rounded_box(
    "Smartphone",
    (0, 0, 0),
    (2.3, 0.36, 4.3),
    body_mat,
    0.17
)

screen = rounded_box(
    "Display",
    (0, -0.19, 0),
    (2.08, 0.06, 4.05),
    screen_mat,
    0.025
)

speaker = rounded_box(
    "Speaker",
    (0, -0.23, 1.82),
    (0.5, 0.035, 0.065),
    body_mat,
    0.015
)

# SIMBOLO BLUETOOTH
def line(name, points, mat, thickness=0.055):
    curve = bpy.data.curves.new(name, "CURVE")
    curve.dimensions = "3D"
    curve.bevel_depth = thickness
    curve.bevel_resolution = 5

    spline = curve.splines.new("POLY")
    spline.points.add(len(points) - 1)

    for point, coords in zip(spline.points, points):
        point.co = (*coords, 1)

    obj = bpy.data.objects.new(name, curve)
    scene.collection.objects.link(obj)
    obj.data.materials.append(mat)

    return obj

symbol = line(
    "Bluetooth symbol",
    [
        (-0.48, -0.65, 0.52),
        (0.48, -0.65, -0.52),
        (0, -0.65, -1),
        (0, -0.65, 1),
        (0.48, -0.65, 0.52),
        (-0.48, -0.65, -0.52)
    ],
    cyan_mat
)

# AGRUPAR CELULAR Y SIMBOLO
bpy.ops.object.empty_add(location=(0, 0, 0))
rig = bpy.context.object
rig.name = "Phone animation"

for obj in [phone, screen, speaker, symbol]:
    obj.parent = rig

# ANIMACION DEL CELULAR
for frame, height, angle in [
    (1, 0, -15),
    (90, 0.2, 12),
    (180, 0, -15)
]:
    rig.location.z = height
    rig.rotation_euler.z = math.radians(angle)

    rig.keyframe_insert("location", frame=frame)
    rig.keyframe_insert("rotation_euler", frame=frame)

# ONDAS INALAMBRICAS
for i in range(3):
    bpy.ops.mesh.primitive_torus_add(
        major_radius=1,
        minor_radius=0.018,
        location=(0, 0, -2.4)
    )

    ring = bpy.context.object
    ring.name = f"Signal wave {i}"
    ring.data.materials.append(cyan_mat)

    start = 1 + i * 15

    ring.scale = (0.2, 0.2, 0.2)
    ring.keyframe_insert("scale", frame=start)

    ring.scale = (2.6, 2.6, 2.6)
    ring.keyframe_insert("scale", frame=start + 100)

# SUELO
bpy.ops.mesh.primitive_plane_add(
    size=200,
    location=(0, 0, -2.7)
)

bpy.context.object.data.materials.append(floor_mat)

# ILUMINACION
def aim(obj, target):
    direction = Vector(target) - obj.location
    obj.rotation_euler = direction.to_track_quat(
        "-Z", "Y"
    ).to_euler()

def area_light(name, location, power, color, size):
    bpy.ops.object.light_add(type="AREA", location=location)
    light = bpy.context.object
    light.name = name
    light.data.energy = power
    light.data.color = color
    light.data.shape = "DISK"
    light.data.size = size
    aim(light, (0, 0, 0))

area_light("Key light", (-4, -5, 6), 850, (0.7, 0.85, 1), 5)
area_light("Rim light", (4, 3, 3), 1100, (0.1, 0.5, 1), 4)
area_light("Fill light", (3, -4, 1), 350, (0.4, 0.8, 1), 3)

scene.world.color = (0.12, 0.12, 0.12)

# CAMARA
bpy.ops.object.camera_add(location=(5, -14, 4))
camera = bpy.context.object
scene.camera = camera
camera.data.lens = 48

aim(camera, (0, 0, 0))
camera.keyframe_insert("location", frame=1)
camera.keyframe_insert("rotation_euler", frame=1)

camera.location = (3.5, -13, 3)
aim(camera, (0, 0, 0))
camera.keyframe_insert("location", frame=180)
camera.keyframe_insert("rotation_euler", frame=180)

# GUARDAR ESCENA
scene.frame_set(90)
scene.render.image_settings.file_format = "PNG"
scene.render.filepath = str(OUTPUT / "preview.png")

bpy.ops.wm.save_as_mainfile(
    filepath=str(OUTPUT / "bluetooth_intro.blend")
)

# RENDERIZAR IMAGEN DE PRUEBA
bpy.ops.render.render(write_still=True)

print("Imagen de prueba generada correctamente")
