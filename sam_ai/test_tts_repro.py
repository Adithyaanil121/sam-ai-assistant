from .voice_engine import VoiceEngine
import time

def test_speak():
    print("Subject: TTS Reproduction Test")
    print("Initializing VoiceEngine...")
    try:
        engine = VoiceEngine()
    except Exception as e:
        print(f"Failed to init: {e}")
        return

    print("\n--- Test 1: Multi-line String ---")
    multi_line_text = (
        "This is the first line of the text. "
        "This is the second line, which should also be spoken. "
        "And this is the third line. If you hear this, it works."
    )
    print(f"Speaking: {multi_line_text}")
    engine.speak(multi_line_text)
    
    print("\n--- Test 2: Two separate calls ---")
    print("Speaking: First call.")
    engine.speak("First call.")
    print("Speaking: Second call.")
    engine.speak("Second call.")
    
    print("\nDone.")

if __name__ == "__main__":
    test_speak()
