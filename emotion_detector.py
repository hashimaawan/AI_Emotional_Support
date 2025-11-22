"""
Emotion Detection Module
Handles text, voice, and facial emotion detection
"""

from transformers import pipeline
import numpy as np
from deepface import DeepFace
import speech_recognition as sr
from PIL import Image

# Emotion mapping
EMOTION_MAPPING = {
    'angry': 'angry',
    'disgust': 'disgust',
    'fear': 'fear',
    'happy': 'happy',
    'sad': 'sad',
    'surprise': 'surprise',
    'neutral': 'neutral'
}

class EmotionDetector:
    def __init__(self):
        """Initialize emotion detection models"""
        self.text_emotion_model = pipeline(
            "text-classification", 
            model="j-hartmann/emotion-english-distilroberta-base",
            return_all_scores=False
        )
    
    def detect_text_emotion(self, text):
        """
        Detect emotion from text
        Returns: (emotion, confidence)
        """
        try:
            result = self.text_emotion_model(text)[0]
            return result['label'], result['score']
        except Exception as e:
            print(f"Text emotion error: {e}")
            return "neutral", 0.5
    
    def detect_facial_emotion(self, image):
        """
        Detect emotion from facial image
        Args: PIL Image or numpy array
        Returns: (emotion, confidence)
        """
        try:
            # Convert PIL to numpy if needed
            if isinstance(image, Image.Image):
                img_array = np.array(image)
            else:
                img_array = image
            
            # Analyze with DeepFace
            result = DeepFace.analyze(
                img_array, 
                actions=['emotion'], 
                enforce_detection=False
            )
            
            # Handle list or dict result
            if isinstance(result, list):
                result = result[0]
            
            dominant_emotion = result['dominant_emotion']
            mapped_emotion = EMOTION_MAPPING.get(dominant_emotion, 'neutral')
            confidence = result['emotion'][dominant_emotion]
            
            return mapped_emotion, confidence / 100.0
            
        except Exception as e:
            print(f"Facial emotion error: {e}")
            return None, 0
    
    def record_audio(self, timeout=5, phrase_time_limit=10):
        """
        Record audio from microphone
        Returns: audio data
        """
        recognizer = sr.Recognizer()
        try:
            with sr.Microphone() as source:
                recognizer.adjust_for_ambient_noise(source, duration=0.5)
                audio = recognizer.listen(
                    source, 
                    timeout=timeout, 
                    phrase_time_limit=phrase_time_limit
                )
            return audio
        except Exception as e:
            print(f"Recording error: {e}")
            return None
    
    def transcribe_audio(self, audio):
        """
        Convert speech to text
        Returns: transcribed text
        """
        recognizer = sr.Recognizer()
        try:
            text = recognizer.recognize_google(audio)
            return text
        except sr.UnknownValueError:
            return None
        except sr.RequestError as e:
            print(f"Speech recognition error: {e}")
            return None
    
    def detect_voice_emotion(self, audio=None):
        """
        Detect emotion from voice
        If audio is None, records new audio
        Returns: (text, emotion, confidence)
        """
        if audio is None:
            audio = self.record_audio()
        
        if audio is None:
            return None, None, 0
        
        # Transcribe
        text = self.transcribe_audio(audio)
        
        if text is None:
            return None, None, 0
        
        # Detect emotion from transcribed text
        emotion, confidence = self.detect_text_emotion(text)
        
        return text, emotion, confidence