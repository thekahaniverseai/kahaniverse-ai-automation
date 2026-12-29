import os
import shutil
from pathlib import Path
from gradio_client import Client

OUT = Path("output")
OUT.mkdir(exist_ok=True)
DEST = OUT / "ai-3d-scene-test.mp4"

# Original scene direction based on the user's reference:
# polished stylized 3D game-cinematic animation, expressive character,
# detailed fantasy environment, warm dramatic lighting and bold readable action.
PROMPT = (
    "Create a short, polished, fully 3D animated fantasy game-cinematic scene. "
    "Show one original, stylized cartoon 3D fantasy warrior boss character standing "
    "inside a richly detailed medieval stone castle hall. The character has a large "
    "expressive face, a strong readable silhouette, ornate dark metallic armor with "
    "gold trim, a dramatic shoulder cape and two curved decorative horns on the helmet. "
    "This must look like a high-quality 3D video game cinematic, with smooth sculpted "
    "materials, appealing proportions, detailed textures and expressive facial animation, "
    "not a real human and not a 2D illustration. The character slowly raises its head, "
    "smiles confidently, then turns slightly toward the camera while the camera makes "
    "a gentle cinematic push-in. Subtle natural body movement, blinking, small armor "
    "movement and atmospheric particles. Castle stone walls, warm torchlight, soft "
    "purple and amber cinematic lighting, depth of field and rich environmental detail. "
    "Keep the same character identity, armor, horns, face and proportions throughout "
    "the entire shot. Center the character for a vertical social video crop. "
    "No captions, no text, no logos, no watermark, no scene cuts."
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
    print("Submitting one original 3D fantasy game-cinematic style test.")
    result = client.predict(PROMPT, api_name="/generate_video")
    video_path = locate_video(result)
    if not video_path:
        raise RuntimeError(f"The Space returned an unexpected video result: {result!r}")
    shutil.copy2(video_path, DEST)
    size_mb = DEST.stat().st_size / (1024 * 1024)
    if size_mb < 0.05:
        raise RuntimeError("The generated MP4 is unexpectedly small.")
    print(f"SUCCESS: saved generated moving video to {DEST} ({size_mb:.2f} MB)")
    print("This is an actual AI-generated moving video clip, not a still-image slideshow.")

if __name__ == "__main__":
    main()
