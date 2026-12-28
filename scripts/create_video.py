from pathlib import Path
import subprocess
import textwrap

OUT = Path("output")
AUDIO = OUT / "voice.mp3"
STORY = OUT / "story.txt"
BG = OUT / "background.png"
SRT = OUT / "captions.srt"
VIDEO = OUT / "kahaniverse-short.mp4"

def run(command):
    subprocess.run(command, check=True)

def make_background():
    from PIL import Image, ImageDraw, ImageFilter
    w, h = 1080, 1920
    img = Image.new("RGB", (w, h))
    px = img.load()
    for y in range(h):
        for x in range(w):
            glow = max(0, 1 - (((x - 820) / 850) ** 2 + ((y - 380) / 900) ** 2) ** 0.5)
            px[x, y] = (
                int(5 + 28 * glow),
                int(3 + 5 * glow),
                int(18 + 65 * glow),
            )
    draw = ImageDraw.Draw(img, "RGBA")
    for r in range(180, 900, 150):
        draw.ellipse((540-r, 720-r, 540+r, 720+r), outline=(150, 55, 255, 35), width=3)
    img = img.filter(ImageFilter.GaussianBlur(1))
    img.save(BG)

def timestamp(seconds):
    ms = int(seconds * 1000)
    hh, ms = divmod(ms, 3600000)
    mm, ms = divmod(ms, 60000)
    ss, ms = divmod(ms, 1000)
    return f"{hh:02}:{mm:02}:{ss:02},{ms:03}"

def make_captions(lines, duration):
    usable = [line.strip() for line in lines if line.strip()]
    if not usable:
        raise ValueError("Story is empty")
    weights = [max(1, len(line)) for line in usable]
    total = sum(weights)
    cursor = 0.0
    entries = []
    for line, weight in zip(usable, weights):
        span = duration * weight / total
        wrapped = "\\N".join(textwrap.wrap(line, width=34))
        entries.append(
            f"{len(entries)+1}\n{timestamp(cursor)} --> {timestamp(cursor+span)}\n{wrapped}\n"
        )
        cursor += span
    SRT.write_text("\n".join(entries), encoding="utf-8")

def main():
    if not AUDIO.exists() or not STORY.exists():
        raise FileNotFoundError("Run story and voice generation before video generation")

    OUT.mkdir(exist_ok=True)
    make_background()

    probe = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", str(AUDIO)],
        check=True, capture_output=True, text=True
    )
    duration = float(probe.stdout.strip())
    lines = STORY.read_text(encoding="utf-8").splitlines()
    make_captions(lines, duration)

    run([
        "ffmpeg", "-y",
        "-loop", "1", "-framerate", "30", "-i", str(BG),
        "-i", str(AUDIO),
        "-vf", f"subtitles={SRT}:force_style='FontName=DejaVu Sans,FontSize=18,PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,BorderStyle=1,Outline=2,Shadow=1,Alignment=2,MarginV=250'",
        "-c:v", "libx264", "-tune", "stillimage",
        "-c:a", "aac", "-b:a", "192k",
        "-pix_fmt", "yuv420p", "-shortest",
        "-movflags", "+faststart", str(VIDEO)
    ])
    print(f"Video created: {VIDEO} ({duration:.1f} seconds)")

if __name__ == "__main__":
    main()
