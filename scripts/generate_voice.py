from pathlib import Path
import asyncio
import random
import edge_tts

# Keep one consistent Hindi male voice for the channel.
VOICE = "hi-IN-MadhurNeural"

async def generate_with_retry(text, output_path):
    last_error = None
    for attempt in range(1, 6):
        try:
            communicate = edge_tts.Communicate(
                text,
                voice=VOICE,
                rate="-6%",
                pitch="-5Hz",
            )
            await communicate.save(str(output_path))
            print(f"Voice generated with {VOICE}: {output_path}")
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
