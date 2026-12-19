#!/usr/bin/env python3
"""Hero reel: NOT ALL RIVERS HAVE GOLDEN AXES.
Title card first, then Hermes slide sets in sequence like animation:
setup (8256) -> turn (8258) -> judgment (8259), 12 panels full-screen
one at a time, crossfade+flash transitions, zoom into action.
No stacked grid visible. Clear narration, music ducked. Nothing posts."""
import os, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
from myth_reel_v4 import load_panels, dur, run, HERE, W, H, FPS, SERIF, SANS

TITLE = "NOT ALL RIVERS\nHAVE GOLDEN AXES"
# (grid, panel, focal_x, caption, narration)
SLIDES = [
 ("hermes-setup.webp",0,.42,"The axe slips.","A woodcutter was chopping by the river, when his axe slipped from his hands."),
 ("hermes-setup.webp",1,.52,"Into the deep.","It sank into the deep water. He sat down on the bank, and wept."),
 ("hermes-setup.webp",2,.68,"Hermes rises, with gold.","Then Hermes rose from the river, holding an axe made of gold. Is this yours, he asked."),
 ("hermes-setup.webp",3,.52,"No. Mine was iron.","No, said the woodcutter. Mine was iron."),
 ("hermes-turn.webp",0,.58,"Hermes dives again.","So Hermes dove back into the river."),
 ("hermes-turn.webp",1,.55,"Silver, this time.","He came up with an axe made of silver. Is this yours?"),
 ("hermes-turn.webp",2,.58,"Not mine either.","Not mine either, said the woodcutter."),
 ("hermes-turn.webp",3,.55,"The worn iron axe.","The third time, Hermes brought up the worn iron axe. That one, he cried, is mine."),
 ("hermes-judgment.webp",0,.50,"The truth, when lying paid.","He had told the truth, when lying would have paid him in gold."),
 ("hermes-judgment.webp",1,.50,"Gold. Silver. Iron.","So Hermes laid all three axes before him."),
 ("hermes-judgment.webp",2,.50,"All three are yours.","And he gave him all three."),
 ("hermes-judgment.webp",3,.52,"Honesty opens the first gate.","The first gate of Olympus is not strength. It is honesty."),
]
END_LINE = "Pugna Olympi. The myth is the gate."
TITLE_LINE = "Not all rivers have golden axes."

_bgcache={}
def bg_fill(panel):
    key=id(panel)
    if key in _bgcache: return _bgcache[key].copy()
    # blurred, darkened panel fills the vertical frame behind the slide
    s = max(W/panel.width, H/panel.height)
    im = panel.resize((int(panel.width*s)+2,int(panel.height*s)+2), Image.BILINEAR)
    x = (im.width-W)//2; y = (im.height-H)//2
    im = im.crop((x,y,x+W,y+H)).filter(ImageFilter.GaussianBlur(28))
    out=ImageEnhance.Brightness(im).enhance(0.45)
    _bgcache[key]=out
    return out.copy()

def slide_frame(panel, focal, k):
    im = bg_fill(panel)
    ease = k*k*(3-2*k)
    zoom = 1.45 + 1.75*ease
    pw = int(W*zoom); ph = int(pw*panel.height/panel.width)
    scaled = panel.resize((pw,ph), Image.BILINEAR)
    fx = focal + (0.5-focal)*0.3*ease
    cx, cy = int(fx*pw), int(ph*0.52)
    x0 = min(max(W//2-cx, W-pw), 0)
    y0 = min(max(H//2-30-cy, H-ph), 0) if ph >= H else (H//2-30)-ph//2
    d = ImageDraw.Draw(im,"RGBA")
    d.rounded_rectangle([x0-8,y0-8,x0+pw+8,y0+ph+8],16,fill=(6,8,20,160),
                        outline=(255,205,60,220),width=5)
    im.paste(scaled,(x0,y0))
    return im

def title_card(panel, k):
    im = bg_fill(panel)
    # panel slide small at center, zooming slowly, title over
    ease = k*k*(3-2*k)
    zoom = 1.15 + 0.5*ease
    pw = int(W*zoom); ph = int(pw*panel.height/panel.width)
    scaled = panel.resize((pw,ph), Image.BILINEAR)
    im.paste(scaled,((W-pw)//2, 560-ph//2))
    d = ImageDraw.Draw(im,"RGBA")
    d.rectangle([0,0,W,H],fill=(6,8,24,120))
    f = ImageFont.truetype(SERIF,64)
    while max(d.textlength(ln,font=f) for ln in TITLE.split("\n")) > W-64 and f.size>28:
        f = ImageFont.truetype(SERIF,f.size-2)
    for j,ln in enumerate(TITLE.split("\n")):
        d.text((W/2,190+j*82),ln,font=f,anchor="mm",fill=(255,240,210,255),
               stroke_width=4,stroke_fill=(0,0,0,235))
    d.line([(W/2-180,392),(W/2+180,392)],fill=(255,205,60,255),width=5)
    fs = ImageFont.truetype(SANS,30)
    d.text((W/2,442),"Hermes and the Woodcutter · Ring 1",font=fs,anchor="mm",
           fill=(240,230,210,255),stroke_width=3,stroke_fill=(0,0,0,220))
    d.text((W/2,H-120),"PUGNA OLYMPI",font=ImageFont.truetype(SERIF,44),anchor="mm",
           fill=(255,214,64,255),stroke_width=3,stroke_fill=(0,0,0,230))
    return im

def end_card(panel, k):
    im = slide_frame(panel,.52,k)
    d = ImageDraw.Draw(im,"RGBA")
    d.rectangle([0,H-330,W,H],fill=(6,8,24,205))
    d.text((W/2,H-262),"PUGNA OLYMPI",font=ImageFont.truetype(SERIF,58),anchor="mm",
           fill=(255,214,64,255),stroke_width=3,stroke_fill=(0,0,0,230))
    d.text((W/2,H-196),"Battle Olympus · The myth is the gate.",
           font=ImageFont.truetype(SANS,29),anchor="mm",fill=(255,246,225,255))
    d.text((W/2,H-138),"kairos-coder.github.io/gaia/battle-olympus",
           font=ImageFont.truetype(SANS,27),anchor="mm",fill=(170,205,255,255))
    d.text((W/2,H-82),"Ring 1 · Aesop, Perry 173",
           font=ImageFont.truetype(SANS,24),anchor="mm",fill=(220,210,190,255))
    return im

def caption(im, text, idx, total):
    d = ImageDraw.Draw(im,"RGBA")
    fc = ImageFont.truetype(SERIF,37)
    while d.textlength(text,font=fc) > W-90 and fc.size>22:
        fc = ImageFont.truetype(SERIF,fc.size-2)
    d.rounded_rectangle([36,H-148,W-36,H-62],18,fill=(255,214,64,242),
                        outline=(12,9,6,255),width=4)
    d.text((W/2,H-105),text,font=fc,anchor="mm",fill=(22,15,8,255))
    # act chip top-left
    act = "ACT I" if idx<4 else ("ACT II" if idx<8 else "ACT III")
    f = ImageFont.truetype(SANS,24)
    tw = d.textlength(act,font=f)+30
    d.rounded_rectangle([26,28,26+tw,72],10,fill=(255,205,60,245),
                        outline=(12,9,6,255),width=3)
    d.text((26+tw/2,50),act,font=f,anchor="mm",fill=(22,15,8,255))
    return im

def render():
    grids = {g: load_panels(g) for g in
             ["hermes-setup.webp","hermes-turn.webp","hermes-judgment.webp"]}
    voices = [os.path.join(HERE,"voice",f"hero-{i}.wav") for i in range(len(SLIDES)+2)]
    secs = [max(2.8,dur(voices[0])+0.9)]
    secs += [max(2.6,dur(v)+0.55) for v in voices[1:-1]]
    secs += [max(3.4,dur(voices[-1])+0.9)]
    total = sum(secs)
    out = os.path.join(HERE,"not-all-rivers-golden-axes-hero.mp4")
    ainputs, afilt, starts, acc = [], [], [], 0
    for v in voices: ainputs += ["-i",v]
    ainputs += ["-i",os.path.join(HERE,"music.mp3")]
    for s in secs: starts.append(acc+0.3); acc += s
    n = len(voices)
    for i in range(n):
        afilt.append(f"[{i+1}:a]highpass=f=90,equalizer=f=3000:width_type=o:width=1.2:g=3,"
                     f"acompressor=threshold=-18dB:ratio=3,volume=1.35,"
                     f"adelay={int(starts[i]*1000)}|{int(starts[i]*1000)}[v{i}]")
    afilt.append(f"[{n+1}:a]atrim=0:{total:.2f},volume=0.11,afade=t=in:st=0:d=0.5,"
                 f"afade=t=out:st={total-1.6:.2f}:d=1.6[mus]")
    afilt.append("[mus]"+"".join(f"[v{i}]" for i in range(n))+
                 f"amix=inputs={n+1}:duration=first:dropout_transition=0:normalize=0,"
                 "alimiter=limit=0.92[aout]")
    cmd = ["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24",
           "-s",f"{W}x{H}","-r",str(FPS),"-i","-"]+ainputs+[
           "-filter_complex",";".join(afilt),"-map","0:v","-map","[aout]",
           "-t",f"{total:.2f}","-c:v","libx264","-preset","medium","-crf","21",
           "-pix_fmt","yuv420p","-c:a","aac","-b:a","160k","-movflags","+faststart",out]
    proc = subprocess.Popen(cmd,stdin=subprocess.PIPE,stderr=subprocess.PIPE)
    prev = None; frames = 0
    beats = [("title",None)] + [("slide",i) for i in range(len(SLIDES))] + [("end",None)]
    try:
        for bi,(kind,idx) in enumerate(beats):
            nn = int(secs[bi]*FPS)
            for i in range(nn):
                k = i/max(1,nn-1)
                if kind == "title":
                    im = title_card(grids["hermes-setup.webp"][2],k)
                elif kind == "end":
                    im = end_card(grids["hermes-judgment.webp"][3],k)
                else:
                    g,p,focal,cap,_ = SLIDES[idx]
                    im = caption(slide_frame(grids[g][p],focal,k),cap,idx,len(SLIDES))
                if prev is not None and i < int(0.5*FPS):
                    a = i/(0.5*FPS); a = a*a*(3-2*a)
                    im = Image.blend(prev,im,a)
                    d = ImageDraw.Draw(im,"RGBA")
                    flash = int(110*(1-a))
                    d.rectangle([0,0,W,H],fill=(255,214,120,flash//3))
                    d.rectangle([0,0,W,16],fill=(255,205,60,flash+80))
                    d.rectangle([0,H-16,W,H],fill=(255,205,60,flash+80))
                if i == nn-1: prev = im.copy()
                proc.stdin.write(im.tobytes()); frames += 1
    finally:
        proc.stdin.close()
    err = proc.stderr.read().decode()
    if proc.wait() != 0:
        print(err[-1500:]); raise SystemExit("hero encode failed")
    run(["ffmpeg","-y","-v","error","-i",out,"-vf",
         f"fps=1/{max(2,int(total/7))},scale=180:320,tile=7x1","-frames:v","1",
         os.path.join(HERE,"hero-contact.jpg")])
    print(out,round(dur(out),1),"s",os.path.getsize(out)//1024,"KB frames",frames)

if __name__ == "__main__":
    render()
