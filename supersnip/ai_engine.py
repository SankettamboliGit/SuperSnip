import google.generativeai as genai
from typing import Generator
import time
import threading

class PromptRouter:
    @staticmethod
    def route(text_content: str, mode: str = "auto") -> str:
        if not text_content:
            return "The image contains no readable text."

        base_context = f"Context Text:\n{text_content}\n\nTask:"

        if mode == "auto":
             return f"{base_context} Briefly explain the meaning of this text or answer the question directly. Keep it concise."
        
        if mode == "explain":
            return f"{base_context} Provide a concise explanation of the text."

        if mode == "answer":
            return f"{base_context} Solve the question. Provide ONLY the final answer or option. Do NOT explain."

        if mode == "summary":
            return f"{base_context} Summarize this text into bullet points."

        return f"{base_context} {text_content}"

class LLMEngine:
    def __init__(self, api_key):
        self.api_key = api_key
        self.last_request_time = 0
        self.cooldown_seconds = 5
        self._last_configured_key = None
        self._lock = threading.Lock()

    def generate_stream(self, prompt: str, image=None) -> Generator[str, None, None]:
        if not self.api_key:
            yield "Error: No API Key configured."
            return

        # Throttling
        with self._lock:
            current_time = time.time()
            elapsed = current_time - self.last_request_time
            if elapsed < self.cooldown_seconds:
                wait_time = int(self.cooldown_seconds - elapsed)
                yield f"AI is cooling down... please wait {wait_time}s."
                return

            self.last_request_time = time.time()

        # Try multiple models in order of preference/speed
        # Based on available models for this key/region
        candidates = [
            'gemini-2.0-flash',
            'gemini-2.0-flash-lite',
            'gemini-flash-latest',
            'gemini-1.5-pro-latest',
        ]

        model = None
        last_error = None

        if self.api_key != self._last_configured_key:
            genai.configure(api_key=self.api_key)
            self._last_configured_key = self.api_key

        for model_name in candidates:
            try:
                model = genai.GenerativeModel(model_name)
                contents = [prompt]
                if image:
                    contents.append(image)
                # Test generation (start stream) to see if model works
                response = model.generate_content(contents, stream=True)
                
                # If we get here without error, the model is valid
                for chunk in response:
                    try:
                        if chunk.text:
                            yield chunk.text
                    except Exception:
                         pass
                return # Success, exit
            except Exception as e:
                # Store error and try next model
                last_error = e
                continue
        
        # If all failed
        yield f"AI Error: All models failed. Last error: {str(last_error)}"
