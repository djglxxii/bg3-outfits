"""Runs before tools/refit_to_body.py on the (unsaved) Tangerine Tide workbench: links the briefs into the skirt's
collection, so they are carried with the skirt they ship with."""
import bpy
col = bpy.data.collections["TT_SkirtItem"]
b = bpy.data.objects["Study_Briefs"]
if b.name not in col.objects:
    col.objects.link(b)
print("OUT linked Study_Briefs into TT_SkirtItem")
