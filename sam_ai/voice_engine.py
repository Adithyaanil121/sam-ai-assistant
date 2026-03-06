import speech_recognition as sr
import pyttsx3
import keyboard
import time
import json
import os
import tempfile
import wave
import io
from .logger import sys_logger
from .config import Config

# Try to import Whisper (optional but recommended)
try:
    import whisper as whisper_module
    WHISPER_AVAILABLE = True
except ImportError:
    WHISPER_AVAILABLE = False
    sys_logger.log("openai-whisper not installed — falling back to Google STT.", "WARN")

class VoiceEngine:
    def __init__(self):
        self.recognizer = sr.Recognizer()
        # Microphone is initialized per-use in listen()
        self.tts_rate = 170
        self.tts_voice_index = 1  # 0=male, 1=female on Windows
        self._interrupt = False    # Set True to stop current speech
        self.engine = None
        self.is_speaking = False
        self._whisper_model = None  # Lazy-loaded on first use

    def is_busy(self):
        """Return True if currently speaking."""
        return self.is_speaking

    def _init_engine(self):
        """Initialize the TTS engine once."""
        try:
            self.engine = pyttsx3.init()
            self._configure_engine()
        except Exception as e:
            sys_logger.log(f"Failed to initialize TTS engine: {e}", "ERROR")
            self.engine = None

    def _configure_engine(self):
        """Configure voice, rate, and volume."""
        if not self.engine:
            return
        try:
            voices = self.engine.getProperty('voices')
            if len(voices) > self.tts_voice_index:
                self.engine.setProperty('voice', voices[self.tts_voice_index].id)
            elif len(voices) > 0:
                self.engine.setProperty('voice', voices[0].id)
            
            self.engine.setProperty('rate', self.tts_rate)
            self.engine.setProperty('volume', 1.0)
        except Exception as e:
            sys_logger.log(f"Error configuring TTS engine: {e}", "WARN")

    # ── Mode management ─────────────────────────────────────────
    def get_mode(self):
        """Return the current communication mode."""
        return Config.COMMUNICATION_MODE

    def set_mode(self, mode):
        """
        Switch communication mode.
        """
        mode = mode.lower().strip()
        if mode not in ("voice", "text_to_speech", "silent"):
            return
        Config.COMMUNICATION_MODE = mode
        sys_logger.log(f"Communication mode set to: {mode}", "INFO")

    # ── Low-level helpers ───────────────────────────────────────
    def speak(self, text):
        """
        Speaks the given text using a fresh TTS engine instance each time.
        Runs on main thread. Interruptible via Escape key (temporarily disabled).
        """
        if not text:
            return
        
        self._interrupt = False
        sys_logger.log("Speaking...", "DEBUG")

        self.is_speaking = True
        try:
            # Clean up any existing engine (though there shouldn't be one)
            if self.engine:
                try:
                    self.engine.stop()
                    del self.engine
                except Exception:
                    pass
            
            # Reinitialize engine fresh every time
            self.engine = pyttsx3.init()
            self._configure_engine()

            # Temporarily disabled interrupt callback as per instructions
            # def _on_word(name, location, length):
            #     if keyboard.is_pressed('escape'):
            #         self.engine.stop()
            #         self._interrupt = True
            #         print("  [interrupted]")
            # self.engine.connect('started-word', _on_word)

            self.engine.say(text)
            self.engine.runAndWait()
            
            # Clean up immediately
            if self.engine:
                try:
                    self.engine.stop()
                    del self.engine
                except Exception:
                    pass
            self.engine = None
            
            if self._interrupt:
                sys_logger.log("Speech interrupted.", "INFO")

        except RuntimeError as e:
            # Driver loop already started? Try to stop and retry once.
            try:
                if self.engine:
                    self.engine.stop()
                    del self.engine
                self.engine = pyttsx3.init() 
                self._configure_engine()
                self.engine.say(text)
                self.engine.runAndWait()
            except Exception:
                pass
        except Exception as e:
            sys_logger.log(f"TTS Error: {e}", "ERROR")
            self.engine = None
        finally:
            self.is_speaking = False

    def _get_whisper_model(self):
        """Lazy-load the Whisper model (only once)."""
        if self._whisper_model is None and WHISPER_AVAILABLE:
            model_name = Config.WHISPER_MODEL
            sys_logger.log(f"Loading Whisper model '{model_name}'... (first use, may take a moment)", "INFO")
            print(f"  [Loading Whisper '{model_name}' model... please wait]")
            self._whisper_model = whisper_module.load_model(model_name)
            sys_logger.log(f"Whisper model '{model_name}' loaded.", "INFO")
        return self._whisper_model

    def _transcribe_whisper(self, audio):
        """Transcribe audio data using local Whisper model."""
        model = self._get_whisper_model()
        if model is None:
            return None

        # Convert SpeechRecognition AudioData to WAV bytes
        wav_data = audio.get_wav_data()

        # Write to a temp file for Whisper
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
            tmp.write(wav_data)
            tmp_path = tmp.name

        try:
            # Transcribe with Whisper — language="en" forces English
            # condition_on_previous_text=False prevents Whisper from hallucinating loops
            result = model.transcribe(
                tmp_path,
                language="en",
                fp16=False,  # CPU-safe; GPU users can set True
                condition_on_previous_text=False
            )
            text = result.get("text", "").strip()
            return text if text else None
        finally:
            # Clean up temp file
            try:
                os.unlink(tmp_path)
            except OSError:
                pass

    def listen(self):
        """
        Listens to the microphone and returns the text.
        Uses Whisper (local) or Google Speech depending on Config.STT_ENGINE.
        Retries on failed recognition to handle noisy environments.
        """
        use_whisper = (Config.STT_ENGINE == "whisper" and WHISPER_AVAILABLE)
        max_retries = Config.VOICE_MAX_RETRIES
        
        for attempt in range(1, max_retries + 1):
            # Create microphone instance fresh every attempt
            with sr.Microphone() as source:
                if attempt == 1:
                    engine_label = "Whisper" if use_whisper else "Google"
                    print(f"  [Listening... ({engine_label})]")
                else:
                    print(f"  [Didn't catch that, try again... (attempt {attempt}/{max_retries})]")
                sys_logger.log(f"Listening (attempt {attempt}/{max_retries})...", "DEBUG")
                
                # Calibrate for ambient noise — longer duration for noisy rooms
                self.recognizer.adjust_for_ambient_noise(
                    source, duration=Config.VOICE_AMBIENT_DURATION
                )
                
                # Fixed energy threshold — prevents false triggers from sustained noise
                self.recognizer.energy_threshold = Config.VOICE_ENERGY_THRESHOLD
                self.recognizer.dynamic_energy_threshold = False
                self.recognizer.pause_threshold = Config.VOICE_PAUSE_THRESHOLD
                
                try:
                    audio = self.recognizer.listen(
                        source,
                        timeout=Config.VOICE_LISTEN_TIMEOUT,
                        phrase_time_limit=Config.VOICE_PHRASE_TIME_LIMIT,
                    )
                    sys_logger.log("Recognizing...", "DEBUG")
                    
                    # Transcribe using selected engine
                    if use_whisper:
                        text = self._transcribe_whisper(audio)
                        if text is None:
                            raise sr.UnknownValueError()
                    else:
                        text = self.recognizer.recognize_google(audio, language="en-IN")
                    
                    sys_logger.log(f"User (Voice): {text}")
                    
                    # Add delay to allow audio driver to switch back
                    time.sleep(0.4)
                    
                    return text.lower()
                except sr.WaitTimeoutError:
                    sys_logger.log("Listen timed out — no speech detected.", "DEBUG")
                    return None
                except sr.UnknownValueError:
                    # Speech detected but not understood — retry if attempts remain
                    sys_logger.log(
                        f"Could not understand audio (attempt {attempt}/{max_retries}).",
                        "WARN",
                    )
                    if attempt < max_retries:
                        continue  # Try again
                    return None
                except sr.RequestError as e:
                    sys_logger.log(f"Could not request results; {e}", "ERROR")
                    return None
                except json.JSONDecodeError:
                    sys_logger.log(
                        "Google Speech Recognition returned invalid JSON. Network or API issue.",
                        "WARN",
                    )
                    return None
                except Exception as e:
                    sys_logger.log(f"Listen Error: {e}", "ERROR")
                    return None
        
        return None

    # ── Mode-aware public API ───────────────────────────────────
    def get_input(self):
        """
        Get user input based on the current communication mode.
        """
        mode = Config.COMMUNICATION_MODE

        if mode == "voice":
            return self.listen()
        else:
            try:
                text = input("You: ").strip()
                if text:
                    sys_logger.log(f"User (Text): {text}")
                    return text.lower()
                return None
            except EOFError:
                return None

    def respond(self, text):
        """
        Deliver Sam's response.
        """
        if not text:
            return

        mode = Config.COMMUNICATION_MODE

        # Always show text
        print(f"\n  Sam: {text}\n")

        if mode in ("voice", "text_to_speech"):
            self.speak(text)

voice = VoiceEngine()
