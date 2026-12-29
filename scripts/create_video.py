from pathlib import Path
import json, random, re, subprocess, textwrap, urllib.parse, urllib.request

OUT=Path("output"); AUDIO=OUT/"voice.mp3"; STORY=OUT/"story.txt"
SCENES=OUT/"scenes"; SRT=OUT/"captions.srt"; VIDEO=OUT/"kahaniverse-short.mp4"
W,H,FPS=1080,1920,30

def run(cmd):
    subprocess.run(cmd, check=True)

def stamp(seconds):
    ms=int(seconds*1000)
    hh,ms=divmod(ms,3600000); mm,ms=divmod(ms,60000); ss,ms=divmod(ms,1000)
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
      (("kaeel","warrior","king","power","battle","fight"),"fantasy game warrior castle cinematic"),
      (("magic","energy","shadow","monster"),"dark fantasy magic portal cinematic"),
    ]
    for words,q in rules:
        if any(x in t for x in words): return q
    return ["dark fantasy castle","misty fantasy forest","ancient stone corridor","mysterious mountain fortress"][i%4]

def commons_search(q):
    params={"action":"query","format":"json","generator":"search","gsrnamespace":"6",
            "gsrsearch":q+" filetype:bitmap","gsrlimit":"10","prop":"imageinfo",
            "iiprop":"url|extmetadata","iiurlwidth":"1200"}
    url="https://commons.wikimedia.org/w/api.php?"+urllib.parse.urlencode(params)
    req=urllib.request.Request(url,headers={"User-Agent":"KahaniVerseAI/1.0 (free story video tool)"})
    with urllib.request.urlopen(req,timeout=18) as f: data=json.loads(f.read().decode())
    pages=list(data.get("query",{}).get("pages",{}).values()); random.shuffle(pages)
    for p in pages:
        info=(p.get("imageinfo") or [{}])[0]
        src=info.get("thumburl") or info.get("url")
        if src:
            meta=info.get("extmetadata") or {}
            artist=re.sub("<[^>]+>","",meta.get("Artist",{}).get("value","Unknown creator"))
            lic=meta.get("LicenseShortName",{}).get("value","Check source page")
            page=meta.get("descriptionshorturl",{}).get("value","")
            return src,f'{p.get("title","Wikimedia Commons")} | {artist} | {lic} | {page}'
    return None,None

def fallback(path,label,i):
    # A deliberate dark fantasy scene card, not a flat blue screen.
    from PIL import Image,ImageDraw,ImageFilter
    im=Image.new("RGB",(W,H)); pix=im.load()
    for y in range(H):
      for x in range(W):
        glow=max(0,1-(((x-(W*.5))/850)**2+((y-(H*.38))/1050)**2)**.5)
        vignette=max(.25,1-abs(x-W/2)/(W*.9))
        pix[x,y]=(int((7+52*glow)*vignette),int((5+18*glow)*vignette),int((14+43*glow)*vignette))
    d=ImageDraw.Draw(im,"RGBA")
    # Atmospheric rings and floating embers.
    for rad in range(150,1000,170):
        d.ellipse((W//2-rad,650-rad,W//2+rad,650+rad),outline=(190,115,255,35),width=4)
    random.seed(i+17)
    for _ in range(90):
        x=random.randrange(W); y=random.randrange(H)
        r=random.choice([2,3,4])
        d.ellipse((x-r,y-r,x+r,y+r),fill=(255,170,75,random.randrange(35,125)))
    d.rounded_rectangle((65,1280,1015,1640),radius=36,fill=(5,4,12,185),outline=(205,150,255,160),width=3)
    d.text((105,1330),"KAEEL  |  KAHANIVERSE",fill=(245,205,130,255),stroke_width=1)
    for n,line in enumerate(textwrap.wrap(label,34)[:4]):
        d.text((105,1400+n*48),line,fill=(255,255,255,245))
    im=im.filter(ImageFilter.GaussianBlur(.25)); im.save(path,quality=94)

def make_scene(src,dest,label,i):
    from PIL import Image,ImageOps,ImageEnhance,ImageDraw
    im=Image.open(src).convert("RGB")
    im=ImageOps.fit(im,(W,H),method=Image.Resampling.LANCZOS)
    im=Image.blend(im,Image.new("RGB",(W,H),(9,5,22)),.28)
    im=ImageEnhance.Contrast(im).enhance(1.16)
    im=ImageEnhance.Color(im).enhance(1.12)
    overlay=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(overlay)
    for y in range(H):
        alpha=int(125*(y/H)**2)
        d.line((0,y,W,y),fill=(0,0,0,alpha))
    Image.alpha_composite(im.convert("RGBA"),overlay).convert("RGB").save(dest,quality=93)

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
            make_scene(srcfile,dest,line,i)
            credits.append(f"Scene {i+1}: {credit}")
            print(f"Scene {i+1}: free Wikimedia image selected")
        except Exception as e:
            fallback(dest,line,i)
            credits.append(f"Scene {i+1}: cinematic generated graphic fallback; source error: {e}")
            print(f"Scene {i+1}: cinematic fallback used - {e}")
        images.append(dest)
    (OUT/"visual-sources.txt").write_text("\n".join(credits)+"\n",encoding="utf-8")
    return images

def captions(lines,duration):
    weights=[max(1,len(x)) for x in lines]; total=sum(weights); pos=0; entries=[]
    for i,(line,weight) in enumerate(zip(lines,weights)):
        span=duration*weight/total
        wrapped="\n".join(textwrap.wrap(line,26))
        entries.append(f"{i+1}\n{stamp(pos)} --> {stamp(pos+span)}\n{wrapped}\n")
        pos+=span
    SRT.write_text("\n".join(entries),encoding="utf-8")
    if not SRT.exists() or SRT.stat().st_size < 20:
        raise RuntimeError("Caption subtitle file was not created correctly")

def main():
    if not AUDIO.exists() or not STORY.exists():
        raise FileNotFoundError("Story and voice files are required")
    OUT.mkdir(exist_ok=True)
    p=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration",
                      "-of","default=noprint_wrappers=1:nokey=1",str(AUDIO)],
                     check=True,capture_output=True,text=True)
    duration=float(p.stdout.strip())
    lines=[x.strip() for x in STORY.read_text(encoding="utf-8").splitlines() if x.strip()]
    if not lines: raise ValueError("Story is empty")
    images=build_scenes(lines)
    weights=[max(1,len(x)) for x in lines]; total=sum(weights); clips=[]
    for i,(img,weight) in enumerate(zip(images,weights)):
        seconds=duration*weight/total; frames=max(1,round(seconds*FPS))
        clip=SCENES/f"clip_{i:02}.mp4"
        vf=(f"scale=1200:2134,zoompan=z='min(zoom+0.0009,1.12)':"
            f"x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:"
            f"s={W}x{H}:fps={FPS},vignette,noise=alls=5:allf=t")
        run(["ffmpeg","-y","-loop","1","-framerate",str(FPS),"-i",str(img),
             "-vf",vf,"-frames:v",str(frames),"-an","-c:v","libx264",
             "-preset","veryfast","-pix_fmt","yuv420p",str(clip)])
        clips.append(clip)
    concat=SCENES/"concat.txt"
    concat.write_text("".join(f"file '{p.resolve().as_posix()}'\n" for p in clips),encoding="utf-8")
    silent=SCENES/"visual_track.mp4"
    run(["ffmpeg","-y","-f","concat","-safe","0","-i",str(concat),"-c","copy",str(silent)])
    captions(lines,duration)
    subtitle_filter=(
        f"subtitles=filename='{SRT.resolve().as_posix()}':"
        "force_style='FontName=DejaVu Sans,FontSize=54,"
        "PrimaryColour=&H0000FFFF,OutlineColour=&H00000000,"
        "BorderStyle=1,Outline=4,Shadow=2,Alignment=2,MarginV=230'"
    )
    # Add quiet original atmospheric noise under narration; no copyrighted music.
    audio_filter=(
        "[1:a]highpass=f=75,acompressor=threshold=0.12:ratio=3:attack=20:release=250,"
        "volume=1.12[voice];"
        "[2:a]lowpass=f=650,volume=0.22[ambience];"
        "[voice][ambience]amix=inputs=2:duration=first:dropout_transition=2[a]"
    )
    run(["ffmpeg","-y","-i",str(silent),"-i",str(AUDIO),
         "-f","lavfi","-i","anoisesrc=color=pink:amplitude=0.012:sample_rate=44100",
         "-filter_complex",f"[0:v]{subtitle_filter},eq=contrast=1.08:saturation=1.15[v];{audio_filter}",
         "-map","[v]","-map","[a]","-t",str(duration),"-c:v","libx264",
         "-preset","veryfast","-c:a","aac","-b:a","192k","-pix_fmt","yuv420p",
         "-movflags","+faststart",str(VIDEO)])
    check=subprocess.run(["ffprobe","-v","error","-show_entries","stream=codec_type,width,height",
                          "-of","json",str(VIDEO)],check=True,capture_output=True,text=True)
    streams=json.loads(check.stdout).get("streams",[])
    if not any(s.get("codec_type")=="video" and s.get("width")==W and s.get("height")==H for s in streams):
        raise RuntimeError("Final video failed the 1080x1920 vertical-video check")
    if not any(s.get("codec_type")=="audio" for s in streams):
        raise RuntimeError("Final video has no audio stream")
    print(f"SUCCESS: Video created: {VIDEO} ({duration:.1f} seconds)")
    print("Captions are burned into the video; subtle original ambience is mixed under narration.")
    print("NOTE: this current pipeline uses still images with motion effects, not full 3D character animation.")

if __name__=="__main__": main()
