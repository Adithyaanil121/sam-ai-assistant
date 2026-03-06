
import ollama
from .config import Config
from .logger import sys_logger

class SamPsychology:
    def __init__(self):
        self.humor = Config.HUMOR_LEVEL
        self.honesty = Config.HONESTY_LEVEL
        self.current_state = "Neutral"

    def analyze_sentiment(self, text):
        """
        Quickly categorize user text into an emotional state.
        Uses a very fast/simple prompt to the Light Model to avoid latency.
        Returns: "Positive", "Neutral", "Distressed", "Anxious", "Focus"
        """
        # Optimization: Don't analyze very short texts (e.g., "yes", "ok")
        if len(text.split()) < 3:
            return "Neutral"

        try:
            # We use the light model for a quick classification
            prompt = f"""
            Classify the emotion of this text into exactly one word: Positive, Neutral, Distressed, Anxious, or Focus.
            Text: "{text}"
            Result:
            """
            
            # Use 'generate' instead of 'chat' for faster single-shot completion if possible, 
            # but chat is safer for format.
            response = ollama.chat(model=Config.LIGHT_MODEL, messages=[
                {"role": "system", "content": "You are a sentiment classifier. Output only one word."},
                {"role": "user", "content": prompt}
            ])
            
            mood = response['message']['content'].strip().replace(".", "")
            
            # Fallback if model hallucinates extra words
            valid_moods = ["Positive", "Neutral", "Distressed", "Anxious", "Focus"]
            for m in valid_moods:
                if m.lower() in mood.lower():
                    self.current_state = m
                    return m
            
            return "Neutral"
            
        except Exception as e:
            sys_logger.log(f"Sentiment Analysis Failed: {e}", "ERROR")
            return "Neutral"

    def get_persona_instructions(self, mood):
        """
        Generate system prompt instructions based on current mood and config.
        """
        base_instruction = ""
        
        if mood in ["Distressed", "Anxious"]:
            # Distress Override
            sys_logger.log(f"Distress Override Active (Mood: {mood})", "INFO")
            base_instruction = (
                f"### CURRENT MODE: EMPATHETIC COMPANION (Override active due to user distress)\n"
                f"- User Status: {mood}.\n"
                f"- HUMOR: 0.0 (Disable all jokes).\n"
                f"- FOCUS: Socratic listening and emotional validation.\n"
                f"- INSTRUCTION: Do not rush to solve problems. Ask 'Why do you feel that way?' or 'Tell me more'. "
                f"Be gentle, supportive, and patient."
            )
        elif mood == "Focus":
            # Work Mode
            base_instruction = (
                f"### CURRENT MODE: EFFICIENT BUTLER\n"
                f"- User Status: Focused/Working.\n"
                f"- HUMOR: {self.humor * 0.5} (Low).\n"
                f"- FOCUS: Efficiency, brevity, precision.\n"
                f"- INSTRUCTION: Provide direct answers. No chit-chat."
            )
        else:
            # Normal / Positive
            base_instruction = (
                f"### CURRENT MODE: NATURAL COMPANION\n"
                f"- User Status: {mood}.\n"
                f"- HUMOR: {self.humor} (Wit allowed).\n"
                f"- HONESTY: {self.honesty}.\n"
                f"- INSTRUCTION: Be helpful but conversational. Check in on the user if appropriate."
            )
            
        return base_instruction

# Global instance
psychology = SamPsychology()
