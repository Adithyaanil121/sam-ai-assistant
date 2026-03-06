import pyttsx3
import sys

print("Testing TTS initialization...")
try:
    engine = pyttsx3.init()
    print("Engine initialized.")
    
    voices = engine.getProperty('voices')
    print(f"Number of voices: {len(voices)}")
    for i, voice in enumerate(voices):
        print(f"Voice {i}: {voice.name}")

    engine.setProperty('rate', 150)
    engine.setProperty('volume', 1.0)
    
    # Try default voice
    print("Speaking with default voice...")
    engine.say("This is the default voice.")
    engine.runAndWait()
    
    # Try second voice if available
    if len(voices) > 1:
        print("Switching to second voice...")
        engine.setProperty('voice', voices[1].id)
        engine.say("This is the second voice.")
        engine.runAndWait()
        
    print("TTS Test complete.")
except Exception as e:
    print(f"TTS Test Failed: {e}")
    sys.exit(1)
