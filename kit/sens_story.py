import bpy, math, os, sys, random
from mathutils import Vector
from math import radians
sys.path.insert(0, ".")
from rig import insert_bone_keyframe

args=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
out=args[0] if args else "sens-test"
scale=int(args[1]) if len(args)>1 else 25
if len(args)>3:
    frames=list(range(int(args[2]),int(args[3])+1))
else:
    frames=[int(x) for x in (args[2] if len(args)>2 else "1,45,90,135,180,225,270,315,360").split(",")]
os.makedirs(out,exist_ok=True)
S=bpy.context.scene
O=bpy.data.objects
hero=O["Soovierr_Rig"]
other=O["Dad_Rig"]

# Keep the kit's real rigged characters and their mesh objects; replace the harbor stage.
for ob in list(O):
    if ob in (hero,other) or ob.type in {"CAMERA","LIGHT"}: 
        continue
    rigged=any(m.type=="ARMATURE" and m.object in (hero,other) for m in ob.modifiers)
    child=ob.parent in (hero,other)
    if ob.type=="MESH" and not (rigged or child):
        ob.hide_render=True
    elif ob.type not in {"MESH","ARMATURE","CAMERA","LIGHT"}:
        ob.hide_render=True

# Character rigs stay genuine kit assets. Place hero and supporting character on the street.
hero.location=(0,0,0)
other.location=(3.2,5.5,0)
hero.hide_render=False; other.hide_render=False
for ob in O:
    if ob.type=="MESH" and any(m.type=="ARMATURE" and m.object in (hero,other) for m in ob.modifiers):
        ob.hide_render=False

def material(name,color,metal=0,rough=.5,emission=0):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
    p=m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value=(*color,1)
    p.inputs["Metallic"].default_value=metal; p.inputs["Roughness"].default_value=rough
    if emission:
        p.inputs["Emission Color"].default_value=(*color,1); p.inputs["Emission Strength"].default_value=emission
    return m
asphalt=material("Rain soaked street",(.018,.03,.05),.25,.24)
concrete=material("Urban concrete",(.09,.12,.16),.12,.58)
glass=material("Night glass",(.012,.055,.10),.55,.18,.18)
amber=material("Window glow",(1,.38,.08),.1,.28,2.2)
neon=material("Blue neon",(.015,.25,1),.15,.2,3)
gold=material("Time energy",(1,.42,.025),.2,.2,4)
white=material("Road paint",(.65,.78,.9),.1,.35,.3)

def cube(name,loc,dim,mat,bevel=.04):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc); o=bpy.context.object; o.name=name
    o.dimensions=dim; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    o.data.materials.append(mat)
    if bevel:
        b=o.modifiers.new("Soft cinematic edges","BEVEL"); b.width=bevel; b.segments=3
        o.modifiers.new("Weighted normals","WEIGHTED_NORMAL")
    return o

# Add procedural surface variation so the city reads as built architecture, not flat cubes.
for mat, texture_scale, strength in [(glass,5.5,.22),(concrete,3.0,.16)]:
    nodes=mat.node_tree.nodes; links=mat.node_tree.links
    tex=nodes.new("ShaderNodeTexNoise"); tex.inputs["Scale"].default_value=texture_scale
    tex.inputs["Detail"].default_value=4; tex.inputs["Roughness"].default_value=.72
    bump=nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value=strength
    bump.inputs["Distance"].default_value=.12
    links.new(tex.outputs["Fac"],bump.inputs["Height"])
    links.new(bump.outputs["Normal"],nodes.get("Principled BSDF").inputs["Normal"])
brick=material("Textured facade stone",(.12,.16,.21),.08,.7)
metal=material("Facade trim metal",(.035,.07,.11),.72,.27)
# Wet road, sidewalks, lane markings and dense city frontage.
cube("Main wet road",(0,0,-.45),(18,100,.8),asphalt,.08)
for x in (-10,10): cube("Raised sidewalk",(x,0,.0),(2,100,.45),concrete,.08)
for y in range(-45,50,8): cube("Lane dash",(0,y,.0),(.16,3,.025),white,.01)
random.seed(33)
for side in (-1,1):
    for i,y in enumerate(range(-36,48,12)):
        h=random.uniform(13,24); w=random.uniform(5,8); x=side*random.uniform(13,16)
        cube("Detailed tower",(x,y,h/2),(w,10,h),glass,.14)
        for floor in range(1,int(h/2)):
            for col in (-1,0,1):
                cube("Lit facade window",(x+col*w*.27,y-5.06,floor*2),(.8,.035,1.05),amber,.025)
        cube("Neon vertical sign",(x-side*w*.42,y-5.12,h*.52),(.12,.045,h*.34),neon,.02)
        # Ledges, facade fins, entrance panels and rooftop equipment add depth.
        for z in (2.2, h*.48, h*.82):
            cube("Facade floor ledge",(x,y-5.18,z),(w+.35,.22,.13),metal,.025)
        for col in (-1,1):
            cube("Facade vertical fin",(x+col*w*.47,y-5.15,h*.48),(.16,.18,h*.92),brick,.025)
        cube("Building entrance",(x,y-5.19,.9),(1.8,.08,1.8),metal,.035)
        cube("Rooftop billboard frame",(x,y,h+.35),(w*.72,.28,.55),metal,.04)
        cube("Rooftop billboard glow",(x,y-.17,h+.35),(w*.66,.025,.38),neon,.02)
        for ax in (-w*.25,w*.25):
            cube("Rooftop antenna",(x+ax,y,h+.9),(.07,.07,1.1),metal,.02)
# Street lamps and rain puddle highlights
for y in range(-30,40,12):
    for side in (-1,1):
        x=side*8.8
        cube("Lamp post",(x,y,3.1),(.12,.12,6.2),concrete,.04)
        cube("Lamp head",(x,y,6.2),(.8,.35,.18),amber,.06)
        bpy.ops.object.light_add(type="AREA",location=(x,y,6.0))
        l=bpy.context.object; l.data.energy=280; l.data.color=(.25,.48,1) if side<0 else (1,.42,.16); l.data.shape="DISK"; l.data.size=3
# puddles
for i in range(24):
    x=random.uniform(-8,8); y=random.uniform(-40,40)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=8,radius=1,location=(x,y,.015))
    p=bpy.context.object; p.name="Street puddle"; p.scale=(random.uniform(.4,1.5),random.uniform(.7,2.8),.012); p.data.materials.append(glass)

# Camera, key/fill/rim lighting.
bpy.ops.object.camera_add(location=(4,-12,5))
cam=bpy.context.object; cam.name="SensBlox story camera"; S.camera=cam; cam.data.lens=42
def aim(obj,target): obj.rotation_euler=(Vector(target)-obj.location).to_track_quat("-Z","Y").to_euler()
def camera_key(f,loc,target,lens):
    cam.location=loc; aim(cam,target); cam.data.lens=lens
    cam.keyframe_insert("location",frame=f); cam.keyframe_insert("rotation_euler",frame=f); cam.data.keyframe_insert("lens",frame=f)
for f,loc,tgt,lens in [
 # Wider master and medium shots: keep full bodies and readable environment in frame.
 (1,(0,-22,7),(0,2,2),27),(45,(-7,-19,6),(0,1,2),28),
 (90,(5,-17,5.5),(0,1,2),30),(135,(-6,-15,6),(0,4,2),29),
 (180,(0,-20,5.5),(0,1,2),28),(225,(4,-17,5),(0,1,2),30),
 (270,(-3,-22,7),(0,2,2),27),(315,(6,-18,6),(0,1,2),29),
 (360,(0,-16,5),(0,1,2),30)]:
    camera_key(f,loc,tgt,lens)

# Animate the actual kit rig through distinct readable actions: walk, dance,
# fight choreography, flight, landing and a seated beat. These are full-body poses,
# not still-image cuts; the real kit skeleton receives keys throughout the timeline.
def pose(f, hips=0, chest=0, head=0, armL=0, armR=0, legL=0, legR=0):
    values={
      "Hips":(0,0,hips),"Chest":(0,0,chest),"Neck":(0,0,0),"Head":(0,0,head),
      "L_Shoulder":(armL,0,0),"R_Shoulder":(armR,0,0),
      "L_Elbow":(-12,0,0),"R_Elbow":(-12,0,0),
      "L_Hip":(legL,0,0),"R_Hip":(legR,0,0),
      "L_Knee":(max(0,-legL)*.7,0,0),"R_Knee":(max(0,-legR)*.7,0,0),
      "L_Ankle":(0,0,0),"R_Ankle":(0,0,0)}
    for name,ang in values.items():
        if name in hero.pose.bones:
            insert_bone_keyframe(hero,name,f,ang,None)
for f in range(1,361,5):
    t=f/30
    if f <= 75:  # brisk walk with alternating stride and arm swing
        stride=math.sin(t*math.tau*1.7)*30
        vals=dict(hips=0,chest=5,head=-5,armL=-25+stride*.5,armR=-25-stride*.5,legL=stride,legR=-stride)
        hero.location=(0,-2.5+f/75*4.5,0)
    elif f <= 120:  # celebratory dance: sway, bounce and raised arms
        q=(f-75)/45*math.tau*2
        vals=dict(hips=math.sin(q)*22,chest=math.sin(q)*10,head=math.sin(q)*12,
                  armL=-105+math.sin(q)*18,armR=-105-math.sin(q)*18,
                  legL=math.sin(q)*20,legR=-math.sin(q)*20)
        hero.location=(0,2+abs(math.sin(q))*0.22,0)
    elif f <= 195:  # stylized, non-contact fight choreography: guard and alternating punches
        q=(f-120)//15
        punch=1 if int(q)%2==0 else -1
        vals=dict(hips=punch*18,chest=punch*22,head=-punch*12,
                  armL=-78 if punch>0 else -8,armR=-8 if punch>0 else -78,
                  legL=-18,legR=18)
        hero.location=(0,2.5+math.sin((f-120)/75*math.tau)*.45,0)
    elif f <= 270:  # take-off and flying with arms spread and knees bent
        u=(f-195)/75
        vals=dict(hips=0,chest=-12,head=8,armL=-88,armR=-88,
                  legL=42,legR=42)
        hero.location=(0,2.5+u*1.8,math.sin(u*math.pi)*3.2)
    elif f <= 315:  # controlled landing into a seated pose
        u=(f-270)/45
        vals=dict(hips=0,chest=12,head=-8,armL=-30,armR=-30,
                  legL=-78,legR=-78)
        hero.location=(0,4.3,3.2*(1-u))
    else:  # rise and look toward the mysterious figure
        vals=dict(hips=0,chest=-8,head=18,armL=-12,armR=-12,legL=0,legR=0)
        hero.location=(0,4.3,0)
    pose(f,**vals)
    hero.keyframe_insert(data_path="location",frame=f)
# Supporting character faces the hero; keep still, then react.
for f,turn in [(1,0),(90,-12),(150,0),(180,25),(225,35),(270,12),(315,-18),(360,0)]:
    if "Head" in other.pose.bones:
        insert_bone_keyframe(other,"Head",f,(0,0,turn),None)
# Give the supporting character visible full-body reactions instead of a static body.
for f in range(1,361,15):
    t=f/30
    stride=math.sin(t*math.tau*1.2)*17
    reacting = 1.0 if 150 <= f <= 300 else 0.45
    for name,ang in {
        "Hips":(0,0,0), "Chest":(4*reacting,0,5*reacting),
        "L_Shoulder":(-28*reacting+stride*.25,0,-8),
        "R_Shoulder":(-42*reacting-stride*.25,0,8),
        "L_Elbow":(-35*reacting,0,0), "R_Elbow":(-48*reacting,0,0),
        "L_Hip":(stride,0,4), "R_Hip":(-stride,0,-4),
        "L_Knee":(max(0,-stride)*.55,0,0), "R_Knee":(max(0,stride)*.55,0,0)
    }.items():
        if name in other.pose.bones:
            insert_bone_keyframe(other,name,f,ang,None)

# Time-stop moment: golden rings and suspended rain-like particles.
for rad in (1.3,1.9,2.5):
    bpy.ops.mesh.primitive_torus_add(major_radius=rad,minor_radius=.035,major_segments=64,minor_segments=8,location=(0,0,2))
    ring=bpy.context.object; ring.name="Time control ring"; ring.data.materials.append(gold)
    ring.rotation_euler=(radians(90),0,0)
    for f,s in [(1,.001),(205,.001),(240,1),(300,1.25),(360,.001)]:
        ring.scale=(s,s,s); ring.keyframe_insert("scale",frame=f)
        ring.rotation_euler.z=radians(f*2); ring.keyframe_insert("rotation_euler",frame=f)
# Rain streaks, frozen at the reveal.
rainmat=material("Rain streaks",(.28,.48,.7),.1,.25,.3)
for i in range(95):
    x=random.uniform(-9,9); y=random.uniform(-18,24); z=random.uniform(2,12)
    r=cube("Suspended rain",(x,y,z),(.018,.018,random.uniform(.2,.55)),rainmat,.005)
    for f,dz in [(1,-4),(210,-4),(240,0),(300,0),(360,-3)]:
        r.location.z=z+dz; r.keyframe_insert("location",frame=f)

# Atmospheric lights and render setup.
world=S.world or bpy.data.worlds.new("Night city world"); S.world=world; world.use_nodes=True
world.node_tree.nodes["Background"].inputs[0].default_value=(.006,.012,.03,1)
world.node_tree.nodes["Background"].inputs[1].default_value=.35
for typ,loc,energy,col,size,target in [
 ("AREA",(0,-5,14),1800,(.55,.72,1),10,(0,0,0)),
 ("AREA",(-9,4,8),1100,(.12,.3,1),8,(0,0,1)),
 ("AREA",(8,12,10),1500,(1,.25,.08),7,(0,2,2))]:
    bpy.ops.object.light_add(type=typ,location=loc); l=bpy.context.object
    l.data.energy=energy; l.data.color=col; l.data.shape="DISK"; l.data.size=size; aim(l,target)
S.render.engine="CYCLES"
S.cycles.samples=16
S.cycles.use_denoising=True
S.render.resolution_x=1080; S.render.resolution_y=1920; S.render.resolution_percentage=scale
S.render.fps=30; S.frame_start=1; S.frame_end=360
S.render.image_settings.file_format="JPEG"; S.render.image_settings.quality=94
S.view_settings.view_transform="AgX"; S.view_settings.look="AgX - Medium High Contrast"
S.render.use_motion_blur=True
cam.data.dof.use_dof=True; cam.data.dof.aperture_fstop=4.5
for f in frames:
    S.frame_set(f); bpy.context.view_layer.update()
    S.render.filepath=os.path.abspath(out)+f"/frame_{f:04}.jpg"
    bpy.ops.render.render(write_still=True)
    print("SAVED STORY FRAME",f,flush=True)
print("SENSBLOX STORY TEST COMPLETE",flush=True)
