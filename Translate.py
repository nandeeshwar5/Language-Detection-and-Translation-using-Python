import os
import json
import joblib
from googletrans import Translator
from langdetect import detect
import speech_recognition as sr
from gtts import gTTS
from textblob import TextBlob
import threading
import time
# File to store cultural adaptations
CULTURAL_ADAPTATIONS_FILE = "cultural_adaptations.json"
# Load the trained language detection model and vectorizer
model = joblib.load("../models/language_detection_model.pkl")  # Update with your model file name
vectorizer = joblib.load("../models/vectorizer.pkl")  # Update with your vectorizer file name
# Supported languages and their codes
supported_languages = {
    "en": "English",
    "es": "Spanish",
    "fr": "French",
    "de": "German",
    "zh": "Chinese",
    "hi": "Hindi",
    "te": "Telugu",
    "ja": "Japanese",
    "ru": "Russian",
    "it": "Italian",
    "ar": "Arabic",
    "pt": "Portuguese",
    "nl": "Dutch",
    "ko": "Korean",
    "tr": "Turkish",
    "pl": "Polish",
    "sv": "Swedish",
    "fi": "Finnish",
    "el": "Greek",
    "he": "Hebrew",
    "th": "Thai",
    "vi": "Vietnamese",
    "as": "Assamese",
    "bn": "Bengali",
    "brx": "Bodo",
    "doi": "Dogri",
    "gu": "Gujarati",
    "kn": "Kannada",
    "ks": "Kashmiri",
    "kok": "Konkani",
    "mai": "Maithili",
    "ml": "Malayalam",
    "mni": "Manipuri",
    "mr": "Marathi",
    "ne": "Nepali",
    "or": "Odia",
    "pa": "Punjabi",
    "sa": "Sanskrit",
    "sd": "Sindhi",
    "ta": "Tamil",
    "ur": "Urdu",
    "sat": "Santali",
}
# Load cultural adaptations from file
def load_cultural_adaptations():
    """
    Loads cultural adaptations from a JSON file.
    """
    try:
        with open(CULTURAL_ADAPTATIONS_FILE, "r") as file:
            return json.load(file)
    except FileNotFoundError:
        return {
            "en": {
                "break a leg": "Good luck!",
                "it's raining cats and dogs": "It's pouring rain.",
                "a piece of cake": "Very easy.",
            },
            "te": {
                "break a leg": "à°à°¦à±à°·à±à°à°!",
                "it's raining cats and dogs": "à°­à°¾à°°à±à°à°¾ à°µà°°à±à°·à° à°ªà°¡à±à°¤à±à°à°¦à°¿.",
                "a piece of cake": "à°à°¾à°²à°¾ à°¸à±à°²à°­à°.",
            },
            "fr": {
                "break a leg": "Bonne chance!",
                "it's raining cats and dogs": "Il pleut des cordes.",
                "a piece of cake": "TrÃ¨s facile.",
            },
            "es": {
                "break a leg": "Â¡Buena suerte!",
                "it's raining cats and dogs": "EstÃ¡ lloviendo a cÃ¡ntaros.",
                "a piece of cake": "Muy fÃ¡cil.",
            },
        }

# Save cultural adaptations to file
def save_cultural_adaptations(cultural_adaptations):
    """
    Saves cultural adaptations to a JSON file.
    """
    with open(CULTURAL_ADAPTATIONS_FILE, "w") as file:
        json.dump(cultural_adaptations, file, indent=4)
# Load cultural adaptations at startup
cultural_adaptations = load_cultural_adaptations()
# Function to preprocess text
def preprocess_text(text):
    """
    Preprocesses the input text (e.g., lowercasing, removing punctuation).
    """
    import re
    text = text.lower()  # Convert to lowercase
    text = re.sub(r"[^\w\s]", "", text)  # Remove punctuation
    return text

# Function to detect language using the trained model
def detect_language_trained(text):
    """
    Detects the language of the input text using the trained model.
    """
    # Preprocess the text
    processed_text = preprocess_text(text)
    # Convert text to TF-IDF features
    X = vectorizer.transform([processed_text])
    # Predict the language
    lang_code = model.predict(X)[0]
    return lang_code

# Function to detect language using langdetect (for non-trained languages)
def detect_language_using_library(text):
    """
    Detects language using langdetect.
    """
    try:
        lang = detect(text)
        return lang
    except Exception as e:
        print(f"Error: {e}")
        return "en"  # Fallback to English

# Function to translate using googletrans
def translate(text, target_lang):
    """
    Translates text using googletrans.
    """
    translator = Translator()
    try:
        translated = translator.translate(text, dest=target_lang)
        return translated.text
    except Exception as e:
        print(f"Error: {e}")
        return text

# Function to convert speech to text
def speech_to_text(input_lang="en-US"):
    """
    Converts speech (audio) to text using the microphone.
    :param input_lang: Language code for speech recognition (e.g., "te-IN" for Telugu).
    """
    recognizer = sr.Recognizer()
    with sr.Microphone() as source:
        print("Listening...")
        recognizer.adjust_for_ambient_noise(source)  # Reduce background noise
        audio = recognizer.listen(source)
        try:
            text = recognizer.recognize_google(audio, language=input_lang)
            print("You said:", text)
            return text
        except sr.UnknownValueError:
            print("Sorry, I could not understand the audio.")
            return None
        except sr.RequestError as e:
            print(f"Could not request results from Google Speech Recognition service; {e}")
            return None

# Function to convert text to speech
def text_to_speech(text, lang="en"):
    """
    Converts text to speech and saves it as an audio file.
    """
    tts = gTTS(text=text, lang=lang)
    tts.save("output.mp3")
    os.system("start output.mp3")  # Play the audio (Windows)
    print("Audio output saved as output.mp3")

# Function to culturally adapt text
def cultural_adaptation(text, target_lang):
    """
    Adapts the translation to the cultural norms and idioms of the target language.
    :param text: Input text.
    :param target_lang: Target language code.
    :return: Culturally adapted translation.
    """
    # Convert text to lowercase for case-insensitive matching
    text_lower = text.lower()

    # Check if the text contains any predefined idioms or phrases
    for phrase, adaptation in cultural_adaptations.get(target_lang, {}).items():
        if phrase in text_lower:
            return adaptation

    # Use TextBlob to detect idioms or provide a generic explanation
    blob = TextBlob(text)
    if len(blob.noun_phrases) > 0:  # Check for potential idioms
        return f"Literal translation: {translate(text, target_lang)} (This may be an idiom.)"

    # If no adaptation is found, return the literal translation
    return translate(text, target_lang)

# Global flag to control the conversation loop
conversation_active = False

# Real-Time Multilingual Conversation Mode
def real_time_conversation(lang1, lang2, update_gui_callback):
    """
    Real-time multilingual conversation mode.
    :param lang1: Language code for Speaker 1.
    :param lang2: Language code for Speaker 2.
    :param update_gui_callback: Function to update the GUI with conversation text.
    """
    global conversation_active
    conversation_active = True

    while conversation_active:
        # Speaker 1 speaks
        print(f"Speaker 1 ({supported_languages[lang1]}), please speak...")
        text1 = speech_to_text(input_lang=f"{lang1}-{lang1.upper()}")
        if text1:
            translated_text1 = translate(text1, lang2)
            update_gui_callback(f"Speaker 1 ({supported_languages[lang1]}): {text1}\nTranslated to {supported_languages[lang2]}: {translated_text1} ð\n", translated_text1, lang2)

        # Speaker 2 speaks
        print(f"Speaker 2 ({supported_languages[lang2]}), please speak...")
        text2 = speech_to_text(input_lang=f"{lang2}-{lang2.upper()}")
        if text2:
            translated_text2 = translate(text2, lang1)
            update_gui_callback(f"Speaker 2 ({supported_languages[lang2]}): {text2}\nTranslated to {supported_languages[lang1]}: {translated_text2} ð\n", translated_text2, lang1)

def stop_conversation():
    """
    Stops the real-time conversation.
    """
    global conversation_active
    conversation_active = False
    print("Conversation stopped.")
