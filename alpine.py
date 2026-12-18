"""Deterministic offline dawn sequence. Coordinates in fractions of the sky height."""
import numpy as np
from PIL import Image
from pathlib import Path
import sys
W,H=1280,720
L=448
out=Path("app/src/main/assets/alpine")
out.mkdir(parents=True,exist_ok=True)
rng=np.random.default_rng(174)
f=np.float32
x=np.arange(W,dtype=f)/W
y=np.arange(L,dtype=f)[:,None]/L
def clip(v):return np.clip(v,0,1)
def noise(w,h,width=W,height=L):
 return np.asarray(Image.fromarray(rng.standard_normal((h,w)).astype(f)).resize((width,height),Image.Resampling.BICUBIC))
def rgb(a):return np.array(a,dtype=f)
def mix(a,b,t):return rgb(a)+(rgb(b)-rgb(a))*np.asarray(t,dtype=f)[...,None]
def grad(t,*colors):
 p=clip(t)*(len(colors)-1)
 i=np.minimum(p.astype(int),len(colors)-2)
 c=rgb(colors)
 return c[i]+(c[i+1]-c[i])*(p-i)[...,None].astype(f)
cloud=sum(noise(6*2**k,13*2**k,W+165)*.56**k for k in range(8))
cloud+=np.sin(y*11)*.32
cloud=clip((cloud-.44)*.43)*clip((.86-y)*3.5)
layers=[]
for j,points in enumerate([
 [.54,.48,.6,.52,.68,.56,.72,.74,.67,.52,.66,.54,.48],
 [.43,.36,.53,.64,.66,.75,.79,.84,.70,.64,.52,.45,.48],
 [.55,.59,.7,.73,.83,.88,.92,.91,.86,.76,.73,.59,.50],
 [.69,.74,.8,.89,.93,.99,1.01,.99,.94,.90,.80,.71,.68],
 [.78,.86,.94,.97,1.03,1.1,1.1,1.1,1.06,.97,.93,.85,.78]]):
 ridge=np.interp(x,np.linspace(0,1,len(points)),points)
 for k in range(8):
  n=18*2**k
  ridge+=np.interp(x,np.linspace(0,1,n),rng.standard_normal(n))*.021*.60**k
 if j>=2:
  for i in range(W):
   size=rng.uniform(.002,.012)*(j-1)
   if j==4 and rng.random()<.07:size*=2
   span=int(size*L*.15)
   a,b=max(0,i-span),min(W,i+span+1)
   if i==0:wood=ridge.copy()
   wood[a:b]=np.minimum(wood[a:b],ridge[i]-size*(1-np.abs(np.arange(a,b)-i)/(span+1))*rng.uniform(.7,1,b-a))
  ridge=wood
 mask=clip((y-ridge)*L+1).astype(f)
 texture=sum(noise(25*2**k,9*2**k)*.67**k for k in range(6))
 haze=clip((y-ridge)*4+noise(8,40)*.055).astype(f)
 layers.append((mask,haze,texture))
z=np.arange(H-L,dtype=f)[:,None]/(H-L)
rip=sum(noise(16*2**k,160*2**k,W,H-L)*.64**k for k in range(5))
reflect=np.clip((L-1-z*(H-L)+rip*(.6+z*10)).astype(int),0,L-1)
stars=rng.random((L,W))>.99964
def frame(t):
 sx=.528+.086*t
 sy=.934-.476*t
 dx=(x-sx)*W/L
 d=np.hypot(dx,y-sy)
 sky=grad(y**1.4,grad(t,[5,8,22],[41,57,104],[102,169,215]),grad(t,[22,22,48],[209,120,128],[255,215,170]),grad(t,[64,42,64],[255,193,123],[255,249,218]))+np.zeros((1,W,1),f)
 sky+=stars[...,None]*clip(1-t*3)*95
 u=int(155*t)
 alpha=cloud[:,155-u:155-u+W]
 tint=grad(t,[11,12,28],[105,81,123],[255,211,163])
 edge=clip((y-.25)*2)*clip(t*3)
 sky=mix(sky,tint,alpha*.8)+edge[...,None]*alpha[...,None]*rgb([106,64,21])
 sky+=np.exp(-d[...,None]*3.5)*rgb([155,98,29])*clip(t*3)
 for j,(mask,haze,texture) in enumerate(layers):
  base=mix([3,6,15],[30,58,72],t)*(1-j*.16)
  air=grad(t,[40,32,54],[206,121,115],[255,227,183])
  mountain=mix(base,air,(.60-.15*j)+haze*.19)
  mountain+=texture[...,None]*(.6+3*t)
  sky=mix(sky,mountain,mask)
 visible=1-np.maximum.reduce([a[0] for a in layers])
 sun=clip((.034-d)*L+.5)*visible
 sky+=np.exp(-d[...,None]*6)*rgb([156,88,28])*clip((t-.14)*3)
 sky+=np.exp(-d[...,None]*18)*rgb([115,105,42])*visible[...,None]*clip(t*3)
 sky=mix(sky,[325,325,325],sun)
 water=sky[reflect,np.arange(W)]*rgb([.83,.85,.91])
 water+=rgb([11,16,22])*t
 water+=clip((rip-.85)*2)[...,None]*np.exp(-abs(dx[...,None])/(.025+.064*z[...,None]))*rgb([245,179,85])*clip((t-.35)*5)
 scene=np.concatenate([sky,water])
 return Image.fromarray(np.clip(scene,0,255).astype('uint8'))
if __name__=='__main__':
 for i in (map(int,sys.argv[1:]) if len(sys.argv)>1 else range(91)):
  frame(i/90).save(out/f'{i:03}.jpg',quality=93,subsampling=0)
