from pathlib import Path
import json, random, re, subprocess, textwrap, urllib.parse, urllib.request

OUT=Path("output"); AUDIO=OUT/"voice.mp3"; STORY=OUT/"story.txt"
SCENES=OUT/"scenes"; SRT=OUT/"captions.srt"; VIDEO=OUT/"kahaniverse-short.mp4"
W,H,FPS=1080,1920,30

def run(cmd): subprocess.run(cmd,check=True)
def stamp(s):
    ms=int(s*1000); hh,ms=divmod(ms,3600000); mm,ms=divmod(ms,60000); ss,ms=divmod(ms,1000)
    return f"{hh:02}:{mm:02}:{ss:02},{ms:03}"

def query_for(line,i):
    t=line.lower()
    rules=[
      (("railway","station","train"),"abandoned railway station night"),
      (("cctv","camera","video","recording"),"security camera dark hallway"),
      (("phone","message","call","notification"),"smartphone dark room"),
      (("door","darwaza","ghar","house","room"),"old abandoned house corridor"),
      (("raat","night","12 baje","3 baje","lights"),"foggy street night"),
      (("police",),"police car night street"),
    ]
    for words,q in rules:
        if any(x in t for x in words): return q
    return ["foggy forest night","abandoned building interior","mysterious dark doorway","misty street night"][i%4]

def commons_search(q):
    params={"action":"query","format":"json","generator":"search","gsrnamespace":"6",
            "gsrsearch":q+" filetype:bitmap","gsrlimit":"10","prop":"imageinfo",
            "iiprop":"url|extmetadata","iiurlwidth":"1200"}
    url="https://commons.wikimedia.org/w/api.php?"+urllib.parse.urlencode(params)
    req=urllib.request.Request(url,headers={"User-Agent":"KahaniVerseAI/1.0 (free story video tool)"})
    with urllib.request.urlopen(req,timeout=18) as f: data=json.loads(f.read().decode())
    pages=list(data.get("query",{}).get("pages",{}).values()); random.shuffle(pages)
    for p in pages:
        info=(p.get("imageinfo") or [{}])[0]; src=info.get("thumburl") or info.get("url")
        if src:
            meta=info.get("extmetadata") or {}
            artist=re.sub("<[^>]+>","",meta.get("Artist",{}).get("value","Unknown creator"))
            lic=meta.get("LicenseShortName",{}).get("value","Check source page")
            page=meta.get("descriptionshorturl",{}).get("value","")
            return src,f'{p.get("title","Wikimedia Commons")} | {artist} | {lic} | {page}'
    return None,None

def fallback(path,label,i):
    from PIL import Image,ImageDraw,ImageFilter
    im=Image.new("RGB",(W,H)); pix=im.load()
    for y in range(H):
      for x in range(W):
        glow=max(0,1-(((x-(250+i*130))/900)**2+((y-500)/1100)**2)**.5)
        pix[x,y]=(int(4+24*glow),int(3+9*glow),int(16+65*glow))
    d=ImageDraw.Draw(im,"RGBA")
    for rad in range(160,950,160): d.ellipse((W//2-rad,700-rad,W//2+rad,700+rad),outline=(160,90,255,45),width=3)
    d.rounded_rectangle((70,720,1010,1190),radius=35,fill=(0,0,0,135),outline=(180,120,255,100),width=2)
    d.text((110,820),"KAHANIVERSE AI",fill=(210,180,255))
    for n,line in enumerate(textwrap.wrap(label,30)[:5]): d.text((110,900+n*60),line,fill="white")
    im=im.filter(ImageFilter.GaussianBlur(.5)); im.save(path)

def make_scene(src,dest,label,i):
    from PIL import Image,ImageOps,ImageEnhance,ImageDraw
    try:
        im=Image.open(src).convert("RGB")
        im=ImageOps.fit(im,(W,H),method=Image.Resampling.LANCZOS)
        im=Image.blend(im,Image.new("RGB",(W,H),(4,3,18)),.36)
        im=ImageEnhance.Contrast(im).enhance(1.12)
        overlay=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(overlay)
        for y in range(H): d.line((0,y,W,y),fill=(0,0,0,int(150*(y/H)**2)))
        Image.alpha_composite(im.convert("RGBA"),overlay).convert("RGB").save(dest,quality=92)
    except Exception: fallback(dest,label,i)

def build_scenes(lines):
    from urllib.request import Request,urlopen
    SCENES.mkdir(parents=True,exist_ok=True); images=[]; credits=[]
    for i,line in enumerate(lines):
        dest=SCENES/f"scene_{i:02}.jpg"; srcfile=SCENES/f"source_{i:02}.jpg"
        try:
            url,credit=commons_search(query_for(line,i))
            if not url: raise RuntimeError("No suitable Commons image found")
            req=Request(url,headers={"User-Agent":"KahaniVerseAI/1.0"})
            with urlopen(req,timeout=25) as f: srcfile.write_bytes(f.read())
            make_scene(srcfile,dest,line,i); credits.append(f"Scene {i+1}: {credit}")
            print(f"Scene {i+1}: free Wikimedia image selected")
        except Exception as e:
            fallback(dest,line,i); credits.append(f"Scene {i+1}: original graphic fallback (no external image)")
            print(f"Scene {i+1}: fallback graphic used - {e}")
        images.append(dest)
    (OUT/"visual-sources.txt").write_text("\n".join(credits)+"\n",encoding="utf-8")
    return images

def captions(lines,duration):
    weights=[max(1,len(x)) for x in lines]; total=sum(weights); pos=0; entries=[]
    for i,(line,weight) in enumerate(zip(lines,weights)):
        span=duration*weight/total
        wrapped="\\N".join(textwrap.wrap(line,30))
        entries.append(f"{i+1}\n{stamp(pos)} --> {stamp(pos+span)}\n{wrapped}\n"); pos+=span
    SRT.write_text("\n".join(entries),encoding="utf-8")

def main():
    if not AUDIO.exists() or not STORY.exists(): raise FileNotFoundError("Story and voice files are required")
    OUT.mkdir(exist_ok=True)
    p=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","default=noprint_wrappers=1:nokey=1",str(AUDIO)],check=True,capture_output=True,text=True)
    duration=float(p.stdout.strip())
    lines=[x.strip() for x in STORY.read_text(encoding="utf-8").splitlines() if x.strip()]
    if not lines: raise ValueError("Story is empty")
    images=build_scenes(lines); weights=[max(1,len(x)) for x in lines]; total=sum(weights); clips=[]
    for i,(img,weight) in enumerate(zip(images,weights)):
        seconds=duration*weight/total; frames=max(1,round(seconds*FPS)); clip=SCENES/f"clip_{i:02}.mp4"
        run(["ffmpeg","-y","-loop","1","-framerate",str(FPS),"-i",str(img),
             "-vf",f"scale=1200:2134,zoompan=z='min(zoom+0.0009,1.12)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s={W}x{H}:fps={FPS}",
             "-frames:v",str(frames),"-an","-c:v","libx264","-preset","veryfast","-pix_fmt","yuv420p",str(clip)])
        clips.append(clip)
    concat=SCENES/"concat.txt"
    concat.write_text("".join(f"file '{p.resolve().as_posix()}'\n" for p in clips),encoding="utf-8")
    silent=SCENES/"visual_track.mp4"
    run(["ffmpeg","-y","-f","concat","-safe","0","-i",str(concat),"-c","copy",str(silent)])
    captions(lines,duration)
    run(["ffmpeg","-y","-i",str(silent),"-i",str(AUDIO),"-vf",
         f"subtitles={SRT}:force_style='FontName=DejaVu Sans,FontSize=48,PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,BorderStyle=1,Outline=2,Shadow=1,Alignment=2,MarginV=250'",
         "-map","0:v:0","-map","1:a:0","-t",str(duration),"-c:v","libx264","-preset","veryfast",
         "-c:a","aac","-b:a","192k","-pix_fmt","yuv420p","-movflags","+faststart",str(VIDEO)])
    print(f"Video created: {VIDEO} ({duration:.1f} seconds)")
    print("Visual credits saved to output/visual-sources.txt")

if __name__=="__main__": main()
