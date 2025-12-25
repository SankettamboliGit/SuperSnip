import google.generativeai as genai
import json
import os

def check_models():
    try:
        # Load settings manually to get key
        # Based on list_dir, api_key.json is in supersnip/
        key_path = os.path.join(os.getcwd(), 'supersnip', 'api_key.json')
        
        api_key = None
        if os.path.exists(key_path):
            with open(key_path, 'r') as f:
                data = json.load(f)
                api_key = data.get('api_key')
        
        if not api_key:
            print(f"No API Key found at {key_path}")
            return

        genai.configure(api_key=api_key)
        
        print("Listing available models...")
        for m in genai.list_models():
            if 'generateContent' in m.supported_generation_methods:
                print(f"Name: {m.name}")
                
    except Exception as e:
        print(f"Error listing models: {e}")

if __name__ == "__main__":
    check_models()
