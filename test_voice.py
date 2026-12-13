
import pyttsx3

print("Initializing Windows voice engine...")

engine = pyttsx3.init("sapi5")

voices = engine.getProperty("voices")

print("\nAvailable Windows voices:")

for index, voice in enumerate(voices):
    print(index, voice.name)

engine.setProperty("rate", 160)
engine.setProperty("volume", 1.0)

engine.say("Hello Akash. Your voice assistant is working.")
engine.runAndWait()

print("\nVoice test completed.")
