
import unittest
from unittest.mock import MagicMock, patch
import json
import speech_recognition as sr
import sys
import os

# Add parent directory to path to import sam_ai
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

# We need to make sure we can import sam_ai.  Adjust path if necessary.
# Current file is in c:\Users\Victus\Desktop\ai\sam_ai\tests\repro_listen_error.py
# Root package is likely c:\Users\Victus\Desktop\ai\sam_ai

try:
    from sam_ai.voice_engine import VoiceEngine
except ImportError:
    # Fallback for running as script from sam_ai root
    sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
    from sam_ai.voice_engine import VoiceEngine

class TestVoiceEngineErrorHandling(unittest.TestCase):
    def setUp(self):
        self.engine = VoiceEngine()

    @patch('speech_recognition.Recognizer.listen')
    @patch('speech_recognition.Recognizer.adjust_for_ambient_noise')
    @patch('speech_recognition.Recognizer.recognize_google')
    @patch('speech_recognition.Microphone')
    def test_json_decode_error_handled(self, mock_mic, mock_recognize, mock_adjust, mock_listen):
        # Setup mocks
        mock_listen.return_value = MagicMock() # Return a dummy audio source
        
        # Simulate JSONDecodeError from recognize_google
        mock_recognize.side_effect = json.JSONDecodeError("Expecting value", "", 0)

        print("\n--- Running Test: test_json_decode_error_handled ---")
        
        try:
            # execution
            result = self.engine.listen()
            
            # verification
            print(f"Result from listen(): {result}")
            self.assertIsNone(result, "Expected listen() to return None when JSONDecodeError occurs")
            print("Test Passed: JSONDecodeError was caught and handled gracefully.")
        except Exception as e:
            print(f"Test Failed with exception: {e}")
            import traceback
            traceback.print_exc()
            self.fail(f"Test failed with exception: {e}")

if __name__ == '__main__':
    unittest.main()
