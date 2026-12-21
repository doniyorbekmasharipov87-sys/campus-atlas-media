"""Flicker + resume test, SHAFT scene, consecutive frames. usage: python3 flicker_bench.py ltoff|lton|half F0 F1 (needs bpy==5.3.1). Used 21 Dec 2026, REFERENCES.md run 4."""
import sys,time,json,os
mode,f0,f1=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
S0='/home/claude/campus-atlas-media/videos/long/2026-12-24/scenes'; sys.path.insert(0,S0); os.chdir(S0)
import bpy, shaft
sc,cam,S,bars=shaft.build(6); upd=shaft.make_update(sc,cam,S,bars)
res=(1920,1080) if mode!='half' else (960,540)
sc.render.resolution_x,sc.render.resolution_y=res
if mode in('ltoff',): sc.cycles.use_light_tree=False
sc.render.image_settings.file_format='PNG'
d='/home/claude/work/flick/'+mode; os.makedirs(d,exist_ok=True)
print("seed",sc.cycles.seed,sc.cycles.use_animated_seed,sc.cycles.use_light_tree,flush=True)
for f in range(f0,f1+1):
    p=f'{d}/f_{f:04d}.png'
    if os.path.exists(p): continue
    t=time.time(); upd(f/60); sc.render.filepath=p+'.tmp.png'; bpy.ops.render.render(write_still=True); os.replace(p+'.tmp.png',p)
    open(d+'/t.txt','a').write(f'{f} {time.time()-t:.2f}\n')
