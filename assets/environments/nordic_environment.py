import bpy
import sys
import math
import random

from pathlib import Path
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[2]

sys.path.insert(
    0,
    str(ROOT / "assets" / "props")
)
sys.path.insert(
    0,
    str(ROOT / "assets" / "effects")
)

from mountains import create_mountain_range
from snowfall import create_snowfall
from viking_house import create_viking_house
from pine_tree import create_pine, material
from clouds import create_clouds


# ==========================================
# TERRENO
# ==========================================

def terrain_height(x, y):

    distance = math.sqrt(x*x + y*y)

    fade = min(
        1.0,
        max(0.0, (distance - 2.5) / 4)
    )

    elevation = (
        math.sin(x * 0.42) * 0.35
        + math.cos(y * 0.37) * 0.25
        + math.sin(x * 0.8 + y * 0.5) * 0.15
    )

    return elevation * fade


def create_terrain(size=40, resolution=60):

    vertices = []
    faces = []

    for row in range(resolution + 1):

        for col in range(resolution + 1):

            x = (col / resolution - 0.5) * size
            y = (row / resolution - 0.5) * size

            vertices.append((
                x,
                y,
                terrain_height(x, y)
            ))

    for row in range(resolution):

        for col in range(resolution):

            a = row * (resolution + 1) + col
            b = a + 1
            c = b + resolution + 1
            d = a + resolution + 1

            faces.append((a, b, c, d))

    mesh = bpy.data.meshes.new("Nordic terrain")

    mesh.from_pydata(vertices, [], faces)
    mesh.update()

    obj = bpy.data.objects.new(
        "Snow terrain",
        mesh
    )

    bpy.context.collection.objects.link(obj)

    snow = material(
        "Nordic snow",
        (0.80, 0.88, 0.95)
    )

    obj.data.materials.append(snow)

    for polygon in mesh.polygons:
        polygon.use_smooth = True

    return obj


# ==========================================
# BOSQUE
# ==========================================

def create_forest(tree_count=24, seed=42):

    rng = random.Random(seed)

    trees = []
    positions = []

    attempts = 0

    while len(trees) < tree_count:

        attempts += 1

        if attempts > tree_count * 100:
            break

        x = rng.uniform(-12, 12)
        y = rng.uniform(3.5, 17)

        # Mantener despejado el centro del escenario

        if abs(x) < 2.0 and y < 12:
            continue

        # Evitar que los arboles atraviesen las casas

        if any(
            math.hypot(x - hx, y - hy) < 3.0
            for hx, hy, _, _ in HOUSE_POSITIONS
        ):
            continue

        if any(
            math.hypot(x-px, y-py) < 1.8
            for px, py in positions
        ):
            continue

        positions.append((x, y))

        tree = create_pine(
            name=f"Nordic pine {len(trees):02d}",
            position=(
                x,
                y,
                terrain_height(x, y)
            ),
            height=rng.uniform(2.0, 4.8),
            snow=True,
            seed=seed + len(trees)
        )

        tree.rotation_euler.z = rng.uniform(
            0,
            math.tau
        )

        trees.append(tree)

    return trees


# ==========================================
# ASENTAMIENTO VIKINGO
# ==========================================

HOUSE_POSITIONS = [
    (-3.8, 8.0, 0.75, -25),
    (4.5, 10.5, 0.80, 30)
]


def create_village():

    houses = []

    for index, (x, y, scale, rotation) in enumerate(
        HOUSE_POSITIONS
    ):

        house = create_viking_house(
            name=f"Viking house {index + 1}",
            position=(
                x,
                y,
                terrain_height(x, y) - 0.12
            ),
            scale=scale,
            rotation=rotation
        )

        houses.append(house)

    return houses


# ==========================================
# ILUMINACION
# ==========================================

def create_light(
    name,
    position,
    target,
    energy,
    color,
    size
):

    data = bpy.data.lights.new(
        name,
        type="AREA"
    )

    data.energy = energy
    data.color = color
    data.shape = "DISK"
    data.size = size

    obj = bpy.data.objects.new(name, data)

    bpy.context.collection.objects.link(obj)

    obj.location = position

    direction = Vector(target) - obj.location

    obj.rotation_euler = direction.to_track_quat(
        "-Z", "Y"
    ).to_euler()

    return obj


def create_sky_gradient():

    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=32,
        ring_count=16,
        radius=90,
        location=(0, 0, 0)
    )

    sky = bpy.context.object
    sky.name = "Nordic sky dome"

    mat = bpy.data.materials.new(
        "Nordic sky gradient V4"
    )

    mat.use_nodes = True

    nodes = mat.node_tree.nodes
    links = mat.node_tree.links

    nodes.clear()

    texcoord = nodes.new(
        "ShaderNodeTexCoord"
    )

    separate = nodes.new(
        "ShaderNodeSeparateXYZ"
    )

    ramp = nodes.new(
        "ShaderNodeValToRGB"
    )

    colors = ramp.color_ramp

    colors.elements[0].position = 0.50

    colors.elements[0].color = (
        0.85, 0.57, 0.36, 1
    )

    colors.elements[1].position = 0.68

    colors.elements[1].color = (
        0.025, 0.09, 0.23, 1
    )

    middle = colors.elements.new(0.55)

    middle.color = (
        0.22, 0.40, 0.65, 1
    )

    colors.interpolation = "EASE"

    emission = nodes.new(
        "ShaderNodeEmission"
    )

    emission.inputs["Strength"].default_value = 0.8

    output = nodes.new(
        "ShaderNodeOutputMaterial"
    )

    links.new(
        texcoord.outputs["Generated"],
        separate.inputs[0]
    )

    links.new(
        separate.outputs["Z"],
        ramp.inputs[0]
    )

    links.new(
        ramp.outputs["Color"],
        emission.inputs["Color"]
    )

    links.new(
        emission.outputs[0],
        output.inputs["Surface"]
    )

    sky.data.materials.append(mat)

    for polygon in sky.data.polygons:
        polygon.use_smooth = True

    return sky


def setup_lighting():

    scene = bpy.context.scene

    if scene.world is None:
        scene.world = bpy.data.worlds.new(
            "Nordic world"
        )

    scene.world.use_nodes = True

    nodes = scene.world.node_tree.nodes
    nodes.clear()

    background = nodes.new(
        "ShaderNodeBackground"
    )

    background.inputs["Color"].default_value = (
        0.18, 0.28, 0.45, 1
    )

    background.inputs["Strength"].default_value = 0.5

    output = nodes.new("ShaderNodeOutputWorld")

    scene.world.node_tree.links.new(
        background.outputs[0],
        output.inputs["Surface"]
    )

    create_light(
        "Nordic warm key",
        (-6, -4, 6),
        (0, 0, 1),
        2200,
        (1.0, 0.72, 0.42),
        5
    )

    create_light(
        "Nordic cold fill",
        (5, -2, 6),
        (0, 0, 1),
        650,
        (0.38, 0.60, 1.0),
        7
    )

    create_light(
        "Nordic forest rim",
        (0, 8, 10),
        (0, 2, 0),
        1800,
        (0.65, 0.80, 1.0),
        8
    )


# ==========================================
# GENERADOR PRINCIPAL
# ==========================================

def create_nordic_environment(
    tree_count=24,
    seed=42,
    frame_end=180,
    mountains=True,
    snowfall=True,
    snow_count=250,
    village=True,
    clouds=True
):

    terrain = create_terrain()

    trees = create_forest(
        tree_count=tree_count,
        seed=seed
    )

    setup_lighting()

    sky = create_sky_gradient()

    mountain_objects = []
    houses = []
    cloud_objects = []
    snow = None

    if mountains:

        mountain_objects = create_mountain_range(
            seed=seed
        )

    if village:

        houses = create_village()

    if clouds:

        cloud_objects = create_clouds(
            frame_end=frame_end,
            seed=seed
        )

    if snowfall:

        snow = create_snowfall(
            count=snow_count,
            frame_end=frame_end,
            seed=seed
        )

    return {
        "terrain": terrain,
        "trees": trees,
        "mountains": mountain_objects,
        "houses": houses,
        "sky": sky,
        "clouds": cloud_objects,
        "snowfall": snow
    }