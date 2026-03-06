import time
import threading
import ctypes
import base64
import os
from PIL import ImageGrab
import ollama
from .config import Config
from .logger import sys_logger

class Eyes:
    def __init__(self):
        self.running = False
        self.thread = None
        self.last_analysis_time = 0
        self.current_observation = None

    def get_active_window_title(self):
        """
        Gets the title of the active window on Windows.
        """
        try:
            hwnd = ctypes.windll.user32.GetForegroundWindow()
            length = ctypes.windll.user32.GetWindowTextLengthW(hwnd)
            buff = ctypes.create_unicode_buffer(length + 1)
            ctypes.windll.user32.GetWindowTextW(hwnd, buff, length + 1)
            return buff.value
        except Exception as e:
            sys_logger.log(f"Error getting window title: {e}", "ERROR")
            return "Unknown"

    def take_screenshot(self):
        """
        Takes a screenshot and returns the path.
        """
        try:
            timestamp = time.strftime("%Y%m%d-%H%M%S")
            filename = f"screenshot_{timestamp}.png"
            path = os.path.join(Config.SCREENSHOTS_DIR, filename)
            screenshot = ImageGrab.grab()
            screenshot.save(path)
            return path
        except Exception as e:
            sys_logger.log(f"Screenshot Error: {e}", "ERROR")
            return None

    def analyze_screenshot(self, screenshot_path):
        """
        Analyze a screenshot using the vision model (llava).
        Returns a text description of what's on screen.
        """
        try:
            # Read image and convert to base64
            with open(screenshot_path, "rb") as img_file:
                image_data = base64.b64encode(img_file.read()).decode('utf-8')
            
            # Use llava to analyze the image
            response = ollama.chat(
                model=Config.VISION_MODEL,
                messages=[{
                    "role": "user",
                    "content": "Describe what you see on this computer screen. Focus on: what application is open, what the user appears to be doing, any notable content or activity. Be concise but informative.",
                    "images": [image_data]
                }]
            )
            
            analysis = response['message']['content']
            sys_logger.log(f"Screen analysis complete.", "DEBUG")
            return analysis
            
        except Exception as e:
            sys_logger.log(f"Vision analysis error: {e}", "ERROR")
            return None
        finally:
            # Clean up screenshot to save disk space
            try:
                if screenshot_path and os.path.exists(screenshot_path):
                    os.remove(screenshot_path)
            except:
                pass

    def look_now(self):
        """
        Take an immediate screenshot and analyze it.
        Returns the analysis text.
        """
        window_title = self.get_active_window_title()
        screenshot_path = self.take_screenshot()
        
        if screenshot_path:
            analysis = self.analyze_screenshot(screenshot_path)
            if analysis:
                # Import here to avoid circular import
                from .memory import memory
                memory.add_observation(window_title, analysis)
                self.current_observation = {
                    "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
                    "window": window_title,
                    "analysis": analysis
                }
                return analysis
        return None

    def _monitor_loop(self):
        """
        Background loop to log active window and take periodic screenshots.
        """
        last_window = ""
        while self.running and Config.MONITORING_ENABLED:
            current_window = self.get_active_window_title()
            
            if current_window != last_window and current_window:
                sys_logger.log(f"User switched to: {current_window}", "DEBUG")
                last_window = current_window
            
            # Vision analysis at configured interval
            current_time = time.time()
            if Config.VISION_ENABLED and (current_time - self.last_analysis_time) >= Config.VISION_INTERVAL:
                self.last_analysis_time = current_time
                screenshot_path = self.take_screenshot()
                
                if screenshot_path:
                    analysis = self.analyze_screenshot(screenshot_path)
                    if analysis:
                        from .memory import memory
                        memory.add_observation(current_window, analysis)
                        self.current_observation = {
                            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
                            "window": current_window,
                            "analysis": analysis
                        }
            
            time.sleep(1)  # Check every second

    def start_monitoring(self):
        if not self.running:
            self.running = True
            self.last_analysis_time = time.time() - Config.VISION_INTERVAL + 5  # First analysis after 5 seconds
            self.thread = threading.Thread(target=self._monitor_loop, daemon=True)
            self.thread.start()
            sys_logger.log("Visual monitoring started.", "INFO")

    def stop_monitoring(self):
        self.running = False
        if self.thread:
            self.thread.join(timeout=2)
        sys_logger.log("Visual monitoring stopped.", "INFO")

    def get_current_observation(self):
        """Returns the most recent screen observation."""
        return self.current_observation

eyes = Eyes()
