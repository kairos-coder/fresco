#!/usr/bin/env python3
"""Pugna myth reels v3 3/1 screen grid: 3 comic scene panels (top 3/4) + 1 caption/orator band (bottom 1/4). Based on v2: clean game-ring stage backgrounds (no old reel beds),
sprite blocking per act, comic orator bubbles, whisper TTS treatment,
Meta-reel footage ONLY as 0.45s transition flashes between acts,
tighter cuts, smaller phone files (720x1280 crf23).
Runs on OptiPlex in ~/devstation/reel-library/myth-synth-v3, reusing v1
grids + cached Piper voices from ../myth-synth. Nothing posts."""
import json, math, os, random, subprocess, sys, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
V1 = os.path.expanduser("~/devstation/reel-library/myth-synth")
VIDEOS = os.path.expanduser("~/devstation/reel-library/videos")
W, H, FPS = 720, 1280, 20
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

def run(cmd, **kw):
    p = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if p.returncode != 0:
        print(p.stderr[-1500:]); raise SystemExit("failed: " + " ".join(cmd[:3]))
    return p

def dur(path):
    return float(run(["ffprobe","-v","error","-show_entries","format=duration",
                      "-of","csv=p=0",path]).stdout.strip())

# ---------- sprite grids (v1 extracted) ----------
_cache = {}
def frames_of(key):
    if key in _cache: return _cache[key]
    im = Image.open(os.path.join(V1,"grids",key+".png")).convert("RGBA")
    cw, ch = im.width//4, im.height//2
    out=[]
    for i in range(8):
        fr = im.crop(((i%4)*cw,(i//4)*ch,(i%4+1)*cw,(i//4+1)*ch))
        bb = fr.getchannel("A").getbbox()
        out.append(fr.crop(bb) if bb else fr)
    _cache[key]=out; return out

def sprite(key, t, height, face=1, rate=7):
    fr = frames_of(key)[int(t*rate)%8]
    if face<0: fr = fr.transpose(Image.FLIP_LEFT_RIGHT)
    s = height/max(1,fr.height)
    return fr.resize((max(1,int(fr.width*s)),height), Image.NEAREST)

# ---------- clean stage backgrounds: ring terrace + stacked Olympus ----------
def stage(pal, prop, seed):
    top,mid,floor,accent = pal
    im = Image.new("RGB",(W,H),top); d=ImageDraw.Draw(im,"RGBA")
    for y in range(H):
        k=y/H
        c=tuple(int(top[i]+(mid[i]-top[i])*min(1,k*1.6)) for i in range(3))
        d.line([(0,y),(W,y)],fill=c)
    rng=random.Random(seed)
    for _ in range(90):  # stars
        x,y=rng.randrange(W),rng.randrange(430); r=rng.choice([1,1,2])
        d.ellipse([x-r,y-r,x+r,y+r],fill=(255,246,220,150))
    # stacked Olympus: contour bands, snow cap, gold current-ring band
    cx,peak,base=360,120,700
    for i in range(12,0,-1):
        wdt=60+i*34; y=peak+(12-i)*46
        shade=tuple(max(0,c-8*i) for c in (96,88,120))
        if i==4: shade=(150,116,52)
        d.polygon([(cx-wdt,y+70),(cx-wdt//3,y),(cx+wdt//3,y),(cx+wdt,y+70)],fill=shade+(235,))
        d.line([(cx-wdt,y+70),(cx+wdt,y+70)],fill=(255,220,150,90),width=2)
    d.polygon([(cx-52,peak+46),(cx,peak-6),(cx+52,peak+46),(cx+20,peak+30),(cx,peak+44),(cx-20,peak+30)],fill=(245,248,255,255))
    # gate arch columns
    for x in (46,W-86):
        d.rectangle([x,300,x+40,860],fill=(52,44,66,255))
        d.rectangle([x-8,282,x+48,308],fill=(150,116,52,255))
        d.rectangle([x-8,846,x+48,872],fill=(150,116,52,255))
        for yy in range(330,840,64): d.line([(x+6,yy),(x+34,yy)],fill=(255,220,150,60),width=3)
    d.rectangle([38,262,W-38,286],fill=(60,50,76,255))
    d.rectangle([38,262,W-38,270],fill=accent+(255,))
    # ring terrace floor: concentric bands + radial seams
    for i,r in enumerate(range(560,60,-62)):
        c=tuple(max(0,min(255,floor[j]+(i%2)*14-7)) for j in range(3))
        d.ellipse([cx-r,760-r//3,cx+r,760+r//3+300],fill=c+(255,),outline=(255,220,150,70),width=2)
    for a in range(0,360,24):
        rad=math.radians(a)
        d.line([(cx+math.cos(rad)*70,910+math.sin(rad)*36),
                (cx+math.cos(rad)*545,910+math.sin(rad)*285)],fill=(0,0,0,45),width=3)
    # environment prop, clean and readable
    if prop=="river":
        for i in range(5):
            y=930+i*34
            d.arc([60,y-40,W-60,y+70],0,180,fill=(110,190,255,190),width=9)
    elif prop=="vine":
        for x in range(70,W-40,86):
            d.line([(x,1010),(x+24,880)],fill=(70,160,90,255),width=7)
            for yy in range(890,1000,30):
                d.ellipse([x+8,yy,x+40,yy+20],fill=(90,190,110,230))
                d.ellipse([x+16,yy+14,x+30,yy+28],fill=(150,80,190,255))
    elif prop=="roses":
        for _ in range(70):
            x,y=rng.randrange(60,W-60),rng.randrange(850,1080)
            d.ellipse([x,y,x+16,y+12],fill=(255,rng.randrange(90,160),150,235))
    elif prop=="spring":
        d.ellipse([150,880,W-150,1060],fill=(70,150,210,220),outline=(180,230,255,255),width=5)
        for i in range(4):
            d.arc([200+i*30,900+i*16,W-200-i*30,1040-i*10],0,180,fill=(200,240,255,200),width=5)
    # torches
    for x in (120,W-120):
        d.rectangle([x-5,790,x+5,900],fill=(70,50,30,255))
        d.ellipse([x-20,742,x+20,800],fill=(255,150,50,235))
        d.ellipse([x-10,752,x+10,792],fill=(255,220,120,255))
    return im

ORATORS=["HOMER","VIRGIL","PLATO","SOCRATES"]
ACTCOL=[(255,205,60),(120,200,255),(190,140,255),(255,130,110)]

def bubble(d, act, text, tail_x):
    """Comic speech bubble, cream, black border, tail, act tab."""
    lines=textwrap.wrap(text,26)
    fh=34; bh=64+fh*len(lines); bw=560; x0=(W-bw)//2; y0=196
    d.polygon([(tail_x-16,y0+bh-6),(tail_x+22,y0+bh-6),(tail_x,y0+bh+44)],
              fill=(255,248,230,255),outline=(18,12,8,255))
    d.rounded_rectangle([x0,y0,x0+bw,y0+bh],26,fill=(255,248,230,255),
                        outline=(18,12,8,255),width=5)
    tab=["ACT I · HOMER","ACT II · VIRGIL · PLATO","ACT III · SOCRATES"][act]
    f=ImageFont.truetype(SANS,24)
    tw=d.textlength(tab,font=f)+28
    d.rounded_rectangle([x0+18,y0-20,x0+18+tw,y0+16],10,fill=ACTCOL[act]+(255,),
                        outline=(18,12,8,255),width=3)
    d.text((x0+18+tw/2,y0-2),tab,font=f,anchor="mm",fill=(18,12,8,255))
    fb=ImageFont.truetype(SERIF,31)
    for j,ln in enumerate(lines):
        d.text((W/2,y0+44+j*fh),ln,font=fb,anchor="mm",fill=(24,16,10,255))
    return y0+bh

def caption(d, text):
    lines=textwrap.wrap(text,36)
    fh=36; ph=34+fh*len(lines)
    d.rounded_rectangle([30,H-ph-26,W-30,H-26],18,fill=(255,214,64,242),
                        outline=(18,12,8,255),width=4)
    f=ImageFont.truetype(SANS,28)
    for j,ln in enumerate(lines):
        d.text((W/2,H-ph-26+30+j*fh),ln,font=f,anchor="mm",fill=(24,16,10,255))

def title_plate(d, title, source, big=False):
    size=44 if big else 36
    f=ImageFont.truetype(SERIF,size)
    while d.textlength(title,font=f)>W-56 and size>20:
        size-=2; f=ImageFont.truetype(SERIF,size)
    d.text((W/2,74),title,font=f,anchor="mm",fill=(255,240,210,255),
           stroke_width=3,stroke_fill=(0,0,0,220))
    fs=ImageFont.truetype(SANS,23)
    d.text((W/2,122),source,font=fs,anchor="mm",fill=(235,225,205,235),
           stroke_width=2,stroke_fill=(0,0,0,200))

# actor spec: key, x0, x1, base_y, height, face, mode
MYTHS=[
 dict(id="ring1-hermes-woodcutter",title="HERMES AND THE WOODCUTTER",
      source="Ring 1 · Aesop, Perry 173",prop="river",seed=11,
      pal=((16,26,54),(24,60,96),(64,74,84),(110,190,255)),scene_grid="hermes-scene-grid.webp",
      bubbles=["Is this yours?","No. Mine was iron.","Honesty opens the first gate."],
      beats=[
        [("woodcutter-axe",.18,.34,980,330,1,"walk"),("hermes-caduceus",.86,.68,960,350,-1,"rise")],
        [("woodcutter-axe",.30,.30,980,330,1,"idle"),("hermes-caduceus",.68,.68,960,350,-1,"idle")],
        [("woodcutter-axe",.30,.38,980,330,1,"walk"),("hermes-caduceus",.68,.60,960,350,-1,"walk")],
        [("woodcutter-axe",.36,.36,980,330,1,"idle"),("hermes-caduceus",.62,.78,940,350,-1,"fadeout")],
        []]),
 dict(id="ring2-dionysus-pentheus",title="DIONYSUS AND PENTHEUS",
      source="Ring 2 · Euripides, Bacchae",prop="vine",seed=22,
      pal=((30,14,52),(62,26,84),(70,54,76),(170,100,220)),scene_grid="dionysus-scene-grid.webp",
      bubbles=["Chains will not hold a god.","Climb, king. Watch.","You cannot cage ecstasy."],
      beats=[
        [("pentheus-king",.20,.34,980,330,1,"walk"),("dionysus-thyrsus",.84,.68,960,350,-1,"walk")],
        [("pentheus-king",.34,.34,980,330,1,"idle"),("dionysus-thyrsus",.68,.68,960,350,-1,"idle")],
        [("pentheus-king",.34,.52,980,330,1,"climb"),("dionysus-thyrsus",.68,.62,960,350,-1,"walk")],
        [("pentheus-king",.52,.52,760,300,1,"fall"),("dionysus-thyrsus",.62,.62,960,350,-1,"idle")],
        []]),
 dict(id="ring3-aphrodite-adonis",title="APHRODITE AND ADONIS",
      source="Ring 3 · Apollodorus 3.14.4 · Ovid, Met. 10",prop="roses",seed=33,
      pal=((54,20,44),(110,44,70),(92,64,66),(255,140,170)),scene_grid="aphrodite-scene-grid.webp",
      bubbles=["A year divided in thirds.","Never the great beasts.","Brief and red: the anemone."],
      beats=[
        [("aphrodite-roses",.18,.32,980,340,1,"walk"),("adonis-hunter",.84,.68,980,330,-1,"walk")],
        [("aphrodite-roses",.32,.32,980,340,1,"idle"),("adonis-hunter",.68,.68,980,330,-1,"idle")],
        [("aphrodite-roses",.32,.26,980,340,1,"fadeout"),("adonis-hunter",.68,.52,980,330,-1,"walk")],
        [("aphrodite-roses",.24,.40,980,340,1,"walk"),("adonis-hunter",.52,.52,1010,300,-1,"fall")],
        []]),
 dict(id="ring4-artemis-actaeon",title="ARTEMIS AND ACTAEON",
      source="Ring 4 · Ovid, Metamorphoses 3",prop="spring",seed=44,
      pal=((10,34,40),(20,74,72),(58,78,72),(140,220,200)),scene_grid="artemis-scene-grid.webp",
      bubbles=["By chance, at noon...","Tell them you saw me. If you can.","The grove keeps its secrets."],
      beats=[
        [("actaeon-hunter",.16,.36,980,330,1,"walk"),("actaeon-hound",.06,.24,1010,190,1,"walk")],
        [("actaeon-hunter",.36,.42,980,330,1,"walk"),("artemis-bowrun",.86,.70,960,340,-1,"rise")],
        [("artemis-bowrun",.70,.62,960,340,-1,"walk"),("actaeon-hunter",.42,.34,980,330,-1,"fadeout")],
        [("actaeon-hound",.14,.58,1010,200,1,"chase"),("artemis-bowrun",.72,.72,960,340,-1,"idle")],
        []]),
]

def meta_flash_frames(myth_id, beat_idx):
    """Meta reel footage, short transition flash only: 9 frames from v1 bed clip."""
    cfg=json.load(open(os.path.join(V1,"myths.json")))
    myth=[m for m in cfg["myths"] if m["id"]==myth_id][0]
    beat=myth["beats"][min(beat_idx,len(myth["beats"])-1)]
    src=os.path.join(VIDEOS,beat["bg"])
    odir=os.path.join(HERE,"flash",myth_id,str(beat_idx)); os.makedirs(odir,exist_ok=True)
    if not os.path.exists(os.path.join(odir,"f8.jpg")):
        run(["ffmpeg","-y","-v","error","-ss",str(beat["bg_off"]+1),"-t","0.45",
             "-i",src,"-vf","fps=20,scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280",
             os.path.join(odir,"f%d.jpg")])
    out=[]
    for i in range(1,10):
        p=os.path.join(odir,f"f{i}.jpg")
        if os.path.exists(p): out.append(Image.open(p).convert("RGB"))
    return out

def actor_xy(spec,t,secs):
    key,x0,x1,base,ht,face,mode=spec
    k=min(1,max(0,t/max(.1,secs-0.7)))
    ease=k*k*(3-2*k)
    x=(x0+(x1-x0)*ease)*W
    y=base; alpha=255
    if mode=="rise": y=base+int(120*(1-ease)); alpha=int(255*ease)
    if mode=="fadeout": alpha=int(255*(1-ease*.85))
    if mode=="climb": y=base-int(220*ease)
    if mode=="fall": y=base+int(90*ease); alpha=int(255*(1-ease*.6))
    bob=int(math.sin(t*7+x)*6) if mode in("walk","chase","climb") else int(math.sin(t*2.2+x)*3)
    return x,y+bob,alpha

# ---------- v3 3/1 screen grid: 3 scene panels + 1 caption band ----------
PANEL_H=320; BAND_Y=960
def panel_bgs(bg):
    crops=[(0,110,W,590),(0,500,540,980),(180,640,W,1120)]
    return [bg.crop(c).resize((W,PANEL_H),Image.LANCZOS) for c in crops]

def place_actor(im,spec,t,secs,panel_y,xfrac,height,alpha_scale=1.0):
    key,x0,x1,base,ht,face,mode=spec
    x,y,alpha=actor_xy(spec,t,secs)
    dy=(y-base)*(height/ht)
    sp=sprite(key,t,height,face,rate=9 if mode=="chase" else 7)
    px=xfrac*W; py=panel_y+PANEL_H-16+dy
    d=ImageDraw.Draw(im,"RGBA")
    d.ellipse([px-sp.width*.32,py-13,px+sp.width*.32,py+11],fill=(0,0,0,125))
    a=int(alpha*alpha_scale)
    if a<255:
        sp=sp.copy(); sp.putalpha(sp.getchannel("A").point(lambda v:int(v*a/255)))
    im.paste(sp,(int(px-sp.width/2),int(py-height)),sp)

def draw_grid(im,bgcrops,myth,bi,t,secs,k):
    specs=myth["beats"][bi] if bi<4 else myth["beats"][3]
    active=int(min(2.999,k*3)) if bi<4 else 1
    for pi in range(3):
        py=pi*PANEL_H
        im.paste(bgcrops[pi],(0,py))
        ImageDraw.Draw(im,"RGBA").rectangle([0,py,W,py+PANEL_H],fill=myth["pal"][3]+(34,))
        if specs:
            if pi==0:  # wide establishing panel: both actors, blocking reads
                for spec in specs:
                    x,_,_=actor_xy(spec,t,secs)
                    place_actor(im,spec,t,secs,py,x/W,int(spec[4]*0.66))
            elif pi==1:  # close on first actor, second small behind
                if len(specs)>1: place_actor(im,specs[1],t,secs,py,0.78,150,0.75)
                place_actor(im,specs[0],t,secs,py,0.40,272)
            else:  # close on second actor / action, first small behind
                if len(specs)>1:
                    place_actor(im,specs[0],t,secs,py,0.20,150,0.75)
                    place_actor(im,specs[1],t,secs,py,0.60,272)
                else:
                    place_actor(im,specs[0],t,secs,py,0.60,272)
        d=ImageDraw.Draw(im,"RGBA")
        if pi!=active:
            d.rectangle([0,py,W,py+PANEL_H],fill=(6,6,16,105))
        # comic panel frame: gold active, black inactive; number chip
        d.rectangle([3,py+3,W-4,py+PANEL_H-4],outline=(255,205,60,255) if pi==active else (10,8,6,255),width=7 if pi==active else 5)
        d.ellipse([16,py+14,52,py+50],fill=(255,248,230,255),outline=(10,8,6,255),width=3)
        f=ImageFont.truetype(SANS,22)
        d.text((34,py+32),str(pi+1),font=f,anchor="mm",fill=(18,12,8,255))
    # title strip on panel 1
    d=ImageDraw.Draw(im,"RGBA")
    f=ImageFont.truetype(SERIF,34)
    title=myth["title"]
    while d.textlength(title,font=f)>W-140 and f.size>20:
        f=ImageFont.truetype(SERIF,f.size-2)
    d.rectangle([60,8,W-16,60],fill=(8,8,20,190))
    d.text((W/2+18,34),title,font=f,anchor="mm",fill=(255,240,210,255),stroke_width=3,stroke_fill=(0,0,0,225))

# ---------- scene-grid panels (Matthew Meta grid): slice, chroma green->sky, pan/zoom ----------
def sky_panel(w,h,seed):
    im=Image.new("RGB",(w,h)); d=ImageDraw.Draw(im,"RGBA")
    top=(14,24,64); mid=(38,84,140); low=(240,170,90)
    for y in range(h):
        k=y/h
        c=tuple(int((top[i]+(mid[i]-top[i])*k*2) if k<.5 else (mid[i]+(low[i]-mid[i])*(k-.5)*2)) for i in range(3))
        d.line([(0,y),(w,y)],fill=c)
    rng=random.Random(seed)
    for _ in range(160):
        x,y=rng.randrange(w),rng.randrange(int(h*.55)); r=rng.choice([1,1,2])
        d.ellipse([x-r,y-r,x+r,y+r],fill=(255,246,220,170))
    # distant Olympus silhouette + snow
    cx=w//2
    d.polygon([(cx-430,h),(cx-120,int(h*.30)),(cx+40,int(h*.18)),(cx+230,int(h*.42)),(cx+470,h)],fill=(30,36,66,235))
    d.polygon([(cx-30,int(h*.27)),(cx+40,int(h*.18)),(cx+110,int(h*.30)),(cx+55,int(h*.27)),(cx+20,int(h*.33)),(cx-5,int(h*.28))],fill=(240,246,255,255))
    d.ellipse([cx-70,int(h*.52),cx+70,int(h*.52)+90],fill=(255,190,90,70))
    return im

def load_scene_panels(fname):
    im=Image.open(os.path.join(HERE,fname)).convert("RGB")
    ph=im.height//4; panels=[]
    for i in range(4):
        panel=im.crop((6,i*ph+6,im.width-6,(i+1)*ph-6))
        sky=sky_panel(panel.width,panel.height,90+i)
        px=panel.load(); sk=sky.load(); out=Image.new("RGB",panel.size); op=out.load()
        for y in range(panel.height):
            for x in range(panel.width):
                r,g,b=px[x,y]
                # key color ~ (61,210,6): distance in green-dominance space
                dom=g-max(r,b)
                if g>150 and dom>70:
                    a=min(1.0,(dom-70)/80.0)  # sky weight
                    sr,sg,sb=sk[x,y]
                    # despill remaining green
                    g2=min(g,int((r+b)/2)+30)
                    op[x,y]=(int(r*(1-a)+sr*a),int(g2*(1-a)+sg*a),int(b*(1-a)+sb*a))
                else:
                    op[x,y]=(r,g,b)
        panels.append(out)
    return panels

def draw_scene_grid(im,panels,myth,bi,t,secs,k):
    # acts map to panels 0,1,2; Act III second half payoff panel 3; end door panel 3 center
    if bi==0: active_src=[0,1,2]; active=0
    elif bi in (1,2): active_src=[0,1,2]; active=bi-1
    elif bi==3:
        active_src=[0,1,2] if k<0.55 else [1,2,3]; active=2
    else: active_src=[1,3,2]; active=1
    for pi,src_i in enumerate(active_src):
        py=pi*PANEL_H; panel=panels[src_i]
        # pan/zoom crop: aspect W:PANEL_H; active panel slow push-in + pan, inactive static
        if pi==active:
            zoom=1.0+0.16*k
            cw=int(panel.height*(W/PANEL_H)/zoom); ch=int(panel.height/zoom)
            maxx=panel.width-cw
            cx=int(maxx*(0.18+0.64*k)); cy=int((panel.height-ch)*0.35)
        else:
            cw=int(panel.height*(W/PANEL_H)); ch=panel.height
            cx=(panel.width-cw)//2; cy=0
        crop=panel.crop((cx,cy,cx+cw,cy+ch)).resize((W,PANEL_H),Image.LANCZOS)
        im.paste(crop,(0,py))
        d=ImageDraw.Draw(im,"RGBA")
        if pi!=active: d.rectangle([0,py,W,py+PANEL_H],fill=(6,6,16,100))
        d.rectangle([3,py+3,W-4,py+PANEL_H-4],outline=(255,205,60,255) if pi==active else (10,8,6,255),width=7 if pi==active else 5)
        d.ellipse([16,py+14,52,py+50],fill=(255,248,230,255),outline=(10,8,6,255),width=3)
        f=ImageFont.truetype(SANS,22)
        d.text((34,py+32),str(src_i+1),font=f,anchor="mm",fill=(18,12,8,255))
    d=ImageDraw.Draw(im,"RGBA")
    f=ImageFont.truetype(SERIF,34); title=myth["title"]
    while d.textlength(title,font=f)>W-140 and f.size>20: f=ImageFont.truetype(SERIF,f.size-2)
    d.rectangle([60,8,W-16,60],fill=(8,8,20,190))
    d.text((W/2+18,34),title,font=f,anchor="mm",fill=(255,240,210,255),stroke_width=3,stroke_fill=(0,0,0,225))


def caption_band(im,myth,bi,lines):
    d=ImageDraw.Draw(im,"RGBA")
    d.rectangle([0,BAND_Y,W,H],fill=(255,214,64,255))
    d.line([(0,BAND_Y),(W,BAND_Y)],fill=(10,8,6,255),width=7)
    if bi==4:
        f=ImageFont.truetype(SERIF,54)
        d.text((W/2,BAND_Y+62),"PUGNA OLYMPI",font=f,anchor="mm",fill=(18,12,8,255))
        f2=ImageFont.truetype(SANS,30)
        d.text((W/2,BAND_Y+128),"Battle Olympus · The myth is the gate.",font=f2,anchor="mm",fill=(18,12,8,255))
        f3=ImageFont.truetype(SANS,27)
        d.text((W/2,BAND_Y+196),"kairos-coder.github.io/gaia/battle-olympus",font=f3,anchor="mm",fill=(30,50,110,255))
        f4=ImageFont.truetype(SANS,23)
        d.text((W/2,BAND_Y+262),myth["source"],font=f4,anchor="mm",fill=(60,44,20,255))
        return
    act=0 if bi==0 else bi-1
    tab=["HOOK · HOMER","ACT I · HOMER","ACT II · VIRGIL · PLATO","ACT III · SOCRATES"][bi]
    f=ImageFont.truetype(SANS,25)
    tw=d.textlength(tab,font=f)+34
    d.rounded_rectangle([26,BAND_Y+18,26+tw,BAND_Y+62],10,fill=ACTCOL[act]+(255,),outline=(10,8,6,255),width=3)
    d.text((26+tw/2,BAND_Y+40),tab,font=f,anchor="mm",fill=(18,12,8,255))
    # orator bubble line (short) right of tab / below
    bubble_text=lines[0] if bi==0 else myth["bubbles"][bi-1]
    fb=ImageFont.truetype(SERIF,32)
    bl=textwrap.wrap(bubble_text,30)[:2]
    for j,ln in enumerate(bl):
        d.text((W/2,BAND_Y+96+j*38),ln,font=fb,anchor="mm",fill=(18,12,8,255))
    # full narration caption
    cap=lines[bi] if bi>0 else myth["source"]+" · Pugna Olympi"
    fc=ImageFont.truetype(SANS,25)
    cl=textwrap.wrap(cap,42)[:4]
    y0=BAND_Y+178 if len(bl)<2 else BAND_Y+190
    for j,ln in enumerate(cl):
        d.text((W/2,y0+j*31),ln,font=fc,anchor="mm",fill=(40,28,12,255))


def render(myth):
    cfg=json.load(open(os.path.join(V1,"myths.json")))
    src=[m for m in cfg["myths"] if m["id"]==myth["id"]][0]
    lines=[b["line"] for b in src["beats"]]
    voices=[os.path.join(V1,"work",myth["id"],f"voice{i}.mp3") for i in range(5)]
    secs=[max(3.2,dur(v)+0.55) for v in voices]  # tighter than v1 +1.4
    secs[0]=max(3.4,secs[0]); secs[4]=max(3.4,secs[4])
    total=sum(secs)
    bg=stage(myth["pal"],myth["prop"],myth["seed"])
    bgcrops=panel_bgs(bg)
    scene_panels=load_scene_panels(myth['scene_grid']) if myth.get('scene_grid') else None
    flashes=[meta_flash_frames(myth["id"],i) for i in range(5)]
    out=os.path.join(HERE,myth["id"]+"-v3.mp4")
    # audio: whisper-treated TTS + dark march ducked
    ainputs=[]; afilt=[]
    for i,v in enumerate(voices): ainputs+=["-i",v]
    ainputs+=["-i",os.path.join(HERE,"music.mp3")]
    starts=[]; acc=0
    for s in secs: starts.append(acc+0.25); acc+=s
    for i in range(5):
        afilt.append(f"[{i+1}:a]highpass=f=280,lowpass=f=5200,"
                     f"equalizer=f=3200:width_type=o:width=1.4:g=7,"
                     f"aecho=0.75:0.6:55|110:0.28|0.16,acompressor=threshold=-20dB:ratio=4,"
                     f"volume=1.5,adelay={int(starts[i]*1000)}|{int(starts[i]*1000)}[v{i}]")
    afilt.append(f"[6:a]atrim=0:{total:.2f},volume=0.15,afade=t=in:st=0:d=0.4,"
                 f"afade=t=out:st={total-1.6:.2f}:d=1.6[mus]")
    afilt.append("[mus]"+"".join(f"[v{i}]" for i in range(5))+
                 f"amix=inputs=6:duration=first:dropout_transition=0:normalize=0,alimiter=limit=0.92[aout]")
    cmd=["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24",
         "-s",f"{W}x{H}","-r",str(FPS),"-i","-"]+ainputs+[
         "-filter_complex",";".join(afilt),"-map","0:v","-map","[aout]",
         "-t",f"{total:.2f}","-c:v","libx264","-preset","medium","-crf","23",
         "-pix_fmt","yuv420p","-c:a","aac","-b:a","128k","-movflags","+faststart",out]
    proc=subprocess.Popen(cmd,stdin=subprocess.PIPE,stderr=subprocess.PIPE)
    frame_no=0
    try:
        for bi in range(5):
            n=int(secs[bi]*FPS)
            for i in range(n):
                t=i/FPS; k=i/max(1,n-1)
                im=Image.new("RGB",(W,H),(10,8,16))
                (draw_scene_grid(im,scene_panels,myth,bi,t,secs[bi],k) if scene_panels else draw_grid(im,bgcrops,myth,bi,t,secs[bi],k))
                caption_band(im,myth,bi,lines)
                # Meta reel transition flash: first 0.45s of acts/end only
                if bi>0 and i<9 and flashes[bi]:
                    fl=flashes[bi][min(i,len(flashes[bi])-1)]
                    im=Image.blend(fl,im,min(1,i/8))
                    d=ImageDraw.Draw(im,"RGBA")
                    d.rectangle([0,0,W,14],fill=(255,205,60,255))
                proc.stdin.write(im.tobytes()); frame_no+=1
    finally:
        proc.stdin.close()
    err=proc.stderr.read().decode()
    if proc.wait()!=0: print(err[-1500:]); raise SystemExit("encode failed "+myth["id"])
    run(["ffmpeg","-y","-v","error","-i",out,"-vf",
         f"fps=1/{max(2,int(total/5))},scale=216:384,tile=5x1","-frames:v","1",
         os.path.join(HERE,myth["id"]+"-v3-contact.jpg")])
    print(out,round(dur(out),1),"s",os.path.getsize(out)//1024,"KB frames",frame_no,flush=True)

if __name__=="__main__":
    sel=sys.argv[1] if len(sys.argv)>1 else ""
    for m in MYTHS:
        if sel and sel not in m["id"]: continue
        render(m)
