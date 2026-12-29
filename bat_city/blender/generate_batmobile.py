"""Procedural brick-built night-patrol car. Run with Blender 4.x: blender -b -P generate_batmobile.py""" 
import bpy, math
from mathutils import Vector
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
def material(name, colour, metallic=0.0, rough=.4, emission=None):
 m=bpy.data.materials.new(name); m.diffuse_color=(*colour,1); m.use_nodes=True
 bs=m.node_tree.nodes.get('Principled BSDF'); bs.inputs['Base Color'].default_value=(*colour,1); bs.inputs['Metallic'].default_value=metallic; bs.inputs['Roughness'].default_value=rough
 if emission: bs.inputs['Emission Color'].default_value=(*emission,1); bs.inputs['Emission Strength'].default_value=3
 return m
armour=material('Obsidian ceramic armour',(0.018,.028,.05),.72,.25); edge=material('Gunmetal edges',(.12,.17,.23),.8,.28); rubber=material('Tyre rubber',(.006,.008,.012),.05,.88); gold=material('Brushed brass',(.62,.39,.12),.78,.26); glass=material('Smoked blue glass',(.015,.065,.10),.65,.12); cyan=material('Reactor cyan',(.01,.45,.65),.3,.2,(.02,.65,1)); red=material('Tail lamps',(.5,.005,.012),.2,.25,(1,.005,.01))
def cube(name,loc,scale,mat, bevel=.04):
 bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o=bpy.context.object; o.name=name; o.dimensions=scale; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); o.data.materials.append(mat)
 if bevel: mod=o.modifiers.new('Machined edge highlights','BEVEL'); mod.width=bevel; mod.segments=2; o.modifiers.new('Weighted corner normals','WEIGHTED_NORMAL')
 return o
# Main low-slung wedge layered in brick-like plates
cube('Armoured chassis',(0,1,0),(3.5,.65,6.4),armour,.16)
cube('Front wedge',(0,1.12,2.95),(3.25,.48,1.25),armour,.18)
cube('Rear power deck',(0,1.25,-2.7),(3.2,.48,1.35),edge,.1)
cube('Smoked cockpit',(0,1.62,-.15),(2.55,.68,2.65),glass,.22)
for side in (-1,1):
 x=side*1.72
 cube('Side rocker armour',(x,.95,0),(.22,.48,5.3),edge,.06)
 cube('Cyan sill strip',(side*1.84,1.0,0),(.035,.1,3.9),cyan,.015)
 cube('Front splitter',(side*1.35,.62,3.35),(.65,.15,.55),armour,.04)
 cube('Rear fin',(side*1.38,1.85,-2.55),(.18,1.05,1.15),armour,.05)
 cube('Tail lamp',(side*1.25,1.35,-3.25),(.5,.16,.08),red,.02)
 # Wheels and brass hubs
 for z in (-2.05,2.05):
  bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=.62, depth=.42, location=(side*1.78,.68,z), rotation=(0,math.pi/2,0)); w=bpy.context.object; w.name='All-terrain performance tyre'; w.data.materials.append(rubber)
  bevel=w.modifiers.new('Tyre shoulder','BEVEL'); bevel.width=.07; bevel.segments=3; w.modifiers.new('Tyre normals','WEIGHTED_NORMAL')
  bpy.ops.mesh.primitive_cylinder_add(vertices=16,radius=.28,depth=.45,location=(side*1.79,.68,z),rotation=(0,math.pi/2,0)); h=bpy.context.object; h.name='Brass turbine hub'; h.data.materials.append(gold)
  for j in range(8):
   a=j*math.tau/8
   cube('Turbine spoke',(side*2.02,.68+math.sin(a)*.19,z+math.cos(a)*.19),(.05,.07,.07),edge,.01)
# Hood ribs, modular armour studs and rear wing
for x in (-.95,-.48,0,.48,.95): cube('Bonnet armour rib',(x,1.39,2.25),(.09,.08,1.2),edge,.02)
cube('Wide rear aerofoil',(0,2.0,-3.1),(4.0,.14,.42),edge,.04)
for x in (-1.5,1.5): cube('Wing support',(x,1.7,-3.0),(.12,.6,.16),gold,.02)
cube('Rear reactor',(0,1.25,-3.36),(.72,.22,.12),cyan,.03)
# Lights, camera, studio
for x in (-1.15,1.15):
 bpy.ops.object.light_add(type='AREA', location=(x,5,4)); l=bpy.context.object; l.data.energy=550; l.data.shape='DISK'; l.data.size=5
bpy.ops.object.camera_add(location=(8,5,9)); cam=bpy.context.object; cam.rotation_euler=(Vector((0,1,0))-cam.location).to_track_quat('-Z','Y').to_euler(); cam.data.lens=52; bpy.context.scene.camera=cam
scene=bpy.context.scene; scene.render.engine='BLENDER_EEVEE_NEXT'; scene.render.resolution_x=1600; scene.render.resolution_y=1000; scene.render.resolution_percentage=100
scene.world.color=(.025,.035,.06); scene.view_settings.view_transform='AgX'
# Select car meshes and export GLB
bpy.ops.object.select_all(action='DESELECT')
for o in scene.objects:
 if o.type=='MESH': o.select_set(True)
bpy.context.view_layer.objects.active=next(o for o in scene.objects if o.type=='MESH')
bpy.ops.export_scene.gltf(filepath='batmobile_brickknight.glb',export_format='GLB',use_selection=True)
