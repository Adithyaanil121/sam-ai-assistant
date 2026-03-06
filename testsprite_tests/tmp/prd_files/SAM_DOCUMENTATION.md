# Sam AI — Complete Documentation

## Overview

Sam is a local AI assistant that runs on Windows, powered by **Ollama** (local LLMs). Sam operates as a conversational butler-like companion with voice interaction, screen awareness, internet search, and GitHub integration.

**Architecture:** Python package (`sam_ai/`) with 7 modules:

| Module | Purpose |
|--------|---------|
| `main.py` | Entry point, main loop, greeting |
| `brain.py` | Command processing, LLM interaction, web search, GitHub ops |
| `voice_engine.py` | Speech recognition (Google), TTS (pyttsx3), mode-aware I/O |
| `config.py` | All settings: models, paths, mode defaults |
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

**Model auto-selection:** Power model activates automatically when the user's message contains coding keywords (code, debug, python, etc.), analysis keywords (analyze, explain, summarize, etc.), or internet/GitHub keywords (search, clone, repo, etc.). Light model is used for all other casual conversation.

---

## Commands Reference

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

1. **3-second thinking delay** in voice mode — gives the user time to finish speaking before Sam processes
2. **Speech interruption** — (Currently Disabled) Press `Escape` at any time to stop Sam mid-sentence
3. **Mode suggestions** — Sam is aware of all its modes and will suggest switching when relevant (e.g., "want me to go online for that?")
4. **Console text always shown** — In all modes, Sam's response text is printed to console
5. **Fresh TTS engine** — A new pyttsx3 engine is created per speak call to avoid Windows COM bugs
6. **Visual monitoring** — Screen analysis is **manual-only by default** (to save GPU). Say "check my screen" to trigger it. (Can be enabled for background monitoring in `config.py`)
7. **Persistent memory** — Conversations, observations, learned docs saved to JSON files in `sam_ai/memory/`
8. **Dual Persona (Butler + Companion)** — Automatically switches between efficient tool usage and empathetic support based on context. Uses psychology knowledge (MBTI, Enneagram) to deepen conversations.
9. **Autonomous Distress Override** — Sam analyzes sentiment of every message. If you are distressed/anxious, it instantly switches to "Empathetic Companion" mode (Humor=0, high empathy) regardless of the previous mode.
10. **Deep Memory (Journaling)** — Meaningful, emotional conversations are automatically detected and saved to `memory/therapy_sessions.json` for long-term recall.
11. **Proactive Health Check** — If Sam is active for 4 hours without user interaction, it politely suggests a hydration break (only if not busy speaking).

---

## Dependencies

```
SpeechRecognition    — Google Speech-to-Text
pyttsx3              — Text-to-Speech (Windows SAPI5)
ollama               — Local LLM inference
pillow               — Screenshot capture
psutil               — System monitoring
ddgs                 — Web search in online mode (duckduckgo-search >= 4.0)
pyaudio              — Microphone access
langchain            — (available for future use)
colorama             — Colored console output
keyboard             — Hotkey detection (Q quit)
```

**External requirement:** Ollama must be running with models pulled:
- `ollama pull llama3.2:3b` (light model)
- `ollama pull llama3` (power model)
- `ollama pull llava` (vision model)

---

## File Structure

```
c:\Users\Victus\Desktop\ai\
├── run_sam.bat              # Quick launcher
├── sam_ai/
│   ├── main.py              # Entry point & main loop
│   ├── brain.py             # LLM interaction, commands, search
│   ├── voice_engine.py      # Voice I/O with mode support
│   ├── config.py            # All configuration
│   ├── memory.py            # Persistent memory system
│   ├── eyes.py              # Screen monitoring & vision
│   ├── psychology.py        # Psychology & persona logic
│   ├── logger.py            # Logging (file + console)
│   ├── requirements.txt     # Python dependencies
│   ├── memory/              # JSON data files
│   │   ├── conversation_history.json
│   │   ├── user_profile.json
│   │   ├── visual_observations.json
│   │   └── learned_documents.json
│   ├── repos/               # Cloned GitHub repos
│   └── logs/                # Log files + screenshots
└── SAM_DOCUMENTATION.md     # This file
```

---

## Configuration Reference (config.py)

| Setting | Default | Description |
|---------|---------|-------------|
| `LIGHT_MODEL` | `"llama3.2:3b"` | Fast model for chat |
| `POWER_MODEL` | `"llama3"` | Powerful model for analysis |
| `VISION_MODEL` | `"llava"` | Vision model for screen reading |
| `ONLINE_MODE` | `False` | Internet search enabled |
| `COMMUNICATION_MODE` | `"voice"` | Voice/text_to_speech/silent |
| `HUMOR_LEVEL` | `0.6` | Personality slider (0.0 = serious, 1.0 = witty) |
| `HONESTY_LEVEL` | `0.9` | Personality slider (0.0 = diplomatic, 1.0 = brutal) |
| `TTS_ENGINE` | `"pyttsx3"` | Text-to-Speech engine selection |
| `MONITORING_ENABLED` | `True` | Background screen monitoring |
| `VISION_ENABLED` | `False` | periodic screen analysis (saves GPU when False) |
| `VISION_INTERVAL` | `60` | Seconds between analyses |
| `WAKE_WORD` | `"sam"` | (Reserved for future use) |

---

## Continuation Prompt for Future Agents

Use this prompt when continuing development of Sam AI with another agent:

---

> **Project:** Sam AI — a local Windows AI assistant powered by Ollama.
> 
> **Location:** `c:\Users\Victus\Desktop\ai\sam_ai\` (run with `python -m sam_ai.main` from parent dir)
> 
> **Architecture:** 7-module Python package:
> - `main.py` — Entry point, main loop with greeting, 3s voice delay, keyboard shortcuts
> - `brain.py` — Command router + Ollama LLM interaction. Handles: mode switching (online/offline, voice/text/silent, light/power model), screen reading via eyes module, GitHub repo cloning + analysis, DuckDuckGo web search in online mode, system clock injection, mode-aware system prompts
> - `voice_engine.py` — Input/output with 3 communication modes. Uses SpeechRecognition (Google) for mic input, pyttsx3 for TTS. Fresh engine per speak call. Speech interruption currently disabled.
> - `config.py` — All settings as class variables. Three independent mode axes.
> - `memory.py` — JSON-file persistence for: conversation history, user profile, visual observations, learned documents
> - `eyes.py` — Background screen monitoring thread. Takes screenshots, analyzes via llava vision model, stores observations in memory.
> - `psychology.py` — Psychology knowledge base (MBTI, Big 5, Enneagram) and "Dual Persona" logic (Butler vs Companion modes).
> 
> **Current capabilities:** Voice/text/silent communication, online/offline search, auto model switching (light for chat, power for analysis), screen reading (read-only), GitHub repo clone + learn, system time awareness, speech interruption (currently disabled), persistent memory across sessions, **Psychology Knowledge**, **Autonomous Distress Override**, **Deep Memory**, **Proactive Health Checks**.
> 
> **DO NOT change:**
> - The module structure (6 files + config)
> - The three independent mode axes (connection, communication, model)
> - The Ollama-based local inference approach
> - The persistent JSON memory system
> - The pyttsx3 + SpeechRecognition voice stack
> - The mode-aware system prompt in brain.py
> 
> **Dependencies:** SpeechRecognition, pyttsx3, ollama, pillow, psutil, ddgs, pyaudio, keyboard, colorama
> 
> **Ollama models required:** llama3.2:3b (light), llama3 (power), llava (vision)

---
