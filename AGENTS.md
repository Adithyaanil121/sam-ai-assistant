# AGENTS.md

This file provides guidance to WARP (warp.dev) when working with code in this repository.

## Project Overview

**Sam AI** is a local Windows AI assistant powered by Ollama. It features voice interaction, screen awareness via vision models, web search integration, and GitHub repo analysis.

## Build & Run Commands

```powershell
# Run Sam AI (from project root)
python -m sam_ai.main

# Or use the batch file
.\run_sam.bat

# Install dependencies
pip install -r sam_ai/requirements.txt
```

### External Requirements

Ollama must be running with these models pulled:
```powershell
ollama pull llama3.2:3b   # Light model (casual chat)
ollama pull llama3        # Power model (coding/analysis)
ollama pull llava         # Vision model (screen reading)
```

## Architecture

The `sam_ai/` package has 8 core modules:

- **main.py** — Entry point. Runs main loop with greeting, 3-second voice delay, keyboard shortcuts (Q to quit)
- **brain.py** — Command router and LLM interaction. Handles mode switching, screen reading, GitHub cloning, web search, auto model selection based on keywords
- **voice_engine.py** — Voice I/O with 3 communication modes. Uses `SpeechRecognition` (Google) for input, `pyttsx3` for TTS. Creates fresh TTS engine per speak call to avoid Windows COM bugs
- **config.py** — All settings as class variables. Three independent mode axes (connection, communication, model)
- **memory.py** — JSON-file persistence for conversation history, user profile, visual observations, learned documents
- **eyes.py** — Screen monitoring thread. Takes screenshots, analyzes via llava vision model
- **psychology.py** — Psychology knowledge base (MBTI, Big 5, Enneagram) and dual persona logic (Butler vs Companion)
- **mcp_client.py** — TestSprite MCP integration for automated testing workflows

### Mode System (Three Independent Axes)

1. **Connection Mode** (default: offline)
   - Offline: Local Ollama only
   - Online: DuckDuckGo search + Ollama

2. **Communication Mode** (default: voice)
   - Voice: Mic input → Speaker output
   - Text-to-Speech: Keyboard → Speaker
   - Silent: Keyboard → Text only

3. **Model Mode** (auto-selected)
   - Light (`llama3.2:3b`): Casual chat
   - Power (`llama3`): Coding, analysis, search, GitHub
   - Vision (`llava`): Screen analysis (triggered by screen commands)

### Data Storage

All persistent data lives in `sam_ai/memory/`:
- `conversation_history.json` — Chat history
- `user_profile.json` — User preferences
- `visual_observations.json` — Screen analysis results
- `therapy_sessions.json` — Deep memory journaling
- `learned_documents.json` — Cloned repos and screen-learned content

## Constraints

When modifying Sam AI:
- Preserve the 8-module structure
- Maintain the three independent mode axes
- Keep Ollama-based local inference approach
- Keep the persistent JSON memory system
- Keep the pyttsx3 + SpeechRecognition voice stack
- The mode-aware system prompt in brain.py is critical for persona behavior
