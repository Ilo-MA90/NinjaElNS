# Ninja El's title screen, in layers to animate (as tools/title_anim/build_assets.py does Quagmire 3's)
import numpy as np, cv2, sys
from PIL import Image
sys.path.insert(0,'/home/claude/q3/tools/title_anim'); from qoi import encode
U='/mnt/user-data/uploads/'
F={'press':'896c5758','torii':'2e73a406','stones':'ea98b9da','moonglow':'e94a20cc','ref':'781c0d04','castle':'df7b7d40','logo':'bfa72f5d','moon':'2a40e309'}
W,H=960,540
def ld(k):
    a=np.array(Image.open(U+F[k]+'-image.png').convert('RGBA')).astype(np.float32)/255
    return cv2.resize(a,(W,H),interpolation=cv2.INTER_AREA)
ref=ld('ref')[...,:3]; yy,xx=np.mgrid[0:H,0:W]
lay={k:ld(k) for k in ('torii','castle','logo','moon','stones','press','moonglow')}
# the stones layer carries a stray piece of the Press Start box: drop it
st=lay['stones']; st[(yy>470)&(xx>400)]=0
assets={}
def put(name,arr,x0=0,y0=0):
    a=(np.clip(arr,0,1)*255+0.5).astype(np.uint8)
    if a.shape[2]==3: a=np.dstack([a,np.full(a.shape[:2],255,np.uint8)])
    assets[name]=(x0,y0,a)
def crop(arr,pad=1):
    ys,xs=np.nonzero(arr[...,3]>0.004); y0,y1,x0,x1=max(0,ys.min()-pad),min(arr.shape[0],ys.max()+pad+1),max(0,xs.min()-pad),min(arr.shape[1],xs.max()+pad+1)
    return arr[y0:y1,x0:x1],x0,y0
lum=ref@np.array([0.3,0.59,0.11],np.float32)
HZ=376                                                      # the horizon's line (in the 960 x 540 picture)
objA=np.clip(sum(lay[k][...,3] for k in ('torii','castle','logo','moon')),0,1)
# the moon as a whole disc (its cut-out has a bite out of one side)
mA=lay['moon'][...,3]; ys,xs=np.nonzero(mA>0.5); mcy=(ys.min()+ys.max())/2; mr=(ys.max()-ys.min())/2+0.5; mcx=xs.min()+mr-0.5
disc=np.clip(mr+0.5-np.sqrt((xx-mcx)**2+(yy-mcy)**2),0,1); lay['moon'][...,3]=disc; print('moon',mcx,mcy,mr)
objA=np.clip(sum(lay[k][...,3] for k in ('torii','castle','logo','moon')),0,1)
objA=np.maximum(objA, cv2.dilate((objA>0.3).astype(np.float32),np.ones((5,5),np.uint8)))
objWide=np.clip(cv2.GaussianBlur(cv2.dilate((objA>0.05).astype(np.float32),np.ones((13,13),np.uint8)),(0,0),5)*1.6,0,1); objWide=np.maximum(objWide,objA)
# stars: bright points well above their surroundings, in the open sky
loc=cv2.GaussianBlur(lum,(0,0),3)
pk=(lum-loc>0.10)&(lum==cv2.dilate(lum,np.ones((3,3),np.uint8)))&(yy<HZ-20)&(objA<0.05)
starpix=np.clip(ref-cv2.medianBlur((ref*255).astype(np.uint8),5).astype(np.float32)/255,0,1)
starpix*=(yy<HZ-10)[...,None]*(objA<0.05)[...,None]
# the cross-stars: the big bright ones
big=((lum>0.80)&(yy<HZ-30)&(objA<0.05)).astype(np.uint8)
n,lab,stats,_=cv2.connectedComponentsWithStats(cv2.dilate(big,np.ones((5,5),np.uint8)))
boxes=[]
for i in range(1,n):
    x,y,w,h,ar=stats[i]
    if ar>=12: boxes.append((max(0,x-8),max(0,y-8),min(W,x+w+8),min(H,y+h+8)))
dots=[(int(x),int(y)) for y,x in zip(*np.nonzero(pk)) if not any(b[0]<=x<b[2] and b[1]<=y<b[3] for b in boxes)]
print('dots',len(dots),'cross-stars',len(boxes))
# the clouds: what lifts the sky above its own darkest, smoothed (stars kept out), above the horizon
sm=cv2.medianBlur((ref*255).astype(np.uint8),5).astype(np.float32)/255
dark=np.zeros_like(sm)
for y in range(H):
    row=sm[y]; l=row@np.array([0.3,0.59,0.11]); dark[y]=np.median(row[l<=np.percentile(l,12)],axis=0)
dark=cv2.GaussianBlur(dark,(0,0),6)
sl=sm@np.array([0.3,0.59,0.11],np.float32); dl=dark@np.array([0.3,0.59,0.11],np.float32)
a=np.clip((sl-dl)/0.22,0,1)**0.8
a*=np.clip((HZ+6-yy)/20,0,1)
a=cv2.GaussianBlur(a,(0,0),1.2)
# behind the gate, castle, logo and moon the clouds are filled in from round about, so they can move behind them
hole=(cv2.dilate((objA>0.05).astype(np.uint8),np.ones((9,9),np.uint8))>0)&(yy<HZ+6)
sm=sm.copy(); sm8=(np.clip(sm,0,1)*255).astype(np.uint8); sm=cv2.inpaint(sm8,hole.astype(np.uint8),9,cv2.INPAINT_TELEA).astype(np.float32)/255
a8=(np.clip(a,0,1)*255).astype(np.uint8); a=cv2.inpaint(a8,hole.astype(np.uint8),9,cv2.INPAINT_TELEA).astype(np.float32)/255
a=cv2.GaussianBlur(a,(0,0),2)*hole+a*(~hole)
s=np.clip(a*3,0,1)[...,None]
B=dark*s+sm*(1-s)                                         # the sky under the clouds
C=np.clip((sm-B*(1-a[...,None]))/np.maximum(a[...,None],1e-3),0,1)
base=ref.copy(); m=(yy<HZ+8)[...,None]
base=np.where(m, np.clip(B,0,1)*(1-objA[...,None])+ref*objA[...,None], ref)   # (stars and objects as painted)
err=np.abs((C*a[...,None]+B*(1-a[...,None]))-sm)[(yy<HZ)&~hole]; print('cloud rebuild error mean %.4f'%err.mean())
put('base',base)
neb=np.dstack([C,a]); neb=neb[:HZ+10]
nb=np.concatenate([neb[:,40:0:-1],neb,neb[:,-2:-42:-1]],axis=1); nb=np.concatenate([nb[12:0:-1],nb],axis=0)
put('nebula',nb,-40,-12)
put('stars',np.dstack([starpix[:HZ],np.ones((HZ,W))]))
# what stands in front of the moving sky: the moon, logo, gate, castle (as painted)
o=np.zeros((H,W,4),np.float32)
for k in ('moon','torii','castle','logo'):
    L=lay[k]; al=L[...,3:4]; o[...,:3]=ref*al+o[...,:3]*(1-al); o[...,3:4]=al+o[...,3:4]*(1-al)
oo,x0,y0=crop(o); put('objects',oo,x0,y0)
# cross-star flares
starcol=ref*(big>0)[...,None]; glow=cv2.GaussianBlur(starcol,(0,0),2.2)
fl=np.clip(starcol*0.9+glow*1.6,0,1); put('flares',np.dstack([fl[:HZ],np.ones((HZ,W))]))
# the logo's shape for the glint
lm=lay['logo'][...,3]; lm2,x0,y0=crop(np.dstack([lm,lm,lm,lm]),0); put('logomask',np.dstack([lm2[...,:3],np.ones(lm2.shape[:2])]),x0,y0)
LOGO=(x0,y0,lm2.shape[1],lm2.shape[0]); print('logo box',LOGO)
# the horizon's glow (not over the gate or the castle)
band=np.exp(-((yy-HZ)/3.0)**2)*0.9+np.exp(-((yy-HZ)/12.0)**2)*0.35
gl=np.dstack([band*0.85,band*0.78,band*1.0,np.ones((H,W))])*np.array([1,1,1,1]); gl[...,:3]*=(1-objA)[...,None]
gg=gl[HZ-40:HZ+40]; put('glow',gg,0,HZ-40)
# Press Start: its words (black: laid over them, they dim)
p=lay['press'][...,3]; pp,x0,y0=crop(np.dstack([np.zeros((H,W,3)),p])); put('press',pp,x0,y0)
# the moon's glow, and the castle's windows
mg=lay['moonglow']; g2=np.dstack([np.full((H,W,3),[0.75,0.8,1.0]),mg[...,3]*3.0]); g3,x0,y0=crop(g2); put('moonglow',g3,x0,y0)
ca=lay['castle']; win=((ca[...,0]>0.75)&(ca[...,1]>0.55)&(ca[...,2]<0.6)&(ca[...,3]>0.5)).astype(np.float32)
wl=cv2.GaussianBlur(win,(0,0),1.6)*1.4+win*0.6; li=np.dstack([np.clip(wl,0,1)[...,None]*np.array([1.0,0.72,0.35]),np.ones((H,W))])
ys,xs=np.nonzero(wl>0.01); li=li[ys.min():ys.max()+1,xs.min():xs.max()+1]; put('lights',li,xs.min(),ys.min()); print('windows at',xs.min(),ys.min())
# mist along the horizon: soft noise, seamless across 1920
rng=np.random.default_rng(7); MW,MH=1920,96
nz=np.zeros((MH,MW),np.float32)
for sc,amp in ((160,1.0),(60,0.5),(24,0.25)):
    g=rng.random((MH//sc*4+4, MW//sc+1)).astype(np.float32); g[:,-1]=g[:,0]
    nz+=cv2.resize(g,(MW,MH),interpolation=cv2.INTER_CUBIC)*amp
nz=(nz-nz.min())/(nz.max()-nz.min()); prof=np.exp(-((np.arange(MH)-MH*0.55)/(MH*0.22))**2)[:,None]
ma=np.clip((nz-0.35)*1.8,0,1)*prof
put('mist',np.dstack([np.full((MH,MW,3),[0.86,0.82,0.95]),ma]))
# the ripple: one soft ring
R=np.zeros((64,128),np.float32); ry,rx=np.mgrid[0:64,0:128]; d=np.sqrt(((rx-63.5)/63.5)**2+((ry-31.5)/31.5)**2)
R=np.exp(-((d-0.9)/0.06)**2); put('ripple',np.dstack([R,R,R,np.ones_like(R)]))
# write the include
out=['// generated by Ninja El\'s art/build.py: its title screen, in layers to animate (QOI images); read by title_anim.h',
     'struct TitleLayer { const char* name; int x, y; const unsigned char* qoi; unsigned len; };']
names=[]
for k,(x0,y0,a) in assets.items():
    q=encode(a); out.append('static const unsigned char kTL_%s[%d] = {'%(k,len(q)))
    for i in range(0,len(q),48): out.append(','.join(map(str,q[i:i+48]))+',')
    out.append('};'); names.append((k,x0,y0,len(q)))
out.append('static const TitleLayer kTitleLayers[] = {'); out+=['    {"%s", %d, %d, kTL_%s, %du},'%(k,x,y,k,n) for k,x,y,n in names]; out.append('};')
out.append('static const int kTitleLayerCount = %d;'%len(names))
out.append('static const short kTitleStars[][4] = {'+','.join('{%d,%d,%d,%d}'%b for b in boxes)+'};'); out.append('static const int kTitleStarCount = %d;'%len(boxes))
out.append('static const short kTitleDots[][2] = {'+','.join('{%d,%d}'%d for d in dots)+'};'); out.append('static const int kTitleDotCount = %d;'%len(dots))
# where this title's moving parts are (title_anim.h reads these)
out.append('#define TITLE_MIST_Y %d'%(HZ-50))
out.append('#define TITLE_GLINT_X0 %d'%(LOGO[0]-10)); out.append('#define TITLE_GLINT_X1 %d'%(LOGO[0]+LOGO[2]+40))
out.append('#define TITLE_RIPPLE_X 150'); out.append('#define TITLE_RIPPLE_Y 402'); out.append('#define TITLE_RIPPLE_CLIP 398')
out.append('#define TITLE_DRIFT_MAXY %d'%(HZ-60))
open('/home/claude/nel/art/ninja_title.inc','w').write('\n'.join(out)+'\n')
np.save('/home/claude/nel/art/assets.npy',{k:v for k,v in assets.items()},allow_pickle=True)
print({k:(v[0],v[1],v[2].shape) for k,v in assets.items()})
