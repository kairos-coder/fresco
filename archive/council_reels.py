#!/usr/bin/env python3
"""Council reel cuts 2026-12-18 — Livia / Daedalus / Calliope. NO NEST.
Reuses panels/engine approach from spiral-hare packet. Held, nothing posted."""
import os, subprocess, json, math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageEnhance

H=os.path.expanduser("~"); OUT=os.path.join(H,"workspace/proactivity/council-reels-2026-12-18")
SRC=os.path.join(H,"workspace/user/files"); W,Hh,FPS=720,1280,30
# name: file, quadrant, focal x,y
P={
 "creation":("1000008323_18_91oj.webp",0,.55,.35),"brothers":("1000008323_18_91oj.webp",1,.55,.40),
 "deer":("1000008323_18_91oj.webp",2,.45,.55),"eye":("1000008328_13_a6zg.webp",0,.60,.30),
 "goldspiral":("1000008328_13_a6zg.webp",1,.55,.35),"fireportal":("1000008328_13_a6zg.webp",2,.60,.55),
 "candle":("1000008327_14_d54t.webp",0,.45,.40),"blackfire":("1000008324_15_doll.webp",1,.60,.40),
 "sharefire":("1000008324_15_doll.webp",3,.55,.65),"net":("1000008321_20_0sgt.webp",0,.45,.45),
 "campghost":("1000008321_20_0sgt.webp",1,.60,.55),"netrabbits":("1000008321_20_0sgt.webp",2,.45,.60),
 "firegift":("1000008321_20_0sgt.webp",3,.50,.60),"woodcutter":("1000008325_16_mykb.webp",0,.45,.45),
 "giant":("1000008325_16_mykb.webp",1,.55,.45),"emptynest":("1000008325_16_mykb.webp",2,.50,.50),
 "giantshore":("1000008325_16_mykb.webp",3,.55,.60),"kingheart":("1000008326_17_hvll.webp",0,.45,.45),
 "throneheart":("1000008326_17_hvll.webp",1,.55,.45),"offering":("1000008326_17_hvll.webp",3,.50,.55),
 "deadhare":("1000008319_21_1gmo.webp",0,.50,.55),"raiseheart":("1000008319_21_1gmo.webp",1,.55,.40),
 "ghostthrone":("1000008319_21_1gmo.webp",2,.50,.50),"galaxymouth":("1000008328_13_a6zg.webp",3,.55,.50),
 "egg":("1000008322_19_1cci.webp",0,.50,.45),"birdchase":("1000008322_19_1cci.webp",1,.55,.40),
 "birdspiral":("1000008322_19_1cci.webp",2,.55,.45),"whirlpool":("1000008329_12_1lsv.webp",0,.55,.50),
 "axeorb":("1000008329_12_1lsv.webp",1,.55,.35),"sunsea":("1000008329_12_1lsv.webp",3,.60,.45),
}
CREDIT=["An Ealdforn telling on living Wabanaki tradition.",
"Kee-wakw / Chenoo tellings vary by nation and teller.",
"The hoarder, the curse, and the Scrooge frame","are the teller's invention."]

CUTS={
"livia":dict(file="livia-hunger-never-thaws-phone.mp4",total=52.0,trans=0.20,length=0.90,
 panels=["giant","giantshore","creation","eye","blackfire","sharefire","net","campghost","firegift","woodcutter","emptynest","giant","kingheart","throneheart","offering","giantshore","campghost","deadhare","raiseheart","ghostthrone","kingheart","galaxymouth","emptynest","sunsea"],
 hard_at={12},flash={},grade=None,end_panel="sunsea",fade_black=2.2,
 title="THE HUNGER",title2="THAT NEVER THAWS",tagline="SHARE YOUR FIRE, OR THE ICE WILL SHARE YOU.",
 lines=[("He had enough food to save them all. He fed no one.",0.7),
 ("This is not a fairy tale. It is a warning.",0.6),
 ("In the beginning, the spiral turned over the water.",0.45),
 ("Mategwas, the Master Rabbit, carried fire in his hands.",0.45),
 ("He taught the people to weave, to wait, to share.",0.45),
 ("But one man watched his neighbours starve, and shut his door.",0.6),
 ("So Mategwas cursed him. A heart of ice. A hunger with no bottom.",0.6),
 ("Kewaqu. Outcast from every tribe. Begging at every fire.",0.55),
 ("A family fed him once, out of pity.",1.3),
 ("He devoured them.",1.0),
 ("No thaw came. No spring forgave him.",0.55),
 ("Winter does not end for him. Hunger does not end.",0.55),
 ("Share your fire, or the ice will share you.",0.3)]),
"daedalus":dict(file="daedalus-ice-wouldnt-thaw-phone.mp4",total=48.0,trans=0.30,length=1.0,
 panels=["creation","eye","blackfire","net","woodcutter","giant","kingheart","throneheart","giantshore","emptynest","campghost","deadhare","raiseheart","ghostthrone","giant","galaxymouth","egg","birdspiral","whirlpool","sunsea","giant","kingheart","ghostthrone","emptynest"],
 hard_at={0},flash={},grade="umber",end_panel=None,fade_black=1.0,drone_in=27.0,
 title="KEWAQU",title2="The Ice That Wouldn't Thaw",tagline="SHARE YOUR FIRE, OR THE ICE WILL SHARE YOU.",
 lines=[("He hoarded food while his people starved.",0.8),
 ("Mategwas saw it.",0.7),("He cursed him.",0.7),
 ("Kewaqu. The Ravenous One.",0.7),("An ice giant. An outcast.",0.7),
 ("A nomadic beggar.",0.7),("He ate what he found.",0.7),
 ("He ate what he was given.",0.8),("A family fed him.",1.1),
 ("He ate them.",1.0),("No thaw.",0.8),("No redemption.",0.3)]),
"calliope":dict(file="calliope-ice-refuses-thaw-phone.mp4",total=48.0,trans=0.0,length=0.92,
 panels=["giant","creation","firegift","net","campghost","eye","woodcutter","whirlpool","birdchase","egg","kingheart","deadhare","ghostthrone","galaxymouth","sunsea"],
 hard_at=set(range(15)),flash={10:(255,255,255),13:(200,20,30)},grade=None,end_panel="sunsea",fade_black=1.2,
 title="KEWAQU",title2="The Ice That Refuses to Thaw",tagline="SHARE YOUR FIRE, OR THE ICE WILL SHARE YOU.",
 lines=[("He kept every crumb in a famine, so the rabbit made him winter.",1.2),
 ("Mategwas carried fire, and taught the people to share it.",1.2),
 ("One man shut his door while his neighbours starved.",1.2),
 ("So his heart turned to ice, and his hunger had no bottom.",1.2),
 ("Kewaqu. Outcast. Begging at every fire.",1.2),
 ("A family fed him once.",1.4),("He ate them.",1.2),
 ("No thaw. No redemption.",1.2),
 ("Share your fire, or the ice will share you.",0.3)]),
}

def quadrant(name):
 f,q,fx,fy=P[name]; im=Image.open(os.path.join(SRC,f)).convert("RGB"); w,h=im.size
 x0,y0=(w//2 if q%2 else 0),(h//2 if q>=2 else 0)
 return im.crop((x0+6,y0+6,x0+w//2-6,y0+h//2-6))

def frame_of(panel,fx,fy,prog,zoom_in):
 pw,ph=panel.size; z=1.0+0.13*(prog if zoom_in else 1-prog)
 cw=min(pw,ph*W/Hh)/z; ch=cw*Hh/W
 if ch>ph: ch=ph/z; cw=ch*W/Hh
 cx=pw*(0.5+(fx-0.5)*(0.35+0.65*prog)); cy=ph*(0.5+(fy-0.5)*(0.35+0.65*prog))
 x0=min(max(cx-cw/2,0),pw-cw); y0=min(max(cy-ch/2,0),ph-ch)
 return panel.crop((x0,y0,x0+cw,y0+ch)).resize((W,Hh),Image.BILINEAR)

def umber(arr):
 gray=arr.mean(2,keepdims=True); a=arr*0.62+gray*0.38
 a=a*np.array([1.06,0.94,0.80],np.float32)+np.array([10,4,-6],np.float32)
 return np.clip(a,0,255)

def end_card(cfg,panel):
 if panel is None: im=Image.new("RGB",(W,Hh),(5,5,8))
 else: im=ImageEnhance.Brightness(frame_of(panel,.6,.45,1.0,True)).enhance(0.38)
 d=ImageDraw.Draw(im); serif="/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"; sans="/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
 def center(text,y,size,fill,bold=True):
  font=ImageFont.truetype(serif if bold else sans,size)
  # shrink to fit
  while d.textlength(text,font=font)>W-70 and size>18:
   size-=4; font=ImageFont.truetype(serif if bold else sans,size)
  d.text(((W-d.textlength(text,font=font))/2,y),text,font=font,fill=fill)
 center(cfg["title"],360,84,(245,220,170)); center(cfg["title2"],460,44,(230,225,215))
 # tagline wrapped
 words=cfg["tagline"].split(); lines=[]; cur=""
 for wd in words:
  if len(cur+" "+wd)>30: lines.append(cur); cur=wd
  else: cur=(cur+" "+wd).strip()
 lines.append(cur); y=610
 for ln in lines: center(ln,y,38,(255,240,210)); y+=52
 y+=70
 for ln in CREDIT: center(ln,y,26,(215,212,205),bold=False); y+=40
 return im

def render(key,cfg):
 os.makedirs(OUT,exist_ok=True)
 env=dict(os.environ,PYTHONPATH="/tmp/piperpkg")
 model=H+"/workspace/proactivity/abenaki-ice-giant-reel-2026-12-18/en_GB-alan-medium.onnx"
 wavs,spans,t=[],[],0.35
 for i,(line,gap) in enumerate(cfg["lines"]):
  txt,wav=f"{OUT}/{key}-line{i}.txt",f"{OUT}/{key}-line{i}.wav"; open(txt,"w").write(line)
  subprocess.run(["python3","-m","piper","-m",model,"-i",txt,"-f",wav,"--length-scale",str(cfg["length"])],check=True,env=env,capture_output=True)
  dur=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",wav]))
  spans.append((t,t+dur,line)); wavs.append(wav); t+=dur+gap
 narr_end=spans[-1][1]; total=cfg["total"]; end_dur=4.4; body=total-end_dur
 print(key,"narration ends",round(narr_end,1),"total",total,flush=True)
 inputs,filt=[],[]
 for i,(wav,(s,e,_)) in enumerate(zip(wavs,spans)):
  inputs+=["-i",wav]; filt.append(f"[{i}:a]adelay={int(s*1000)}|{int(s*1000)}[a{i}]")
 filt.append("".join(f"[a{i}]" for i in range(len(wavs)))+f"amix=inputs={len(wavs)}:normalize=0,apad,atrim=0:{total}[narr]")
 subprocess.run(["ffmpeg","-y","-v","error"]+inputs+["-filter_complex",";".join(filt),"-map","[narr]",f"{OUT}/{key}-narration.wav"],check=True)
 def ts(x): return f"{int(x//3600)}:{int(x%3600//60):02d}:{x%60:05.2f}"
 ass=("[Script Info]\nScriptType: v4.00+\nPlayResX: 720\nPlayResY: 1280\n\n[V4+ Styles]\n"
 "Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, Outline, Shadow, Alignment, MarginL, MarginR, MarginV\n"
 "Style: Cap,DejaVu Serif,40,&H00F5E6C8,&H00000000,&H64000000,1,3,1,2,40,40,90\n\n[Events]\nFormat: Layer, Start, End, Style, Text\n")
 for s,e,line in spans: ass+=f"Dialogue: 0,{ts(s)},{ts(e+0.3)},Cap,{line}\n"
 open(f"{OUT}/{key}-captions.ass","w").write(ass)
 panels=[quadrant(n) for n in cfg["panels"]]; n=len(panels); trans=cfg["trans"]
 step=body/n; scene_dur=step+trans
 end_im=end_card(cfg,quadrant(cfg["end_panel"]) if cfg["end_panel"] else None)
 drone_fade=f"afade=t=in:st={cfg.get('drone_in',0)}:d=2," if "drone_in" in cfg else ""
 proc=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{Hh}","-r",str(FPS),"-i","-",
  "-i",f"{OUT}/{key}-narration.wav","-f","lavfi","-i",f"sine=frequency=55:duration={total}",
  "-f","lavfi","-i",f"sine=frequency=82.41:duration={total}","-f","lavfi","-i",f"anoisesrc=color=pink:duration={total}:amplitude=0.5",
  "-filter_complex",
  f"[0:v]ass={OUT}/{key}-captions.ass,fade=t=out:st={total-cfg['fade_black']}:d={cfg['fade_black']}[vout];"
  f"[1:a]volume=1.15[n];[2:a]{drone_fade}volume=0.09[d1];[3:a]{drone_fade}volume=0.06[d2];"
  "[4:a]lowpass=f=350,volume=0.04[wind];[n][d1][d2][wind]amix=inputs=4:normalize=0,loudnorm=I=-15:TP=-1.5:LRA=11[aout]",
  "-map","[vout]","-map","[aout]","-t",str(total),"-c:v","libx264","-pix_fmt","yuv420p","-crf","19","-preset","medium",
  "-c:a","aac","-b:a","160k","-movflags","+faststart",f"{OUT}/{cfg['file']}"],stdin=subprocess.PIPE)
 for fi in range(int(total*FPS)):
  t=fi/FPS
  if t<body:
   idx=min(int(t//step),n-1); local=t-idx*step; prog=min(local/scene_dur,1.0)
   name=cfg["panels"][idx]
   cur=np.asarray(frame_of(panels[idx],P[name][2],P[name][3],prog,idx%2==0)).astype(np.float32)
   seam=local-step
   if trans>0 and seam>0 and idx+1<n and (idx+1) not in cfg["hard_at"]:
    p=seam/trans; nn=cfg["panels"][idx+1]
    nxt=np.asarray(frame_of(panels[idx+1],P[nn][2],P[nn][3],seam/scene_dur,(idx+1)%2==0)).astype(np.float32)
    frame=cur*(1-p)+nxt*p
   else: frame=cur
   if idx in cfg["flash"] and local<0.08:
    col=np.array(cfg["flash"][idx],np.float32); a=0.85*(1-local/0.08); frame=frame*(1-a)+col*a
  else:
   p=min((t-body)/0.25,1.0)
   last=np.asarray(frame_of(panels[-1],P[cfg["panels"][-1]][2],P[cfg["panels"][-1]][3],1.0,True)).astype(np.float32)
   frame=last*(1-p)+np.asarray(end_im).astype(np.float32)*p
  if cfg["grade"]=="umber": frame=umber(frame)
  proc.stdin.write(np.clip(frame,0,255).astype(np.uint8).tobytes())
 proc.stdin.close(); proc.wait(); assert proc.returncode==0
 return {"file":cfg["file"],"total_s":total,"narration_ends_s":round(narr_end,2),"panels":cfg["panels"],
  "lines":[l for l,g in cfg["lines"]],"transition_s":trans,"nest":False}

if __name__=="__main__":
 keys=sys.argv[1:] or list(CUTS); log=json.load(open(f"{OUT}/scene-log.json")) if os.path.exists(f"{OUT}/scene-log.json") else {}
 for k in keys: log[k]=render(k,CUTS[k]); print("done",k,log[k]["file"],flush=True)
 json.dump(log,open(f"{OUT}/scene-log.json","w"),indent=1)
