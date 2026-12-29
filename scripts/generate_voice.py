from pathlib import Path
import asyncio
import random
import edge_tts

async def generate_with_retry(text, output_path):
    # Try two Indian English male voices. A temporary Edge TTS disconnect
    # should not fail the entire daily workflow immediately.
    voices = ["en-IN-PrabhatNeural", "en-IN-MadhurNeural"]
    last_error = None

    for voice in voices:
        for attempt in range(1, 4):
            try:
                communicate = edge_tts.Communicate(
                    text,
                    voice=voice,
                    rate="-8%",
                    pitch="-8Hz",
                )
                await communicate.save(str(output_path))
                print(f"Voice generated with {voice}: {output_path}")
                return
            except Exception as exc:
                last_error = exc
                print(
                    f"Voice attempt {attempt}/3 failed for {voice}: "
                    f"{type(exc).__name__}: {exc}"
                )
                if attempt < 3:
                    await asyncio.sleep(5 * attempt + random.randint(0, 3))

    raise RuntimeError(
        "All Edge TTS voice attempts failed. The video was not created. "
        f"Last error: {last_error}"
    )

async def main():
    text_path = Path("output/story.txt")
    if not text_path.exists():
        raise FileNotFoundError("output/story.txt was not created")

    text = text_path.read_text(encoding="utf-8").strip()
    if not text:
        raise ValueError("Story text is empty")

    output = Path("output")
    output.mkdir(exist_ok=True)
    await generate_with_retry(text, output / "voice.mp3")

if __name__ == "__main__":
    asyncio.run(main())
