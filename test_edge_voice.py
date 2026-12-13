
import asyncio
import edge_tts
from playsound import playsound

# AKASH AI Natural Voice Test

VOICE = "hi-IN-MadhurNeural"
TEXT = "Hello Akash! Main tumhara personal AI assistant hoon. Ab meri awaaz natural hai."

OUTPUT_FILE = "akash_voice.mp3"


async def generate_voice():
    communicate = edge_tts.Communicate(
        TEXT,
        VOICE,
        rate="-5%",
        pitch="+0Hz"
    )

    await communicate.save(OUTPUT_FILE)


def main():
    print("AKASH AI: Natural voice generate ho rahi hai...")

    asyncio.run(generate_voice())

    print("Voice generated successfully!")
    print("Playing voice...")

    playsound(OUTPUT_FILE)

    print("Voice test complete!")


if __name__ == "__main__":
    main()
