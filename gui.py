import tkinter as tk
from tkinter import messagebox, simpledialog, scrolledtext
from translate import translate, cultural_adaptation, supported_languages, cultural_adaptations, save_cultural_adaptations, speech_to_text, text_to_speech, real_time_conversation, stop_conversation
import threading
import os
import time
root = tk.Tk()
root.title("Language Translation App")
input_label = tk.Label(root, text="Enter text or choose audio input:")
input_label.pack()
input_entry = tk.Entry(root, width=50)
input_entry.pack()
def audio_input():
    input_lang = simpledialog.askstring("Input Language", "Enter input language code (e.g., 'te-IN' for Telugu):")
    if input_lang:
        text = speech_to_text(input_lang=input_lang)
        if text:
            input_entry.delete(0, tk.END)
            input_entry.insert(0, text)
        else:
            messagebox.showerror("Error", "Could not recognize audio.")
audio_input_button = tk.Button(root, text="Audio Input", command=audio_input)
audio_input_button.pack()
target_label = tk.Label(root, text="Enter target language code (e.g., 'te' for Telugu):")
target_label.pack()
target_entry = tk.Entry(root, width=50)
target_entry.pack()
def play_audio(text, lang):
    """
    Plays the audio for the given text and language.
    """
    text_to_speech(text, lang)
    time.sleep(2)  
def translate_text():
    text = input_entry.get()
    target_lang = target_entry.get().strip().lower()
    if not text:
        messagebox.showerror("Error", "Please enter text or use audio input.")
        return
    if target_lang not in supported_languages:
        messagebox.showerror("Error", "Invalid language code. Please try again.")
        return
    translated_text = translate(text, target_lang)
    adapted_text = cultural_adaptation(text, target_lang)
    global last_translated_text
    last_translated_text = translated_text
    popup = tk.Toplevel(root)
    popup.title("Translation Results")
    literal_label = tk.Label(popup, text=f"Literal translation: {translated_text}")
    literal_label.pack()
    literal_audio_button = tk.Button(popup, text="ð", command=lambda: play_audio(translated_text, target_lang))
    literal_audio_button.pack()
    adapted_label = tk.Label(popup, text=f"Culturally adapted translation: {adapted_text}")
    adapted_label.pack()
    adapted_audio_button = tk.Button(popup, text="ð", command=lambda: play_audio(adapted_text, target_lang))
    adapted_audio_button.pack()
translate_button = tk.Button(root, text="Translate", command=translate_text)
translate_button.pack()
conversation_text = scrolledtext.ScrolledText(root, width=60, height=10)
conversation_text.pack()


def update_conversation_gui(text, translated_text, lang):
    """
    Updates the conversation text area in the GUI.
    """
    conversation_text.insert(tk.END, text)
    conversation_text.see(tk.END)  
    def play_audio_callback():
        play_audio(translated_text, lang)
    audio_button = tk.Button(conversation_text, text="ð", command=play_audio_callback)
    conversation_text.window_create(tk.END, window=audio_button)
    conversation_text.insert(tk.END, "\n")
def start_real_time_conversation():
    """
    Starts the real-time conversation in a separate thread.
    """
    lang1 = simpledialog.askstring("Speaker 1 Language", "Enter language code for Speaker 1 (e.g., 'en' for English):")
    lang2 = simpledialog.askstring("Speaker 2 Language", "Enter language code for Speaker 2 (e.g., 'te' for Telugu):")
    if lang1 not in supported_languages or lang2 not in supported_languages:
        messagebox.showerror("Error", "Invalid language code. Please try again.")
        return

    
    conversation_thread = threading.Thread(target=real_time_conversation, args=(lang1, lang2, update_conversation_gui))
    conversation_thread.daemon = True  
    conversation_thread.start()
def stop_real_time_conversation():
    """
    Stops the real-time conversation.
    """
    stop_conversation()
    messagebox.showinfo("Info", "Conversation stopped.")
start_button = tk.Button(root, text="Start Conversation", command=start_real_time_conversation)
start_button.pack()
stop_button = tk.Button(root, text="Stop Conversation", command=stop_real_time_conversation)
stop_button.pack()
root.mainloop()
