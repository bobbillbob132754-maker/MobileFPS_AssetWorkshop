import bpy
import math
import os
from mathutils import Vector, Matrix

OUT = "build-output/hero_knight_v5.glb"
COL = "08_characters_hero_knight_v5"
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

S = mat("V5 steel", (0.20, 0.23, 0.27), 0.9, 0.38)
SB = mat("V5 bright", (0.42, 0.46, 0.52), 0.95, 0.28)
SD = mat("V5 dark", (0.045, 0.055, 0.07), 0.8, 0.48)
C = mat("V5 cloth", (0.045, 0.048, 0.055), 0.0, 0.92)
TC = mat("V5 tabard", (0.08, 0.085, 0.095), 0.0, 0.9)
L = mat("V5 leather", (0.16, 0.08, 0.035), 0.0, 0.78)
LD = mat("V5 leather dark", (0.06, 0.03, 0.014), 0.0, 0.82)
TN = mat("V5 tan", (0.34, 0.24, 0.13), 0.0, 0.82)
BR = mat("V5 brass", (0.48, 0.35, 0.12), 0.85, 0.35)
WD = mat("V5 wood", (0.19, 0.10, 0.05), 0.0, 0.85)
BK = mat("V5 black", (0.006, 0.008, 0.012), 0.2, 0.5)
GL = mat("V5 glow", (0.03, 0.45, 1.0), 0.0, 0.2, 6.0)
