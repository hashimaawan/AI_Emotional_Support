"""
Main Streamlit Application
Multimodal Emotion Detection with Voice, Facial, and Text Analysis
Powered by Llama 3.2 for empathetic responses
"""

import streamlit as st
from PIL import Image
import sys

from emotion_detector import EmotionDetector
from llm_response_generator import LLMResponseGenerator
from utils import (
    VoiceOutput, WebcamCapture, format_emotion_result, 
    get_emotion_emoji, create_disclaimer, SessionManager
)

st.set_page_config(
    page_title="AI Emotional Support",
    page_icon="🎭",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize components
@st.cache_resource
def init_components():
    """Initialize emotion detector and LLM"""

    detector = EmotionDetector()    # Emotion Detector class -- Initialization
    llm = LLMResponseGenerator()   # LLM Response Generator class -- Initialization
    voice = VoiceOutput()
    return detector, llm, voice

detector, llm, voice_output = init_components()

# Let's first test llm


# Initialize session
SessionManager.init_session(st.session_state)

# App header
st.title("🎭 AI Emotion Companion")
st.markdown("*Multimodal emotion detection with **Llama 3.2** for empathetic support*")
st.markdown("---")

# Disclaimer
with st.expander("⚠️ Important Safety Information - Please Read"):
    st.warning(create_disclaimer())

# Check Llama status
llm_status = llm.check_llm_available()
if llm_status:
    st.success("Llama 3.2 is connected and ready!")
else:
    st.warning("⚠️ Llama 3.2 not detected. Using fallback responses. To enable AI responses, run: `ollama run llama3.2`")

# Create tabs
tab1, tab2, tab3, tab4 = st.tabs(["🎤 Voice Input", "📸 Facial Analysis", "💬 Text Chat", " Your Stats"])


# ============================================
# TAB 1: VOICE INPUT
# ============================================


with tab1:
    st.header("🎤 Voice Emotion Detection")
    st.write("Speak about your feelings, and I'll understand your emotions")
    
    col1, col2 = st.columns([3, 1])
    
    with col1:
        if st.button("🎤 Start Recording", key="voice_record", use_container_width=True, type="primary"):
            try:
                with st.spinner("🎙️ Listening... Please speak now!"):
                    text, emotion, confidence = detector.detect_voice_emotion()
                
                if text and emotion:
                    st.success(f"**You said:** {text}")
                    
                    emoji = get_emotion_emoji(emotion)

                    st.metric(
                        "Detected Emotion",
                        f"{emoji} {emotion.upper()}",
                        f"{confidence:.1%} confidence"
                    )
                    
                    # Generate LLM response
                    with st.spinner("🤖 Generating empathetic response..."):
                        empathy, coping = llm.generate_full_response(text, emotion, confidence)
                    
                    st.info(f"**💙 Response:**\n{empathy}")
                    st.success(f"**🧘 Coping Strategy:**\n{coping}")
                    
                    if st.session_state.voice_enabled:
                        with st.spinner("🔊 Speaking response..."):
                            voice_output.speak(empathy)
                    
                    SessionManager.add_emotion_record(st.session_state, emotion, confidence, "voice")
                    
                else:
                    st.error("❌ Could not understand audio. Please try again with clearer speech.")
                    
            except Exception as e:
                st.error(f"Error: {str(e)}")
                st.info("💡 Make sure your microphone is connected and permissions are granted.")
    
    with col2:
        st.session_state.voice_enabled = st.checkbox(
            "🔊 Enable voice response", 
            value=st.session_state.voice_enabled
        )
        
        st.info("""
        **Tips:**
        - Speak clearly for 3-10 seconds
        - Minimize background noise
        - Express naturally
        - Allow microphone access
        """)

# ============================================
# TAB 2: FACIAL EMOTION
# ============================================

with tab2:
    st.header("📸 Facial Emotion Recognition")
    st.write("Detect emotions from facial expressions using AI")
    
    input_method = st.radio(
        "Choose input method:",
        ["📤 Upload Image", "📷 Use Webcam"],
        horizontal=True
    )
    
    if input_method == "📤 Upload Image":
        uploaded_file = st.file_uploader(
            "Upload a photo showing your facial expression",
            type=['jpg', 'jpeg', 'png']
        )
        
        if uploaded_file:
            image = Image.open(uploaded_file)
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.image(image, caption="Your Image", use_container_width=True)
            
            with col2:
                with st.spinner("🔍 Analyzing facial expression..."):
                    emotion, confidence = detector.detect_facial_emotion(image)
                
                if emotion:
                    emoji = get_emotion_emoji(emotion)
                    st.metric(
                        "Detected Emotion",
                        f"{emoji} {emotion.upper()}",
                        f"{confidence:.1%} confidence"
                    )
                    
                    with st.spinner("🤖 Generating response..."):
                        empathy, coping = llm.generate_full_response(
                            f"I'm showing a {emotion} expression",
                            emotion,
                            confidence
                        )
                    
                    st.info(f"**💙 Response:**\n{empathy}")
                    st.success(f"**🧘 Coping Strategy:**\n{coping}")
                    
                    # Save to history
                    SessionManager.add_emotion_record(st.session_state, emotion, confidence, "facial")
                else:
                    st.error(" Could not detect face. Please upload a clearer photo.")
    
    else:  # Webcam
        st.info("📷 Click the button below to capture from your webcam")
        
        if WebcamCapture.test_webcam():
            if st.button("📸 Capture Photo", use_container_width=True, type="primary"):
                with st.spinner("📸 Capturing..."):
                    image = WebcamCapture.capture_frame()
                
                if image:
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.image(image, caption="Captured Image", use_container_width=True)
                    
                    with col2:
                        with st.spinner("🔍 Analyzing..."):
                            emotion, confidence = detector.detect_facial_emotion(image)
                        
                        if emotion:
                            emoji = get_emotion_emoji(emotion)
                            st.metric(
                                "Detected Emotion",
                                f"{emoji} {emotion.upper()}",
                                f"{confidence:.1%} confidence"
                            )
                            
                            with st.spinner("🤖 Generating response..."):
                                empathy, coping = llm.generate_full_response(
                                    f"I'm showing a {emotion} expression",
                                    emotion,
                                    confidence
                                )
                            
                            st.info(f"**💙 Response:**\n{empathy}")
                            st.success(f"**🧘 Coping Strategy:**\n{coping}")
                            
                            SessionManager.add_emotion_record(st.session_state, emotion, confidence, "facial")
                else:
                    st.error("❌ Could not capture image")
        else:
            st.error("❌ Webcam not available. Please check your camera connection.")

# ============================================
# TAB 3: TEXT CHAT
# ============================================
with tab3:
    st.header("💬 Text-based Emotional Support")
    
    # Display chat history
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
    
    # Chat input
    if user_input := st.chat_input("Share what's on your mind..."):
        # Add user message
        SessionManager.add_message(st.session_state, "user", user_input)
        with st.chat_message("user"):
            st.markdown(user_input)
        
        # Generate response
        with st.chat_message("assistant"):
            with st.spinner("🤖 Understanding your emotions..."):
                # Detect emotion
                emotion, confidence = detector.detect_text_emotion(user_input)
                
                # Generate empathetic response with Llama
                empathy, coping = llm.generate_full_response(user_input, emotion, confidence)
                
                # Format response
                emoji = get_emotion_emoji(emotion)
                full_response = f"{empathy}\n\n"
                full_response += f"*{emoji} Detected: {emotion} ({confidence:.0%})*\n\n"
                full_response += f"**🧘 Coping Strategy:**\n{coping}"
                
                st.markdown(full_response)
                SessionManager.add_message(st.session_state, "assistant", full_response)
                
                # Save to history
                SessionManager.add_emotion_record(st.session_state, emotion, confidence, "text")

# ============================================
# TAB 4: STATISTICS
# ============================================
with tab4:
    st.header("📊 Your Emotion Journey")
    
    stats = SessionManager.get_emotion_stats(st.session_state)
    
    if stats:
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Total Interactions", stats["total_detections"])
        
        with col2:
            if stats["most_common"]:
                emotion, count = stats["most_common"]
                emoji = get_emotion_emoji(emotion)
                st.metric("Most Common Emotion", f"{emoji} {emotion.upper()}", f"{count} times")
        
        with col3:
            st.metric("Modes Used", len(set(r["mode"] for r in st.session_state.emotion_history)))
        
        st.markdown("---")
        st.subheader("Emotion Distribution")
        
        # Create bar chart data
        chart_data = stats["emotion_distribution"]
        st.bar_chart(chart_data)
        
        st.info("💡 Track your emotional patterns over time to better understand yourself!")
        
    else:
        st.info("📝 No data yet. Start interacting to see your emotion journey!")

# ============================================
# SIDEBAR
# ============================================
with st.sidebar:
    st.title("About")
    
    st.markdown("""
    **AI Emotion Companion** uses advanced AI to understand and support your emotional wellbeing.
    
    **Features:**
    - 🎤 Voice emotion detection
    - 📸 Facial expression analysis  
    - 💬 Text sentiment understanding
    - 🤖 Llama 3.2 empathetic responses
    - 📊 Emotion tracking
    
    **Technologies:**
    - **Llama 3.2** (LLM responses)
    - **DeepFace** (facial recognition)
    - **DistilRoBERTa** (text emotions)
    - **Speech Recognition** (voice)
    """)
    
    st.markdown("---")
    
    st.subheader("🧘 Quick Wellness Tools")
    
    if st.button("🫁 Box Breathing", use_container_width=True):
        st.info("""
        **4-4-4-4 Technique:**
        1. Inhale for 4 seconds
        2. Hold for 4 seconds
        3. Exhale for 4 seconds
        4. Hold for 4 seconds
        
        Repeat 4 times 🔄
        """)
    
    if st.button("🌟 Gratitude Practice", use_container_width=True):
        st.success("""
        **Write down:**
        1. Three things you're grateful for
        2. One person who made you smile
        3. A small win you had today
        """)
    
    if st.button("🧠 5-4-3-2-1 Grounding", use_container_width=True):
        st.info("""
        **Notice around you:**
        - 5 things you can SEE
        - 4 things you can TOUCH
        - 3 things you can HEAR
        - 2 things you can SMELL
        - 1 thing you can TASTE
        """)
    
    st.markdown("---")
    st.caption("Made with 💙 for emotional wellness")
    st.caption("Not a substitute for professional care")