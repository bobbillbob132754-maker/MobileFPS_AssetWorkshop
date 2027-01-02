import bpy
import math
import os
from mathutils import Vector, Matrix

OUT = "build-output/hero_knight_v14.glb"
COL = "08_characters_hero_knight_v14"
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

def mat(name, c, m=0.0, r=0.6, e=0.0, grunge=0.0, bump=0.0):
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
        ns.inputs["Scale"].default_value = 9.0
        ns.inputs["Detail"].default_value = 6.0
        ns.inputs["Roughness"].default_value = 0.65
        links.new(tc.outputs["Object"], ns.inputs["Vector"])
        rp = nodes.new("ShaderNodeValToRGB")
        rp.color_ramp.elements[0].position = 0.32
        rp.color_ramp.elements[1].position = 0.72
        rlo = max(0.08, r * 0.72)
        rhi = min(0.95, r * 1.28)
        rp.color_ramp.elements[0].color = (rlo, rlo, rlo, 1.0)
        rp.color_ramp.elements[1].color = (rhi, rhi, rhi, 1.0)
        links.new(ns.outputs["Fac"], rp.inputs["Fac"])
        links.new(rp.outputs["Color"], b.inputs["Roughness"])
        if bump > 0:
            bp = nodes.new("ShaderNodeBump")
            bp.inputs["Strength"].default_value = 0.18 * grunge
            bp.inputs["Distance"].default_value = bump
            links.new(ns.outputs["Fac"], bp.inputs["Height"])
            links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return x

S = mat("V14 steel", (0.21, 0.24, 0.285), 0.90, 0.42, grunge=1.0, bump=0.008)
SB = mat("V14 bright", (0.36, 0.40, 0.46), 0.92, 0.32, grunge=1.0, bump=0.006)
SD = mat("V14 dark", (0.045, 0.055, 0.07), 0.80, 0.52, grunge=1.0, bump=0.006)
C = mat("V14 cloth", (0.04, 0.043, 0.05), 0.0, 0.95, grunge=0.5, bump=0.012)
TC = mat("V14 tabard", (0.08, 0.085, 0.095), 0.0, 0.92, grunge=0.5, bump=0.010)
L = mat("V14 leather", (0.09, 0.045, 0.02), 0.0, 0.78, grunge=1.0, bump=0.010)
LD = mat("V14 leather dark", (0.035, 0.018, 0.009), 0.0, 0.84, grunge=1.0, bump=0.010)
TN = mat("V14 tan", (0.24, 0.16, 0.08), 0.0, 0.84, grunge=0.5, bump=0.008)
BR = mat("V14 brass", (0.48, 0.34, 0.10), 0.85, 0.35, grunge=0.6, bump=0.004)
WD = mat("V14 wood", (0.08, 0.04, 0.018), 0.0, 0.86, grunge=1.0, bump=0.014)
BK = mat("V14 black", (0.004, 0.006, 0.009), 0.2, 0.5)
GL = mat("V14 glow", (0.0, 0.42, 1.0), 0.0, 0.2, e=3.5)
GLC = mat("V14 glow core", (0.35, 0.78, 1.0), 0.0, 0.15, e=5.0)
