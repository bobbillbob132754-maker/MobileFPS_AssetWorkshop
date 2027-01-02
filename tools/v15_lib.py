import bpy
import math
import os
from mathutils import Vector, Matrix

OUT = "build-output/hero_knight_v15.glb"
COL = "08_characters_hero_knight_v15"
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

def mat(name, c, m=0.0, r=0.6, e=0.0, grunge=0.0):
    x = bpy.data.materials.get(name)
    if x:
        return x
    x = bpy.data.materials.new(name)
    x.use_nodes = True
    nodes = x.node_tree.nodes
    links = x.node_tree.links
    b = nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*c, 1.0)
    b.inputs["Metallic"].default_value = m
    b.inputs["Roughness"].default_value = r
    if e > 0:
        b.inputs["Emission Color"].default_value = (*c, 1.0)
        b.inputs["Emission Strength"].default_value = e
    if grunge > 0:
        tc = nodes.new("ShaderNodeTexCoord")
        ns = nodes.new("ShaderNodeTexNoise")
        ns.inputs["Scale"].default_value = 8.0
        ns.inputs["Detail"].default_value = 5.0
        ns.inputs["Roughness"].default_value = 0.6
        links.new(tc.outputs["Object"], ns.inputs["Vector"])
        rp = nodes.new("ShaderNodeValToRGB")
        rp.color_ramp.elements[0].position = 0.30
        rp.color_ramp.elements[1].position = 0.75
        lo = max(0.05, r * 0.78)
        hi = min(0.95, r * 1.22)
        rp.color_ramp.elements[0].color = (lo, lo, lo, 1.0)
        rp.color_ramp.elements[1].color = (hi, hi, hi, 1.0)
        links.new(ns.outputs["Fac"], rp.inputs["Fac"])
        links.new(rp.outputs["Color"], b.inputs["Roughness"])
    return x

S = mat("V15 steel", (0.14, 0.165, 0.20), 0.88, 0.46, grunge=1.0)
SB = mat("V15 bright", (0.30, 0.34, 0.39), 0.90, 0.36, grunge=1.0)
SD = mat("V15 dark", (0.03, 0.04, 0.055), 0.78, 0.55, grunge=1.0)
C = mat("V15 cloth", (0.035, 0.038, 0.045), 0.0, 0.95, grunge=0.4)
TC = mat("V15 tabard", (0.07, 0.075, 0.085), 0.0, 0.93, grunge=0.4)
L = mat("V15 leather", (0.085, 0.042, 0.018), 0.0, 0.80, grunge=0.8)
LD = mat("V15 leather dark", (0.03, 0.015, 0.007), 0.0, 0.85, grunge=0.8)
TN = mat("V15 tan", (0.20, 0.135, 0.065), 0.0, 0.85, grunge=0.4)
BR = mat("V15 brass", (0.45, 0.32, 0.10), 0.85, 0.38, grunge=0.6)
WD = mat("V15 wood", (0.055, 0.028, 0.012), 0.0, 0.88, grunge=0.8)
BK = mat("V15 black", (0.003, 0.005, 0.008), 0.2, 0.5)
GL = mat("V15 glow", (0.0, 0.36, 1.0), 0.0, 0.2, e=2.6)
GLC = mat("V15 glow core", (0.0, 0.62, 1.0), 0.0, 0.15, e=4.0)
