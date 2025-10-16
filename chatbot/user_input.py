import speech_recognition as sr
from flask import Flask, request, jsonify

app = Flask(__name__)

class UserInput:
    @staticmethod
    def get_text_input():
        """Get text input from user"""
        # For web interface
        if request.method == 'POST':
            data = request.get_json()
            return data.get('text', '')
        
        # For CLI testing
        return input("You: ")
    
    @staticmethod
    def get_voice_input():
        """Get voice input from user"""
        recognizer = sr.Recognizer()
        with sr.Microphone() as source:
            print("Listening...")
            audio = recognizer.listen(source)
            
            try:
                text = recognizer.recognize_google(audio)
                print(f"You said: {text}")
                return text
            except Exception as e:
                print("Sorry, I didn't catch that.")
                return ""

# Example usage
if __name__ == "__main__":
    ui = UserInput()
    print("Type something or say it:")
    input_method = input("Choose input method (text/voice): ").lower()
    
    if input_method == "voice":
        user_input = ui.get_voice_input()
    else:
        user_input = ui.get_text_input()
    
    print(f"Processed input: {user_input}")