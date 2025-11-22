from transformers import pipeline

# Load emotion classifier (uses DistilBERT under the hood)
classifier = pipeline("text-classification", model="j-hartmann/emotion-english-distilroberta-base")

# Simple emotional support messages
support_messages = {
    "sadness": "I'm really sorry you're feeling sad. Want to share what's hurting you?",
    "joy": "That's wonderful! I'm happy you're experiencing something positive.",
    "anger": "I hear your frustration. It’s okay to feel angry—want to talk about what caused it?",
    "fear": "That sounds scary. I'm here for you, you're not alone.",
    "love": "That's lovely. It sounds like something meaningful is happening.",
    "surprise": "Wow! That seems unexpected. Tell me more about it."
}

def emotional_support(text):
    result = classifier(text)[0]
    print(f"Classification result: {result}")
    emotion = result["label"]
    score = result["score"]

    print(f"Detected emotion: {emotion} ({score:.2f})")

    # Get support message
    support = support_messages.get(emotion, "I'm here for you. Tell me more about how you're feeling.")
    return support


# Example
user_text = "I am stressed about my exams and can't sleep."
response = emotional_support(user_text)
print("Support Response:", response)
