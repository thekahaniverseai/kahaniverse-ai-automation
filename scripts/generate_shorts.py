"""Generate three vertical Shorts per run; no paid video-inference API is used."""
import argparse, asyncio, json, os, random, re, subprocess, textwrap, urllib.request
from datetime import datetime
from zoneinfo import ZoneInfo
from pathlib import Path
import edge_tts
from PIL import Image, ImageDraw, ImageFilter

ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/"output"; BG=ROOT/"backgrounds"
W,H,FPS=1080,1920,30
VOICE=os.getenv("TTS_VOICE","en-IN-PrabhatNeural")
MODEL=os.getenv("GEMINI_MODEL","").strip() or "gemini-3.5-flash-lite"
FALLBACKS=[
{"title":"THE ECLIPSE GATE","hook":"The arena chose every champion except KAEEL. Then the forbidden gate opened.","narration":"The arena chose every champion except KAEEL. While the crowd cheered for the golden champion, a forbidden gate opened beneath the tournament floor. KAEEL stepped inside and found an ancient guardian waiting. The guardian attacked with a wave of shadow. KAEEL did not run. He studied the energy, absorbed its pattern, and turned the next strike back. The arena shook. For the first time, the masters stood up. KAEEL had not inherited a power. He had discovered how to evolve one.","scenes":["A grand fantasy tournament arena","A mysterious gate opens beneath the arena","KAEEL faces an ancient shadow guardian","Eclipse energy surrounds the hero","The crowd watches the new champion"]},
{"title":"THE LAST TRIAL","hook":"One final trial stood between KAEEL and the crown. Nobody survived it.","narration":"One final trial stood between KAEEL and the crown. Nobody had survived it. The challenge began inside a floating arena above the clouds. Three elemental guardians attacked together: fire, storm, and gravity. KAEEL was pushed to the edge, but every impact revealed a weakness. He absorbed the rhythm of the storm, redirected the fire, and reversed the gravity field. The guardians combined their power for one final attack. KAEEL raised his hand. An eclipse shield appeared. When the light faded, all three guardians bowed. The trial was over. The real battle was coming.","scenes":["Floating arena above clouds","Three elemental guardians appear","KAEEL dodges fire, storm and gravity","Eclipse shield forms","Guardians bow before KAEEL"]},
{"title":"THE KING'S WARNING","hook":"The king gave KAEEL one warning: never enter the arena after sunset.","narration":"The king gave KAEEL one warning: never enter the arena after sunset. But that night, a signal flashed from the empty stadium. KAEEL entered and found the royal champion frozen in time. A dark figure appeared above the arena and released a wave of blue lightning. KAEEL moved through the frozen moment, broke the time seal, and faced the figure. Their powers collided. The dark figure vanished, leaving a crown made of black light. The king arrived and stepped back in fear. He recognized the crown. It belonged to the first Eclipse Sovereign. And it had chosen KAEEL.","scenes":["Empty royal stadium at sunset","Champion frozen in time","Dark figure releases blue lightning","KAEEL breaks the time seal","A black-light crown chooses KAEEL"]}
]

def gemini_story(i):
    key=os.getenv("GEMINI_API_KEY","").strip()
    if not key:
        print("No GEMINI_API_KEY: using built-in fallback story.")
        return FALLBACKS[i%len(FALLBACKS)]
    prompt=("Write one original 55-75 second English fantasy tournament YouTube Short for KahaniVerse AI. "
    "KAEEL is always the hero; keep identity consistent and do not invent face, hair or outfit specifics. "
    "Roblox-inspired stylized 3D fantasy world, tournament arena, elemental powers, strong 2-second hook, satisfying payoff. "
    "Return ONLY JSON with title, hook, narration, scenes. title <=7 words; narration 100-145 words; scenes exactly 5 short visual descriptions.")
    body={"contents":[{"parts":[{"text":prompt}]}],"generationConfig":{"responseMimeType":"application/json","temperature":0.9}}
    req=urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent?key={key}",data=json.dumps(body).encode(),headers={"Content-Type":"application/json"},method="POST")
    try:
        with urllib.request.urlopen(req,timeout=75) as r: data=json.loads(r.read().decode())
        story=json.loads(data["candidates"][0]["content"]["parts"][0]["text"])
        if len(story.get("scenes",[]))!=5 or not all(k in story for k in ("title","hook","narration")): raise ValueError("Invalid story JSON")
        if not 75<=len(story["narration"].split())<=180: raise ValueError("Narration word count out of range")
        return story
    except Exception as e:
        print(f"Gemini failed for short {i+1}: {type(e).__name__}: {e}; using fallback.")
        return FALLBACKS[i%len(FALLBACKS)]

async def tts(text,path):
    # Edge TTS is a community endpoint and can temporarily disconnect or rate-limit.
    # Retry with increasing delays, then fall back to locally installed eSpeak NG.
    last_error=None
    for attempt in range(4):
        try:
            if path.exists(): path.unlink()
            await edge_tts.Communicate(text,voice=VOICE,rate="-3%",pitch="-4Hz").save(str(path))
            if path.exists() and path.stat().st_size>1500:
                print(f"TTS: generated narration with Edge TTS ({VOICE}).")
                return
            raise RuntimeError("Edge TTS output missing or too small")
        except Exception as exc:
            last_error=exc
            print(f"Edge TTS attempt {attempt+1}/4 failed: {type(exc).__name__}: {exc}")
            if attempt<3:
                await asyncio.sleep(5*(attempt+1))
    print(f"Edge TTS unavailable after retries; switching to local eSpeak NG: {last_error}")
    wav=path.with_suffix(".wav")
    subprocess.run(["espeak-ng","-v","en-us","-s","148","-p","38","-w",str(wav),text],check=True)
    subprocess.run(["ffmpeg","-y","-i",str(wav),"-codec:a","libmp3lame","-q:a","3",str(path)],check=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    wav.unlink(missing_ok=True)
    if not path.exists() or path.stat().st_size<1500:
        raise RuntimeError("Both Edge TTS and local eSpeak NG failed to create usable narration audio")
    print("TTS: generated narration with local eSpeak NG fallback (voice quality is more robotic).")

def cmd(args): subprocess.run(args,check=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
def ass_time(t):
    cs=int(t*100); h,cs=divmod(cs,360000); m,cs=divmod(cs,6000); s,cs=divmod(cs,100)
    return f"{h}:{m:02}:{s:02}.{cs:02}"

def make_captions(text,duration,path):
    sentences=[s.strip() for s in re.split(r"(?<=[.!?])\s+",text) if s.strip()]
    weights=[max(1,len(s)) for s in sentences]; total=sum(weights); pos=0
    header="""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Center,DejaVu Sans,66,&H00FFFFFF,&H0000FFFF,&H00101018,&H88000000,-1,0,0,0,100,100,0,0,1,5,2,5,80,80,0,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    events=[]
    for s,w in zip(sentences,weights):
        span=duration*w/total
        cap=r"{\fad(130,100)}"+r"\N".join(textwrap.wrap(s,28))
        events.append(f"Dialogue: 0,{ass_time(pos)},{ass_time(min(duration,pos+span))},Center,,0,0,0,,{cap}")
        pos+=span
    path.write_text(header+"\n".join(events)+"\n",encoding="utf-8")

def fallback_bg(path,seed,scenes):
    random.seed(seed); im=Image.new("RGB",(W,H)); p=im.load()
    for y in range(H):
        for x in range(W):
            g=max(0,1-(((x-W*.5)/900)**2+((y-H*.42)/1300)**2)**.5)
            p[x,y]=(int(5+34*g),int(5+18*g),int(15+52*g))
    d=ImageDraw.Draw(im,"RGBA")
    for r in range(180,1000,170): d.ellipse((W//2-r,720-r,W//2+r,720+r),outline=(150,105,255,35),width=5)
    for _ in range(180):
        x,y=random.randrange(W),random.randrange(H); r=random.choice((2,3,4,5))
        d.ellipse((x-r,y-r,x+r,y+r),fill=(255,175,85,random.randrange(35,145)))
    d.rounded_rectangle((60,140,1020,390),radius=30,fill=(4,4,14,170),outline=(190,150,255,110),width=3)
    d.text((100,185),"KAEEL | KAHANIVERSE",fill=(255,218,150,255))
    for j,line in enumerate(scenes[:2]): d.text((100,260+j*45),line[:52],fill=(245,245,255,230))
    im.filter(ImageFilter.GaussianBlur(.3)).save(path,quality=93)

def render(story,i,day):
    work=day/f"work_{i+1:02d}"; work.mkdir(parents=True,exist_ok=True)
    narration=(story["hook"].strip()+" "+story["narration"].strip()).strip()
    voice=work/"voice.mp3"; asyncio.run(tts(narration,voice))
    probe=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","default=noprint_wrappers=1:nokey=1",str(voice)],check=True,capture_output=True,text=True)
    duration=float(probe.stdout.strip()); ass=work/"captions.ass"; make_captions(narration,duration,ass)
    clips=sorted(BG.glob("*.mp4")); stills=sorted(list(BG.glob("*.jpg"))+list(BG.glob("*.png")))
    safe=re.sub(r"[^A-Za-z0-9]+","_",story["title"]).strip("_")[:36]
    out=day/f"KahaniVerse_{i+1:02d}_{safe}.mp4"
    segment_len=duration/5
    segments=[]; notes=[]
    for j,scene in enumerate(story["scenes"]):
        seg=work/f"scene_{j+1:02d}.mp4"
        if clips:
            source=clips[(i+j)%len(clips)]
            vf=f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS}"
            cmd(["ffmpeg","-y","-stream_loop","-1","-i",str(source),"-t",str(segment_len),"-vf",vf,"-an","-c:v","libx264","-preset","veryfast","-crf","22","-pix_fmt","yuv420p","-r",str(FPS),str(seg)])
            notes.append(f"Scene {j+1}: animated clip {source.name}")
        else:
            still=work/f"scene_{j+1:02d}.jpg"
            if stills:
                source=stills[(i+j)%len(stills)]
                Image.open(source).convert("RGB").resize((W,H)).save(still)
                notes.append(f"Scene {j+1}: still background {source.name} with slow camera motion")
            else:
                fallback_bg(still,i*10+j+datetime.now().day,[scene])
                notes.append(f"Scene {j+1}: procedural fantasy card; not 3D character animation")
            vf=f"scale={W}:{H},zoompan=z='min(zoom+0.0008,1.12)':d=1:s={W}x{H}:fps={FPS}"
            cmd(["ffmpeg","-y","-loop","1","-i",str(still),"-t",str(segment_len),"-vf",vf,"-an","-c:v","libx264","-preset","veryfast","-crf","22","-pix_fmt","yuv420p","-r",str(FPS),str(seg)])
        segments.append(seg)
    concat=work/"visuals.txt"
    concat.write_text("".join(f"file '{p.resolve().as_posix()}'\n" for p in segments),encoding="utf-8")
    visual_track=work/"visual_track.mp4"
    cmd(["ffmpeg","-y","-f","concat","-safe","0","-i",str(concat),"-c","copy",str(visual_track)])
    vf=f"subtitles={ass.as_posix()}"
    cmd(["ffmpeg","-y","-i",str(visual_track),"-i",str(voice),"-vf",vf,"-map","0:v:0","-map","1:a:0","-t",str(duration),"-r",str(FPS),"-c:v","libx264","-preset","veryfast","-crf","22","-pix_fmt","yuv420p","-c:a","aac","-b:a","160k","-movflags","+faststart",str(out)])
    (work/"story.json").write_text(json.dumps(story,ensure_ascii=False,indent=2),encoding="utf-8")
    (work/"visual-note.txt").write_text("\n".join(notes)+"\n",encoding="utf-8")
    print(f"Created {out} | {duration:.1f}s | five visual segments")
    return out

def main():
    p=argparse.ArgumentParser(); p.add_argument("--count",type=int,default=3); a=p.parse_args()
    if not 1<=a.count<=3: raise ValueError("count must be 1..3")
    date=datetime.now(ZoneInfo("Asia/Kolkata")).strftime("%Y-%m-%d")
    day=OUT/date; day.mkdir(parents=True,exist_ok=True)
    for i in range(a.count): render(gemini_story(i),i,day)
    print(f"SUCCESS: generated {a.count} Shorts in {day}")

if __name__=="__main__": main()
