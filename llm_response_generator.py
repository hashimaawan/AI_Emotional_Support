"""
LLM Response Generator
Uses Llama 3.2 (via Ollama) for empathetic responses and coping strategies
"""

import requests
import json

class LLMResponseGenerator:
    def __init__(self, llama_url="http://localhost:11434/api/generate"):
        """
        Initialize LLM generator
        Args:
            llama_url: URL for Ollama API (default: localhost:11434)
        """
        self.llama_url = llama_url
        self.model = "llama3.2:1b"   # <--- Updated model name

        # Fallback empathetic responses
        self.fallback_responses = {
            "angry": "I can sense frustration. Take a deep breath. I'm here to listen.",
            "sad": "I hear the sadness. It's okay to feel this way. Want to talk about it?",
            "happy": "Your happiness is wonderful! Keep that positive energy going!",
            "fear": "I sense worry. Let's work through this together, one step at a time.",
            "surprise": "That sounds unexpected! Tell me more about what happened.",
            "disgust": "That doesn't sound pleasant. I'm here if you want to share more.",
            "neutral": "I'm listening. How can I support you today?"
        }

        # Fallback coping strategies
        self.coping_tools = {
            "angry": "💨 Breathing: Inhale 4 sec, hold 4 sec, exhale 6 sec. Repeat 5 times.",
            "sad": "🌟 Write 3 things you're grateful for. Small wins count!",
            "fear": "🧘 Try 5-4-3-2-1 grounding: 5 see, 4 touch, 3 hear, 2 smell, 1 taste.",
            "happy": "🎉 Celebrate by sharing this joy with someone you care about!",
            "surprise": "🤔 Take a moment to journal your thoughts.",
            "disgust": "🚿 Try a quick walk or wash your face to reset your senses.",
            "neutral": "✨ Take 3 mindful breaths and check in with yourself."
        }

    def check_llm_available(self):
        """Check if Ollama is running locally"""
        try:
            response = requests.get("http://localhost:11434/api/tags", timeout=2)
            return response.status_code == 200
        except:
            return False

    def call_llama(self, prompt, max_tokens=150):
        """Send request to Ollama Llama 3.2 model"""
        payload = {
            "model": self.model,
            "prompt": prompt,     # <-- Correct field for Ollama
            "stream": False,
            "options": {
                "temperature": 0.7,
                "num_predict": max_tokens
            }
        }

        response = requests.post(self.llama_url, json=payload, timeout=10)

        if response.status_code == 200:
            data = response.json()
            return data.get("response", "").strip()

        return None

    def generate_empathetic_response(self, user_message, detected_emotion, confidence):
        """Generate empathetic response using Llama 3.2"""

        print("Now",self.check_llm_available())
        if self.check_llm_available():
            try:
                prompt = f"""
You are an empathetic emotional-support assistant.

User said: "{user_message}"
Detected emotion: {detected_emotion} (confidence {confidence:.0%})

Write a compassionate, supportive response in 2–3 sentences that:
- Acknowledges their emotion
- Shows empathy
- Offers gentle support
- Avoids medical advice
                """

                result = self.call_llama(prompt, max_tokens=150)
                print("LLM empathetic response:", result)
                if result:
                    return result

            except Exception as e:
                print("LLM empathetic response error:", e)

        # fallback
        return self.fallback_responses.get(detected_emotion, self.fallback_responses["neutral"])

    def generate_coping_strategy(self, detected_emotion, user_message):
        """Generate specific coping strategy using Llama 3.2"""

        if self.check_llm_available():
            try:
                prompt = f"""
You are a wellness coach. 
Give ONE short, actionable, evidence-based coping strategy.

Emotion: {detected_emotion}
User message: "{user_message}"

Write only the technique (1–2 sentences). No extra text.
                """

                result = self.call_llama(prompt, max_tokens=80)
                if result:
                    return result

            except Exception as e:
                print("LLM coping error:", e)

        # fallback
        return self.coping_tools.get(detected_emotion, self.coping_tools["neutral"])

    def generate_full_response(self, user_message, detected_emotion, confidence):
        """Return empathy + coping strategy"""

        empathy = self.generate_empathetic_response(user_message, detected_emotion, confidence)
        coping = self.generate_coping_strategy(detected_emotion, user_message)
        return empathy, coping
