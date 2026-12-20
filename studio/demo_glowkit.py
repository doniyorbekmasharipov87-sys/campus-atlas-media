import sys; sys.path.insert(0,'/home/claude/campus-atlas-media/studio')
from glowkit import *
img=canvas(); d=ImageDraw.Draw(img)
perspective_grid(d)
gl=glow_layer()
# 8x8 board of glossy cubes, gradient by diagonal, bloom on the hot diagonal
s=74; x0=(W-8*s)/2-14; y0=560
for r in range(8):
    for c in range(8):
        col=grad((r+c)/14)
        cube(d,x0+c*s,y0+r*s,s-6,col,depth=0.22)
glow_spot(gl, W/2, y0+4*s, 260, (60,40,90))
gd=ImageDraw.Draw(gl)
cut=[(x0,y0+8*s-6),(x0+8*s-6,y0)]
gd.line(cut,fill=(255,120,60),width=26)
fy=y0+8*s+10
floor(d,fy)
img=add_glow(img,gl,radius=34,strength=1.4)
ImageDraw.Draw(img).line(cut,fill=(255,236,200),width=4)
reflection(img,fy,height=200,alpha=0.22)
d=ImageDraw.Draw(img)
chip(d,"cut it into 4 pieces…","4 pieces",kcol=GOLD)
tex_row(img,[(r"$8\times8=64$",WHITE),(r"$\rightarrow$",(150,150,160)),(r"$5\times13=$",WHITE),(r"$65\ ?$",RED)],cy=1340,size=46)
handle(d)
img.save('demo_glowkit.png')
