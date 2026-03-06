# Sam AI — Complete Documentation

## Overview

Sam is a local AI assistant that runs on Windows, powered by **Ollama** (local LLMs). Sam operates as a conversational butler-like companion with voice interaction, screen awareness, internet search, GitHub integration, and OS control.

**Architecture:** Python package (`sam_ai/`) with 8 modules:

| Module | Purpose |
|--------|---------|
| `main.py` | Entry point, main loop, greeting |
| `brain.py` | Command processing, LLM interaction, web search, GitHub ops, OS control routing |
| `voice_engine.py` | Speech recognition (Whisper/Google), TTS (pyttsx3), mode-aware I/O |
| `os_control.py` | App management (open, close, minimize) |
| `config.py` | All settings: models, paths, mode defaults, voice thresholds |
| `memory.py` | Conversation history, user profile, visual observations, learned docs |
| `eyes.py` | Screen monitoring, screenshot + vision model analysis |
| `psychology.py` | Psychology knowledge base (MBTI, Big 5, Enneagram) & persona logic |

**Run command:** `python -m sam_ai.main` from the project root (`c:\Users\Victus\Desktop\ai`)

---

## Mode System

Sam has **three independent mode axes** that work in any combination:

### 1. Connection Mode (default: OFFLINE)

| Mode | Behavior | Switch command |
|------|----------|----------------|
| **Offline** | Uses only local Ollama models | "switch to offline mode" / "go offline" |
| **Online** | Searches DuckDuckGo for every query, feeds results to Ollama | "switch to online mode" / "go online" |

### 2. Communication Mode (default: VOICE)

| Mode | User Input | Sam Output | Switch command |
|------|-----------|------------|----------------|
| **Voice** | 🎤 Microphone | 🔊 Speaker + console text | "switch to voice mode" / "voice mode" |
| **Text-to-Speech** | ⌨️ Keyboard | 🔊 Speaker + console text | "switch to text mode" / "type mode" |
| **Silent** | ⌨️ Keyboard | 📝 Console text only | "switch to silent mode" / "mute" / "go silent" |

### 3. Model Mode (default: auto-select)

| Mode | Ollama Model | When used | Switch command |
|------|-------------|-----------|----------------|
| **Light** | `llama3.2:3b` | Casual conversation (auto) | "use light model" / "use fast model" |
| **Power** | `llama3` | Coding, analysis, search, GitHub (auto) | "use power model" / "use heavy model" |
| **Vision** | `llava` | Screen analysis (auto, not user-selectable) | Triggered by screen commands |

---

## Commands Reference

### OS Control
- `"open [app name]"` / `"launch [app name]"` — Open an application (e.g., "open chrome")
- `"close [app name]"` / `"kill [app name]"` — Terminate an application (e.g., "close notepad")
- `"minimize [app name]"` — Minimize a specific application window
- `"minimize everything"` / `"minimize all"` — Minimize all visible windows (Show Desktop)

### Mode Switching
- `"switch to online mode"` / `"go online"` — Enable internet search
- `"switch to offline mode"` / `"go offline"` — Local-only mode
- `"switch to voice mode"` / `"voice mode"` — Mic input, speaker output
- `"switch to text mode"` / `"type mode"` — Keyboard input, speaker output
- `"switch to silent mode"` / `"mute"` / `"go silent"` — Keyboard input, text output
- `"use light model"` / `"use fast model"` — Force fast lightweight model
- `"use power model"` / `"use heavy model"` — Force powerful model

### Screen Reading
- `"read my screen"` / `"check my screen"` / `"screen check"` / `"read mode"` — Analyze current screen (read-only)
- `"what do you see"` / `"look at my screen"` — Describe what's on screen
- `"read this"` / `"learn this"` / `"remember this"` — Learn content from screen and store in memory

### GitHub
- `"clone repo owner/repo"` — Clone, analyze (README + up to 5 source files), and learn
- `"clone github github.com/owner/repo"` — Same with full URL

### System
- `"what time is it"` / date/time questions — Sam reads system clock (injected into every prompt)
- `"stop"` / `"shutdown"` — Shut down Sam
- Press `Q` — Manual exit
- Press `Escape` — Interrupt Sam mid-speech (Currently Disabled)

---

## Key Behaviors

1. **High-Accuracy Voice Input** — Uses local **OpenAI Whisper** STT by default, providing superior accent handling and noise robustness.
2. **OS Automation** — Can open, close, and minimize applications via voice or text commands.
3. **3-second thinking delay** in voice mode — gives the user time to finish speaking before Sam processes.
4. **Speech interruption** — (Currently Disabled) Press `Escape` at any time to stop Sam mid-sentence.
5. **Mode suggestions** — Sam is aware of all its modes and will suggest switching when relevant.
6. **Persistent memory** — Conversations, observations, learned docs saved to JSON files in `sam_ai/memory/`.
7. **Dual Persona (Butler + Companion)** — Automatically switches between efficient tool usage and empathetic support.
8. **Autonomous Distress Override** — Instantly switches to "Empathetic Companion" mode if user distress is detected.
9. **Deep Memory (Journaling)** — Automatically saves meaningful/emotional conversations to `memory/therapy_sessions.json`.
10. **Proactive Health Check** — Suggests hydration breaks after 4 hours of inactivity.

---

## Dependencies

```
SpeechRecognition    — Audio capture wrapper
openai-whisper       — Local Speech-to-Text (High Accuracy)
pyttsx3              — Text-to-Speech (Windows SAPI5)
pywin32              — Window control (minimize/maximize)
rapidfuzz            — Fuzzy string matching (fixes voice typos)
ollama               — Local LLM inference
pillow               — Screenshot capture
psutil               — Process monitoring (OS control)
ddgs                 — Web search in online mode
pyaudio              — Microphone access
colorama             — Colored console output
keyboard             — Hotkey detection
```

**External requirements:** 
1. **Ollama** must be running with models: `llama3.2:3b` (light), `llama3` (power), `llava` (vision).
2. **FFmpeg** must be installed on the system (required by Whisper).

---

## File Structure

```
c:\Users\Victus\Desktop\ai\
├── run_sam.bat              # Quick launcher
├── sam_ai/
│   ├── main.py              # Entry point & main loop
│   ├── brain.py             # LLM/Command routing
│   ├── voice_engine.py      # Voice I/O (Whisper/Google STT)
│   ├── os_control.py        # App management logic
│   ├── config.py            # All configuration
│   ├── memory.py            # Persistent memory system
│   ├── eyes.py              # Screen monitoring & vision
│   ├── psychology.py        # Psychology & persona logic
│   ├── logger.py            # Logging (file + console)
│   ├── requirements.txt     # Python dependencies
│   ├── memory/              # JSON data files
│   ├── repos/               # Cloned GitHub repos
│   └── logs/                # Log files + screenshots
└── SAM_DOCUMENTATION.md     # This file
```

---

## Configuration Reference (config.py)

| Setting | Default | Description |
|---------|---------|-------------|
| `STT_ENGINE` | `"whisper"` | Speech engine (`whisper` or `google`) |
| `WHISPER_MODEL` | `"base"` | Whisper model size (`tiny`/`base`/`small`/`medium`) |
| `VOICE_ENERGY_THRESHOLD`| `800` | Sensitivity to sound (higher = more noise rejection) |
| `VOICE_AMBIENT_DURATION`| `1.5` | Seconds spent learning room noise floor |
| `LIGHT_MODEL` | `"llama3.2:3b"` | Fast model for chat |
| `POWER_MODEL` | `"llama3"` | Powerful model for analysis/coding |
| `HUMOR_LEVEL` | `0.8` | Personality slider (0.0 to 1.0) |
| `MONITORING_ENABLED` | `True` | Background screen monitoring |

---

## Continuation Prompt for Future Agents

Use this prompt when continuing development of Sam AI with another agent:

---

> **Project:** Sam AI — a local Windows AI assistant powered by Ollama.
> 
> **Architecture:** 8-module Python package:
> - `main.py` — Entry point, main loop with greeting, keyboard shortcuts.
> - `brain.py` — Command router + Ollama interaction. Handles: mode switching, screen reading, GitHub, web search, OS control routing.
> - `voice_engine.py` — Input/output. Uses **Whisper (local)** or Google STT for input, pyttsx3 for TTS.
> - `os_control.py` — Handles opening, closing, and minimizing Windows applications via `psutil` and `pywin32`.
> - `config.py` — All settings (STT models, energy thresholds, persona sliders).
> - `memory.py` — JSON persistence (history, profile, observations, learned docs).
> - `eyes.py` — Screen monitoring thread via llava.
> - `psychology.py` — Persona logic and psychology knowledge base.
> 
> **Current capabilities:** High-accuracy Whisper voice input, OS control (open/close/minimize), online/offline search, auto model switching, screen reading, GitHub integration, persistent memory, dual persona logic, distress override.
> 
> **DO NOT change:** The 3-axis mode system, local Ollama approach, or the persistent JSON memory architecture.
> 
> **Ollama models:** llama3.2:3b (light), llama3 (power), llava (vision).

