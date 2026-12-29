import google.generativeai as genai

# PASTE YOUR API KEY HERE
API_KEY = "AIzaSyAGHAWrPNEk-pUXS-P9zQ3w094TJc2bM9o" # <--- PASTE YOUR KEY HERE AGAIN

genai.configure(api_key=API_KEY)

print("Checking available models...")
try:
    for m in genai.list_models():
        if 'generateContent' in m.supported_generation_methods:
            print(f"- {m.name}")
except Exception as e:
    print(f"Error: {e}")