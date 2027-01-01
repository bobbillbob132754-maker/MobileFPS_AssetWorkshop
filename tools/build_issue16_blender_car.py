import bpy, math, os
from mathutils import Vector

# Issue 16 standalone voxel-style cyber sports car.
# Coordinate system: X = width, Y = length (front is +Y), Z = up.
OUT = os.path.abspath("build-output")
os.makedirs(OUT, exist_ok=True)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
for datablocks in (bpy.data.meshes, bpy.data.curves, bpy.data.materials, bpy.data.cameras, bpy.data.lights):
    pass

def mat(name, colour, metallic=0.0, rough=0.4, emission=None, strength=0.0):
    m=bpy.data.materials.new(name); m.diffuse_color=(*colour,1); m.use_nodes=True
    p=m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value=(*colour,1)
    p.inputs["Metallic"].default_value=metallic
    p.inputs["Roughness"].default_value=rough
    if emission:
        p.inputs["Emission Color"].default_value=(*emission,1)
        p.inputs["Emission Strength"].default_value=strength
    return m

blue=mat("01 | Electric cobalt body", (0.018,0.105,0.42), .78,.23)
blue_hi=mat("02 | Bright blue stepped panels", (.025,.23,.68), .68,.25)
blue_dark=mat("03 | Deep navy structure", (.012,.025,.055), .48,.32)
graphite=mat("04 | Graphite chassis", (.035,.045,.06), .72,.3)
rubber=mat("05 | Tyre rubber", (.009,.012,.018), .05,.68)
rim=mat("06 | Gunmetal wheel alloy", (.11,.15,.22), .88,.2)
glass=mat("07 | Smoked blue glass", (.008,.035,.075), .55,.12)
purple=mat("08 | Violet trim", (.22,.018,.65), .55,.22)
pink=mat("09 | Magenta neon", (.65,.008,.32), .25,.2,(1,.015,.42),4.0)
cyan=mat("10 | Cyan hologram", (.015,.3,.5), .25,.18,(.02,.65,1),3.0)
white=mat("11 | Headlight white", (.65,.8,1), .1,.18,(.45,.7,1),3.2)
red=mat("12 | Rear red lamps", (.5,.005,.02), .15,.2,(1,.005,.02),2.8)

def cube(name, loc, scale, material, bevel=.045):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o=bpy.context.object; o.name=name; o.dimensions=scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if material: o.data.materials.append(material)
    if bevel:
        mod=o.modifiers.new("Small stepped edge", "BEVEL"); mod.width=bevel; mod.segments=1
        mod.profile=.5
        # Avoid legacy weighted-normal warnings on Blender 4.0.
    return o

def beam(name, a, b, radius, material):
    d=Vector(b)-Vector(a); mid=(Vector(a)+Vector(b))*0.5
    bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=radius, depth=d.length, location=mid)
    o=bpy.context.object; o.name=name
    o.rotation_euler=d.to_track_quat('Z','Y').to_euler(); o.data.materials.append(material)
    return o

# Chassis and low wide underbody.
cube("Chassis | central tub",(0,0,0.62),(3.35,7.25,.48),graphite,.12)
cube("Floor pan",(0,-.05,.42),(3.55,6.7,.18),blue_dark,.04)
cube("Front splitter",(0,3.88,.42),(4.15,.62,.18),graphite,.035)
cube("Splitter blue lip",(0,4.12,.5),(3.85,.12,.12),blue_hi,.025)
cube("Rear diffuser",(0,-3.85,.45),(3.9,.58,.22),graphite,.04)
for x in (-1.35,1.35):
    cube("Side sill",(x,0,.68),(.42,5.55,.48),blue_dark,.06)
    cube("Blue sill upper step",(x*1.02,-.1,.94),(.36,5.2,.16),blue,.035)
    cube("Magenta sill light",(x*1.15,-.15,.83),(.035,3.35,.07),pink,.012)

# Main body as stepped voxel-like blocks, tapering at nose and tail.
cube("Lower central body",(0,-.05,1.05),(3.55,6.8,.65),blue,.16)
cube("Upper side belt",(0,-.25,1.42),(3.85,5.4,.42),blue_hi,.09)
cube("Long hood",(0,2.35,1.52),(3.45,2.65,.3),blue,.09)
cube("Hood centre raised spine",(0,2.52,1.72),(.72,2.45,.12),blue_hi,.035)
for x in (-1.0,1.0):
    cube("Hood dark vent",(x,2.45,1.7),(.34,1.2,.08),blue_dark,.025)
    for j in range(4):
        cube("Hood vent rib",(x,2.0+j*.28,1.75),(.37,.055,.035),graphite,.008)
# Nose wedge steps and front light panels.
cube("Nose upper step",(0,3.58,1.35),(2.85,.72,.38),blue_hi,.08)
cube("Front fascia",(0,3.92,1.0),(3.45,.34,.55),blue_dark,.05)
cube("Front grille",(0,3.99,.92),(1.35,.08,.25),graphite,.02)
for x in (-1.25,1.25):
    cube("Front corner bumper",(x,4.0,.78),(.82,.34,.28),blue,.04)
    cube("Front magenta headlight",(x*.78,4.12,1.25),(.82,.08,.16),pink,.025)
    cube("Headlight cyan inner",(x*.78,4.17,1.27),(.48,.035,.045),white,.01)
    cube("Front blue canard",(x*1.45,4.22,.55),(.75,.32,.12),blue_hi,.025)
cube("Front centre badge",(0,4.18,1.22),(.26,.055,.22),pink,.025)

# Wheel arches: stepped fender blocks around four exposed tyres.
wheel_y=(2.35,-2.55)
for x in (-1.92,1.92):
  for y in wheel_y:
    side=1 if x>0 else -1
    # tyre axis is X
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=.76, depth=.48, location=(x,y,.83), rotation=(0,math.pi/2,0))
    t=bpy.context.object; t.name="Four tread tyre"; t.data.materials.append(rubber)
    bev=t.modifiers.new("Tyre edge softness","BEVEL"); bev.width=.045; bev.segments=2
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=.48, depth=.51, location=(x+side*.02,y,.83), rotation=(0,math.pi/2,0))
    r=bpy.context.object; r.name="Alloy wheel face"; r.data.materials.append(rim)
    bpy.ops.mesh.primitive_torus_add(major_radius=.405, minor_radius=.055, major_segments=24, minor_segments=8, location=(x+side*.285,y,.83), rotation=(0,math.pi/2,0))
    tr=bpy.context.object; tr.name="Violet illuminated rim ring"; tr.data.materials.append(purple)
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=.14, depth=.54, location=(x+side*.03,y,.83), rotation=(0,math.pi/2,0))
    hub=bpy.context.object; hub.name="Wheel hub"; hub.data.materials.append(blue_dark)
    # Five visible spokes on each outer wheel face.
    for k in range(5):
      ang=2*math.pi*k/5
      yy=y+math.sin(ang)*.27; zz=.83+math.cos(ang)*.27
      cube("Wheel spoke",(x+side*.31,yy,zz),(.07,.09,.33),blue_hi,.025)
    # segmented fender crown and front/rear arch shoulders
    cube("Fender crown",(x*0.91,y,1.68),(.48,1.52,.22),blue_hi,.055)
    cube("Fender front stair",(x*.91,y+.66,1.48),(.48,.34,.34),blue,.04)
    cube("Fender rear stair",(x*.91,y-.66,1.48),(.48,.34,.34),blue,.04)
    cube("Fender neon marker",(x*1.03,y,1.78),(.08,.75,.045),pink,.01)

# Cabin: angular low canopy with windshield, roof and side windows.
cube("Cabin lower frame",(0,-.15,1.68),(2.9,3.35,.34),blue_dark,.08)
cube("Front windscreen",(0,1.05,2.12),(2.48,1.28,.12),glass,.05)
cube("Roof canopy",(0,-.28,2.48),(2.55,2.05,.25),blue,.08)
cube("Roof raised centre",(0,-.25,2.63),(1.25,1.85,.1),blue_hi,.03)
cube("Rear glass",(0,-1.45,2.1),(2.42,.78,.12),glass,.04)
for x in (-1.43,1.43):
    cube("Side window front",(x,.43,2.08),(.12,1.25,.68),glass,.035)
    cube("Side window rear",(x,-.9,2.08),(.12,.95,.68),glass,.035)
    cube("Window blue pillar",(x,.0,2.12),(.18,.16,.92),blue_hi,.025)
    cube("Door side armour",(x*1.02,-.45,1.48),(.2,1.85,.38),blue,.04)
    cube("Door magenta circuit strip",(x*1.13,-.55,1.58),(.055,1.28,.075),pink,.01)
    cube("Door cyan short strip",(x*1.14,.25,1.53),(.055,.42,.05),cyan,.01)
# Roof and hood circuit accents.
for x in (-.95,.95):
    cube("Roof neon rails",(x,-.28,2.72),(.1,1.5,.06),pink,.015)
for y in (1.75,2.0,2.25):
    cube("Hood side pulse",(1.22,y,1.72),(.055,.22,.045),pink,.008)
    cube("Hood side pulse",(-1.22,y,1.72),(.055,.22,.045),pink,.008)

# Rear deck and broad stepped spoiler.
cube("Rear deck",(0,-2.75,1.55),(3.25,1.05,.38),blue_hi,.08)
cube("Rear light bar",(0,-3.42,1.43),(2.65,.08,.13),red,.02)
for x in (-1.45,1.45):
    cube("Rear light block",(x,-3.42,1.43),(.45,.1,.2),red,.02)
    cube("Spoiler support",(x,-3.48,2.02),(.2,.22,.78),blue_dark,.025)
cube("Rear spoiler blade",(0,-3.52,2.38),(4.15,.42,.18),blue,.045)
cube("Spoiler upper step",(0,-3.52,2.5),(3.7,.32,.08),blue_hi,.025)
cube("Rear diffuser centre",(0,-4.02,.55),(1.7,.18,.22),graphite,.025)

# Roof hologram platform and cyan/magenta polygon-like floating frames.
cube("Hologram roof plinth",(0,-.22,2.83),(1.9,1.55,.12),blue_dark,.035)
for x in (-.62,.62):
    cube("Hologram magenta emitter",(x,-.22,2.92),(.14,1.18,.07),pink,.02)
    # Hexagon-like open frame drawn with short beams, above roof.
    pts=[]
    cx=x; cy=-.18; cz=3.38; rad=.42
    for k in range(6):
      a=math.radians(60*k+30); pts.append((cx+rad*math.cos(a),cy+rad*math.sin(a),cz))
    for k in range(6): beam("Cyan hologram hex frame",pts[k],pts[(k+1)%6],.035,cyan)
    beam("Hologram base stem",(x,-.18,2.92),(x,-.18,3.16),.025,cyan)
for x in (-.3,.3):
    cube("Hologram energy bar",(x,-.2,3.02),(.07,.85,.06),cyan,.01)

# Rear lower exhausts and front/rear detail blocks.
for x in (-1.05,1.05):
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=.16, depth=.2, location=(x,-4.08,.68), rotation=(math.pi/2,0,0))
    e=bpy.context.object; e.name="Rear exhaust"; e.data.materials.append(rim)

# Studio floor.
floor=mat("Studio floor",(0.018,.025,.04),.22,.48)
cube("Ground",(0,0,-.22),(200,200,.2),floor,0)

scene=bpy.context.scene
scene.render.engine='BLENDER_EEVEE'
scene.render.resolution_x=1000; scene.render.resolution_y=720; scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.render.image_settings.color_mode='RGBA'
scene.render.film_transparent=False
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - Medium High Contrast'
scene.world.color=(.055,.07,.11)
scene.render.image_settings.compression=25
scene.camera=None

def area(name,loc,power,size,color):
    d=bpy.data.lights.new(name,'AREA'); d.energy=power; d.shape='DISK'; d.size=size; d.color=color
    o=bpy.data.objects.new(name,d); scene.collection.objects.link(o); o.location=loc
    o.rotation_euler=(Vector((0,0,1.1))-o.location).to_track_quat('-Z','Y').to_euler()
area("Large cool key", (6,5,9), 1700,7,(.58,.72,1))
area("Long white strip",(-6,-1,7),2100,8,(1,1,1))
area("Blue rim",(1,-7,5),1900,6,(.12,.35,1))
area("Soft front fill",(0,8,4),800,5,(.8,.9,1))
area("Magenta accent",(-4,0,3),450,4,(1,.08,.4))

cam_data=bpy.data.cameras.new("Issue 16 preview camera"); cam=bpy.data.objects.new("Issue 16 preview camera",cam_data)
scene.collection.objects.link(cam); scene.camera=cam; cam_data.type='ORTHO'; cam_data.ortho_scale=11.5
views=[
 ("front-three-quarter",(10,11,7),(0,0,1.2)),
 ("side",(13,0,4.5),(0,0,1.2)),
 ("front",(0,13,4.2),(0,0,1.2)),
 ("rear",(0,-13,4.2),(0,0,1.2)),
 ("top",(0,0,16),(0,0,0)),
]
for name,loc,target in views:
    cam.location=loc; cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()
    cam_data.ortho_scale=11.2 if name!="top" else 10.5
    scene.render.filepath=os.path.join(OUT,f"{name}.png")
    bpy.ops.render.render(write_still=True)

# Save native editable Blender asset with a useful opening camera.
cam.location=(10,11,7); cam.rotation_euler=(Vector((0,0,1.2))-cam.location).to_track_quat('-Z','Y').to_euler()
scene.camera=cam
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,"issue-16-blue-purple-voxel-car.blend"))
expected = [os.path.join(OUT, f"{v}.png") for v in ("front-three-quarter","side","front","rear","top")]
expected.append(os.path.join(OUT,"issue-16-blue-purple-voxel-car.blend"))
missing = [p for p in expected if not os.path.isfile(p) or os.path.getsize(p) == 0]
if missing:
    raise RuntimeError("Missing Blender outputs: " + ", ".join(missing))
print("ISSUE16_BLENDER_BUILD_COMPLETE: " + ", ".join(os.path.basename(p) for p in expected))
