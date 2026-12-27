#!/usr/bin/env python3
"""Reference-first Blender reconstruction of the Magenta Pulse Rifle.

Coordinate convention: X = weapon length (muzzle -X, stock +X),
Y = vertical, Z = width.  All weapon surfaces are explicit voxel-style
cuboids/beams; presentation geometry is kept in its own collection and
excluded from the GLB export.
"""
import bpy, math, json, os, sys
from mathutils import Vector, Matrix

# ---------------------------------------------------------------------------
# Arguments / clean scene
# ---------------------------------------------------------------------------
argv=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
OUT=os.path.abspath(argv[0] if argv else "assets/weapons/magenta_pulse_rifle_v18_reference_match")
os.makedirs(OUT,exist_ok=True)
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
for datablocks in (bpy.data.collections,):
    for block in list(datablocks):
        if block.name != "Collection":
            try: datablocks.remove(block)
            except: pass
scene=bpy.context.scene
root=scene.collection
weapon=bpy.data.collections.new("WPN_MagentaPulse_ReferenceMatch")
root.children.link(weapon)
parts={}
for name in ("Receiver","ForeEnd","EnergyCage","BarrelAndMuzzle","OpticsAndSights",
             "Magazine","PistolGrip","Stock","VFX"):
    col=bpy.data.collections.new(name)
    weapon.children.link(col); parts[name]=col
presentation=bpy.data.collections.new("PRESENTATION_ONLY_not_exported")
root.children.link(presentation)

# ---------------------------------------------------------------------------
# Materials
# ---------------------------------------------------------------------------
def mat(name, color, metallic=0.0, rough=.42, emission=None, strength=0.0):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1)
    m.use_nodes=True
    bs=m.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value=(*color,1)
    bs.inputs["Metallic"].default_value=metallic
    bs.inputs["Roughness"].default_value=rough
    if emission is not None:
        key="Emission Color" if "Emission Color" in bs.inputs else "Emission"
        bs.inputs[key].default_value=(*emission,1)
        if "Emission Strength" in bs.inputs: bs.inputs["Emission Strength"].default_value=strength
    return m

M={
 "black":mat("Graphite | near-black",(.018,.016,.025),.60,.38),
 "dark":mat("Blackened gunmetal",(.050,.047,.061),.72,.34),
 "steel":mat("Cool gunmetal edges",(.22,.23,.27),.78,.31),
 "steel_hi":mat("Machined steel highlight",(.38,.39,.43),.82,.26),
 "burg":mat("Deep oxblood burgundy",(.145,.014,.050),.42,.39),
 "burg_hi":mat("Raised wine-red armour",(.245,.026,.082),.40,.34),
 "maroon":mat("Dark magenta alloy",(.19,.012,.065),.48,.35),
 "pink":mat("Magenta enamel",(.78,.025,.25),.26,.30,(.9,.02,.28),.38),
 "hot":mat("Hot pink emissive",(.93,.055,.40),.15,.26,(1.0,.025,.38),1.05),
 "core":mat("White-pink energy core",(1.0,.42,.72),.05,.2,(1.0,.26,.68),1.45),
 "glass":mat("Dark optic glass",(.025,.018,.055),.35,.16,(.2,.02,.16),.25),
 "rubber":mat("Stock recoil rubber",(.025,.022,.03),.05,.8),
 "pale":mat("Floating pale energy fragments",(.31,.28,.32),.05,.55,(.11,.06,.12),.10),
 "floor":mat("Warm ivory studio floor",(.48,.41,.35),.0,.86),
 "grid":mat("Subtle floor grid",(.33,.28,.24),.0,.94)
}

# ---------------------------------------------------------------------------
# Voxel helpers
# ---------------------------------------------------------------------------
counter=0
def collection(name): return parts[name]
def cube(col,name,loc,dims,material,bevel=.022,rot=(0,0,0)):
    global counter
    counter+=1
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o=bpy.context.object; o.name=f"{name}_{counter:04d}"
    o.dimensions=dims
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    o.rotation_euler=rot
    for c in list(o.users_collection): c.objects.unlink(o)
    col.objects.link(o)
    if material: o.data.materials.append(M[material])
    if bevel>0:
        mod=o.modifiers.new("Single-step voxel edge chamfer","BEVEL")
        mod.width=min(bevel,min(dims)*.22); mod.segments=1
        mod.profile=.5
        norm=o.modifiers.new("Weighted corner normals","WEIGHTED_NORMAL")
        norm.keep_sharp=True
    return o
def box(part,name,loc,dims,material,bevel=.022,rot=0):
    return cube(collection(part),name,loc,dims,material,bevel,(0,0,math.radians(rot)))
def beam(part,name,a,b,thick,depth,material,bevel=.018,z=0):
    ax,ay=a; bx,by=b
    dx,dy=bx-ax,by-ay
    length=math.hypot(dx,dy)
    o=cube(collection(part),name,((ax+bx)/2,(ay+by)/2,z),(length,thick,depth),material,bevel,
           (0,0,math.atan2(dy,dx)))
    return o
def side_plate(part,name,x,y,z,dx,dy,dz,material,bevel=.012,rot=0):
    return box(part,name,(x,y,z),(dx,dy,dz),material,bevel,rot)
def pixel_run(part,name,points,z,material,size=.045,depth=.025):
    for i,(x,y) in enumerate(points):
        side_plate(part,name,x,y,z,size,size,depth,material,.006)

# ---------------------------------------------------------------------------
# BARREL, MUZZLE AND FRONT SIGHT
# ---------------------------------------------------------------------------
# Long inner barrel and its stepped muzzle block.
box("BarrelAndMuzzle","Inner barrel",(-2.25,.16,0),(4.35,.19,.30),"black")
box("BarrelAndMuzzle","Barrel upper rail",(-2.20,.31,0),(3.95,.12,.43),"dark")
box("BarrelAndMuzzle","Muzzle collar",(-4.18,.17,0),(.42,.43,.60),"black")
box("BarrelAndMuzzle","Muzzle collar side armour",(-4.18,.17,.32),(.32,.30,.08),"steel")
box("BarrelAndMuzzle","Muzzle collar opposite armour",(-4.18,.17,-.32),(.32,.30,.08),"dark")
box("BarrelAndMuzzle","Muzzle face surround",(-4.42,.17,0),(.16,.36,.48),"dark")
box("BarrelAndMuzzle","Muzzle aperture",(-4.515,.17,0),(.035,.23,.31),"black",.006)
box("BarrelAndMuzzle","Energy emitter",(-4.72,.17,0),(.42,.13,.18),"core",.010)
box("BarrelAndMuzzle","Muzzle energy lance",(-4.96,.17,0),(.42,.055,.105),"hot",.006)
box("BarrelAndMuzzle","Lance white-pink core",(-4.96,.17,0),(.38,.026,.052),"core",.004)
box("BarrelAndMuzzle","Lance magenta sheath",(-4.94,.085,0),(.46,.035,.16),"hot",.006)
box("BarrelAndMuzzle","Emitter lower pink rail",(-4.72,.075,0),(.48,.045,.25),"hot",.008)
box("BarrelAndMuzzle","Muzzle left side pixel",(-4.42,.33,.27),(.16,.065,.06),"pink")
box("BarrelAndMuzzle","Muzzle right side pixel",(-4.42,.33,-.27),(.16,.065,.06),"hot")

# FRONT IRON SIGHT: compact vertical post and stepped ears.
box("OpticsAndSights","Front sight pedestal",(-3.78,.64,0),(.30,.15,.36),"burg")
box("OpticsAndSights","Front sight block",(-3.78,.84,0),(.16,.32,.18),"dark")
box("OpticsAndSights","Front sight blade",(-3.78,1.02,0),(.065,.20,.085),"steel")
box("OpticsAndSights","Front sight bright notch",(-3.78,1.115,0),(.07,.025,.05),"hot",.004)

# ---------------------------------------------------------------------------
# FORE-END: long, narrow, stepped rectangular handguard
# ---------------------------------------------------------------------------
box("ForeEnd","Handguard structural core",(-2.18,.16,0),(3.62,.66,.82),"black",.035)
box("ForeEnd","Top handguard armour",(-2.18,.485,0),(3.58,.20,.78),"dark",.025)
box("ForeEnd","Top armour ridge",(-2.18,.595,0),(3.52,.075,.64),"burg",.012)
box("ForeEnd","Lower handguard rail",(-2.18,-.205,0),(3.64,.10,.86),"maroon",.012)
for zs in (-1,1):
    z=zs*.425
    side_plate("ForeEnd","Long side cheek", -2.18,.15,z,3.48,.46,.09,"dark",.022)
    # Raised grey front shroud panels like the machined segmented muzzle-side plates.
    side_plate("ForeEnd","Front shroud grey face", -3.69,.15,zs*.53,.50,.34,.055,"steel",.012)
    side_plate("ForeEnd","Front shroud dark inset", -3.69,.15,zs*.565,.34,.22,.025,"black",.008)
    for vi in range(5):
        side_plate("ForeEnd","Front shroud vent", -3.83+vi*.07,.15,zs*.586,.028,.13,.018,"steel_hi",.004)
    side_plate("ForeEnd","Side cheek inset", -2.18,.17,zs*.478,3.16,.29,.035,"black",.012)
    # Repeated vents with machined rims, running along fore-end.
    for i in range(15):
        x=-3.72+i*.215
        side_plate("ForeEnd","Vent recess",x,.31,zs*.503,.105,.085,.022,"black",.006)
        if i%3==0:
            side_plate("ForeEnd","Vent lip",x,.365,zs*.519,.075,.022,.018,"steel",.004)
    # lower stepped rib rail
    for i in range(24):
        x=-3.86+i*.145
        side_plate("ForeEnd","Lower rail tooth",x,-.235,zs*.455,.075,.075,.07,
                   "burg_hi" if i%3 else "dark",.008)
    # slim upper side channel with split hot-pink pixels
    side_plate("ForeEnd","Upper side channel", -2.15,.43,zs*.515,2.85,.055,.025,"black",.006)
    for i in range(13):
        x=-3.40+i*.205
        side_plate("ForeEnd","Upper channel pixel",x,.43,zs*.535,.105,.024,.018,
                   "hot" if i%4==0 else "pink",.004)

# top rail along the full handguard, low profile with square tooth blocks.
box("ForeEnd","Top rail dark bed",(-2.20,.69,0),(3.58,.09,.29),"black",.012)
for i in range(31):
    x=-3.88+i*.112
    box("ForeEnd","Picatinny top tooth",(x,.755,0),(.065,.085,.34),
        "steel" if i%6==0 else "dark",.008)

# ---------------------------------------------------------------------------
# FIVE RECTANGULAR ENERGY HOOPS around the fore-end (not vertical fins)
# ---------------------------------------------------------------------------
ring_x=(-2.95,-2.60,-2.25,-1.90,-1.55)
for ri,x in enumerate(ring_x):
    # dark structural clamp behind every luminous ring
    box("EnergyCage","Hoop dark carrier",(x,.30,0),(.125,1.10,.82),"black",.018)
    # Four glowing rails form a complete rectangular loop around Y/Z section.
    box("EnergyCage","Hoop upper magenta rail",(x,.875,0),(.12,.12,1.08),"pink",.012)
    box("EnergyCage","Hoop lower magenta rail",(x,-.275,0),(.115,.085,.91),"pink",.012)
    for zs in (-1,1):
        box("EnergyCage","Hoop outer vertical rail",(x,.30,zs*.535),(.12,1.12,.10),"pink",.012)
        # luminous narrow inset runs, broken into small square cells
        for j in range(8):
            y=-.20+j*.145
            box("EnergyCage","Hoop segmented inset",(x-.062,y,zs*.588),(.042,.074,.020),
                "core" if j in (2,3,4) else "pink",.004)
        # small clamp shoes on both sides of every hoop
        for y in (-.16,.72):
            box("EnergyCage","Hoop clamp shoe",(x+.078,y,zs*.45),(.07,.12,.14),"steel",.01)
    # top cap squares and tiny bright central pixel
    for z in (-.24,0,.24):
        box("EnergyCage","Hoop top cap pixel",(x,.933,z),(.09,.035,.09),
            "core" if z==0 else "hot",.006)

# ---------------------------------------------------------------------------
# RECEIVER: central layered angular housing and mechanical panels
# ---------------------------------------------------------------------------
box("Receiver","Main receiver core",(.47,.13,0),(2.10,1.00,.94),"black",.04)
box("Receiver","Upper receiver shell",(.40,.52,0),(2.02,.30,.91),"dark",.025)
box("Receiver","Lower receiver shell",(.48,-.315,0),(1.87,.28,.86),"burg",.025)
box("Receiver","Front receiver transition",(-.57,.14,0),(.34,.76,.94),"steel",.025)
box("Receiver","Rear receiver end cap",(1.47,.19,0),(.20,.82,.98),"maroon",.025)
box("Receiver","Top cover plate",(.47,.685,0),(1.92,.11,.82),"burg_hi",.012)
# layered side armour and long recessed neon channel
for zs in (-1,1):
    z=zs*.485
    side_plate("Receiver","Receiver side armour",.48,.205,z,1.72,.62,.075,"burg",.018)
    # Layered charcoal control block with recessed inset panel and switch pixels.
    side_plate("Receiver","Central control block outer",.12,.20,zs*.565,.68,.40,.045,"dark",.012)
    side_plate("Receiver","Central control block recess",.12,.20,zs*.595,.52,.27,.025,"black",.008)
    side_plate("Receiver","Control block upper lip",.12,.355,zs*.615,.55,.035,.018,"steel",.004)
    side_plate("Receiver","Control block lower lip",.12,.045,zs*.615,.55,.035,.018,"burg_hi",.004)
    for ci in range(5):
        side_plate("Receiver","Control block switch",-.07+ci*.085,.20,zs*.622,.045,.105,.018,
                   "hot" if ci in (1,4) else "steel",.004)
    side_plate("Receiver","Control block status line",.12,.265,zs*.625,.28,.022,.014,"pink",.003)
    # small grey segmented vents across the forward edge of the receiver.
    for vi in range(5):
        side_plate("Receiver","Receiver forward vent",-.23+vi*.075,.28,zs*.59,.040,.12,.018,"steel",.004)

    # Narrow perimeter rails frame the receiver plate without covering its circuitry.
    side_plate("Receiver","Receiver frame front edge",-.36,.205,zs*.545,.045,.58,.03,"black",.008)
    side_plate("Receiver","Receiver frame rear edge",1.32,.205,zs*.545,.045,.58,.03,"black",.008)
    side_plate("Receiver","Receiver frame upper lip",.48,.505,zs*.545,1.72,.035,.03,"black",.006)
    side_plate("Receiver","Receiver frame lower lip",.48,-.095,zs*.545,1.72,.035,.03,"black",.006)
    side_plate("Receiver","Upper receiver inlay",.47,.47,zs*.53,1.55,.10,.035,"dark",.008)
    side_plate("Receiver","Neon channel undercut",.45,.46,zs*.552,1.34,.045,.018,"black",.004)
    # A crisp stepped circuit path: long strip, terminals, right-angle branches.
    for i in range(12):
        x=-.20+i*.112
        side_plate("Receiver","Circuit segment",x,.46,zs*.568,.074,.024,.018,
                   "core" if i in (2,3,8) else "hot",.003)
    for x in (-.14,.04,.88,1.06):
        side_plate("Receiver","Circuit vertical branch",x,.37,zs*.565,.034,.13,.018,"pink",.003)
    side_plate("Receiver","Lower circuit bed",.37,-.12,zs*.535,.75,.065,.025,"black",.005)
    for i in range(9):
        x=.02+i*.085
        side_plate("Receiver","Lower circuit pixel",x,-.12,zs*.555,.044,.028,.018,
                   "hot" if i%3==0 else "pink",.003)
    # screws and edge lugs
    for x in (-.34,-.18,1.12,1.30):
        for y in (-.12,.38):
            side_plate("Receiver","Receiver fastener",x,y,zs*.56,.055,.055,.022,"steel",.005)
            side_plate("Receiver","Fastener centre",x,y,zs*.578,.018,.018,.012,"black",.002)
    # framed diamond crystal on the receiver cheek
    cx,cy=.84,.245
    side_plate("Receiver","Crystal dark bezel",cx,cy,zs*.56,.32,.32,.035,"black",.012,45)
    side_plate("Receiver","Crystal burgundy bezel",cx,cy,zs*.585,.255,.255,.03,"burg_hi",.009,45)
    side_plate("Receiver","Receiver power diamond",cx,cy,zs*.608,.185,.185,.035,"pink",.006,45)
    side_plate("Receiver","Power diamond white glint",cx-.035,cy+.042,zs*.633,.045,.045,.012,"core",.003,45)
    # front-side smaller jewel at transition
    side_plate("Receiver","Secondary crystal bezel",-.43,.18,zs*.535,.22,.22,.035,"black",.008,45)
    side_plate("Receiver","Secondary crystal",-.43,.18,zs*.56,.13,.13,.028,"hot",.005,45)
    # lower glyph made of small square cells, distinct not random clutter
    glyph=[(0,0),(0,1),(0,2),(1,2),(2,2),(2,1),(2,0),(3,0),(3,1),(3,2),
           (4,2),(4,1),(5,1),(5,0)]
    for gx,gy in glyph:
        side_plate("Receiver","Magenta rune pixel",-.18+gx*.045,-.30+gy*.048,zs*.56,
                   .036,.038,.018,"hot",.003)
    # side mechanical latch and pin
    side_plate("Receiver","Receiver latch base",.25,.00,zs*.565,.18,.29,.06,"dark",.012)
    side_plate("Receiver","Receiver latch lever",.32,.02,zs*.615,.075,.34,.045,"steel",.008,-8)
    side_plate("Receiver","Latch indicator",.32,.15,zs*.646,.035,.08,.018,"pink",.003)

# Small selector and trigger guard, visibly attached beneath receiver.
box("Receiver","Trigger pivot housing",(.91,-.47,0),(.24,.22,.38),"black",.012)
for zs in (-1,1):
    beam("Receiver","Trigger guard upper",(.55,-.39),(.93,-.39),.075,.11,"steel")
    beam("Receiver","Trigger guard rear",(.93,-.39),(.88,-.70),.065,.11,"dark")
    beam("Receiver","Trigger guard front",(.55,-.39),(.60,-.66),.065,.11,"dark")
    box("Receiver","Trigger blade",(.72,-.54,zs*.20),(.06,.24,.055),"steel",.008,rot=10)

# ---------------------------------------------------------------------------
# MAGAZINE: slimmer, almost vertical, slightly canted forward
# ---------------------------------------------------------------------------
box("Magazine","Magazine well collar",(-.18,-.46,0),(.68,.34,.66),"black",.022)
box("Magazine","Magazine body",(-.19,-1.13,0),(.58,1.24,.56),"burg",.035,rot=4)
for zs in (-1,1):
    side_plate("Magazine","Magazine inset side",-.19,-1.13,zs*.302,.44,1.05,.038,"maroon",.018,4)
    side_plate("Magazine","Magazine spine",-.39,-1.13,zs*.326,.065,1.10,.025,"black",.008,4)
    side_plate("Magazine","Magazine edge highlight",.02,-1.13,zs*.327,.045,1.10,.022,"burg_hi",.006,4)
    # lightning-like segmented inlay, following a diagonal stepped path
    light_path=[(-.30,-.63),(-.23,-.73),(-.30,-.86),(-.18,-.98),
                (-.24,-1.11),(-.10,-1.24),(-.16,-1.37),(-.02,-1.51)]
    for idx,(x,y) in enumerate(light_path):
        side_plate("Magazine","Magazine energy pixel",x,y,zs*.35,.095,.09,.024,
                   "core" if idx in (1,5) else "hot",.005,4)
    # traction ribs across the magazine, restrained and inset
    for i in range(9):
        y=-.72-i*.095
        side_plate("Magazine","Magazine traction rib",-.19,y,zs*.33,.36,.035,.025,
                   "burg_hi" if i%2==0 else "dark",.006,4)

# ---------------------------------------------------------------------------
# PISTOL GRIP: compact, raked rearward, densely stepped grip texture
# ---------------------------------------------------------------------------
box("PistolGrip","Grip upper collar",(1.14,-.48,0),(.48,.30,.65),"black",.02)
box("PistolGrip","Pistol grip shell",(1.30,-.91,0),(.48,.92,.56),"burg",.035,rot=-13)
for zs in (-1,1):
    side_plate("PistolGrip","Grip side armour",1.30,-.91,zs*.30,.39,.78,.035,"maroon",.02,-13)
    # closely spaced stepped grip teeth
    for i in range(11):
        y=-.56-i*.065
        x=1.30+math.sin(math.radians(-13))*(y+.91)
        side_plate("PistolGrip","Grip traction voxel",x,y,zs*.325,.29,.035,.028,
                   "burg_hi" if i%2==0 else "dark",.005,-13)
    side_plate("PistolGrip","Grip heel cap",1.39,-1.37,zs*.32,.36,.12,.04,"black",.012,-13)
    side_plate("PistolGrip","Grip heel magenta pin",1.40,-1.37,zs*.345,.12,.045,.018,"hot",.003,-13)

# ---------------------------------------------------------------------------
# OPTICS: one compact raised optic, one separate low-profile forward block
# ---------------------------------------------------------------------------
# low forward black sight module
box("OpticsAndSights","Forward optic foot",(-.44,.78,0),(.66,.18,.66),"black",.02)
box("OpticsAndSights","Forward optic housing",(-.44,.91,0),(.56,.28,.56),"dark",.025)
box("OpticsAndSights","Forward optic top cap",(-.44,1.075,0),(.44,.065,.48),"steel",.012)
# main optic body, compact with stepped burgundy cap
box("OpticsAndSights","Main optic mounting block",(.24,.82,0),(.64,.20,.58),"black",.018)
box("OpticsAndSights","Main optic housing",(.24,1.105,0),(.56,.48,.52),"burg",.028)
box("OpticsAndSights","Main optic upper crown",(.24,1.36,0),(.48,.10,.48),"burg_hi",.016)
box("OpticsAndSights","Main optic top pixel plate",(.24,1.42,0),(.30,.025,.30),"maroon",.008)
# optic lens front face, side display, jewel and micro-pixels
for zs in (-1,1):
    side_plate("OpticsAndSights","Optic side bezel",.24,1.10,zs*.275,.32,.24,.035,"dark",.012)
    side_plate("OpticsAndSights","Optic display inset",.20,1.14,zs*.30,.18,.12,.02,"black",.004)
    side_plate("OpticsAndSights","Optic magenta display",.20,1.14,zs*.315,.105,.065,.014,"hot",.003)
    side_plate("OpticsAndSights","Optic cheek crystal",.43,.94,zs*.31,.14,.14,.025,"pink",.005,45)
    for i in range(4):
        side_plate("OpticsAndSights","Optic status pixel",.08+i*.075,1.43,zs*.15,.035,.025,.022,
                   "core" if i==1 else "hot",.003)
# rear top electronic sight block
box("OpticsAndSights","Rear top sight base",(.95,.80,0),(.42,.18,.42),"black",.015)
box("OpticsAndSights","Rear top sight body",(.95,.93,0),(.28,.16,.34),"dark",.012)
box("OpticsAndSights","Rear sight magenta notch",(.95,1.02,0),(.09,.035,.10),"hot",.004)

# ---------------------------------------------------------------------------
# STOCK: slim horizontal top shell, open triangular lower skeleton
# ---------------------------------------------------------------------------
# Stock top body is a narrow box beam, not a large solid rectangular block.
box("Stock","Stock receiver hinge",(1.48,.27,0),(.42,.66,.82),"dark",.025)
box("Stock","Stock upper beam",(2.73,.50,0),(2.42,.56,.76),"burg",.035)
box("Stock","Stock upper edge rail",(2.72,.80,0),(2.34,.08,.66),"black",.012)
box("Stock","Stock top burgundy cap",(2.72,.855,0),(2.18,.055,.58),"burg_hi",.01)
for zs in (-1,1):
    z=zs*.405
    # cheek plate with layered line; the beam remains narrow in vertical profile
    side_plate("Stock","Stock side shell",2.76,.49,z,2.18,.40,.065,"maroon",.02)
    side_plate("Stock","Stock neon channel",2.80,.53,zs*.444,1.74,.075,.024,"black",.006)
    # segmented stripe and end glyph, based on source's long pink stock marking
    for i in range(15):
        x=1.98+i*.105
        side_plate("Stock","Stock pink stripe",x,.53,zs*.462,.075,.035,.018,
                   "core" if i in (2,3,12) else "hot",.003)
    # square glyph near butt
    side_plate("Stock","Stock rear glyph border",3.82,.55,zs*.46,.22,.23,.035,"burg_hi",.008)
    side_plate("Stock","Stock rear glyph dark centre",3.82,.55,zs*.485,.15,.16,.02,"black",.004)
    glyph2=[(0,0),(0,1),(0,2),(1,2),(2,2),(2,1),(2,0)]
    for gx,gy in glyph2:
        side_plate("Stock","Stock glyph pixel",3.76+gx*.045,.51+gy*.045,zs*.50,.035,.035,.014,"hot",.003)
    # open triangular stock frame: two rails plus angled brace, leaving a real empty window
    beam("Stock","Stock upper diagonal rail",(1.52,.22),(4.02,.02),.15,.15,"black",z=zs*.47)
    beam("Stock","Stock lower diagonal rail",(1.65,-.77),(4.02,.02),.14,.15,"dark",z=zs*.47)
    beam("Stock","Stock front triangle brace",(1.55,.20),(2.30,-.76),.13,.15,"dark",z=zs*.47)
    beam("Stock","Stock rear triangle brace",(2.30,-.76),(4.02,.02),.095,.15,"dark",z=zs*.47)
    beam("Stock","Stock brace emissive trace",(2.34,-.72),(3.72,-.08),.025,.018,"hot",z=zs*.55)
    # small metal rivets on truss joints
    for x,y in ((1.62,.12),(2.30,-.76),(3.92,.0)):
        side_plate("Stock","Stock truss rivet",x,y,zs*.50,.065,.065,.025,"steel",.006)
# butt plate, slim vertical recoil cap with dark rubber end
box("Stock","Stock butt plate",(4.08,.20,0),(.18,.96,.88),"black",.025)
box("Stock","Stock recoil pad",(4.19,.20,0),(.08,.80,.78),"rubber",.018)
box("Stock","Stock top butt cap",(4.02,.73,0),(.20,.12,.92),"dark",.012)

# ---------------------------------------------------------------------------
# Floating energy pixels and fine pale shard fragments around weapon
# ---------------------------------------------------------------------------
particles=[
 (-4.82,.24,.15,.060),(-4.92,.34,-.12,.052),(-5.04,.12,.06,.048),
 (-5.18,.28,-.20,.045),(-5.31,.04,.16,.042),(-5.43,.23,-.07,.038),
 (-3.58,.78,.36,.070),(-3.36,.98,-.10,.055),(-3.16,.89,.24,.050),
 (-2.92,1.04,-.25,.060),(-2.68,.92,.28,.047),(-2.42,1.10,-.10,.054),
 (-2.18,.89,.33,.045),(-1.94,1.02,-.24,.052),(-1.73,.88,.22,.044),
 (-1.46,1.08,-.10,.050),(-4.72,.46,.30,.055),(-4.61,.02,-.24,.046),
 (-4.43,-.05,.38,.040),(-4.32,.42,-.34,.044),(-4.08,-.10,-.35,.036),
 (-3.91,.64,.28,.035),(-3.28,.50,-.40,.038)
]
for x,y,z,s in particles:
    cube(collection("VFX"),"Floating energy voxel",(x,y,z),(s,s,s),"pink",.004)
# pale thin shard-like fragments around the weapon (part of the effect, low opacity).
for i,(x,y,z,ang) in enumerate(((-3.6,1.45,-.7,-18),(-2.8,1.55,.8,22),
                                (-1.8,1.62,-.6,-23),(-.9,1.42,.9,19),
                                (.7,1.65,-.8,-17),(1.55,.95,.9,26),
                                (2.7,1.22,-.7,-23),(3.2,.10,.9,18))):
    o=box("VFX","Pale suspended energy shard",(x,y,z),(.018,.54,.018),"pale",.003,rot=ang)
    o.rotation_euler[1]=math.radians(6 if i%2 else -6)

# Pivots / attach points for future first-person animation.
def empty(name,loc):
    o=bpy.data.objects.new(name,None); weapon.objects.link(o); o.location=loc
    o.empty_display_type="PLAIN_AXES"; o.empty_display_size=.18
    return o
empty("WeaponRoot",(0,0,0))
empty("BodyPivot",(.46,.13,0))
empty("MagPivot",(-.19,-.46,0))
empty("SlidePivot",(.55,.48,0))
empty("TriggerPivot",(.72,-.49,0))
empty("MuzzlePoint",(-4.67,.17,0))

# ---------------------------------------------------------------------------
# Presentation scene: warm ivory floor, subtle grid, soft shadows
# ---------------------------------------------------------------------------
def pres_cube(name,loc,dims,material):
    return cube(presentation,name,loc,dims,material,.0)
# floor plane
bpy.ops.mesh.primitive_plane_add(size=60,location=(0,-1.90,0))
floor=bpy.context.object; floor.name="Studio floor"
for c in list(floor.users_collection): c.objects.unlink(floor)
presentation.objects.link(floor); floor.data.materials.append(M["floor"])
# grid lines on floor plane (horizontal/vertical)
for i in range(-120,121):
    p=i*.25
    pres_cube("Grid X",(p,-1.894,0),(0.008,.004,18),"grid")
    pres_cube("Grid Z",(0,-1.894,p),(18,.004,.008),"grid")

world=bpy.data.worlds.new("Warm ivory studio") if not bpy.data.worlds else bpy.data.worlds[0]
scene.world=world; world.use_nodes=True
bg=world.node_tree.nodes.get("Background")
bg.inputs["Color"].default_value=(.48,.42,.36,1)
bg.inputs["Strength"].default_value=.30

def area(name,loc,power,size,color):
    d=bpy.data.lights.new(name,"AREA"); d.energy=power; d.shape="DISK"; d.size=size
    d.color=color
    o=bpy.data.objects.new(name,d); presentation.objects.link(o); o.location=loc
    o.rotation_euler=(Vector((0,0,0))-o.location).to_track_quat("-Z","Y").to_euler()
    return o
area("Large warm key",(-3.8,6.0,4.6),560,5.5,(1.0,.84,.78))
area("Cool soft fill",(1.5,3.8,-4.5),300,4.5,(.78,.82,1.0))
area("Pink rim",(4.8,3.5,3.5),90,3.0,(1.0,.72,.82))
area("Front muzzle fill",(-5.5,2.0,1.5),140,2.5,(1.0,.68,.78))

def camera(name,loc,target,ortho):
    d=bpy.data.cameras.new(name); d.type="ORTHO"; d.ortho_scale=ortho
    o=bpy.data.objects.new(name,d); presentation.objects.link(o); o.location=loc
    direction=(Vector(target)-o.location).normalized()
    world_up=Vector((0,1,0))
    if abs(direction.dot(world_up)) > .94:
        world_up=Vector((0,0,1))
    right=direction.cross(world_up).normalized()
    camera_up=right.cross(direction).normalized()
    # Explicit camera basis avoids the track_quat roll that mirrored the rifle
    # and placed the studio floor above it in the first review render.
    o.rotation_euler=Matrix((right,camera_up,-direction)).transposed().to_euler()
    return o
scene.camera=camera("Hero reference camera",(-6.3,3.85,8.8),(-.05,-.02,0),9.8)

scene.render.engine="BLENDER_EEVEE_NEXT" if hasattr(bpy.types,"EEVEE_NEXT") else "BLENDER_EEVEE"
scene.eevee.taa_render_samples=96 if hasattr(scene,"eevee") else 64
scene.render.resolution_x=1536; scene.render.resolution_y=864; scene.render.resolution_percentage=100
scene.render.image_settings.file_format="PNG"
scene.render.film_transparent=False
scene.view_settings.view_transform="Standard"
scene.view_settings.look="Medium High Contrast"
scene.view_settings.exposure=0
scene.view_settings.gamma=1
# restrained bloom only around emissive crystals and muzzle.
scene.use_nodes=True
nt=scene.node_tree; nt.nodes.clear()
rl=nt.nodes.new("CompositorNodeRLayers")
gl=nt.nodes.new("CompositorNodeGlare"); gl.glare_type="FOG_GLOW"; gl.quality="HIGH"; gl.threshold=1.4
gl.size=7; gl.mix=-.90
comp=nt.nodes.new("CompositorNodeComposite")
nt.links.new(rl.outputs["Image"],gl.inputs["Image"])
nt.links.new(gl.outputs["Image"],comp.inputs["Image"])
scene.render.filepath=os.path.join(OUT,"hero_reference_match.png")
bpy.ops.render.render(write_still=True)

# Additional validation angles, still at native resolution.
hero_cam=scene.camera
extra=[
 ("side_reference",(0,1.1,10),(0,0,0),9.8),
 ("opposite_three_quarter",(6.0,3.6,-8.5),(0,0,0),10.25),
 ("front_muzzle",(-10,0.25,0),(-2.8,.15,0),2.25),
 ("rear_stock",(10,.3,0),(2.4,.25,0),2.35),
 ("top_inferred",(0,10,0),(0,0,0),9.2)
]
for name,loc,target,scale in extra:
    cam=camera(name,loc,target,scale); scene.camera=cam
    scene.render.filepath=os.path.join(OUT,name+".png")
    bpy.ops.render.render(write_still=True)
scene.camera=hero_cam

# Export weapon collections only. Presentation grid/lights/cameras are excluded.
bpy.ops.object.select_all(action="DESELECT")
for col in list(weapon.children):
    for o in col.objects:
        if o.type in {"MESH","EMPTY"}:
            o.select_set(True)
for o in weapon.objects:
    if o.type in {"MESH","EMPTY"}: o.select_set(True)
bpy.context.view_layer.objects.active=bpy.data.objects.get("WeaponRoot")
glb=os.path.join(OUT,"magenta_pulse_rifle_v18_reference_match.glb")
bpy.ops.export_scene.gltf(filepath=glb,export_format="GLB",use_selection=True,
                          export_apply=True,export_animations=False)
blend=os.path.join(OUT,"magenta_pulse_rifle_v18_reference_match.blend")
# Open the saved project in camera/rendered material preview on reopen.
for screen in bpy.data.screens:
    for a in screen.areas:
        if a.type=="VIEW_3D":
            a.spaces.active.region_3d.view_perspective="CAMERA"
bpy.ops.wm.save_as_mainfile(filepath=blend)

# Mesh validation statistics.
mesh_objects=[o for o in weapon.all_objects if o.type=="MESH"]
triangles=sum(len(p.vertices)-2 for o in mesh_objects for p in o.data.polygons)
report={
 "asset_name":"Magenta Pulse Rifle — reference-first reconstruction",
 "authoring":"Blender Python API; voxel cuboids, segmented hoops and explicit stock truss",
 "reference":"User-supplied 1536x864 hero reference uploaded in this conversation",
 "blender_version":bpy.app.version_string,
 "mesh_objects":len(mesh_objects),
 "triangles":triangles,
 "collections":list(parts.keys()),
 "energy_hoops":5,
 "weapon_axis":"X; muzzle -X, stock +X; Y vertical; Z width",
 "hero_render":"hero_reference_match.png",
 "glb":"magenta_pulse_rifle_v18_reference_match.glb",
 "blend":"magenta_pulse_rifle_v18_reference_match.blend",
 "validation":"Exported from Blender; Godot import and visual side-by-side review still required"
}
with open(os.path.join(OUT,"reference_match_report.json"),"w") as f: json.dump(report,f,indent=2)
print("REFERENCE MATCH EXPORT COMPLETE",json.dumps(report))
