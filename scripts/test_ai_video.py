import os
import shutil
from pathlib import Path
from gradio_client import Client

OUT = Path("output")
OUT.mkdir(exist_ok=True)
DEST = OUT / "ai-3d-scene-test.mp4"

PROMPT = (
    "A polished Roblox-inspired 3D animated suspense story scene, with unmistakable "
    "blocky toy-like game avatars: square heads, rectangular torsos, simple geometric "
    "arms and legs, smooth plastic-like materials, expressive simple faces. One original "
    "fictional blocky avatar with a dark hoodie and dark trousers walks slowly along "
    "an abandoned Roblox-like railway platform at night. The camera follows from behind "
    "at a medium-wide angle. A second tall dark blocky shadow avatar becomes visible "
    "in the distance under a flickering platform light. The main avatar stops, turns "
    "its square head and upper body toward the shadow, then takes one cautious step "
    "back. Keep the same avatar design, hoodie colour, body proportions and platform "
    "layout throughout the entire shot. Clearly readable continuous character movement, "
    "smooth simple game animation, cinematic suspense lighting, blue moonlight, soft fog, "
    "glowing lamps, detailed stylized 3D game environment, professional animated game "
    "story look, vertical-friendly centered composition, no photorealistic humans, "
    "no realistic skin, no text, no subtitles, no logos, no watermark."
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
    print("Submitting one Roblox-inspired blocky 3D animation test. This uses Hugging Face daily ZeroGPU quota.")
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
