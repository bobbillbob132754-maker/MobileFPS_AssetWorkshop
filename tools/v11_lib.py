import bpy
import math
import os
from mathutils import Vector, Matrix

OUT = "build-output/hero_knight_v11.glb"
COL = "08_characters_hero_knight_v11"
os.makedirs("build-output", exist_ok=True)

for n in ("Cube", "Camera", "Light"):
    o = bpy.data.objects.get(n)
    if o:
        bpy.data.objects.remove(o, do_unlink=True)

col = bpy.data.collections.get(COL)
if col is None:
    col = bpy.data.collections.new(COL)
if bpy.context.scene.collection.children.get(COL) is None:
    bpy.context.scene.collection.children.link(col)

def mv(o):
    for u in list(o.users_collection):
        u.objects.unlink(o)
    col.objects.link(o)

def mat(name, c, m=0.0, r=0.6, e=0.0):
    x = bpy.data.materials.get(name)
    if x:
        return x
    x = bpy.data.materials.new(name)
    x.use_nodes = True
    b = x.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*c, 1)
    b.inputs["Metallic"].default_value = m
    b.inputs["Roughness"].default_value = r
    if e:
        b.inputs["Emission Color"].default_value = (*c, 1)
        b.inputs["Emission Strength"].default_value = e
    return x

S = mat("V11 steel", (0.185, 0.215, 0.255), 0.85, 0.52)
SB = mat("V11 bright", (0.33, 0.37, 0.42), 0.88, 0.40)
SD = mat("V11 dark", (0.035, 0.045, 0.06), 0.75, 0.55)
C = mat("V11 cloth", (0.035, 0.038, 0.045), 0.0, 0.95)
TC = mat("V11 tabard", (0.07, 0.075, 0.085), 0.0, 0.92)
L = mat("V11 leather", (0.08, 0.04, 0.018), 0.0, 0.80)
LD = mat("V11 leather dark", (0.03, 0.015, 0.007), 0.0, 0.84)
TN = mat("V11 tan", (0.20, 0.135, 0.065), 0.0, 0.84)
BR = mat("V11 brass", (0.42, 0.30, 0.10), 0.8, 0.40)
WD = mat("V11 wood", (0.075, 0.04, 0.018), 0.0, 0.86)
BK = mat("V11 black", (0.004, 0.006, 0.009), 0.2, 0.5)
GL = mat("V11 glow", (0.0, 0.42, 1.0), 0.0, 0.2, 4.0)
GLC = mat("V11 glow core", (0.45, 0.82, 1.0), 0.0, 0.15, 6.0)