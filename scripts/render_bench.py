"""Cycles speed/quality benchmark on the SHAFT master scene. usage: python3 render_bench.py OUTDIR  (needs bpy==5.3.1). Used 21 Dec 2026, REFERENCES.md run 3."""
import sys,time,json,os,statistics as st
sys.path.insert(0,'/home/claude/campus-atlas-media/videos/long/2026-12-24/scenes')
os.chdir(sys.path[0])
import bpy, shaft
sc,cam,S,bars=shaft.build(6); upd=shaft.make_update(sc,cam,S,bars); c=sc.cycles
print('defaults',sc.render.resolution_x,sc.render.resolution_y,sc.render.resolution_percentage,c.samples,c.adaptive_threshold,c.adaptive_min_samples,c.use_light_tree,c.denoising_prefilter,c.denoising_quality,c.denoising_input_passes,sc.render.use_persistent_data,c.tile_size,c.use_auto_tile,c.seed,flush=True)
F20=list(range(1500,8626,375)); F6=F20[::4]+[F20[-1]]
def run(name,res,frames,**kw):
    old={k:getattr(c,k) for k in kw}
    for k,v in kw.items(): setattr(c,k,v)
    sc.render.resolution_x,sc.render.resolution_y=res; ts=[]
    d=f'{sys.argv[1]}/{name}'; os.makedirs(d,exist_ok=True)
    # warm-up render excluded from timings
    upd(frames[0]/60); sc.render.filepath=d+'/warm.png'; bpy.ops.render.render(write_still=True)
    for f in frames:
        t=time.time(); upd(f/60); sc.render.filepath=f'{d}/f_{f:04d}.png'; bpy.ops.render.render(write_still=True); ts.append(time.time()-t)
    for k,v in old.items(): setattr(c,k,v)
    print(json.dumps(dict(name=name,n=len(ts),mean=round(st.mean(ts),2),median=round(st.median(ts),2),min=round(min(ts),2),max=round(max(ts),2),frames=frames,ts=[round(x,2) for x in ts])),flush=True)
sc.render.image_settings.file_format='PNG'
N=(1920,1080)
run('r1440',(1440,810),F20)
run('n_ref',N,F6)
run('n_nodenoise',N,F6,use_denoising=False)
run('n_preFAST',N,F6,denoising_prefilter='FAST')
run('n_qBAL',N,F6,denoising_quality='BALANCED')
run('n_lt_off',N,F6,use_light_tree=not c.use_light_tree)
run('n_thr05',N,F6,adaptive_threshold=0.05)
run('n_ref2',N,F6)
run('n_64',N,F6[1:4],samples=64)
