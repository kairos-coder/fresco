#!/usr/bin/env python3
"""Fox layered pixel slides: segment 72x128 pixel scene into layers,
repaint occluded areas, animate by discrete frame slides (no warp squares).
Layers: bg(moon/trees/snow) / cloud / body / tail / head / ear. Soft snow at display res.
"""
import base64, io, json, math, os, random, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

SRC='/home/hatch/workspace/your_files/cartoon-library/animals/fox/keyframes/trot.jpg'
OUT=os.path.dirname(os.path.abspath(__file__))
W,H=72,128

im=Image.open(SRC).convert('RGB')
im=ImageEnhance.Color(im).enhance(1.18); im=ImageEnhance.Contrast(im).enhance(1.06)
small=im.resize((W,H),Image.LANCZOS)
base=small.quantize(colors=64,method=Image.MEDIANCUT).convert('RGB')
a=np.array(base).astype(int)
R,G,B=a[:,:,0],a[:,:,1],a[:,:,2]

def poly_mask(pts):
    m=Image.new('L',(W,H),0); ImageDraw.Draw(m).polygon(pts,fill=255)
    return np.array(m)>0

orange=(R>80)&(R-B>38)&(R-G>12)
white=(R>150)&(G>140)&(B>120)&(np.abs(R-B)<45)
dark=(R<70)&(G<70)&(B<80)

# --- region polygons (grid coords, read off overlay) ---
head_poly=[(6,64),(11,58),(13,47),(16,54),(19,47),(23,54),(27,60),(30,68),(28,76),(21,78),(16,72),(9,70)]
ear_poly=[(12,60),(13,47),(16,54),(19,47),(23,54),(24,61),(18,62)]
tail_poly=[(71,82),(71,105),(62,111),(37,112),(33,106),(42,100),(56,98),(61,90),(66,84)]
body_poly=[(16,70),(28,66),(40,70),(58,74),(71,82),(71,96),(64,100),(50,96),(38,94),(30,92),(24,100),(20,112),(14,112),(20,96),(18,82)]
leg_poly=[(13,112),(22,94),(28,94),(30,112),(34,112),(33,94),(38,94),(40,112),(62,112),(64,94),(68,94),(68,116),(64,116),(63,104),(58,112),(44,112),(40,100),(30,100),(24,112)]
chest_poly=[(15,68),(23,70),(24,86),(20,94),(16,84)]

head_m=poly_mask(head_poly)&(orange|white|dark)
ear_m=poly_mask(ear_poly)&(orange|white|dark)
tail_m=poly_mask(tail_poly)&(orange|white|dark)
# hind leg stays with body, not tail
tail_m &= ~poly_mask([(63,101),(69,101),(69,117),(63,117)])
body_m=(poly_mask(body_poly)&orange)|(poly_mask(leg_poly)&dark)|(poly_mask(chest_poly)&white)
body_m &= ~head_m; body_m &= ~tail_m
head_m &= ~ear_m

def close(m,iters=1):
    for _ in range(iters):
        p=np.pad(m,1); m=m|(p[:-2,1:-1]&p[2:,1:-1])|(p[1:-1,:-2]&p[1:-1,2:])
    return m
head_m,tail_m,body_m=close(head_m),close(tail_m),close(body_m)
ear_m=close(ear_m)
# Ear layer = ear tips only (y<=56). Forehead below that belongs to the
# anchored head, so an ear twitch never drags the whole head with it.
ear_m[57:,:]=False
head_m[57:,:]|=(poly_mask(ear_poly)&(orange|white|dark))[57:,:]

def layer(mask):
    out=np.zeros((H,W,4),dtype=np.uint8); out[:,:,:3]=np.array(base); out[:,:,3]=mask*255
    return Image.fromarray(out,'RGBA')

# --- background: repaint whole fox silhouette by horizontal nearest-bg smear + texture ---
yy=np.arange(H)[:,None]
fox_m=close(head_m|ear_m|tail_m|body_m|(orange&(yy>44))|(white&poly_mask([(14,62),(30,62),(30,96),(14,96)]))|(white&poly_mask(tail_poly)),2)
# dilate 1
p=np.pad(fox_m,1); fox_m=fox_m|p[:-2,1:-1]|p[2:,1:-1]|p[1:-1,:-2]|p[1:-1,2:]
bg=np.array(base).astype(float)
# diffusion inpaint fox area from surrounding bg (trees above, snow below)
for _ in range(300):
    avg=(np.roll(bg,1,0)+np.roll(bg,-1,0)+np.roll(bg,1,1)+np.roll(bg,-1,1))/4
    bg[fox_m]=avg[fox_m]
bg=bg.astype(np.uint8)
# add back pixel texture: borrow high-freq from mirrored bg
tex=np.array(base).astype(int)-np.array(Image.fromarray(np.array(base)).filter(ImageFilter.GaussianBlur(1))).astype(int)
lum=tex.mean(axis=2,keepdims=True); bg=np.clip(bg.astype(int)+lum[:,::-1]*0.8,0,255).astype(np.uint8)
# desaturate repaint so no fox-orange ghost
g=bg.mean(axis=2,keepdims=True); bg=np.where(fox_m[:,:,None],(0.35*bg+0.65*g),bg).astype(np.uint8)
# soften repaint only, keep pixel grid: blend fox area with vertical neighbours from repaint
bg_img=Image.fromarray(bg)
blur=bg_img.filter(ImageFilter.GaussianBlur(1.2))
bg2=np.array(bg_img); bl=np.array(blur)
bg2[fox_m]=(0.45*bg2[fox_m]+0.55*bl[fox_m]).astype(np.uint8)
# re-quantize repaint to palette-ish steps
bg_img=Image.fromarray(bg2).quantize(colors=64,method=Image.MEDIANCUT).convert('RGB')
# restore non-fox pixels exactly
arr=np.array(bg_img); arr[~fox_m]=np.array(base)[~fox_m]
bg_img=Image.fromarray(arr)

# body under-layer repaint: where head/tail move away, body layer gets dark fur/snow fill
body_img=layer(body_m)
# add neck/shoulder fill under head and rump fill under tail (sampled fur tones)
bd=np.array(body_img)
for y in range(H):
    for x in range(W):
        if head_m[y,x] and 60<y<79 and x>17:
            bd[y,x]=[150,62,28,255]  # neck fur under head
        if ear_m[y,x] and y>=52:
            # under-ear fill sampled from below: sky stays sky, fur stays fur,
            # so a shifted ear never reveals floating orange pixels
            bd[y,x]=list(base.getpixel((x,min(y+4,H-1))))+[255]
        if tail_m[y,x] and y<100 and x>52:
            bd[y,x]=[138+(x*7+y*13)%28,55+(x*3)%14,24,255]  # rump fur under tail base, textured
body_img=Image.fromarray(bd,'RGBA')

# --- cloud layer: soft pixel wisps drawn on grid, alpha ---
cloud=Image.new('RGBA',(W,H),(0,0,0,0)); cd=ImageDraw.Draw(cloud)
for (cx,cy,cw,ch,al) in [(18,20,26,4,70),(44,30,30,5,55),(10,38,22,3,45),(52,14,20,3,50)]:
    cd.ellipse([cx-cw//2,cy-ch//2,cx+cw//2,cy+ch//2],fill=(205,212,225,al))
cloud=cloud.filter(ImageFilter.GaussianBlur(1.4))

layers={'bg':bg_img.convert('RGBA'),'cloud':cloud,'body':body_img,
        'tail':layer(tail_m),'head':layer(head_m),'ear':layer(ear_m)}
os.makedirs(f'{OUT}/layers',exist_ok=True)
for n,img in layers.items(): img.save(f'{OUT}/layers/{n}.png')
base.save(f'{OUT}/base-72x128.png')

def shift(img,dx,dy):
    out=Image.new('RGBA',(W,H),(0,0,0,0)); out.paste(img,(dx,dy),img); return out

def tail_sway(img,amt):
    """Progressive horizontal offset by row below base y=84: tip moves most. Discrete pixels."""
    src=np.array(img); out=np.zeros_like(src)
    for y in range(H):
        t=max(0.0,(y-84)/28.0)
        dx=int(round(amt*t))
        for x in range(W):
            nx=x+dx
            if 0<=nx<W: out[y,nx]=src[y,x]
    return Image.fromarray(out,'RGBA')

# --- discrete slides: each is a held frame, slight variations only ---
# Head is ANCHORED: never translated. Life comes from tail sway (ok per
# Matthew), ear-only twitch/flick/dip, and 1-2px eye/muzzle detail edits.
# (tail_amt, ear_dx, ear_dy, cloud_dx, face, label)  face: '' | 'blink' | 'sniff'
slides=[
 (0,0,0,0,'','hold'),
 (1,0,0,1,'','tail sway R'),
 (2,0,0,2,'blink','tail R + eye blink'),
 (1,-1,1,3,'','ear twitch'),
 (0,0,0,4,'sniff','hold + muzzle sniff'),
 (-1,0,0,5,'','tail sway L'),
 (-2,0,0,6,'blink','tail L + eye blink'),
 (-1,1,0,7,'','ear flick'),
 (0,0,0,8,'','hold'),
 (1,0,1,9,'sniff','tail R + ear dip + sniff'),
]

def face_detail(img,face):
    """Tiny anchored-head variations: recolor 1-3 pixels only, no head motion.
    Eye sits ~(15,61); nose tip ~(7,66-67)."""
    if not face: return img
    px=img.load()
    if face=='blink':
        # close eye: dark eye pixel -> fur, glint -> shadow fur; lid line above stays
        px[15,61]=(176,89,49,255); px[16,61]=(128,61,37,255)
    elif face=='sniff':
        # nose tip lifts one pixel within the muzzle + one wrinkle pixel
        px[7,66]=(21,21,21,255); px[7,67]=(132,131,125,255); px[8,65]=(98,36,20,255)
    return img

frames=[]
os.makedirs(f'{OUT}/slides',exist_ok=True)
for i,(ta,edx,edy,cdx,face,label) in enumerate(slides):
    f=layers['bg'].copy()
    f.alpha_composite(shift(layers['cloud'],cdx-4,0))
    f.alpha_composite(layers['body'])
    f.alpha_composite(tail_sway(layers['tail'],ta))
    f.alpha_composite(layers['head'])  # anchored: dx=dy=0 always
    f.alpha_composite(shift(layers['ear'],edx,edy))
    f=face_detail(f,face)
    f.convert('RGB').save(f'{OUT}/slides/slide-{i:02d}.png')
    frames.append((f.convert('RGB'),label))

# --- display render: upscale nearest, soft round snow at display res, hold each slide ---
random.seed(7)
flakes=[(random.uniform(0,720),random.uniform(0,1280),random.uniform(1.2,3.4),random.uniform(14,38),random.uniform(0,6.28)) for _ in range(110)]
os.makedirs(f'{OUT}/render',exist_ok=True)
FPS=12; HOLD=6  # each slide held 0.5s
n=0
for si,(f,label) in enumerate(frames):
    big=f.resize((720,1280),Image.NEAREST).convert('RGBA')
    for h in range(HOLD):
        t=n/FPS
        img=big.copy(); ov=Image.new('RGBA',(720,1280),(0,0,0,0)); d=ImageDraw.Draw(ov)
        for (x,y,r,sp,ph) in flakes:
            yy=(y+sp*t)%1280; xx=x+math.sin(t*0.9+ph)*9
            d.ellipse([xx-r,yy-r,xx+r,yy+r],fill=(255,255,255,150))
        ov=ov.filter(ImageFilter.GaussianBlur(1.1))
        img.alpha_composite(ov)
        img.convert('RGB').save(f'{OUT}/render/f{n:03d}.png'); n+=1
subprocess.run(['ffmpeg','-y','-framerate',str(FPS),'-i',f'{OUT}/render/f%03d.png',
 '-c:v','libx264','-pix_fmt','yuv420p','-r','24',f'{OUT}/fox-slides-preview.mp4'],
 capture_output=True)
subprocess.run(['ffmpeg','-y','-i',f'{OUT}/fox-slides-preview.mp4','-vf','fps=8,scale=360:640:flags=neighbor',
 f'{OUT}/fox-slides-preview.gif'],capture_output=True)

# --- contact sheets: layers + slides ---
def sheet(items,cols,path,scale=5,label_h=16):
    rows=math.ceil(len(items)/cols)
    S=Image.new('RGB',(cols*W*scale,rows*(H*scale+label_h)),(18,18,24))
    d=ImageDraw.Draw(S)
    for i,(img,label) in enumerate(items):
        x,y=(i%cols)*W*scale,(i//cols)*(H*scale+label_h)
        bgc=Image.new('RGBA',(W,H),(40,40,52,255)); bgc.alpha_composite(img.convert('RGBA'))
        S.paste(bgc.convert('RGB').resize((W*scale,H*scale),Image.NEAREST),(x,y))
        d.text((x+4,y+H*scale+3),label,fill=(240,230,200))
    S.save(path)
sheet([(layers[k],k) for k in ['bg','cloud','body','tail','head','ear']],3,f'{OUT}/layers-contact.png')
sheet(frames,5,f'{OUT}/slides-contact.png')

json.dump({'grid':[W,H],'slides':[{'i':i,'label':l} for i,(_,l) in enumerate(frames)],
 'layers':list(layers),'method':'segmented pixel layers, discrete held slides, tail row-sway, head anchored (never translated), ear-only twitch/flick/dip, 1-2px eye-blink/muzzle-sniff detail edits, cloud drift, soft display-res snow'},
 open(f'{OUT}/manifest.json','w'),indent=1)

# --- self-contained HTML player: play button + all slides + layers ---
def data_uri(img):
    buf=io.BytesIO(); img.convert('RGBA').save(buf,'PNG')
    return 'data:image/png;base64,'+base64.b64encode(buf.getvalue()).decode()
slide_uris=[data_uri(f) for f,_ in frames]
labels=[l for _,l in frames]
layer_uris={k:data_uri(v) for k,v in layers.items()}
html='''<!doctype html><html><head><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>Fox Pixel Slides — Ealdforn Studios</title>
<style>body{background:#101018;color:#f0e6c8;font-family:system-ui;margin:0;padding:16px}h1{font-size:20px}
.stage{max-width:420px;margin:auto}canvas{width:100%;aspect-ratio:9/16;image-rendering:pixelated;background:#000;border-radius:12px}
button{font-size:18px;padding:12px 28px;border-radius:999px;border:0;background:#d4652a;color:#fff;margin:12px 0}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(130px,1fr));gap:10px;max-width:900px;margin:20px auto}
figure{margin:0}figure img{width:100%;image-rendering:pixelated;border-radius:8px}figcaption{font-size:12px;text-align:center;padding:4px}
.layers img{background:#28283a}</style></head><body>
<div class=stage><h1>🦊 Fox Pixel Slides</h1>
<canvas id=c width=720 height=1280></canvas><br>
<button id=play>▶ Play</button> <span id=lab></span></div>
<h2 style="text-align:center">All slides</h2><div class=grid id=grid></div>
<h2 style="text-align:center">Layers</h2><div class="grid layers" id=layers></div>
<script>
const slides=__SLIDES__, labels=__LABELS__;
const layerSrc=__LAYERS__;
const imgs=slides.map(s=>{const i=new Image();i.src=s;return i});
const grid=document.getElementById('grid');
slides.forEach((s,i)=>grid.innerHTML+=`<figure><img src="${s}"><figcaption>${i} · ${labels[i]}</figcaption></figure>`);
const lg=document.getElementById('layers');
Object.entries(layerSrc).forEach(([n,s])=>lg.innerHTML+=`<figure><img src="${s}"><figcaption>${n}</figcaption></figure>`);
const cv=document.getElementById('c'),ctx=cv.getContext('2d');ctx.imageSmoothingEnabled=false;
let idx=0,playing=false,timer=null,snowT=0;
const flakes=Array.from({length:110},()=>({x:Math.random()*720,y:Math.random()*1280,r:1.2+Math.random()*2.2,sp:14+Math.random()*24,ph:Math.random()*6.28}));
function draw(){
 ctx.drawImage(imgs[idx],0,0,720,1280);
 ctx.fillStyle='rgba(255,255,255,.55)';
 flakes.forEach(f=>{const y=(f.y+f.sp*snowT)%1280,x=f.x+Math.sin(snowT*.9+f.ph)*9;
  ctx.beginPath();ctx.arc(x,y,f.r,0,6.29);ctx.fill()});
 document.getElementById('lab').textContent=idx+' · '+labels[idx];
}
imgs[0].onload=draw;
function step(){idx=(idx+1)%slides.length;snowT+=.5;draw()}
document.getElementById('play').onclick=e=>{
 playing=!playing;e.target.textContent=playing?'⏸ Pause':'▶ Play';
 if(playing)timer=setInterval(step,500);else clearInterval(timer);
};
window.__scene={duration:5,slides:slides.length,setBeat:t=>{idx=Math.floor(t*2)%slides.length;snowT=t;draw()}};
</script></body></html>
'''
html=html.replace('__SLIDES__',json.dumps(slide_uris)).replace('__LABELS__',json.dumps(labels)).replace('__LAYERS__',json.dumps(layer_uris))
open(f'{OUT}/fox-slides-player.html','w').write(html)
print('slides',len(frames),'frames',n,'html',len(html))
