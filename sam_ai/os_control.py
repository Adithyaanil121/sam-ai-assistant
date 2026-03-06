"""
OS Control module for Sam AI.
Provides open, close, and minimize functionality for Windows applications.
"""

import os
import subprocess
import psutil
import time
from .logger import sys_logger
from rapidfuzz import process, fuzz

try:
    import win32gui
    import win32con
    import win32process
    WIN32_AVAILABLE = True
except ImportError:
    WIN32_AVAILABLE = False
    sys_logger.log("pywin32 not installed — minimize features disabled.", "WARN")

# Common app name → executable mapping
APP_MAP = {
    "chrome": "chrome.exe",
    "google chrome": "chrome.exe",
    "firefox": "firefox.exe",
    "edge": "msedge.exe",
    "microsoft edge": "msedge.exe",
    "notepad": "notepad.exe",
    "calculator": "calc.exe",
    "calc": "calc.exe",
    "file explorer": "explorer.exe",
    "explorer": "explorer.exe",
    "terminal": "cmd.exe",
    "cmd": "cmd.exe",
    "powershell": "powershell.exe",
    "vscode": "code",
    "vs code": "code",
    "code": "code",
    "spotify": "spotify.exe",
    "discord": "discord.exe",
    "word": "winword.exe",
    "microsoft word": "winword.exe",
    "excel": "excel.exe",
    "microsoft excel": "excel.exe",
    "powerpoint": "powerpnt.exe",
    "paint": "mspaint.exe",
    "task manager": "taskmgr.exe",
    "settings": "ms-settings:",
    "snipping tool": "snippingtool.exe",
    "camera": "microsoft.windows.camera:",
    "photos": "microsoft.photos:",
    "teams": "ms-teams:",
    "outlook": "outlook.exe",
    "steam": "steam.exe",
    "vlc": "vlc.exe",
    "obs": "obs64.exe",
}

# Reverse mapping: executable → friendly name(s) for window title matching
EXE_TO_TITLES = {
    "chrome.exe": ["chrome", "google chrome"],
    "firefox.exe": ["firefox", "mozilla firefox"],
    "msedge.exe": ["edge", "microsoft edge"],
    "notepad.exe": ["notepad"],
    "explorer.exe": ["file explorer", "explorer"],
    "code": ["visual studio code", "vscode"],
    "spotify.exe": ["spotify"],
    "discord.exe": ["discord"],
    "winword.exe": ["word", "document"],
    "excel.exe": ["excel"],
    "powerpnt.exe": ["powerpoint"],
    "vlc.exe": ["vlc"],
}


class OSControl:
    """Handles opening, closing, and minimizing Windows applications."""

    def _fuzzy_match_app(self, input_app_name, threshold=65):
        """Find the closest matching app in APP_MAP."""
        input_lower = input_app_name.lower().strip()
        
        # Exact match first
        if input_lower in APP_MAP:
            return input_lower, APP_MAP[input_lower]
        
        # Fuzzy match
        choices = list(APP_MAP.keys())
        result = process.extractOne(input_lower, choices, scorer=fuzz.WRatio)
        
        if result:
            best_match, score, _ = result
            if score >= threshold:
                sys_logger.log(f"Fuzzy matched '{input_app_name}' to '{best_match}' (score: {score})", "INFO")
                return best_match, APP_MAP[best_match]
                
        return input_lower, None

    def open_app(self, app_name):
        """
        Open an application by name (with fuzzy matching).
        Returns a status message.
        """
        matched_name, exe = self._fuzzy_match_app(app_name)

        try:
            if exe:
                os.startfile(exe)
                sys_logger.log(f"Opened app: {matched_name} ({exe})", "INFO")
                display_name = matched_name.title() if len(matched_name) > 3 else matched_name.upper()
                return f"Opening {display_name}."
            else:
                # Try launching by name directly (works for many Windows apps) if no map match
                os.startfile(app_name.lower().strip())
                sys_logger.log(f"Opened app via startfile: {app_name}", "INFO")
                return f"Opening {app_name}."
        except FileNotFoundError:
            sys_logger.log(f"App not found: {app_name} (mapped: {matched_name})", "WARN")
            return f"I couldn't find '{app_name}' on your system. Make sure it's installed."
        except Exception as e:
            sys_logger.log(f"Error opening {app_name}: {e}", "ERROR")
            return f"Failed to open {app_name}: {str(e)}"

    def _get_active_window_process(self):
        """Helper to get the active window's process name and PID."""
        if not WIN32_AVAILABLE:
            return None, None
        try:
            hwnd = win32gui.GetForegroundWindow()
            _, pid = win32process.GetWindowThreadProcessId(hwnd)
            for proc in psutil.process_iter(['name', 'pid']):
                if proc.info['pid'] == pid:
                    return proc.info['name'].lower(), pid
        except Exception:
            pass
        return None, None

    def close_app(self, app_name):
        """
        Close an application by finding and terminating its processes.
        Supports "this", "current", or specific app names with fuzzy matching.
        """
        app_name_lower = app_name.lower().strip()
        
        # Close active window logic
        active_triggers = ["this", "it", "current", "active", "the window", "this window", "the current window", "current window"]
        if app_name_lower in active_triggers:
            proc_name, pid = self._get_active_window_process()
            if pid:
                try:
                    psutil.Process(pid).terminate()
                    sys_logger.log(f"Closed active window process (PID: {pid})", "INFO")
                    return "Closed the active window."
                except Exception as e:
                    return f"Failed to close current window: {str(e)}"
            return "I couldn't determine which window is currently active."

        # Specific app logic
        matched_name, exe = self._fuzzy_match_app(app_name)
        target_exe = exe.lower() if exe else f"{app_name_lower}.exe"

        killed = 0
        try:
            for proc in psutil.process_iter(['name', 'pid']):
                try:
                    proc_name = proc.info['name'].lower()
                    if proc_name == target_exe or proc_name.startswith(app_name_lower):
                        proc.terminate()
                        killed += 1
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue

            display_name = (matched_name or app_name).title()
            if killed > 0:
                sys_logger.log(f"Closed {killed} process(es) for: {display_name}", "INFO")
                return f"Closed {display_name} ({killed} process{'es' if killed > 1 else ''} terminated)."
            else:
                sys_logger.log(f"No running processes found for: {display_name}", "WARN")
                return f"I couldn't find {display_name} running. It might already be closed."
        except Exception as e:
            sys_logger.log(f"Error closing {app_name}: {e}", "ERROR")
            return f"Failed to close {app_name}: {str(e)}"

    def minimize_app(self, app_name):
        """
        Minimize an application's window by matching the window title.
        Supports "this", "current", or specific app names.
        """
        if not WIN32_AVAILABLE:
            return "Window control isn't available. Install pywin32: pip install pywin32"

        app_name_lower = app_name.lower().strip()
        
        # Minimize active window logic
        active_triggers = ["this", "it", "current", "active", "the window", "this window", "the current window", "current window"]
        if app_name_lower in active_triggers:
            hwnd = win32gui.GetForegroundWindow()
            if hwnd:
                win32gui.ShowWindow(hwnd, win32con.SW_MINIMIZE)
                sys_logger.log("Minimized active window.", "INFO")
                return "Minimized the active window."
            return "I couldn't determine the active window."

        # Specific app logic
        matched_name, exe = self._fuzzy_match_app(app_name)
        search_term = matched_name if matched_name else app_name_lower
        minimized = 0

        def _enum_callback(hwnd, _):
            nonlocal minimized
            if win32gui.IsWindowVisible(hwnd):
                title = win32gui.GetWindowText(hwnd).lower()
                if search_term in title:
                    win32gui.ShowWindow(hwnd, win32con.SW_MINIMIZE)
                    minimized += 1

        try:
            win32gui.EnumWindows(_enum_callback, None)
            display_name = (matched_name or app_name).title()
            
            if minimized > 0:
                sys_logger.log(f"Minimized {minimized} window(s) for: {display_name}", "INFO")
                return f"Minimized {display_name}."
            else:
                sys_logger.log(f"No visible window found for: {display_name}", "WARN")
                return f"I couldn't find a visible window for {display_name}."
        except Exception as e:
            sys_logger.log(f"Error minimizing {app_name}: {e}", "ERROR")
            return f"Failed to minimize {app_name}: {str(e)}"

    def minimize_all(self):
        """
        Minimize all visible windows (like pressing Win+D).
        """
        if not WIN32_AVAILABLE:
            return "Window control isn't available. Install pywin32: pip install pywin32"

        try:
            # Use the shell COM object to toggle desktop
            import ctypes
            ctypes.windll.user32.keybd_event(0x5B, 0, 0, 0)  # Win key down
            ctypes.windll.user32.keybd_event(0x44, 0, 0, 0)  # D key down
            ctypes.windll.user32.keybd_event(0x44, 0, 2, 0)  # D key up
            ctypes.windll.user32.keybd_event(0x5B, 0, 2, 0)  # Win key up
            sys_logger.log("Minimized all windows.", "INFO")
            return "Minimized all windows."
        except Exception as e:
            sys_logger.log(f"Error minimizing all: {e}", "ERROR")
            return f"Failed to minimize all windows: {str(e)}"


os_control = OSControl()
