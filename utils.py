"""
Utility Functions
Helper functions for the emotion detection app
"""

import pyttsx3
import cv2
from PIL import Image
import numpy as np

class VoiceOutput:
    """Text-to-speech handler"""
    
    def __init__(self):
        """Initialize TTS engine"""
        try:
            self.engine = pyttsx3.init()
            self.engine.setProperty('rate', 150)
            self.engine.setProperty('volume', 0.9)
            self.available = True
        except Exception as e:
            print(f"TTS initialization error: {e}")
            self.available = False
    
    def speak(self, text):
        """Speak the given text"""
        if not self.available:
            return False
        
        try:
            self.engine.say(text)
            self.engine.runAndWait()
            return True
        except Exception as e:
            print(f"TTS error: {e}")
            return False

class WebcamCapture:
    """Webcam image capture handler"""
    
    @staticmethod
    def capture_frame():
        """
        Capture a single frame from webcam
        Returns: PIL Image or None
        """
        try:
            cap = cv2.VideoCapture(0)
            
            if not cap.isOpened():
                print("Cannot access webcam")
                return None
            
            ret, frame = cap.read()
            cap.release()
            
            if ret:
                # Convert BGR to RGB
                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                image = Image.fromarray(frame_rgb)
                return image
            else:
                print("Failed to capture frame")
                return None
                
        except Exception as e:
            print(f"Webcam error: {e}")
            return None
    
    @staticmethod
    def test_webcam():
        """
        Test if webcam is available
        Returns: bool
        """
        try:
            cap = cv2.VideoCapture(0)
            available = cap.isOpened()
            cap.release()
            return available
        except:
            return False

def format_emotion_result(emotion, confidence):
    """
    Format emotion detection result for display
    Returns: formatted string
    """
    confidence_emoji = "🟢" if confidence > 0.7 else "🟡" if confidence > 0.5 else "🔴"
    return f"{confidence_emoji} **{emotion.upper()}** ({confidence:.1%} confidence)"

def get_emotion_emoji(emotion):
    """Get emoji for emotion"""
    emoji_map = {
        "angry": "😠",
        "sad": "😢",
        "happy": "😊",
        "fear": "😰",
        "surprise": "😲",
        "disgust": "🤢",
        "neutral": "😐"
    }
    return emoji_map.get(emotion, "🙂")

def create_disclaimer():
    """Return safety disclaimer text"""
    return """
    **⚠️ This AI is NOT a substitute for professional mental health care.**
    
    **If you're experiencing:**
    - Thoughts of self-harm or suicide
    - Severe depression or anxiety
    - A mental health crisis
    
    **Please reach out immediately:**
    - 🆘 **988 Suicide & Crisis Lifeline** (US): Call/Text 988
    - 🌍 **International Association for Suicide Prevention**: https://www.iasp.info/resources/Crisis_Centres/
    - 🌐 **Befrienders Worldwide**: https://befrienders.org
    - 🏥 Your mental health professional or local emergency services
    
    This tool is designed for emotional wellness support only.
    """

def validate_audio_input(audio):
    """Validate audio input"""
    return audio is not None

def validate_image_input(image):
    """Validate image input"""
    if image is None:
        return False
    
    # Check if it's a valid PIL Image or numpy array
    if isinstance(image, Image.Image):
        return True
    
    if isinstance(image, np.ndarray):
        return image.size > 0
    
    return False

class SessionManager:
    """Manage conversation session state"""
    
    @staticmethod
    def init_session(st_session):
        """Initialize session state"""
        if "messages" not in st_session:
            st_session.messages = []
            st_session.messages.append({
                "role": "assistant",
                "content": "Hi there! 👋 I'm your AI emotion companion. Share your feelings through text, voice, or facial expression. I'm here to listen and support you."
            })
        
        if "voice_enabled" not in st_session:
            st_session.voice_enabled = True
        
        if "emotion_history" not in st_session:
            st_session.emotion_history = []
    
    @staticmethod
    def add_message(st_session, role, content):
        """Add message to chat history"""
        st_session.messages.append({
            "role": role,
            "content": content
        })
    
    @staticmethod
    def add_emotion_record(st_session, emotion, confidence, mode):
        """
        Add emotion detection record
        Args:
            emotion: detected emotion
            confidence: confidence score
            mode: 'text', 'voice', or 'facial'
        """
        st_session.emotion_history.append({
            "emotion": emotion,
            "confidence": confidence,
            "mode": mode
        })
    
    @staticmethod
    def get_emotion_stats(st_session):
        """Get statistics from emotion history"""
        if not st_session.emotion_history:
            return None
        
        emotions = [record["emotion"] for record in st_session.emotion_history]
        
        # Count emotions
        from collections import Counter
        emotion_counts = Counter(emotions)
        
        return {
            "total_detections": len(emotions),
            "most_common": emotion_counts.most_common(1)[0] if emotions else None,
            "emotion_distribution": dict(emotion_counts)
        }