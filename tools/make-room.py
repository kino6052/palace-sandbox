# A palace room in Blender: stone chamber, four pillars, a doorway, a plinth
# with a floating cube. Rendered as one equirectangular panorama, then cut into
# six cube faces by tools/equirect-to-cube.sh.
#
#   blender -b -P tools/make-room.py -- panos/atrium/equirect.jpg
import sys, math, os, bpy

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
out = argv[0] if argv else "panos/atrium/equirect.jpg"

# ---- clean scene ----
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene


def mat(name, color, rough=0.9, emit=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*color, 1)
    m.diffuse_color = (*color, 1)          # Workbench reads this, not the node tree
    bsdf.inputs["Roughness"].default_value = rough
    if emit:
        bsdf.inputs["Emission Color"].default_value = (*color, 1)
        bsdf.inputs["Emission Strength"].default_value = emit
    return m


stone = mat("stone", (0.55, 0.45, 0.33))      # warm sand
stone_dark = mat("stone_dark", (0.28, 0.36, 0.48))  # slate blue
floor_m = mat("floor", (0.20, 0.16, 0.13))     # dark earth
wood = mat("wood", (0.28, 0.18, 0.10))
glow = mat("glow", (0.20, 0.85, 0.95), emit=6.0)   # cyan cube
lamp = mat("lamp", (1.0, 0.62, 0.20), emit=12.0)   # amber lamp

# ---- room shell (10 x 10 x 4.2) ----
W, D, H = 10.0, 10.0, 4.2

def plane(name, size, loc, rot, material):
    bpy.ops.mesh.primitive_plane_add(size=size, location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    o.data.materials.append(material)
    return o

plane("floor", W, (0, 0, 0), (0, 0, 0), floor_m)
plane("ceiling", W, (0, 0, H), (math.pi, 0, 0), stone_dark)
plane("wall_back", W, (0, D / 2, H / 2), (math.pi / 2, 0, 0), stone)
plane("wall_front", W, (0, -D / 2, H / 2), (-math.pi / 2, 0, 0), stone)
plane("wall_left", W, (-W / 2, 0, H / 2), (math.pi / 2, 0, math.pi / 2), stone)
plane("wall_right", W, (W / 2, 0, H / 2), (math.pi / 2, 0, -math.pi / 2), stone)

# checker floor: replace the plane's material with a two-tone procedural checker
floor = bpy.data.objects["floor"]
chk = bpy.data.materials.new("checker")
chk.use_nodes = True
chk.diffuse_color = (0.22, 0.15, 0.11, 1)
nt = chk.node_tree
bsdf = nt.nodes["Principled BSDF"]
tex = nt.nodes.new("ShaderNodeTexChecker")
tex.inputs["Scale"].default_value = 26.0
tex.inputs["Color1"].default_value = (0.26, 0.25, 0.24, 1)
tex.inputs["Color2"].default_value = (0.15, 0.15, 0.16, 1)
nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
bsdf.inputs["Roughness"].default_value = 0.8
floor.data.materials.clear()
floor.data.materials.append(chk)

# ---- four pillars ----
for x, y in [(-3.2, -3.2), (3.2, -3.2), (-3.2, 3.2), (3.2, 3.2)]:
    bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.42, depth=H, location=(x, y, H / 2))
    p = bpy.context.object
    p.data.materials.append(stone)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, 0.12))
    base = bpy.context.object
    base.scale = (1.1, 1.1, 0.24)
    base.data.materials.append(stone_dark)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, H - 0.15))
    cap = bpy.context.object
    cap.scale = (1.1, 1.1, 0.3)
    cap.data.materials.append(stone_dark)

# ---- doorway on the front wall (y = -5) ----
door_y = -D / 2 + 0.02
bpy.ops.mesh.primitive_cube_add(size=1, location=(-0.95, door_y, 1.4))
l = bpy.context.object
l.scale = (0.22, 0.12, 2.8)
l.data.materials.append(stone_dark)
bpy.ops.mesh.primitive_cube_add(size=1, location=(0.95, door_y, 1.4))
r = bpy.context.object
r.scale = (0.22, 0.12, 2.8)
r.data.materials.append(stone_dark)
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, door_y, 2.95))
t = bpy.context.object
t.scale = (2.1, 0.12, 0.28)
t.data.materials.append(stone_dark)
# the dark opening (so you can see where the door is)
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, door_y + 0.01, 1.35), rotation=(math.pi / 2, 0, 0))
opening = bpy.context.object
opening.scale = (1.7, 2.6, 1)
opening.data.materials.append(mat("void", (0.02, 0.02, 0.03), rough=1.0))

# ---- plinth + floating cube in the middle ----
bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.55, depth=1.0, location=(1.15, 0.2, 0.5))
pl = bpy.context.object
pl.data.materials.append(mat("plinth", (0.30, 0.55, 0.35)))  # green plinth
bpy.ops.mesh.primitive_cube_add(size=0.5, location=(1.15, 0.2, 1.62), rotation=(0.12, 0.18, 0.1))
orb = bpy.context.object
orb.data.materials.append(glow)

# ---- two wall lamps ----
for y, x in [(D / 2 - 0.06, -2.2), (D / 2 - 0.06, 2.2)]:
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, 2.6))
    lm = bpy.context.object
    lm.scale = (0.18, 0.1, 0.3)
    lm.data.materials.append(lamp)

# ---- floor rug and ceiling beams (so the up/down faces are not blank) ----
bpy.ops.mesh.primitive_plane_add(size=6.0, location=(0, 0, 0.02))
rug = bpy.context.object
rug.data.materials.append(mat("rug", (0.24, 0.08, 0.10)))

for y in (-2.6, 0.0, 2.6):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, y, H - 0.22))
    beam = bpy.context.object
    beam.scale = (W - 0.2, 0.34, 0.3)
    beam.data.materials.append(mat("beam", (0.26, 0.20, 0.16)))

# ---- lighting ----
world = bpy.data.worlds.new("world")
scene.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.05, 0.06, 0.08, 1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.9

bpy.ops.object.light_add(type="AREA", location=(0, 0, H - 0.3))
key = bpy.context.object
key.data.energy = 420
key.data.use_shadow = False
key.data.size = 5
key.data.color = (1.0, 0.92, 0.82)

bpy.ops.object.light_add(type="POINT", location=(0, 0, 2.4))
pl_light = bpy.context.object
pl_light.data.energy = 110
pl_light.data.use_shadow = False
pl_light.data.color = (0.5, 0.8, 1.0)
pl_light.data.shadow_soft_size = 0.4

bpy.ops.object.light_add(type="AREA", location=(0, -4.6, 2.2))
fill = bpy.context.object
fill.data.energy = 140
fill.data.use_shadow = False
fill.data.size = 3
fill.data.color = (0.6, 0.72, 1.0)
fill.rotation_euler = (math.radians(80), 0, 0)

# ---- six cube faces, one perspective camera per face (90 deg fov) ----
bpy.ops.object.camera_add(location=(0, 2.8, 1.7))
cam = bpy.context.object
cam.data.lens = 18.0
cam.data.sensor_fit = "HORIZONTAL"
cam.data.sensor_width = 36.0
scene.camera = cam

R = math.radians
FACES = {
    "front":  (R(90), 0, R(180)),     # -Y, the door
    "right":  (R(90), 0, R(90)),      # +X
    "back":   (R(90), 0, 0),         # +Y
    "left":   (R(90), 0, R(-90)),     # -X
    "top":    (R(180), 0, R(180)),   # +Z (ceiling)
    "bottom": (0, 0, R(180)),        # -Z (floor)
}

scene.render.engine = os.environ.get("ENGINE", "BLENDER_EEVEE")
scene.eevee.taa_render_samples = int(os.environ.get("SAMPLES", "8"))
scene.eevee.use_raytracing = False
scene.eevee.taa_render_samples = int(os.environ.get("SAMPLES", "4"))
scene.render.resolution_x = int(os.environ.get("W", "1024"))
scene.render.resolution_y = int(os.environ.get("H", "1024"))
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"


base = os.path.dirname(out) or "."
os.makedirs(base, exist_ok=True)
from mathutils import Vector

if os.environ.get("GIST"):
    loc = (0.0, -3.4, 1.85)
    cam.location = loc
    d = Vector((0.6, 0.6, 1.2)) - Vector(loc)
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 24.0
    scene.render.resolution_x = 960
    scene.render.resolution_y = 540
    scene.render.filepath = os.path.abspath(out)
    bpy.ops.render.render(write_still=True)
    print("wrote", out)
    sys.exit(0)

only = os.environ.get("FACE")
for name, rot in FACES.items():
    if only and name != only:
        continue
    cam.rotation_euler = rot
    scene.view_settings.exposure = -0.4
    scene.render.filepath = os.path.abspath(os.path.join(base, f"{name}.png"))
    bpy.ops.render.render(write_still=True)
    print("wrote", scene.render.filepath)
