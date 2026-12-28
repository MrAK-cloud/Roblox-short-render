import bpy, math, os, sys, random
from mathutils import Vector

# Procedural cinematic block-world short: "Everyone Gets a Superpower Except Me"
# First automated preview validation run.
random.seed(21)
args = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
start = int(args[0]) if len(args) > 0 else 1
end = int(args[1]) if len(args) > 1 else 360
outdir = args[2] if len(args) > 2 else "frames"
os.makedirs(outdir, exist_ok=True)

bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
for datablocks in (bpy.data.materials, bpy.data.curves, bpy.data.cameras, bpy.data.lights):
    pass

def mat(name, color, metallic=0.0, rough=0.65, emission=0.0):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
    p=m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value=(*color,1)
    p.inputs["Metallic"].default_value=metallic
    p.inputs["Roughness"].default_value=rough
    if emission:
        p.inputs["Emission Color"].default_value=(*color,1)
        p.inputs["Emission Strength"].default_value=emission
    return m

asphalt=mat("Wet charcoal asphalt",(0.035,0.055,0.075),.18,.28)
concrete=mat("Concrete",(0.12,.15,.19))
glass=mat("Blue city glass",(.025,.12,.2),.45,.22,.12)
window=mat("Lit windows",(.8,.55,.22),.1,.3,1.8)
skin=mat("Warm block skin",(.72,.43,.28))
black=mat("Deep shadow",(.012,.018,.03),.1,.3)
white=mat("Eye white",(.9,.92,.95))
red=mat("Power red",(.9,.035,.025),.1,.3,1.2)
blue=mat("Power blue",(.025,.3,1),.1,.25,2.0)
green=mat("Power green",(.02,.9,.3),.1,.25,2.0)
gold=mat("Time energy gold",(1,.48,.025),.2,.25,3.0)
purple=mat("Shadow violet",(.16,.015,.32),.2,.25,1.8)
hero_cloth=mat("Hero jacket teal",(.025,.22,.25),.1,.42)
pants=mat("Hero trousers",(.035,.055,.095),.05,.65)
shoe=mat("Shoes",(.018,.022,.03),.15,.35)
rainmat=mat("Rain streaks",(.22,.42,.58),.15,.25,.25)

def cube(name, loc, scale, material, bevel=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o=bpy.context.object; o.name=name; o.dimensions=scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if material: o.data.materials.append(material)
    if bevel:
        mod=o.modifiers.new("Soft toy edges","BEVEL"); mod.width=bevel; mod.segments=2
        o.modifiers.new("Weighted corners","WEIGHTED_NORMAL")
    return o

def sphere(name, loc, scale, material):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=1, location=loc)
    o=bpy.context.object; o.name=name; o.scale=scale
    if material:o.data.materials.append(material)
    bpy.ops.object.shade_smooth()
    return o

def point_at(obj, target):
    obj.rotation_euler=(Vector(target)-obj.location).to_track_quat('-Z','Y').to_euler()

# Ground, road, sidewalks and markings
cube("City base",(0,0,-.55),(34,58,1),concrete)
cube("Wet road",(0,0,-.015),(13,58,.12),asphalt,.04)
for x in (-7.2,7.2):
    cube("Sidewalk",(x,0,.02),(1.5,58,.22),concrete,.05)
for y in range(-27,29,7):
    cube("Road dash",(0,y,.055),(.16,2.6,.025),window)

# City blocks with lit windows
for side in (-1,1):
    for i,y in enumerate(range(-24,28,8)):
        h=random.uniform(8,18); w=random.uniform(4.3,6.2); x=side*random.uniform(10,13)
        b=cube("Tower",(x,y,h/2-.1),(w,7.4,h),glass,.12)
        for floor in range(1,int(h//2)):
            for col in (-1,0,1):
                wx=x+col*w*.27
                cube("Glowing window",(wx,y-3.76,floor*2+.4),(.72,.035,.92),window,.025)
        cube("Roof edge",(x,y,h),(w+.12,7.55,.18),concrete,.03)
# distant skyline
for i in range(12):
    x=random.uniform(-24,24); y=27+random.uniform(0,5); h=random.uniform(9,25)
    cube("Distant tower",(x,y,h/2-0.1),(random.uniform(3,6),5,h),glass,.1)

# Character builder with articulated block parts grouped under a root empty
def avatar(name, x, y, outfit, height=1.0, is_hero=False):
    root=bpy.data.objects.new(name+"_ROOT",None); bpy.context.collection.objects.link(root); root.location=(x,y,0)
    def part(n,loc,sz,ma,bev=.04):
        o=cube(name+"_"+n,(x+loc[0],y+loc[1],loc[2]),sz,ma,bev); o.parent=root; o.matrix_parent_inverse=root.matrix_world.inverted(); return o
    # proportions in world units
    part("LeftLeg",(-.24,0,.48),(.38,.42,.95),pants,.05)
    part("RightLeg",(.24,0,.48),(.38,.42,.95),pants,.05)
    part("LeftShoe",(-.25,-.08,.12),(.43,.62,.22),shoe,.06)
    part("RightShoe",(.25,-.08,.12),(.43,.62,.22),shoe,.06)
    part("Torso",(0,0,1.42),(.95,.48,1.05),outfit,.08)
    part("LeftArm",(-.64,0,1.43),(.34,.42,1.0),outfit,.06)
    part("RightArm",(.64,0,1.43),(.34,.42,1.0),outfit,.06)
    part("Head",(0,-.005,2.25),(.82,.72,.78),skin,.08)
    part("Hair",(0,.02,2.64),(.86,.74,.22),black,.06)
    part("EyeL",(-.18,-.372,2.3),(.1,.035,.12),white,.02)
    part("EyeR",(.18,-.372,2.3),(.1,.035,.12),white,.02)
    part("PupilL",(-.18,-.397,2.3),(.045,.018,.06),black,.01)
    part("PupilR",(.18,-.397,2.3),(.045,.018,.06),black,.01)
    if is_hero:
        part("Backpack",(0,.32,1.48),(.72,.28,.72),black,.06)
    return root

hero=avatar("THE_HERO",0,-5,hero_cloth,is_hero=True)
# Power-discovering crowd in midground
crowd=[]
for i,(x,y,ma) in enumerate([(-4,-1,red),(3,1,blue),(-2,3,green),(5,5,purple),(-6,7,gold)]):
    a=avatar("POWERED_"+str(i),x,y,ma); crowd.append(a)
    aura=sphere("Power aura",(x,y,3.4),(.85,.85,.85),ma)
    aura.keyframe_insert("location",frame=1)
    aura.location.z=4.3; aura.keyframe_insert("location",frame=60+i*8)
    aura.location.z=3.4; aura.keyframe_insert("location",frame=120+i*8)

# Ominous entity at end of street
villain=sphere("MYSTERIOUS_FORCE",(0,17,5),(1.5,1.5,2.1),purple)
for k,s in [(1,.1),(480,1),(1500,1.4),(3000,1.8),(3600,2.2)]:
    villain.scale=(s,s,s); villain.keyframe_insert("scale",frame=k)

# Floating time rings around hero
for rad in (1.1,1.55,2.0):
    bpy.ops.mesh.primitive_torus_add(major_radius=rad,minor_radius=.035,major_segments=48,minor_segments=8,location=(0,-5,1.8))
    tor=bpy.context.object; tor.name="Time ring"; tor.data.materials.append(gold)
    tor.rotation_euler=(math.radians(75),0,0)
    tor.keyframe_insert("rotation_euler",frame=1800)
    tor.rotation_euler.z=math.tau; tor.keyframe_insert("rotation_euler",frame=2100)
    tor.scale=(.001,.001,.001); tor.keyframe_insert("scale",frame=1)
    tor.scale=(1,1,1); tor.keyframe_insert("scale",frame=1800)

# Rain: a field of thin suspended streaks; they descend during storm, then freeze around reveal
for i in range(125):
    x=random.uniform(-8,8); y=random.uniform(-18,18); z=random.uniform(2,15)
    o=cube("Rain",(x,y,z),(.018,.018,random.uniform(.22,.55)),rainmat)
    o.rotation_euler[0]=math.radians(10)
    o.keyframe_insert("location",frame=1)
    o.location.z=z-3; o.keyframe_insert("location",frame=45)
    o.location.z=z-7; o.keyframe_insert("location",frame=120)
    o.location.z=z-7; o.keyframe_insert("location",frame=1800)
    o.location.z=z-10; o.keyframe_insert("location",frame=2200)

# Camera, animated cinematic cuts and tracking
bpy.ops.object.camera_add(location=(0,-19,7))
cam=bpy.context.object; cam.name="Cinematic Camera"; bpy.context.scene.camera=cam
cam.data.lens=42
shots=[
 (1,(0,-22,10),(0,2,3),32),
 (180,(0,-12,5),(0,0,2),48),
 (360,(-7,-5,4),(0,1,2),55),
 (600,(5,-1,4),(0,4,2),58),
 (840,(0,-11,3),(0,-4,2),65),
 (1080,(0,-18,5),(0,10,5),42),
 (1320,(-3,-8,3),(0,0,2),65),
 (1560,(0,-10,3),(0,-5,2),72),
 (1800,(0,-7,3),(0,-5,2),50),
 (2100,(2,-6,4),(0,-5,2),60),
 (2400,(0,-16,8),(0,17,5),35),
 (2700,(0,-7,3),(0,-5,2),70),
 (3000,(0,-10,3),(0,17,5),50),
 (3300,(0,-6,3),(0,-5,2),65),
 (3600,(0,-4,3),(0,-5,2),55)
]
for f,loc,target,lens in shots:
    cam.location=loc; point_at(cam,target); cam.data.lens=lens
    cam.keyframe_insert("location",frame=f); cam.keyframe_insert("rotation_euler",frame=f); cam.data.keyframe_insert("lens",frame=f)

# Hero remains visible; a golden energy pulse forms around him at the reveal
pulse=sphere("TIME_CONTROL_PULSE",(0,-5,1.8),(.65,.65,.65),gold)
for f,scale in [(1,.001),(1550,.001),(1800,.15),(1900,.8),(2200,1.5),(2450,.001)]:
    pulse.scale=(scale,scale,scale); pulse.keyframe_insert("scale",frame=f)
# At reveal hero moves forward, then resets
for f,loc in [(1,(0,-5,0)),(900,(0,-5,0)),(1300,(0,-2,0)),(1750,(0,-2,0)),(2100,(0,-5,0)),(2400,(0,-5,0)),(3600,(0,-5,0))]:
    hero.location=loc; hero.keyframe_insert("location",frame=f)

# Title cards as 3D text facing camera at opening and end
def text_obj(body, loc, size, material):
    cu=bpy.data.curves.new("TitleText","FONT"); cu.body=body; cu.size=size; cu.extrude=.006
    ob=bpy.data.objects.new("Title_"+body,cu); bpy.context.collection.objects.link(ob); ob.location=loc; ob.rotation_euler=(math.radians(90),0,0); ob.data.materials.append(material)
    return ob
title=text_obj("EVERYONE GETS A POWER",(-5.8,4.8,10),.9,white)
title.keyframe_insert("location",frame=1); title.location=(-5.8,4.8,10); title.keyframe_insert("location",frame=170)
title.location=(-5.8,4.8,40); title.keyframe_insert("location",frame=200)
sub=text_obj("EXCEPT ME",(-2.5,4.8,8.8),.72,gold)
sub.keyframe_insert("location",frame=1); sub.keyframe_insert("location",frame=170)
sub.location=(-2.5,4.8,40); sub.keyframe_insert("location",frame=200)

# Lighting and atmosphere
world=bpy.context.scene.world or bpy.data.worlds.new("Night city")
bpy.context.scene.world=world; world.use_nodes=True
world.node_tree.nodes["Background"].inputs[0].default_value=(.008,.018,.04,1)
world.node_tree.nodes["Background"].inputs[1].default_value=.35
bpy.ops.object.light_add(type="AREA",location=(0,-8,14)); key=bpy.context.object; key.data.energy=2200; key.data.shape="DISK"; key.data.size=12; point_at(key,(0,0,0))
bpy.ops.object.light_add(type="AREA",location=(-10,5,9)); fill=bpy.context.object; fill.data.energy=1300; fill.data.color=(.12,.35,1); fill.data.size=10; point_at(fill,(0,0,1))
bpy.ops.object.light_add(type="AREA",location=(8,14,12)); rim=bpy.context.object; rim.data.energy=1700; rim.data.color=(.15,.25,1); rim.data.size=8; point_at(rim,(0,0,2))
bpy.ops.object.light_add(type="POINT",location=(0,17,6)); evil=bpy.context.object; evil.data.energy=900; evil.data.color=(.4,.04,1); evil.data.shadow_soft_size=3

scene=bpy.context.scene
scene.frame_start=1; scene.frame_end=3600; scene.render.fps=30
scene.render.engine="BLENDER_EEVEE_NEXT"
scene.eevee.taa_render_samples=8
scene.render.resolution_x=1080; scene.render.resolution_y=1920; scene.render.resolution_percentage=60
scene.render.image_settings.file_format="PNG"; scene.render.film_transparent=False
scene.render.filepath=os.path.join(outdir,"frame_")
scene.render.image_settings.color_mode="RGB"
scene.view_settings.view_transform="AgX"
scene.render.use_file_extension=True
# Motion blur kept subtle to avoid smeared low-res test
scene.render.use_motion_blur=True
scene.camera.data.dof.use_dof=True
scene.camera.data.dof.focus_object=hero
scene.camera.data.dof.aperture_fstop=5.6
# Linear interpolation for deliberate camera movements
for ob in bpy.data.objects:
    if ob.animation_data and ob.animation_data.action:
        for fc in ob.animation_data.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation="BEZIER"
scene.frame_set(start)
scene.render.filepath=os.path.join(outdir,"frame_")
for frame in range(start,end+1):
    scene.frame_set(frame)
    scene.render.filepath=os.path.join(outdir,"frame_%04d.png"%frame)
    bpy.ops.render.render(write_still=True)
print("Rendered frames",start,end,"to",outdir)
