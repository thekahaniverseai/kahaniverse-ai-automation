import os
import shutil
from pathlib import Path
from gradio_client import Client

OUT = Path("output")
OUT.mkdir(exist_ok=True)
DEST = OUT / "ai-3d-scene-test.mp4"

PROMPT = (
    "A high quality stylized 3D animated suspense short film, original fictional "
    "young Indian man wearing a dark hoodie walking slowly through a deserted "
    "Indian railway platform at midnight, thick drifting fog, flickering overhead "
    "lights, a mysterious tall shadow briefly appears far behind him, the man "
    "stops and slowly turns his head in fear, cinematic dramatic lighting, "
    "detailed 3D characters and environment, expressive natural character motion, "
    "smooth continuous animation, subtle camera dolly forward, atmospheric "
    "volumetric lighting, professional animated movie look, no text, no logos."
)

def locate_video(value):
    if isinstance(value, str) and Path(value).is_file():
        return Path(value)
    if isinstance(value, dict):
        for key in ("video", "path", "name"):
            found = locate_video(value.get(key))
            if found:
                return found
    if isinstance(value, (tuple, list)):
        for item in value:
            found = locate_video(item)
            if found:
                return found
    return None

def main():
    token = os.environ.get("HF_TOKEN", "").strip()
    if not token:
        raise RuntimeError("HF_TOKEN is missing. Add it as a GitHub Actions repository secret.")
    print("Connecting to the public Wan 2.2 text-to-video ZeroGPU Space...")
    client = Client("mastaP/wan22-remix-sfw-t2v", token=token, verbose=True)
    print("Submitting one short 3D animation test. This uses Hugging Face daily ZeroGPU quota.")
    result = client.predict(PROMPT, api_name="/generate_video")
    video_path = locate_video(result)
    if not video_path:
        raise RuntimeError(f"The Space returned an unexpected video result: {result!r}")
    shutil.copy2(video_path, DEST)
    size_mb = DEST.stat().st_size / (1024 * 1024)
    if size_mb < 0.05:
        raise RuntimeError("The generated MP4 is unexpectedly small.")
    print(f"SUCCESS: saved generated moving video to {DEST} ({size_mb:.2f} MB)")
    print("This is an actual AI-generated video clip, not a still-image slideshow.")

if __name__ == "__main__":
    main()
