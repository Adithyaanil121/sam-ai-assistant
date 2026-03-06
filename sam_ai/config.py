import os

class Config:
    # Model Configuration
    LIGHT_MODEL = "llama3.2:3b"  # Fast model for casual chat
    POWER_MODEL = "llama3"       # Powerful model for coding/analysis
    VISION_MODEL = "llava"       # Vision model for screen analysis
    ONLINE_MODEL = "gpt-3.5-turbo"  # Placeholder if we add API later

    # Paths
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    LOG_DIR = os.path.join(BASE_DIR, "logs")
    SCREENSHOTS_DIR = os.path.join(LOG_DIR, "screenshots")
    MEMORY_FILE = os.path.join(BASE_DIR, "memory", "conversation_history.json")
    USER_PROFILE_FILE = os.path.join(BASE_DIR, "memory", "user_profile.json")
    VISUAL_MEMORY_FILE = os.path.join(BASE_DIR, "memory", "visual_observations.json")
    LEARNED_DOCS_FILE = os.path.join(BASE_DIR, "memory", "learned_documents.json")
    GITHUB_REPOS_DIR = os.path.join(BASE_DIR, "repos")  # Where cloned repos are stored

    # Audio
    WAKE_WORD = "sam"
    VOICE_ID = 0 # Index of the voice to use (pyttsx3)
    
    # Voice Recognition (noise handling)
    STT_ENGINE = "whisper"            # "whisper" (local, accurate) or "google" (cloud, fast)
    WHISPER_MODEL = "small"            # tiny / base / small / medium (bigger = more accurate + slower)
    VOICE_ENERGY_THRESHOLD = 800      # Min energy to treat as speech (higher = ignores more noise)
    VOICE_AMBIENT_DURATION = 1.5      # Seconds to calibrate ambient noise
    VOICE_PAUSE_THRESHOLD = 1.2       # Seconds of silence before phrase is considered complete
    VOICE_LISTEN_TIMEOUT = 5          # Seconds to wait for speech before timing out
    VOICE_PHRASE_TIME_LIMIT = 20      # Max seconds for a single phrase
    VOICE_MAX_RETRIES = 2             # How many times to retry on failed recognition
    
    # Behavior
    ONLINE_MODE = False # Default starts offline, switches if needed/requested
    MONITORING_ENABLED = True
    VISION_ENABLED = False  # Automatic screen analysis OFF by default (uses llava, hogs GPU)
    VISION_INTERVAL = 60   # Seconds between auto-analyses IF enabled
    
    # Communication Mode: "voice" (mic→speaker), "text_to_speech" (keyboard→speaker), "silent" (keyboard→text)
    # Communication Mode: "voice" (mic→speaker), "text_to_speech" (keyboard→speaker), "silent" (keyboard→text)
    COMMUNICATION_MODE = "voice"
    
    # Personality
    HUMOR_LEVEL = 0.8  # 0.0 to 1.0
    HONESTY_LEVEL = 1.0 # 0.0 to 1.0
    
    @staticmethod
    def setup_dirs():
        os.makedirs(Config.LOG_DIR, exist_ok=True)
        os.makedirs(Config.SCREENSHOTS_DIR, exist_ok=True)
        os.makedirs(os.path.dirname(Config.MEMORY_FILE), exist_ok=True)
        os.makedirs(Config.GITHUB_REPOS_DIR, exist_ok=True)

# Initialize directories on import
Config.setup_dirs()
