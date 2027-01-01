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

def body_shell(name, sections, bottom, material):
    # Stepped low-poly hull: each section is (Y, half-width, top-height).
    verts=[]
    for y,half_width,top in sections:
        verts.extend([(-half_width,y,bottom),(half_width,y,bottom),
                      (-half_width,y,top),(half_width,y,top)])
    faces=[]
    for i in range(len(sections)-1):
        a=i*4; b=(i+1)*4
        faces.extend([(a,b,b+2,a+2),(a+1,a+3,b+3,b+1),
                      (a+2,b+2,b+3,a+3),(a+1,b+1,b,a)])
    last=(len(sections)-1)*4
    faces.extend([(0,2,3,1),(last,last+1,last+3,last+2)])
    mesh=bpy.data.meshes.new(name+" mesh")
    mesh.from_pydata(verts,[],faces); mesh.materials.append(material); mesh.update()
    obj=bpy.data.objects.new(name,mesh); bpy.context.collection.objects.link(obj)
    bevel=obj.modifiers.new("Fine voxel edge","BEVEL"); bevel.width=.035; bevel.segments=1
    return obj

def side_prism(name, side, inner_x, outer_x, profile, material, bevel=.018):
    # Closed side panel extruded across X; profile points are (Y,Z).
    import bmesh
    xs=sorted((side*inner_x, side*outer_x))
    count=len(profile)
    verts=[(xs[0],y,z) for y,z in profile]+[(xs[1],y,z) for y,z in profile]
    faces=[tuple(range(count)),tuple(reversed(range(count,2*count)))]
    for i in range(count):
        j=(i+1)%count
        faces.append((i,j,count+j,count+i))
    mesh=bpy.data.meshes.new(name+" mesh")
    mesh.from_pydata(verts,[],faces)
    mesh.materials.append(material)
    mesh.update()
    bm=bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    obj=bpy.data.objects.new(name,mesh)
    bpy.context.collection.objects.link(obj)
    if bevel:
        edge=obj.modifiers.new("Fine angled panel edges","BEVEL")
        edge.width=bevel
        edge.segments=1
    return obj

def plan_prism(name, outline, bottom_z, top_z, material, bevel=.02):
    # Closed splitter/chin slab extruded vertically from an XY outline.
    import bmesh
    count=len(outline)
    verts=[(x,y,bottom_z) for x,y in outline]+[(x,y,top_z) for x,y in outline]
    faces=[tuple(range(count)),tuple(reversed(range(count,2*count)))]
    for i in range(count):
        j=(i+1)%count
        faces.append((i,j,count+j,count+i))
    mesh=bpy.data.meshes.new(name+" mesh")
    mesh.from_pydata(verts,[],faces)
    mesh.materials.append(material)
    mesh.update()
    bm=bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    obj=bpy.data.objects.new(name,mesh)
    bpy.context.collection.objects.link(obj)
    if bevel:
        edge=obj.modifiers.new("Chamfered chin edge","BEVEL")
        edge.width=bevel
        edge.segments=1
    return obj

def hood_shell(name, sections, material):
    # Solid low-profile hood panel. Each section is (Y, half-width, underside-Z, top-Z).
    verts=[]
    for y,half_width,lower,top in sections:
        verts.extend([(-half_width,y,lower),(half_width,y,lower),
                      (-half_width,y,top),(half_width,y,top)])
    faces=[]
    for i in range(len(sections)-1):
        a=i*4; b=(i+1)*4
        faces.extend([(a,b,b+2,a+2),(a+1,a+3,b+3,b+1),
                      (a+2,b+2,b+3,a+3),(a+1,b+1,b,a)])
    last=(len(sections)-1)*4
    faces.extend([(0,2,3,1),(last,last+1,last+3,last+2)])
    mesh=bpy.data.meshes.new(name+" mesh")
    mesh.from_pydata(verts,[],faces); mesh.materials.append(material); mesh.update()
    obj=bpy.data.objects.new(name,mesh); bpy.context.collection.objects.link(obj)
    bevel=obj.modifiers.new("Fine tapered hood edge","BEVEL"); bevel.width=.025; bevel.segments=1
    return obj

def glass_panel(name, side, corners, material):
    # Flat trapezoid panel on the car's side: corners are (Y, Z) pairs.
    x=side*1.275
    verts=[(x,y,z) for y,z in corners]
    # Reverse the face winding on the negative-X side so each glass outer face
    # has an outward-facing normal rather than both sides pointing +X.
    if side < 0:
        verts.reverse()
    mesh=bpy.data.meshes.new(name+" mesh")
    mesh.from_pydata(verts,[],[(0,1,2,3)]); mesh.materials.append(material); mesh.update()
    obj=bpy.data.objects.new(name,mesh); bpy.context.collection.objects.link(obj)
    return obj

def windshield_panel(name, lower_y, lower_z, lower_half_width, upper_y, upper_z, upper_half_width, material):
    # Tapered front glass: wider at the cowl and narrower where it meets the roof.
    front = [
        (-lower_half_width, lower_y, lower_z),
        ( lower_half_width, lower_y, lower_z),
        ( upper_half_width, upper_y, upper_z),
        (-upper_half_width, upper_y, upper_z),
    ]
    back = [(x, y-0.035, z) for x, y, z in front]
    verts = front + back
    faces = [
        (0, 1, 2, 3), (7, 6, 5, 4),
        (0, 4, 5, 1), (1, 5, 6, 2),
        (2, 6, 7, 3), (3, 7, 4, 0),
    ]
    mesh = bpy.data.meshes.new(name + " mesh")
    mesh.from_pydata(verts, [], faces)
    mesh.materials.append(material)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    return obj


def front_angular_fender(name, side, centre_y):
    # Closed, stepped arch shell extruded across the original fender width.
    # The inner contour clears the unchanged 0.76-radius front tyre.
    outer = [
        (-.98,1.12),(-.88,1.34),(-.70,1.53),(-.52,1.67),
        (-.40,1.73),(-.20,1.75),(0.00,1.75),(.20,1.75),
        (.40,1.73),(.52,1.67),(.70,1.53),
        # The front half becomes a long angular shoulder, tapering down to
        # the existing nose/body top instead of ending as a separate arch hump.
        (.88,1.36),(1.05,1.25),(1.22,1.15),
        (1.40,1.05),(1.58,.94),(1.72,.88)
    ]
    inner = [
        (-.78,1.12),(-.68,1.28),(-.54,1.43),(-.34,1.56),
        (-.17,1.63),(0.00,1.66),(.17,1.63),(.34,1.56),
        (.54,1.43),(.68,1.28),(.78,1.12)
    ]
    outline = outer + list(reversed(inner))
    count = len(outline)

    # Keep the same 0.48-unit width and lateral position as the old crown.
    x_values = sorted((side*1.507, side*1.987))
    # Blend the cabin-facing fender edge down to the hood's measured section heights.
    # Only the outer contour on the inboard X layer moves; the outside crown,
    # inner tyre-opening contour, wheel position and fender width stay fixed.
    hood_sections = (
        (1.48, 1.42),
        (2.12, 1.38),
        (2.82, 1.30),
        (3.42, 1.17),
    )
    verts = []
    inner_x = min(x_values, key=abs)
    for x in x_values:
        for index, (dy, z) in enumerate(outline):
            adjusted_z = z
            world_y = centre_y + dy
            if x == inner_x and index < len(outer) and hood_sections[0][0] <= world_y <= hood_sections[-1][0]:
                hood_height = None
                for (y0, z0), (y1, z1) in zip(hood_sections, hood_sections[1:]):
                    if y0 <= world_y <= y1:
                        t = (world_y - y0) / (y1 - y0)
                        hood_height = z0 + (z1 - z0) * t
                        break
                if hood_height is not None:
                    # Fade in/out at the ends so the wedge does not form a hard step.
                    fade = min(
                        1.0,
                        max(0.0, (world_y - 1.34) / 0.28),
                        max(0.0, (3.56 - world_y) / 0.28),
                    )
                    hood_target = hood_height + 0.020
                    adjusted_z -= max(0.0, z - hood_target) * fade
            verts.append((x, world_y, adjusted_z))
    faces = [tuple(range(count)), tuple(reversed(range(count,2*count)))]
    for i in range(count):
        j=(i+1)%count
        faces.append((i,j,count+j,count+i))

    mesh=bpy.data.meshes.new(name+" mesh")
    mesh.from_pydata(verts,[],faces)
    mesh.materials.append(blue)
    mesh.materials.append(blue_hi)
    mesh.update()

    # Use the brighter existing blue on the outer wheel-side face only.
    outer_cap = 1 if side > 0 else 0
    mesh.polygons[outer_cap].material_index = 1

    obj=bpy.data.objects.new(name,mesh)
    bpy.context.collection.objects.link(obj)
    bevel=obj.modifiers.new("Small voxel arch edge","BEVEL")
    bevel.width=.018
    bevel.segments=1

    # Recalculate the closed shell normals without changing its outline.
    import bmesh
    bm=bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()

    return obj

def rear_angular_fender(name, side, centre_y):
    # Closed, stepped rear arch shell matching the front arch style.
    # The inner contour clears the unchanged 0.76-radius rear tyre.
    outer = [
        (-1.06,1.12),(-.86,1.42),(-.58,1.68),(-.30,1.82),
        (.22,1.84),(.54,1.70),(.84,1.44),(1.06,1.12)
    ]
    inner = [
        (-.78,1.12),(-.68,1.28),(-.54,1.43),(-.34,1.56),
        (-.17,1.63),(0.00,1.66),(.17,1.63),(.34,1.56),
        (.54,1.43),(.68,1.28),(.78,1.12)
    ]
    outline = outer + list(reversed(inner))
    count = len(outline)

    # Keep the exact original 0.48-unit fender width and side position.
    x_values = sorted((side*1.507, side*1.987))
    verts = [(x, centre_y+dy, z) for x in x_values for dy,z in outline]
    faces = [tuple(range(count)), tuple(reversed(range(count,2*count)))]
    for i in range(count):
        j=(i+1)%count
        faces.append((i,j,count+j,count+i))

    mesh=bpy.data.meshes.new(name+" mesh")
    mesh.from_pydata(verts,[],faces)
    mesh.materials.append(blue)
    mesh.materials.append(blue_hi)
    mesh.update()

    # Use the same brighter blue on the outer wheel-side face as the front arches.
    outer_cap = 1 if side > 0 else 0
    mesh.polygons[outer_cap].material_index = 1

    obj=bpy.data.objects.new(name,mesh)
    bpy.context.collection.objects.link(obj)
    bevel=obj.modifiers.new("Small voxel arch edge","BEVEL")
    bevel.width=.018
    bevel.segments=1

    import bmesh
    bm=bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    return obj

# Chassis and low wide underbody.
cube("Chassis | central tub",(0,0,0.62),(3.35,7.25,.48),graphite,.12)
cube("Floor pan",(0,-.05,.42),(3.55,6.7,.18),blue_dark,.04)
# Broad swept chin with clipped corners; the front wheels and fascia stay unchanged.
plan_prism("Front splitter | swept wide chin",[
    (-1.78,3.43),(1.78,3.43),(1.98,3.63),(2.06,3.98),
    (1.84,4.27),(1.43,4.43),(.86,4.47),(-.86,4.47),
    (-1.43,4.43),(-1.84,4.27),(-2.06,3.98),(-1.98,3.63)
],.32,.445,graphite,.025)
plan_prism("Splitter blue centre lip",[
    (-.84,3.66),(.84,3.66),(1.02,3.84),(1.04,4.18),
    (.78,4.39),(-.78,4.39),(-1.04,4.18),(-1.02,3.84)
],.445,.495,blue_hi,.018)
cube("Rear diffuser",(0,-3.85,.45),(3.9,.58,.22),graphite,.04)
for x in (-1.35,1.35):
    cube("Side sill",(x,0,.68),(.42,5.55,.48),blue_dark,.06)
    cube("Blue sill upper step",(x*1.02,-.1,.94),(.36,5.2,.16),blue,.035)
    cube("Magenta sill light",(x*1.15,-.15,.83),(.035,3.35,.07),pink,.012)

# Low connected rocker panels bridge the gap between the front and rear arch feet.
# Their ends overlap the arch bases slightly, but stop short of each tyre's swept envelope.
for side in (-1,1):
    # A tapered rocker follows the body line and stops clear of both tyre envelopes.
    side_prism("Angular lower side skirt",side,1.42,1.56,[
        (1.40,.78),(1.25,1.02),(.94,1.10),(-.90,1.09),
        (-1.28,.98),(-1.52,.76),(-1.34,.72),(1.18,.72)
    ],blue_dark,.018)
    side_prism("Skirt upper shoulder",side,1.50,1.60,[
        (1.24,1.04),(.94,1.16),(-.82,1.15),(-1.20,1.03),
        (-1.30,.98),(-.86,1.10),(.91,1.12),(1.30,1.02)
    ],blue,.012)

# Main body as stepped voxel-like blocks, tapering at nose and tail.
body_shell("Main tapered voxel body",[
    (-4.05,1.38,1.08),(-3.45,1.67,1.36),(-2.55,1.74,1.40),
    (-1.55,1.68,1.36),(1.55,1.62,1.34),(2.75,1.50,1.30),
    (3.55,1.34,1.14),(4.08,1.14,.88)],.64,blue)
cube("Mid side shoulder",(0,-.12,1.43),(3.42,2.12,.18),blue_hi,.055)
hood_shell("Long hood | lowered tapered panel",[
    (1.48,1.50,1.34,1.42),(2.12,1.43,1.30,1.38),
    (2.82,1.27,1.22,1.30),(3.42,1.10,1.08,1.17)],blue)
hood_shell("Hood centre raised spine",[
    (1.72,.24,1.42,1.46),(2.50,.20,1.34,1.38),
    (3.25,.14,1.20,1.24)],blue_hi)
for x in (-1.0,1.0):
    cube("Hood dark vent",(x*.88,2.48,1.375),(.25,.82,.035),blue_dark,.012)
    for j in range(4):
        yy=2.05+j*.22
        zz=1.405-j*.025
        cube("Hood vent rib",(x*.88,yy,zz),(.27,.04,.025),graphite,.005)
# Joined front fascia: dark sloped nose, recessed grille, connected lower intakes and swept light bars.
# Preserve the original 3.18-unit fascia width and 1.35-unit grille width.
front_pink=mat("Front | hot magenta light",(.55,.008,.25),.18,.2,(1,.008,.35),6.0)
front_violet=mat("Front | violet light",(.18,.015,.62),.2,.2,(.48,.02,1),5.0)
front_cyan=mat("Front | cyan edge light",(.01,.22,.42),.2,.2,(.01,.72,1),4.5)
front_white=mat("Front | white light core",(.72,.86,1),.08,.16,(.62,.82,1),5.5)
front_red=mat("Front | red centre badge",(.5,.004,.018),.15,.2,(1,.005,.025),4.5)

# The upper nose stays inside the existing body width and slopes down toward the grille.
cube("Nose upper step",(0,3.62,1.08),(2.28,.62,.18),blue_dark,.035)
cube("Front fascia backing",(0,3.94,.98),(3.18,.28,.48),graphite,.035)
# Dark inset face: same 1.35-unit grille width as the starting build.
cube("Recessed grille well",(0,4.105,.91),(1.35,.10,.25),blue_dark,.012)
for z in (.83,.91,.99):
    cube("Recessed grille horizontal vane",(0,4.17,z),(1.23,.045,.025),rim,.008)

# One continuous V-shaped outer fascia band, with mirrored swept cheeks joined to the centre.
def joined_front_cheek(name, side):
    pts=[(side*.46,1.34),(side*1.52,1.12),(side*1.52,.77),(side*.46,.88)]
    if side < 0: pts.reverse()
    yf,yb=4.205,3.985
    verts=[(x,yf,z) for x,z in pts]+[(x,yb,z) for x,z in pts]
    faces=[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]
    mesh=bpy.data.meshes.new(name+" mesh"); mesh.from_pydata(verts,[],faces); mesh.materials.append(blue_hi); mesh.update()
    obj=bpy.data.objects.new(name,mesh); bpy.context.collection.objects.link(obj)
    bevel=obj.modifiers.new("Joined fascia edge","BEVEL"); bevel.width=.025; bevel.segments=1
    return obj
joined_front_cheek("Joined V fascia cheek left",-1)
joined_front_cheek("Joined V fascia cheek right",1)
cube("Continuous lower bumper bridge",(0,4.12,.66),(2.95,.34,.16),blue_dark,.025)
for side in (-1,1):
    # Angled intake recess and blue outer lip connect into the lower bumper.
    beam("Angled dark front intake",(side*.93,4.235,.78),(side*1.43,4.235,.91),.075,blue_dark)
    beam("Angled blue intake edge",(side*1.02,4.255,.70),(side*1.48,4.255,.82),.045,blue_hi)
    # Long swept headlight: violet outer rail, magenta core and bright white inner strip.
    beam("Swept violet headlight rail",(side*.62,4.245,1.23),(side*1.39,4.245,1.08),.075,front_violet)
    beam("Swept magenta headlight bar",(side*.66,4.285,1.19),(side*1.35,4.285,1.055),.043,front_pink)
    beam("Headlight white inner strip",(side*.74,4.31,1.145),(side*1.28,4.31,1.04),.018,front_white)
    beam("Cyan outer headlight accent",(side*1.18,4.27,1.30),(side*1.48,4.27,1.22),.022,front_cyan)
# Larger red badge centred on the dark nose, backed by a graphite surround.
cube("Front badge dark surround",(0,4.225,1.13),(.34,.10,.30),blue_dark,.035)
cube("Front red centre emblem",(0,4.29,1.13),(.19,.045,.18),front_red,.018)
cube("Front badge white core",(0,4.32,1.13),(.075,.02,.075),front_white,.008)
# Keep the original splitter and canard width; connect the corner tips to the fascia.
for side in (-1,1):
    cube("Front corner bumper join",(side*1.34,4.08,.62),(.48,.34,.18),blue,.025)
    cube("Front blue canard",(side*1.42,4.18,.52),(.68,.26,.10),blue_hi,.02)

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
    if y == wheel_y[0]:
      # Only the two front fenders use the new angular arch shell.
      front_angular_fender("Front fender | angular wheel arch",side,y)
    else:
      # Replace only the two rear three-block fenders with matching angular shells.
      rear_angular_fender("Rear fender | angular wheel arch",side,y)
    # Keep the existing pink material; step only the front marker to follow the arch crown.
    if y == wheel_y[0]:
      marker_steps=((-0.28125,1.764),(-0.09375,1.7725),(0.09375,1.7725),(0.28125,1.764))
      for dy,zz in marker_steps:
        cube("Fender neon marker",(x*1.03,y+dy,zz),(.08,.20,.045),pink,.005)
    else:
      # Rear marker remains exactly as before.
      cube("Fender neon marker",(x*1.03,y,1.78),(.08,.75,.045),pink,.01)

# Cabin: angular low canopy with windshield, roof and side windows.
cube("Cabin lower frame",(0,-.18,1.57),(2.72,2.92,.22),blue_dark,.055)
windshield_panel("Front windscreen | lower swept rake",1.52,1.68,1.24,.18,2.10,1.02,glass)
hood_shell("Low swept fastback roof",[
    (.48,1.16,1.96,2.08),(-.42,1.20,1.97,2.09),
    (-1.02,1.17,1.80,1.92),(-1.48,1.10,1.64,1.76),
    (-1.82,1.12,1.52,1.66)],blue)
hood_shell("Roof raised centre",[
    (.34,.54,2.06,2.13),(-.48,.56,2.08,2.15),
    (-1.12,.52,1.88,1.95)],blue_hi)
rear_glass=cube("Rear glass",(0,-1.68,1.76),(2.12,.70,.075),glass,.025)
rear_glass.rotation_euler[0]=math.radians(35)
# Close the remaining rear-cabin step with a shallow fastback ramp into the existing deck.
hood_shell("Fastback C-pillar to rear-deck sweep",[
    (-1.82,1.12,1.42,1.66),
    (-2.02,1.20,1.41,1.65),
    (-2.22,1.32,1.40,1.63),
    (-2.42,1.44,1.40,1.62),
    (-2.58,1.52,1.40,1.61)
],blue)
for side in (-1,1):
    x=side*1.275
    glass_panel("Side fastback trapezoid glass",side,[(1.52,1.68),(.16,2.06),(-1.34,1.82),(-2.12,1.50)],glass)
    cube("Window blue centre pillar",(x,-.48,1.89),(.12,.14,.36),blue_hi,.018)
    # Raised rear-haunch shoulder carries the side intake line into the arch crown.
    side_prism("Rear-haunch shoulder flare",side,1.61,1.77,[
        (-1.18,1.34),(-1.38,1.52),(-1.76,1.68),
        (-2.12,1.80),(-2.38,1.80),(-2.58,1.68),
        (-2.38,1.48),(-1.70,1.36)
    ],blue_hi,.018)
    # Tapered side armour with a framed dark intake recess; mirrored on both sides.
    side_prism("Angled side armour panel",side,1.56,1.72,[
        (.34,1.31),(.18,1.56),(-.78,1.53),(-1.12,1.42),
        (-1.23,1.33),(-1.08,1.28),(.18,1.28)
    ],blue,.022)
    intake_profile=[(-.08,1.47),(-.20,1.49),(-.78,1.43),(-.94,1.37),(-.80,1.33),(-.12,1.36)]
    side_prism("Recessed angled side intake",side,1.704,1.731,intake_profile,blue_dark,.004)
    for i in range(len(intake_profile)):
        y0,z0=intake_profile[i]
        y1,z1=intake_profile[(i+1)%len(intake_profile)]
        beam("Raised blue side-intake surround",(side*1.755,y0,z0),(side*1.755,y1,z1),.022,blue_hi)
    cube("Door magenta circuit strip",(side*1.76,-.55,1.58),(.065,1.28,.075),pink,.01)
    cube("Door cyan short strip",(side*1.78,.25,1.53),(.065,.42,.05),cyan,.01)
    side_steps=[(.98,1.48),(.72,1.53),(.46,1.57),(.20,1.53),(-.06,1.48),(-.32,1.46),(-.58,1.49),(-.84,1.55)]
    for yy,zz in side_steps:
        cube("Magenta side pixel strip",(side*1.79,yy,zz),(.065,.16,.065),pink,.008)
# Roof and hood circuit accents.
for x in (-.95,.95):
    cube("Roof neon rails",(x,-.45,2.39),(.1,1.55,.055),pink,.015)
for y,z in ((1.78,1.42),(2.02,1.40),(2.26,1.38)):
    cube("Hood side pulse",(1.22,y,z),(.055,.20,.04),pink,.007)
    cube("Hood side pulse",(-1.22,y,z),(.055,.20,.04),pink,.007)

# Rear deck and broad stepped spoiler.
cube("Rear deck",(0,-2.78,1.47),(3.02,.88,.28),blue_hi,.055)
cube("Rear light bar",(0,-3.42,1.43),(2.35,.07,.10),blue_dark,.015)
for x in (-1.18,1.18):
    cube("Rear light block",(x,-3.44,1.47),(.62,.075,.17),red,.015)
    cube("Rear pink pixel tail strip",(x,-3.49,1.48),(.40,.035,.06),pink,.008)
cube("Rear centre badge",(0,-3.49,1.34),(.24,.055,.18),pink,.015)
for x in (-1.42,1.42):
    cube("Spoiler support",(x,-3.48,1.70),(.18,.20,.42),blue_dark,.02)
cube("Rear spoiler blade",(0,-3.52,1.96),(3.62,.38,.14),blue,.035)
cube("Spoiler upper step",(0,-3.52,2.06),(3.28,.28,.06),blue_hi,.018)
cube("Rear diffuser centre",(0,-4.02,.55),(1.7,.18,.22),graphite,.025)

# Roof hologram platform and cyan/magenta polygon-like floating frames.
cube("Hologram roof plinth",(0,-.30,2.22),(1.72,1.28,.08),blue_dark,.025)
for x in (-.58,.58):
    cube("Hologram magenta emitter",(x,-.30,2.30),(.12,.98,.045),pink,.015)
    # Hexagon-like open frame drawn with short beams, above roof.
    pts=[]
    cx=x; cy=-.24; cz=2.68; rad=.34
    for k in range(6):
      a=math.radians(60*k+30); pts.append((cx+rad*math.cos(a),cy+rad*math.sin(a),cz))
    for k in range(6): beam("Cyan hologram hex frame",pts[k],pts[(k+1)%6],.035,cyan)
    beam("Hologram base stem",(x,-.24,2.30),(x,-.24,2.52),.022,cyan)
for x in (-.3,.3):
    cube("Hologram energy bar",(x,-.24,2.40),(.06,.72,.05),cyan,.008)

# Rear lower exhausts and front/rear detail blocks.
for x in (-1.05,1.05):
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=.16, depth=.2, location=(x,-4.08,.68), rotation=(math.pi/2,0,0))
    e=bpy.context.object; e.name="Rear exhaust"; e.data.materials.append(rim)

# Studio floor.
floor=mat("Studio floor",(0.018,.025,.04),.22,.48)
cube("Ground",(0,0,-.22),(200,200,.2),floor,0)

scene=bpy.context.scene
scene.render.engine='BLENDER_EEVEE'
scene.eevee.taa_render_samples=32
# Drafts render fewer pixels; final checks retain the original full resolution.
render_mode = os.environ.get("ISSUE16_RENDER_MODE", "draft").strip().lower()
if render_mode not in {"draft", "final"}:
    raise RuntimeError("ISSUE16_RENDER_MODE must be 'draft' or 'final'")
if render_mode == "final":
    scene.render.resolution_x, scene.render.resolution_y = 2000, 1440
else:
    scene.render.resolution_x, scene.render.resolution_y = 1280, 922
scene.render.resolution_percentage = 100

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
area("Large neutral key +X", (6,-1,7), 1150,8,(.86,.92,1))
area("Large neutral key -X",(-6,-1,7),1150,8,(.86,.92,1))
area("Blue rim",(0,-7,5),1500,6,(.12,.35,1))
area("Soft front fill",(0,8,4),1000,6,(.86,.93,1))
area("Broad neutral side fill",(8,1,6),1150,9,(.86,.92,1))
area("Broad neutral side fill negative-X",(-8,1,6),1150,9,(.86,.92,1))
area("Soft lower detail fill",(0,3,2.6),650,6,(.92,.96,1))
area("Magenta accent",(0,0,3),160,4,(1,.08,.4))

cam_data=bpy.data.cameras.new("Issue 16 preview camera"); cam=bpy.data.objects.new("Issue 16 preview camera",cam_data)
scene.collection.objects.link(cam); scene.camera=cam; cam_data.type='ORTHO'; cam_data.ortho_scale=11.5
views=[
 ("front-three-quarter",(-10,11,7),(0,0,1.2)),
 ("side",(-13,0,1.2),(0,0,1.2)),
 ("opposite-side",(13,0,1.2),(0,0,1.2)),
 ("front",(0,13,4.2),(0,0,1.2)),
 ("rear",(0,-13,4.2),(0,0,1.2)),
 ("rear-three-quarter",(-10,-11,7),(0,0,1.2)),
 ("top",(0,0,16),(0,0,0)),
]
# Select only the views requested for this draft. Final checks always render all seven.
all_view_names = [entry[0] for entry in views]
if render_mode == "final":
    selected_view_names = set(all_view_names)
else:
    requested = os.environ.get(
        "ISSUE16_RENDER_VIEWS",
        "side,opposite-side,rear,rear-three-quarter,top"
    )
    selected_view_names = {name.strip() for name in requested.split(",") if name.strip()}
    unknown = selected_view_names - set(all_view_names)
    if unknown:
        raise RuntimeError("Unknown Issue 16 render view(s): " + ", ".join(sorted(unknown)))
    if not selected_view_names:
        raise RuntimeError("Draft render needs at least one view in ISSUE16_RENDER_VIEWS")
selected_views = [(name, loc, target) for name, loc, target in views if name in selected_view_names]
for name,loc,target in selected_views:
    cam.location=loc; cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()
    cam_data.ortho_scale=11.2 if name!="top" else 13.0
    scene.render.filepath=os.path.join(OUT,f"{name}.png")
    bpy.ops.render.render(write_still=True)
print(f"ISSUE16_RENDER_MODE={render_mode}; resolution={scene.render.resolution_x}x{scene.render.resolution_y}; views={','.join(name for name,_,_ in selected_views)}")

# Save native editable Blender asset with a useful opening camera.
cam.location=(10,11,7); cam.rotation_euler=(Vector((0,0,1.2))-cam.location).to_track_quat('-Z','Y').to_euler()
scene.camera=cam
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,"issue-16-blue-purple-voxel-car.blend"))
expected = [os.path.join(OUT, f"{name}.png") for name,_,_ in selected_views]
expected.append(os.path.join(OUT,"issue-16-blue-purple-voxel-car.blend"))
missing = [p for p in expected if not os.path.isfile(p) or os.path.getsize(p) == 0]
if missing:
    raise RuntimeError("Missing Blender outputs: " + ", ".join(missing))
print("ISSUE16_BLENDER_BUILD_COMPLETE: " + ", ".join(os.path.basename(p) for p in expected))
