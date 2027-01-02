# v10 trigger
import bpy
import math
import os
from mathutils import Vector, Matrix

OUT = "build-output/hero_knight_v10.glb"
COL = "08_characters_hero_knight_v10"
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

S = mat("V10 steel", (0.22, 0.25, 0.29), 0.88, 0.36)
SB = mat("V10 bright", (0.44, 0.48, 0.54), 0.92, 0.26)
SD = mat("V10 dark", (0.04, 0.05, 0.065), 0.8, 0.48)
C = mat("V10 cloth", (0.038, 0.041, 0.048), 0.0, 0.94)
TC = mat("V10 tabard", (0.075, 0.08, 0.09), 0.0, 0.92)
L = mat("V10 leather", (0.085, 0.042, 0.018), 0.0, 0.78)
LD = mat("V10 leather dark", (0.035, 0.017, 0.008), 0.0, 0.82)
TN = mat("V10 tan", (0.23, 0.155, 0.075), 0.0, 0.82)
BR = mat("V10 brass", (0.48, 0.35, 0.12), 0.85, 0.35)
WD = mat("V10 wood", (0.06, 0.03, 0.012), 0.0, 0.86)
BK = mat("V10 black", (0.004, 0.006, 0.009), 0.2, 0.5)
GL = mat("V10 glow", (0.0, 0.40, 1.0), 0.0, 0.2, 4.0)
GLC = mat("V10 glow core", (0.45, 0.82, 1.0), 0.0, 0.15, 6.0)
