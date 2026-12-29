from pathlib import Path
import asyncio
import random
import edge_tts

# Consistent, lower-pitched Hindi male narration for the channel.
# Keep this voice identity and tuning stable between episodes.
VOICE = "hi-IN-MadhurNeural"
RATE = "-8%"
PITCH = "-12Hz"

async def generate_with_retry(text, output_path):
    last_error = None
    for attempt in range(1, 6):
        try:
            communicate = edge_tts.Communicate(
                text,
                voice=VOICE,
                rate=RATE,
                pitch=PITCH,
                volume="+0%",
            )
            await communicate.save(str(output_path))
            if not output_path.exists() or output_path.stat().st_size < 1024:
                raise RuntimeError("TTS output is missing or unexpectedly small")
            print(
                f"Voice generated: {VOICE}, rate={RATE}, pitch={PITCH}: "
                f"{output_path}"
            )
            return
        except Exception as exc:
            last_error = exc
            print(
                f"Voice attempt {attempt}/5 failed for {VOICE}: "
                f"{type(exc).__name__}: {exc}"
            )
            if attempt < 5:
                await asyncio.sleep(5 * attempt + random.randint(0, 3))

    raise RuntimeError(
        f"All attempts failed for the consistent Hindi male voice {VOICE}. "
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
