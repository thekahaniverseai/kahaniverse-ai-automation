from pathlib import Path
import asyncio
import edge_tts

async def main():
    text_path = Path("output/story.txt")
    if not text_path.exists():
        raise FileNotFoundError("output/story.txt was not created")

    text = text_path.read_text(encoding="utf-8").strip()
    if not text:
        raise ValueError("Story text is empty")

    output = Path("output")
    output.mkdir(exist_ok=True)

    # Indian male neural voice. Slightly slower and lower-pitched for suspense.
    communicate = edge_tts.Communicate(
        text,
        voice="en-IN-PrabhatNeural",
        rate="-8%",
        pitch="-8Hz",
    )
    await communicate.save(str(output / "voice.mp3"))
    print("Voice generated: output/voice.mp3")

if __name__ == "__main__":
    asyncio.run(main())
