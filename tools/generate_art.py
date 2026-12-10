"""Recreate original abstract editorial WebP artwork (optional Pillow + numpy)."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
import numpy as np, math, random
OUT=Path(__file__).resolve().parents[1]/'site/assets'
OUT.mkdir(parents=True,exist_ok=True)
W,H=1600,900
palettes={'hero':((5,13,28),(28,90,151),(96,224,231)), 'hub':((7,20,36),(28,91,143),(120,232,235)), 'ip':((9,21,40),(45,79,156),(122,184,255)), 'ai':((16,12,40),(101,61,166),(196,152,255)), 'creative':((32,13,33),(147,53,107),(254,179,137)), 'learn':((8,26,32),(22,115,103),(125,238,184)), 'tools':((20,24,35),(89,99,128),(224,202,147)), 'other':((19,25,35),(64,83,101),(167,188,207))}
for i,(name,(base,mid,hi)) in enumerate(palettes.items()):
 rng=random.Random(2041+i); y,x=np.mgrid[0:H,0:W]; X=x/W;Y=y/H
 cx=.66 if name=='hero' else .5;cy=.50
 field=np.exp(-((X-cx)**2*7+(Y-cy)**2*5))*0.72 + .16*np.exp(-((X-.1)**2*12+(Y-.85)**2*8))
 noise=np.random.default_rng(99+i).normal(0,.85,(H,W,1))
 a=np.array(base)+field[:,:,None]*(np.array(mid)-np.array(base))+noise
 im=Image.fromarray(np.uint8(np.clip(a,0,255)),'RGB').convert('RGBA'); overlay=Image.new('RGBA',(W,H));d=ImageDraw.Draw(overlay)
 for xx in range(0,W,80):d.line((xx,0,xx,H),fill=(*hi,11),width=1)
 for yy in range(0,H,80):d.line((0,yy,W,yy),fill=(*hi,11),width=1)
 for _ in range(350):
  xx=rng.randrange(W);yy=rng.randrange(H);r=rng.choice([1,1,1,2,3]);d.ellipse((xx-r,yy-r,xx+r,yy+r),fill=(*hi,rng.randint(25,130)))
 C=(int(W*cx),int(H*cy)); R=280
 if name in ('hero','hub','ai','creative'):
  # Interlocking orbital / waveforms, unique geometry per discipline.
  for k in range(12):
   points=[]; rot=(k*math.pi/12 + i*.08); rx=R+32*math.sin(k*1.7); ry=90+16*k
   for j in range(361):
    t=j*math.pi/180; u=rx*math.cos(t);v=ry*math.sin(t); w=1+.035*math.sin(5*t+k)
    points.append((C[0]+w*(u*math.cos(rot)-v*math.sin(rot)),C[1]+w*(u*math.sin(rot)+v*math.cos(rot))))
   d.line(points,fill=(*hi,55+k*8),width=2)
  for k in range(6):
   r=60+k*53;d.ellipse((C[0]-r,C[1]-r,C[0]+r,C[1]+r),outline=(*hi,24),width=1)
  pts=[]
  for j in range(46):
   angle=rng.uniform(0,math.tau);r=rng.uniform(50,300);pts.append((C[0]+math.cos(angle)*r,C[1]+math.sin(angle)*r))
  for p in pts:
   for q in sorted(pts,key=lambda q:(p[0]-q[0])**2+(p[1]-q[1])**2)[1:3]:d.line((*p,*q),fill=(*hi,42),width=1)
   d.ellipse((p[0]-4,p[1]-4,p[0]+4,p[1]+4),fill=(*hi,220))
 elif name in ('ip','tools','other'):
  # Architectural lattice and evidence nodes.
  for k in range(7):
   r=100+k*34;pts=[(C[0]+r*math.cos(t*math.pi/3+math.pi/6),C[1]+r*math.sin(t*math.pi/3+math.pi/6)) for t in range(6)];d.line(pts+[pts[0]],fill=(*hi,65+k*13),width=2)
   for p in pts:d.ellipse((p[0]-4,p[1]-4,p[0]+4,p[1]+4),fill=(*hi,180))
  for k in range(6):
   t=k*math.pi/3+math.pi/6;d.line((*C,C[0]+304*math.cos(t),C[1]+304*math.sin(t)),fill=(*hi,100),width=2)
 else:
  # Stepped isometric learning paths.
  for k in range(10):
   xx=390+k*89;yy=620-40*k+50*math.sin(k*.8);s=48
   pts=[(xx,yy-s),(xx+s,yy),(xx,yy+s),(xx-s,yy)];d.polygon(pts,fill=(*hi,18+k*7),outline=(*hi,150));d.line((xx-s,yy,xx-s,yy+50,xx,yy+s+50,xx+s,yy+50,xx+s,yy),fill=(*hi,100),width=2)
   if k:d.line((prev[0]+48,prev[1],xx-48,yy),fill=(*hi,190),width=3)
   prev=(xx,yy)
 # Glow behind crisp lines
 glow=overlay.filter(ImageFilter.GaussianBlur(11));im=Image.alpha_composite(im,glow);im=Image.alpha_composite(im,overlay)
 im.convert('RGB').save(OUT/(name+'.webp'),'WEBP',quality=88,method=6)
 print(name,(OUT/(name+'.webp')).stat().st_size)
