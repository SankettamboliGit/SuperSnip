import pytesseract
import google.generativeai as genai
import shutil
import os

# If you have Tesseract installed locally, set path here if not in PATH
tesseract_path = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
if shutil.which('tesseract') is None and os.path.exists(tesseract_path):
    pytesseract.pytesseract.tesseract_cmd = tesseract_path

class OCREngine:
    def __init__(self, settings_manager=None):
        """Initialize OCR engine.
        Lazy checks for API key. Does NOT raise error at init to allow app usage without key.
        """
        self.settings = settings_manager
        self.model = None
        self._last_configured_key = None
        self._ensure_gemini()

    def _ensure_gemini(self):
        if not self.settings:
            return
            
        current_key = getattr(self.settings, 'api_key', None)
        if current_key and current_key != self._last_configured_key:
             try:
                genai.configure(api_key=current_key)
                self.model = genai.GenerativeModel('gemini-1.5-flash')
                self._last_configured_key = current_key
             except:
                pass # Fail silently at init, will fallback later

    def extract_text(self, image) -> str:
        """Extract text from a PIL Image.
        Tries Gemini Vision first; on failure falls back to Tesseract.
        Provides explicit error messages for missing dependencies.
        """
        self._ensure_gemini()
        # 1. Gemini Vision (high accuracy) if available
        if self.model:
            try:
                response = self.model.generate_content(["Perform OCR on this image. Return ONLY the text found.", image])
                return response.text.strip()
            except Exception as e:
                print(f"Gemini OCR Failed: {e}")
        
        if not shutil.which('tesseract') and not os.path.exists(tesseract_path):
            raise RuntimeError('Tesseract OCR is not installed or not in PATH. Install it to enable OCR fallback.')
        try:
            return pytesseract.image_to_string(image)
        except Exception as te:
            raise RuntimeError(f"Tesseract OCR failed: {te}")
