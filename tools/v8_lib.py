# trigger
import bpy
import math
import os
from mathutils import Vector, Matrix

OUT = "build-output/hero_knight_v8.glb"
COL = "08_characters_hero_knight_v8"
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

S = mat("V8 steel", (0.19, 0.22, 0.26), 0.9, 0.36)
SB = mat("V8 bright", (0.38, 0.42, 0.48), 0.95, 0.28)
SD = mat("V8 dark", (0.035, 0.045, 0.06), 0.8, 0.48)
C = mat("V8 cloth", (0.04, 0.043, 0.05), 0.0, 0.93)
TC = mat("V8 tabard", (0.075, 0.08, 0.09), 0.0, 0.90)
L = mat("V8 leather", (0.11, 0.055, 0.024), 0.0, 0.78)
LD = mat("V8 leather dark", (0.045, 0.022, 0.01), 0.0, 0.82)
TN = mat("V8 tan", (0.30, 0.21, 0.11), 0.0, 0.82)
BR = mat("V8 brass", (0.48, 0.35, 0.12), 0.85, 0.35)
WD = mat("V8 wood", (0.07, 0.035, 0.016), 0.0, 0.85)
BK = mat("V8 black", (0.005, 0.007, 0.011), 0.2, 0.5)
GL = mat("V8 glow", (0.0, 0.35, 1.0), 0.0, 0.2, 3.2)
GLC = mat("V8 core bright", (0.35, 0.80, 1.0), 0.0, 0.15, 5.0)
