# SAM AI Assistant

## Overview

`sam-ai-assistant` is a personal AI companion that can understand voice or text input, route commands through a brain module, and execute a variety of capabilities such as OS control, screen vision, web search, GitHub integration, and memory management. It leverages a local LLM (Ollama) for processing and provides responses via voice or text.

## Architecture Flow

```
User Input
   ↓
Voice / Text Interface
   ↓
Command Router (Brain)
   ↓
Mode System
   ↓
Capability Modules
   ├── OS Control
   ├── Screen Vision
   ├── Web Search
   ├── GitHub Integration
   └── Memory System
   ↓
LLM Processing (Ollama)
   ↓
Response Output (Voice/Text)
```

## Features
- Voice and text interaction
- Modular capability system
- Local LLM inference with Ollama
- Memory persistence across sessions
- GitHub integration for repository management

## Project Structure
```
sam-ai-assistant
│
├── README.md
├── requirements.txt
├── run_sam.bat
│
├── sam_ai
│   ├── main.py
│   ├── brain.py
│   ├── config.py
│   │
│   ├── modules
│   │   ├── voice_engine.py
│   │   ├── os_control.py
│   │   ├── memory.py
│   │   ├── eyes.py
│   │   └── psychology.py
│   │
│   ├── memory
│   │   ├── conversation.json
│   │   └── therapy_sessions.json
│   │
│   ├── logs
│   │
│   └── repos
│
├── assets
│   ├── demo.gif
│   └── architecture.png
│
└── docs
    └── architecture.md
```

## Installation
```bash
# Clone the repository (once it is pushed)
git clone https://github.com/Adithyaanil121/sam-ai-assistant.git
cd sam-ai-assistant

# Create a virtual environment
python -m venv venv
source venv/bin/activate  # on Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

## Usage
```bash
# Run the assistant
python -m sam_ai.main
```

## License
MIT License
