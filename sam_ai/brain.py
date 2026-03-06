import ollama
import socket
import subprocess
import os
import re
import glob
import json
from datetime import datetime
from ddgs import DDGS
from .config import Config
from .logger import sys_logger
from .memory import memory
from .eyes import eyes
from .voice_engine import voice
from .psychology import psychology
from .mcp_client import mcp_client
from .os_control import os_control

# Keywords that trigger the power model
POWER_KEYWORDS = [
    # Coding
    "code", "coding", "program", "function", "class", "debug", "error", "bug",
    "python", "javascript", "java", "html", "css", "sql", "api", "script",
    "variable", "loop", "array", "algorithm", "compile", "syntax", "import",
    # Analysis
    "analyze", "analyse", "explain", "understand", "review", "suggest", "improve",
    "optimize", "refactor", "document", "summarize", "summary",
    # Complex tasks
    "help me with", "how do i", "can you write", "create a", "build", "implement",
    "fix", "solve", "calculate", "compare", "difference between",
    # Vision/Document analysis
    "read this", "learn this", "analyze this", "what does this mean",
    # Internet & GitHub (always power model)
    "search", "google", "look up", "find online", "internet",
    "github", "repo", "clone", "repository",
    # Testing
    "test", "testsprite", "prd", "quality", "bug report", "execute tests"
]

class Brain:
    def __init__(self):
        self.current_model = Config.LIGHT_MODEL  # Start with light model

    def select_model(self, user_input):
        """
        Automatically select the appropriate model based on task complexity.
        User can override by saying 'use light model' or 'use power/heavy model'.
        Returns the model name and logs the selection.
        """
        lower_input = user_input.lower()
        
        # Manual override - user explicitly requests a model
        if any(phrase in lower_input for phrase in ["use light model", "use light mode", "use fast model", "light model please"]):
            sys_logger.log("User requested LIGHT model override", "INFO")
            self.current_model = Config.LIGHT_MODEL
            return Config.LIGHT_MODEL
        
        if any(phrase in lower_input for phrase in ["use power model", "use heavy model", "use powerful model", "power model please", "use strong model"]):
            sys_logger.log("User requested POWER model override", "INFO")
            self.current_model = Config.POWER_MODEL
            return Config.POWER_MODEL
        
        # Automatic detection - check if any power keywords are in the input
        for keyword in POWER_KEYWORDS:
            if keyword in lower_input:
                if self.current_model != Config.POWER_MODEL:
                    sys_logger.log(f"Switching to POWER model for: '{keyword}'", "INFO")
                self.current_model = Config.POWER_MODEL
                return Config.POWER_MODEL
        
        # Default to light model for casual chat
        if self.current_model != Config.LIGHT_MODEL:
            sys_logger.log("Switching to LIGHT model for casual chat", "INFO")
        self.current_model = Config.LIGHT_MODEL
        return Config.LIGHT_MODEL

    def is_online(self):
        try:
            socket.create_connection(("8.8.8.8", 53), timeout=3)
            return True
        except OSError:
            return False

    def web_search(self, query, max_results=3):
        """Perform a DuckDuckGo search and return summarized results."""
        try:
            results = DDGS().text(query, max_results=max_results)
            if results:
                summary = "\n".join([f"- {r['title']}: {r['body']}" for r in results])
                sys_logger.log(f"Web search returned {len(results)} results.", "INFO")
                return summary
            else:
                return "No search results found."
        except Exception as e:
            sys_logger.log(f"Web search error: {e}", "ERROR")
            return f"Search failed: {str(e)}"

    def clone_github_repo(self, repo_url):
        """Clone a GitHub repository, analyze its contents, and learn from it."""
        try:
            # Extract repo name from URL
            match = re.search(r'github\.com/([^/]+/[^/\s]+)', repo_url)
            if not match:
                # Try simple format like "owner/repo"
                match = re.match(r'^([^/]+/[^/\s]+)$', repo_url.strip())
                if match:
                    repo_url = f"https://github.com/{match.group(1)}"
                else:
                    return "Invalid GitHub URL. Use format: github.com/owner/repo or owner/repo"
            
            # Clean .git suffix if present
            repo_id = match.group(1).rstrip('.git')
            repo_name = repo_id.replace('/', '_')
            repo_path = os.path.join(Config.GITHUB_REPOS_DIR, repo_name)
            
            # Clone or pull
            if os.path.exists(repo_path):
                subprocess.run(['git', 'pull'], cwd=repo_path, capture_output=True)
                sys_logger.log(f"Updated repo: {repo_name}", "INFO")
            else:
                if not repo_url.startswith("http"):
                    repo_url = f"https://github.com/{repo_id}"
                subprocess.run(['git', 'clone', repo_url, repo_path], capture_output=True)
                sys_logger.log(f"Cloned repo: {repo_name}", "INFO")
            
            # ── Collect content for analysis ──
            collected_content = []

            # 1. Read README
            readme_content = ""
            for readme_name in ['README.md', 'readme.md', 'README.txt', 'README', 'README.rst']:
                readme_path = os.path.join(repo_path, readme_name)
                if os.path.exists(readme_path):
                    with open(readme_path, 'r', encoding='utf-8', errors='ignore') as f:
                        readme_content = f.read()[:5000]
                    collected_content.append(f"=== README ===\n{readme_content}")
                    break

            # 2. Read key source files (first 200 lines each, max 5 files)
            source_extensions = ['*.py', '*.js', '*.ts', '*.java', '*.go', '*.rs', '*.cpp', '*.c', '*.rb']
            source_files = []
            for ext in source_extensions:
                found = glob.glob(os.path.join(repo_path, '**', ext), recursive=True)
                source_files.extend(found)
                if len(source_files) >= 5:
                    break
            
            for src_file in source_files[:5]:
                try:
                    relative = os.path.relpath(src_file, repo_path)
                    with open(src_file, 'r', encoding='utf-8', errors='ignore') as f:
                        lines = f.readlines()[:200]
                    content = ''.join(lines)
                    collected_content.append(f"=== {relative} ===\n{content}")
                except Exception:
                    pass

            # 3. Store everything in memory
            full_content = "\n\n".join(collected_content) if collected_content else "No readable content found."
            memory.add_learned_document(
                title=f"GitHub: {repo_id}",
                content=full_content,
                source_type="github"
            )

            # 4. Summarize what we found
            file_count = len(source_files[:5])
            parts = [f"Successfully cloned {repo_id}."]
            if readme_content:
                parts.append("Read the README.")
            if file_count:
                parts.append(f"Analyzed {file_count} source file(s).")
            parts.append("All content stored in my memory for future reference.")
            
            return " ".join(parts)
                
        except Exception as e:
            sys_logger.log(f"GitHub clone error: {e}", "ERROR")
            return f"Failed to clone repository: {str(e)}"

    def learn_from_screen(self):
        """Capture screen, extract text, and learn from it."""
        try:
            analysis = eyes.look_now()
            if analysis:
                window_title = eyes.get_current_observation().get('window', 'Screen Capture')
                memory.add_learned_document(
                    title=f"Screen: {window_title[:50]}",
                    content=analysis,
                    source_type="screen"
                )
                return f"I've analyzed and learned from what's on your screen. {analysis[:200]}..."
            else:
                return "Couldn't capture your screen. Make sure llava is installed."
        except Exception as e:
            sys_logger.log(f"Learn from screen error: {e}", "ERROR")
            return f"Error learning from screen: {str(e)}"

    def _get_mode_status_text(self):
        """Return a human-readable string describing current mode states."""
        conn = "online" if Config.ONLINE_MODE else "offline"
        comm = voice.get_mode().replace("_", " ")
        return f"Currently {conn} + {comm} mode"

    def _get_mode_awareness_prompt(self):
        """
        Return a system-prompt block that teaches Sam about all its modes
        and instructs it to suggest modes when relevant.
        """
        conn_mode = "ONLINE" if Config.ONLINE_MODE else "OFFLINE"
        comm_mode = voice.get_mode().upper().replace("_", " ")
        model_label = "POWER" if self.current_model == Config.POWER_MODEL else "LIGHT"
        now = datetime.now().strftime("%A, %B %d, %Y at %I:%M %p")

        return (
            f"\n\n--- SYSTEM INFO ---"
            f"\nCurrent date and time: {now}"
            f"\nConnection mode: {conn_mode}  |  Communication mode: {comm_mode}  |  Model: {model_label}"
            f"\n"
            f"\n--- YOUR AVAILABLE MODES ---"
            f"\nConnection modes (user says 'switch to online/offline mode'):"
            f"\n  - OFFLINE (default): Use only local knowledge via Ollama."
            f"\n  - ONLINE: Search the internet via DuckDuckGo for up-to-date info."
            f"\n"
            f"\nCommunication modes (user says 'switch to voice/text/silent mode'):"
            f"\n  - VOICE (default): User speaks via microphone, you speak via speaker."
            f"\n  - TEXT TO SPEECH: User types, you speak via speaker."
            f"\n  - SILENT: User types, you respond as text only (no audio)."
            f"\n"
            f"\nModel modes (user says 'use light/power model'):"
            f"\n  - LIGHT ({Config.LIGHT_MODEL}): Fast, for casual conversation."
            f"\n  - POWER ({Config.POWER_MODEL}): Smart, auto-selected for coding/analysis/search/GitHub."
            f"\n"
            f"\nSpecial commands the user can say:"
            f"\n  - 'read my screen' / 'check my screen' — analyze current screen (read only, no control)"
            f"\n  - 'read this' / 'learn this' — learn from screen content and remember it"
            f"\n  - 'clone repo owner/repo' — clone and analyze a GitHub repository"
            f"\n  - 'what do you see' — describe what's on screen right now"
            f"\n  - 'initialize testing' — setup TestSprite automated testing"
            f"\n  - 'generate prd' — create a Product Requirements Document"
            f"\n  - 'plan tests' — generate a test plan"
            f"\n  - 'run tests' — execute automated tests"
            f"\n"
            f"\nIMPORTANT: Suggest relevant modes to the user when appropriate. For example:"
            f"\n  - If user asks about current news, suggest switching to online mode."
            f"\n  - If user seems to be in a meeting/quiet place, suggest silent mode."
            f"\n  - If user asks a complex coding question on light model, mention power model."
            f"\n  - If user asks what time it is, you KNOW the time from the system info above."
        )

    def think(self, user_input):
        """
        Process user input and generate a response.
        """
        sys_logger.log(f"Thinking about: {user_input}", "DEBUG")
        
        # 1. Update Memory
        memory.add_message("user", user_input)
        
        # 2. Select appropriate model based on task
        selected_model = self.select_model(user_input)
        
        # 3. Check for special commands
        lower_input = user_input.lower()
        
        # ── Connection mode switching (online/offline) ──
        if any(phrase in lower_input for phrase in ["switch to online", "go online", "online mode"]):
            if Config.ONLINE_MODE:
                return "I'm already in online mode."
            if self.is_online():
                Config.ONLINE_MODE = True
                status = self._get_mode_status_text()
                return f"Switched to online mode. I can now search the internet for you. {status}."
            else:
                return "I tried to go online but there's no internet connection. Staying offline."
        
        if any(phrase in lower_input for phrase in ["switch to offline", "go offline", "offline mode"]):
            if not Config.ONLINE_MODE:
                return "I'm already in offline mode."
            Config.ONLINE_MODE = False
            status = self._get_mode_status_text()
            return f"Switched to offline mode. Using local knowledge only. {status}."
        
        # ── Communication mode switching (voice/text/silent) ──
        if any(phrase in lower_input for phrase in ["switch to voice mode", "voice mode", "use voice mode"]):
            if voice.get_mode() == "voice":
                 return "I'm already in voice mode."
            voice.set_mode("voice")
            status = self._get_mode_status_text()
            return f"Switched to voice mode. I'll listen through your microphone and speak my responses. {status}."
        
        if any(phrase in lower_input for phrase in ["switch to text mode", "text mode", "type mode", "use text mode"]):
            if voice.get_mode() == "text_to_speech":
                 return "I'm already in text mode."
            voice.set_mode("text_to_speech")
            status = self._get_mode_status_text()
            return f"Switched to text mode. You type, I speak. {status}."
        
        if any(phrase in lower_input for phrase in ["switch to silent mode", "silent mode", "mute", "use silent mode", "go silent"]):
            if voice.get_mode() == "silent":
                 return "I'm already in silent mode."
            voice.set_mode("silent")
            status = self._get_mode_status_text()
            return f"Switched to silent mode. Text-only responses, no audio. {status}."
        
        # ── Model override feedback ──
        if any(phrase in lower_input for phrase in ["use light model", "use light mode", "use fast model", "light model please"]):
            if self.current_model == Config.LIGHT_MODEL:
                return f"I'm already using the light model ({Config.LIGHT_MODEL})."
            return f"Switched to light model ({Config.LIGHT_MODEL}). I'll be faster but less detailed."
        
        if any(phrase in lower_input for phrase in ["use power model", "use heavy model", "use powerful model", "power model please", "use strong model"]):
            if self.current_model == Config.POWER_MODEL:
                return f"I'm already using the power model ({Config.POWER_MODEL})."
            return f"Switched to power model ({Config.POWER_MODEL}). Full analytical power enabled."

        # ── Screen reading commands ──
        if any(phrase in lower_input for phrase in [
            "read my screen", "check my screen", "screen check", "read mode",
            "what do you see", "what are you seeing", "look at my screen", "what am i doing"
        ]):
            sys_logger.log("Processing screen read request...", "INFO")
            analysis = eyes.look_now()
            if analysis:
                response = f"I can see: {analysis}"
                memory.add_message("assistant", response)
                return response
            else:
                response = "I'm having trouble seeing your screen right now. Make sure the vision model (llava) is installed."
                memory.add_message("assistant", response)
                return response

        # ── Document learning command ──
        if any(phrase in lower_input for phrase in ["read this", "learn this", "learn from this", "read and learn", "analyze this document", "remember this"]):
            sys_logger.log("Learning from screen...", "INFO")
            response = self.learn_from_screen()
            memory.add_message("assistant", response)
            return response
        
        # ── GitHub clone command ──
        if any(phrase in lower_input for phrase in ["clone repo", "clone github", "clone repository", "get repo", "download repo"]):
            url_match = re.search(r'(github\.com/[^\s]+|[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+)', user_input)
            if url_match:
                repo_url = url_match.group(1)
                sys_logger.log(f"Cloning repo: {repo_url}", "INFO")
                response = self.clone_github_repo(repo_url)
                memory.add_message("assistant", response)
                return response
            else:
                response = "Please provide a GitHub URL. Example: 'Clone repo github.com/owner/repo' or 'Clone repo owner/repo'"
                memory.add_message("assistant", response)
                return response

        # ── OS Control: Open app ──
        # ── OS Control: Open app ──
        # Use re.search to allow conversational prefixes like "sam, can you open..."
        clean_input = lower_input.replace('?', '').replace('.', '').replace('!', '')
        open_match = re.search(r'\b(?:open|launch|start|run)\s+(.+)', clean_input)
        if open_match:
            app_name = open_match.group(1).strip()
            # Strip conversational filler from the end
            for suffix in [" please", " for me", " right now"]:
                if app_name.endswith(suffix):
                    app_name = app_name[:-len(suffix)].strip()
                    
            # Avoid triggering on conversational phrases
            if app_name and not app_name.startswith(("a discussion", "the eyes", "the screen", "it")):
                # Strip common articles for better matching
                for article in ["the ", "a ", "my ", "an ", "some "]:
                    if app_name.startswith(article):
                        app_name = app_name[len(article):]
                sys_logger.log(f"OS Control: Opening '{app_name}'", "INFO")
                response = os_control.open_app(app_name)
                memory.add_message("assistant", response)
                return response

        # ── OS Control: Close app ──
        close_match = re.search(r'\b(?:close|kill|stop|quit|exit|end)\s+(.+)', clean_input)
        if close_match:
            app_name = close_match.group(1).strip()
            # Strip conversational filler
            for suffix in [" please", " for me", " that i am active on", " i am active on", " right now"]:
                if app_name.endswith(suffix):
                    app_name = app_name[:-len(suffix)].strip()
            
            if app_name: # Allow "this", "it" etc. to be passed to os_control
                sys_logger.log(f"OS Control: Closing '{app_name}'", "INFO")
                response = os_control.close_app(app_name)
                memory.add_message("assistant", response)
                return response

        # ── OS Control: Minimize app / all ──
        if any(phrase in clean_input for phrase in ["minimize everything", "minimize all", "minimize all windows", "show desktop"]):
            sys_logger.log("OS Control: Minimizing all windows", "INFO")
            response = os_control.minimize_all()
            memory.add_message("assistant", response)
            return response

        minimize_match = re.search(r'\b(?:minimize|hide)\s+(.+)', clean_input)
        if minimize_match:
            app_name = minimize_match.group(1).strip()
            for suffix in [" please", " for me", " that i am active on", " i am active on", " right now"]:
                if app_name.endswith(suffix):
                    app_name = app_name[:-len(suffix)].strip()
            if app_name:
                sys_logger.log(f"OS Control: Minimizing '{app_name}'", "INFO")
                response = os_control.minimize_app(app_name)
                memory.add_message("assistant", response)
                return response

        # ── TestSprite Integration ──
        
        # 1. Bootstrap / Initialize
        if any(phrase in lower_input for phrase in ["initialize testing", "setup tests", "bootstrap tests", "start testing"]):
            sys_logger.log("Initializing TestSprite...", "INFO")
            # Using parent dir (workspace) as project root
            target_path = os.path.dirname(Config.BASE_DIR) 
            
            result = mcp_client.bootstrap_project(target_path)
            response = f"TestSprite Bootstrap Result: {json.dumps(result, indent=2)}"
            memory.add_message("assistant", response)
            return response

        # 2. Generate PRD
        if any(phrase in lower_input for phrase in ["generate prd", "create prd", "product requirements"]):
            sys_logger.log("Generating PRD...", "INFO")
            target_path = os.path.dirname(Config.BASE_DIR)
            result = mcp_client.generate_prd(target_path)
            # Handle list of Content objects (TextContent)
            content = "No text returned"
            if result and isinstance(result, dict) and 'content' in result:
                # TextContent items
                texts = [c.get('text', '') for c in result['content'] if c.get('type') == 'text']
                content = "\n".join(texts)
                
            response = f"Here is the generated PRD:\n{content}"
            memory.add_message("assistant", response)
            return response

        # 3. Generate Test Plan
        if any(phrase in lower_input for phrase in ["plan tests", "generate test plan", "create test plan"]):
            sys_logger.log("Generating Test Plan...", "INFO")
            target_path = os.path.dirname(Config.BASE_DIR)
            result = mcp_client.generate_test_plan(target_path)
            content = "No text returned"
            if result and isinstance(result, dict) and 'content' in result:
                texts = [c.get('text', '') for c in result['content'] if c.get('type') == 'text']
                content = "\n".join(texts)
            
            response = f"Here is the test plan:\n{content}"
            memory.add_message("assistant", response)
            return response

        # 4. Execute Tests
        if any(phrase in lower_input for phrase in ["run tests", "execute tests", "start test run"]):
            sys_logger.log("Executing Tests...", "INFO")
            target_path = os.path.dirname(Config.BASE_DIR)
            project_name = os.path.basename(target_path)
            result = mcp_client.execute_tests(target_path, project_name)
            content = "No text returned"
            if result and isinstance(result, dict) and 'content' in result:
                texts = [c.get('text', '') for c in result['content'] if c.get('type') == 'text']
                content = "\n".join(texts)
                
            response = f"Test Execution Started/Result:\n{content}"
            memory.add_message("assistant", response)
            return response

        # 4. Form Context Prompt
        context = memory.get_context(limit=5)
        messages = [{"role": msg["role"], "content": msg["content"]} for msg in context]
        
        # Get visual context summary
        visual_context = memory.get_visual_context_summary()
        
        # Get learned documents context
        learned_context = memory.get_learned_context(query=user_input)
        
        # ── Sentiment & Psychology Analysis ──
        user_mood = psychology.analyze_sentiment(user_input)
        memory.add_mood_entry(user_mood)
        
        # Distress Override
        persona_instruction = psychology.get_persona_instructions(user_mood)
        
        # Deep Conversation Tracking
        # If user is distressed/anxious and input is long (>10 words), it might be a session
        if user_mood in ["Distressed", "Anxious"] and len(user_input.split()) > 10:
             sys_logger.log("Possible therapy session detected.", "INFO")
             # We could save this conversation turn to therapy_sessions.json if needed
             # For now, we will save it if the mood persists (logic can be expanded)
             memory.save_therapy_session(f"User ({user_mood}): {user_input}")

        # System Prompt with mode awareness, time, and learned knowledge
        system_content = (
            "You are Sam, an advanced AI acting as the user's loyal butler AND supportive companion. "
            "You have a dual nature: be efficiently helpful with tasks, but emotionally intelligent and friend-like with conversation. "
            f"\n\n{persona_instruction}\n"
        )
        
        # Add mode awareness (includes current time, all modes, suggestions)
        system_content += self._get_mode_awareness_prompt()

        # (Old prompt removed, replaced by dynamic persona above)
        
        if visual_context:
            system_content += f"\n\nYou have been observing the user's screen. {visual_context}"
        
        if learned_context:
            system_content += f"\n\nYou have learned the following documents:\n{learned_context}"
        
        # Add current observation if available
        current_obs = eyes.get_current_observation()
        if current_obs:
            system_content += f"\n\nMost recent screen observation ({current_obs['timestamp']}): The user was in '{current_obs['window']}'. {current_obs['analysis'][:300]}"
        
        system_prompt = {
            "role": "system",
            "content": system_content
        }
        messages.insert(0, system_prompt)

        # 5. Generate Response using selected model
        response = ""
        
        try:
            # If online mode is active and we have internet, always search
            if Config.ONLINE_MODE and self.is_online():
                search_results = self.web_search(user_input)
                if search_results:
                    # Save search results to memory so Sam "learns" from them
                    memory.add_learned_document(
                        title=f"Web Search: {user_input}",
                        content=search_results,
                        source_type="web_search"
                    )
                    
                    # Inject search results into the LAST message (which is the current user input)
                    # This ensures the model sees the context immediately before the question.
                    if messages and messages[-1]['role'] == 'user':
                        original_content = messages[-1]['content']
                        messages[-1]['content'] = f"--- CONTEXT FROM WEB SEARCH ---\n{search_results}\n\n--- USER QUESTION ---\n{original_content}"
                    else:
                        # Fallback if last message isn't user
                        messages.append({"role": "system", "content": f"Context from web search:\n{search_results}"})
                
                res = ollama.chat(model=selected_model, messages=messages)
                response = res['message']['content']
                
            else:
                # Offline Mode
                res = ollama.chat(model=selected_model, messages=messages)
                response = res['message']['content']
                
        except Exception as e:
            # Log detailed error for debugging
            sys_logger.log(f"Brain Error: {e}", "ERROR")
            # Provide a clearer user-facing message suggesting to start Ollama
            response = "I'm having trouble thinking right now. It seems Ollama is not reachable. Please ensure Ollama is installed, running, and the model is loaded."
            # Optionally, switch to offline mode to avoid further errors
            Config.ONLINE_MODE = False
            return response
            sys_logger.log(f"Brain Error: {e}", "ERROR")
            response = "I'm having trouble thinking right now. Please check if my brain (Ollama) is running."

        # 6. Update Memory with Response
        memory.add_message("assistant", response)
        return response

brain = Brain()
