
import bpy
from pathlib import Path

# ==========================================
# CONFIGURACION
# ==========================================

ROOT = Path(__file__).resolve().parent.parent

EPISODE = ROOT / "episodes" / "001_bluetooth"
OUTPUT = EPISODE / "renders"
IMAGE = EPISODE / "images" / "harald.png"

OUTPUT.mkdir(parents=True, exist_ok=True)

if not IMAGE.exists():
    raise FileNotFoundError(IMAGE)

# Limpiar escena
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)

scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE"

scene.render.resolution_x = 540
scene.render.resolution_y = 960
scene.render.resolution_percentage = 100

scene.render.fps = 30
scene.render.fps_base = 1
scene.frame_start = 1
scene.frame_end = 180

# ==========================================
# CARGAR ILUSTRACION
# ==========================================

image = bpy.data.images.load(str(IMAGE))
image.pack()

width, height = image.size
aspect = width / height

# Crear plano vertical en la imagen
bpy.ops.mesh.primitive_plane_add(
    size=2,
    location=(0, 0, 0)
)

plane = bpy.context.object
plane.name = "Harald illustration"

plane.scale = (5 * aspect, 5, 1)

# ==========================================
# MATERIAL DE LA IMAGEN
# ==========================================

mat = bpy.data.materials.new("Harald artwork")
mat.use_nodes = True

nodes = mat.node_tree.nodes
links = mat.node_tree.links

nodes.clear()

texture = nodes.new("ShaderNodeTexImage")
texture.image = image

emission = nodes.new("ShaderNodeEmission")
emission.inputs["Strength"].default_value = 1

output = nodes.new("ShaderNodeOutputMaterial")

links.new(
    texture.outputs["Color"],
    emission.inputs["Color"]
)

links.new(
    emission.outputs["Emission"],
    output.inputs["Surface"]
)

plane.data.materials.append(mat)

# Mantener los colores de la ilustracion
scene.view_settings.view_transform = "Standard"

# ==========================================
# CAMARA
# ==========================================

bpy.ops.object.camera_add(
    location=(0, 0, 10)
)

camera = bpy.context.object
camera.name = "Cinematic camera"

camera.rotation_euler = (0, 0, 0)

camera.data.type = "ORTHO"
scene.camera = camera

# ==========================================
# ANIMACION DE CAMARA
# ==========================================

for frame, y, zoom in [
    (1, 0.35, 9.2),
    (60, 0.1, 8.6),
    (120, -0.65, 7.6),
    (180, -1.3, 6.8)
]:

    camera.location = (0, y, 10)
    camera.data.ortho_scale = zoom

    camera.keyframe_insert(
        "location",
        frame=frame
    )

    camera.data.keyframe_insert(
        "ortho_scale",
        frame=frame
    )

# ==========================================
# GUARDAR ESCENA
# ==========================================

scene.render.image_settings.media_type = "IMAGE"
scene.render.image_settings.file_format = "PNG"

scene.frame_set(1)

bpy.ops.wm.save_as_mainfile(
    filepath=str(OUTPUT / "harald_intro.blend")
)

# ==========================================
# RENDERIZAR PREVIEWS
# ==========================================

for frame in [1, 90, 180]:

    scene.frame_set(frame)

    scene.render.filepath = str(
        OUTPUT / f"harald_preview_{frame:03d}.png"
    )

    bpy.ops.render.render(write_still=True)

    print(f"Preview {frame} completada")

print("Escena de Harald generada correctamente")
