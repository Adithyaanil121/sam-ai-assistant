import time
import sys
import threading
import keyboard
import os
import shutil
import winreg as reg
from datetime import datetime
from .voice_engine import voice
from .brain import brain
from .eyes import eyes
from .logger import sys_logger
from .config import Config

class SamAI:
    def __init__(self):
        self.running = True
        sys_logger.log("Sam AI Initializing...", "INFO")

    def greeting(self):
        """
        Greets the user based on the time of day.
        """
        hour = datetime.now().hour
        if 5 <= hour < 12:
            greet = "Good Morning"
        elif 12 <= hour < 18:
            greet = "Good Afternoon"
        else:
            greet = "Good Evening"
        
        response = f"Hello. {greet}. I am Sam, your AI assistant. All systems are online. I'm in voice mode and offline by default. You can switch modes anytime."
        voice.respond(response)

    def add_to_startup(self):
        """
        Adds the current script to Windows startup.
        """
        file_path = os.path.abspath(__file__) 
        python_exe = sys.executable
        command = f'"{python_exe}" "{file_path}"'
        
        key_path = r"Software\Microsoft\Windows\CurrentVersion\Run"
        try:
            key = reg.OpenKey(reg.HKEY_CURRENT_USER, key_path, 0, reg.KEY_ALL_ACCESS)
            reg.SetValueEx(key, "SamAI", 0, reg.REG_SZ, command)
            reg.CloseKey(key)
            sys_logger.log("Added SamAI to system startup.", "INFO")
        except Exception as e:
            sys_logger.log(f"Failed to add to startup: {e}", "ERROR")

    def run(self):
        # 1. Start Eyes
        eyes.start_monitoring()
        
        # 2. Add to Startup (Optional)
        # self.add_to_startup() 
        
        # 3. Greet
        self.greeting()
        
        # 4. Main Loop
        mode_label = voice.get_mode().replace('_', '-')
        sys_logger.log(f"Sam is ready in {mode_label} mode. Press 'q' to quit, 'Escape' to interrupt speech.", "INFO")
        
        last_interaction_time = time.time()
        HEALTH_CHECK_INTERVAL = 4 * 3600  # 4 hours in seconds
        
        while self.running:
            try:
                if keyboard.is_pressed('q'):
                    sys_logger.log("Manual exit triggered.", "INFO")
                    self.stop()
                    break

                # -- Proactive Health Check --
                if (time.time() - last_interaction_time) > HEALTH_CHECK_INTERVAL:
                    if not voice.is_busy():
                        sys_logger.log("Proactive health check triggered.", "INFO")
                        prompt_msg = "Excuse me, you've been working and active for quite a while now. Please consider taking a short break to stretch and hydrate."
                        voice.respond(prompt_msg)
                        last_interaction_time = time.time() # Reset so it doesn't spam

                # Get user input (voice or keyboard depending on mode)
                user_input = voice.get_input()
                if user_input:
                    normalized_input = user_input.lower().strip()
                    shutdown_commands = ["stop", "shutdown", "shut down", "exit", "quit", "power off", "terminate"]
                    if any(cmd in normalized_input for cmd in shutdown_commands):
                        voice.respond("Shutting down. Goodbye.")
                        self.stop()
                        break
                    
                    last_interaction_time = time.time()
                    
                    # In voice mode, wait 3 seconds to let user finish thinking
                    if voice.get_mode() == "voice":
                        time.sleep(3)
                    
                    # Think & Respond
                    response = brain.think(user_input)
                    voice.respond(response)

            except KeyboardInterrupt:
                self.stop()
                break
            except Exception as e:
                sys_logger.log(f"Runtime Error: {e}", "ERROR")

    def stop(self):
        self.running = False
        eyes.stop_monitoring()
        sys_logger.log("Sam AI Shutting Down.", "INFO")
        sys.exit(0)

if __name__ == "__main__":
    app = SamAI()
    app.run()
