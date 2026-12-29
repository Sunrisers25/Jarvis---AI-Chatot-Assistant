import os
import subprocess
import platform
from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import google.generativeai as genai

# --- CONFIGURATION ---
API_KEY = "AIzaSyAGHAWrPNEk-pUXS-P9zQ3w094TJc2bM9o" # <--- PASTE YOUR KEY HERE AGAIN

# --- APP LIBRARY (Configure your apps here) ---
# For Windows, common commands are 'calc', 'notepad', 'explorer'.
# For specific apps (like Spotify), you might need the full path.
APP_PATHS = {
    "calculator": "calc",
    "notepad": "notepad",
    "paint": "mspaint",
    "file explorer": "explorer",
    "chrome": "start chrome",
    "cmd": "start cmd",
    "settings": "start ms-settings:",
    "task manager": "taskmgr",
    "vscode": "code",
}

# Configure AI
genai.configure(api_key=API_KEY)
model = genai.GenerativeModel('gemini-2.5-flash')

app = Flask(__name__, template_folder='.')
CORS(app)

# --- SYSTEM PROMPT ---
# We teach JARVIS to return a specific command format when asked to open things.
SYSTEM_INSTRUCTION = """
You are JARVIS, an AI assistant.
1. If the user specifically asks to OPEN an application (like "open notepad", "start calculator"), 
   you must reply ONLY with this specific format: [[OPEN:app_name]].
   Example: If user says "Open calculator", you reply: [[OPEN:calculator]]
   Example: If user says "Launch chrome", you reply: [[OPEN:chrome]]
   
2. If the user wants to chat normally, reply as a helpful, witty AI assistant (max 2 sentences).
"""

chat_session = model.start_chat(history=[
    {"role": "user", "parts": SYSTEM_INSTRUCTION},
    {"role": "model", "parts": "Protocol accepted. I will use the [[OPEN:app_name]] format for commands."}
])

def open_application(app_name):
    """Function to execute system commands"""
    app_name = app_name.lower().strip()
    
    # Check if we know the app
    command = APP_PATHS.get(app_name)
    
    if not command:
        # Try to guess common system commands if not in our list
        command = f"start {app_name}"
    
    try:
        if platform.system() == "Windows":
            os.system(command)
        elif platform.system() == "Darwin": # macOS
            os.system(f"open -a {app_name}")
        else: # Linux
            os.system(f"xdg-open {app_name}")
            
        return f"Opening {app_name}, sir."
    except Exception as e:
        return f"I attempted to open {app_name}, but encountered an error: {str(e)}"

@app.route('/')
def home():
    return render_template('jarvis.html')

@app.route('/chat', methods=['POST'])
def chat():
    user_input = request.json.get('message')
    if not user_input:
        return jsonify({"response": "No input received."})

    print(f"User: {user_input}")

    try:
        # Ask Gemini
        response = chat_session.send_message(user_input)
        ai_text = response.text.strip()

        # --- CHECK FOR COMMANDS ---
        if "[[OPEN:" in ai_text:
            # Extract app name (e.g., "[[OPEN:calculator]]" -> "calculator")
            app_name = ai_text.split("[[OPEN:")[1].split("]]")[0]
            print(f"JARVIS Command Detected: Open {app_name}")
            
            # Execute Python function to open app
            result_message = open_application(app_name)
            return jsonify({"response": result_message})
        
        else:
            # Normal Chat
            clean_text = ai_text.replace("*", "")
            return jsonify({"response": clean_text})

    except Exception as e:
        print(f"Error: {e}")
        return jsonify({"response": "System error. Please check the terminal."})

if __name__ == '__main__':
    print("------------------------------------------------")
    print("JARVIS SYSTEM ONLINE (With System Control)")
    print("------------------------------------------------")
    app.run(debug=True, port=5000)