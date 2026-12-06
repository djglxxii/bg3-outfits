r"""Trial (2026-12-06): what the workbench holds for each mesh a pieces.json names. Read-only.

    tools\bin\blender.cmd --background reference\game\workbench\<outfit>.blend --python tools\pieces_vs_mesh.py -- projects\<outfit>\reference\pack\pieces.json

Prints the KN_* style mesh objects, then per named mesh its loose parts (vertex count, height range in cm, centre),
its height range and triangles, as one RESULT{json} line. Comparing them with the file's counts is still done by eye.
"""
import bpy, bmesh, json, sys, collections
pj = sys.argv[sys.argv.index('--')+1]
d = json.load(open(pj, encoding='utf-8'))
names = sorted({p['mesh'] for p in d['pieces'].values() if p.get('mesh')})
print('OBJECTS', sorted(o.name for o in bpy.data.objects if o.name.startswith('KN_') and o.type=='MESH'))
out = {}
for n in names:
    o = bpy.data.objects.get(n)
    if not o: out[n] = None; continue
    bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table()
    seen = set(); isl = []
    for v in bm.verts:
        if v.index in seen: continue
        st=[v]; seen.add(v.index); vs=[]
        while st:
            a=st.pop(); vs.append(a)
            for e in a.link_edges:
                b=e.other_vert(a)
                if b.index not in seen: seen.add(b.index); st.append(b)
        co=[o.matrix_world @ x.co for x in vs]
        isl.append((len(vs), round(min(c.z for c in co)*100,1), round(max(c.z for c in co)*100,1), round(sum(c.x for c in co)/len(co)*100,1), round(sum(c.y for c in co)/len(co)*100,1)))
    zs=[(o.matrix_world @ v.co).z for v in bm.verts]
    sizes=collections.Counter(i[0] for i in isl)
    out[n]={'islands':len(isl),'z_cm':[round(min(zs)*100,1),round(max(zs)*100,1)],'tris':sum(len(f.verts)-2 for f in bm.faces),
            'by_size':sorted(sizes.items(), key=lambda x:-x[1])[:12], 'isl': sorted(isl)[:0]}
    out[n]['list']=sorted(isl, key=lambda i:-i[0]) if len(isl)<=40 else None
    bm.free()
print('RESULT'+json.dumps(out))
