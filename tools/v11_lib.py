import bpy
import math
import os
from mathutils import Vector, Matrix

OUT = "build-output/hero_knight_v13.glb"
COL = "08_characters_hero_knight_v13"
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

S = mat("V11 steel", (0.15, 0.18, 0.22), 0.88, 0.48)
SB = mat("V11 bright", (0.27, 0.31, 0.36), 0.90, 0.38)
SD = mat("V11 dark", (0.028, 0.036, 0.05), 0.75, 0.55)
C = mat("V11 cloth", (0.03, 0.033, 0.04), 0.0, 0.96)
TC = mat("V11 tabard", (0.06, 0.065, 0.075), 0.0, 0.93)
L = mat("V11 leather", (0.065, 0.032, 0.014), 0.0, 0.82)
LD = mat("V11 leather dark", (0.024, 0.012, 0.006), 0.0, 0.86)
TN = mat("V11 tan", (0.17, 0.115, 0.055), 0.0, 0.85)
BR = mat("V11 brass", (0.40, 0.28, 0.09), 0.8, 0.42)
WD = mat("V11 wood", (0.05, 0.025, 0.01), 0.0, 0.88)
BK = mat("V11 black", (0.003, 0.005, 0.008), 0.2, 0.5)
GL = mat("V11 glow", (0.0, 0.30, 0.95), 0.0, 0.2, 2.2)
GLC = mat("V11 glow core", (0.0, 0.58, 1.0), 0.0, 0.15, 3.0)
