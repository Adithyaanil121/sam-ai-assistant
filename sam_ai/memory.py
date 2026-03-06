import json
import os
import time
from .config import Config
from .logger import sys_logger

class Memory:
    def __init__(self):
        self.conversation_history = []
        self.user_profile = {}
        self.visual_observations = []
        self.learned_documents = []  # Documents Sam has learned from
        self.load_memory()

    def load_memory(self):
        # Load conversation history
        if os.path.exists(Config.MEMORY_FILE):
            with open(Config.MEMORY_FILE, 'r') as f:
                try:
                    self.conversation_history = json.load(f)
                except json.JSONDecodeError:
                    self.conversation_history = []

        # Load user profile
        if os.path.exists(Config.USER_PROFILE_FILE):
             with open(Config.USER_PROFILE_FILE, 'r') as f:
                try:
                    self.user_profile = json.load(f)
                except json.JSONDecodeError:
                    self.user_profile = {}

        # Load visual observations
        if os.path.exists(Config.VISUAL_MEMORY_FILE):
            with open(Config.VISUAL_MEMORY_FILE, 'r') as f:
                try:
                    self.visual_observations = json.load(f)
                except json.JSONDecodeError:
                    self.visual_observations = []

        # Load learned documents
        if os.path.exists(Config.LEARNED_DOCS_FILE):
            with open(Config.LEARNED_DOCS_FILE, 'r') as f:
                try:
                    self.learned_documents = json.load(f)
                except json.JSONDecodeError:
                    self.learned_documents = []

        # Load therapy sessions
        self.therapy_sessions = []
        therapy_file = os.path.join(os.path.dirname(Config.MEMORY_FILE), 'therapy_sessions.json')
        if os.path.exists(therapy_file):
            with open(therapy_file, 'r') as f:
                try:
                    self.therapy_sessions = json.load(f)
                except json.JSONDecodeError:
                    self.therapy_sessions = []

    def save_memory(self):
        # Save conversation history
        with open(Config.MEMORY_FILE, 'w') as f:
            json.dump(self.conversation_history, f, indent=4)
        
        # Save user profile
        with open(Config.USER_PROFILE_FILE, 'w') as f:
            json.dump(self.user_profile, f, indent=4)

    def save_visual_memory(self):
        # Save visual observations
        with open(Config.VISUAL_MEMORY_FILE, 'w') as f:
            json.dump(self.visual_observations, f, indent=4)

    def add_message(self, role, content):
        self.conversation_history.append({"role": role, "content": content})
        self.save_memory()

    def get_context(self, limit=10):
        # Return last N messages for context
        return self.conversation_history[-limit:]
    
    def update_user_profile(self, key, value):
        self.user_profile[key] = value
        self.save_memory()

    def add_observation(self, window_title, analysis):
        """Add a screen observation to visual memory."""
        observation = {
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "window": window_title,
            "analysis": analysis
        }
        self.visual_observations.append(observation)
        
        # Keep only last 100 observations to prevent file from growing too large
        if len(self.visual_observations) > 100:
            self.visual_observations = self.visual_observations[-100:]
        
        self.save_visual_memory()
        sys_logger.log(f"Visual observation saved: {window_title[:30]}...", "DEBUG")

    def get_recent_observations(self, limit=5):
        """Get recent screen observations for context."""
        return self.visual_observations[-limit:]

    def get_visual_context_summary(self):
        """Get a text summary of recent visual observations for the AI."""
        recent = self.get_recent_observations(limit=3)
        if not recent:
            return ""
        
        summary_parts = []
        for obs in recent:
            summary_parts.append(f"[{obs['timestamp']}] {obs['window']}: {obs['analysis'][:200]}")
        
        return "Recent screen activity:\n" + "\n".join(summary_parts)

    def save_learned_docs(self):
        """Save learned documents to file."""
        with open(Config.LEARNED_DOCS_FILE, 'w') as f:
            json.dump(self.learned_documents, f, indent=4)

    def add_learned_document(self, title, content, source_type="screen"):
        """Add a document to Sam's learned knowledge."""
        doc = {
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "title": title,
            "content": content[:5000],  # Limit size to prevent huge files
            "source": source_type  # "screen", "github", "file"
        }
        self.learned_documents.append(doc)
        
        # Keep last 50 documents
        if len(self.learned_documents) > 50:
            self.learned_documents = self.learned_documents[-50:]
        
        self.save_learned_docs()
        sys_logger.log(f"Learned document saved: {title}", "INFO")
        return True

    def add_mood_entry(self, mood, note=""):
        """Log the user's current mood."""
        entry = {
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "mood": mood,
            "note": note
        }
        if "mood_history" not in self.user_profile:
            self.user_profile["mood_history"] = []
        
        self.user_profile["mood_history"].append(entry)
        # Keep last 100 entries
        if len(self.user_profile["mood_history"]) > 100:
             self.user_profile["mood_history"] = self.user_profile["mood_history"][-100:]
        
        self.save_memory()
        
    def get_recent_moods(self, limit=5):
        """Get recent mood entries."""
        if "mood_history" in self.user_profile:
            return self.user_profile["mood_history"][-limit:]
        return []

    def save_therapy_session(self, summary):
        """Save a deep conversation summary."""
        session = {
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "summary": summary
        }
        self.therapy_sessions.append(session)
        therapy_file = os.path.join(os.path.dirname(Config.MEMORY_FILE), 'therapy_sessions.json')
        with open(therapy_file, 'w') as f:
            json.dump(self.therapy_sessions, f, indent=4)
        sys_logger.log("Therapy session saved.", "INFO")

    def get_learned_context(self, query="", limit=3):
        """Get relevant learned documents for context."""
        if not self.learned_documents:
            return ""
        
        # Simple relevance: get most recent or those matching query keywords
        relevant = []
        query_lower = query.lower()
        
        for doc in self.learned_documents[-limit*2:]:
            if query_lower and query_lower in doc['title'].lower():
                relevant.append(doc)
            elif query_lower and query_lower in doc['content'].lower():
                relevant.append(doc)
        
        # If no matches, just get most recent
        if not relevant:
            relevant = self.learned_documents[-limit:]
        else:
            relevant = relevant[-limit:]
        
        if not relevant:
            return ""
        
        summary_parts = []
        for doc in relevant:
            summary_parts.append(f"[{doc['source']}] {doc['title']}: {doc['content'][:500]}...")
        
        return "Learned documents:\n" + "\n".join(summary_parts)

memory = Memory()

