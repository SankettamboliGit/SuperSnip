# SuperSnip

SuperSnip is an advanced screen capture utility that integrates Optical Character Recognition (OCR) and Google Gemini AI to analyze and understand selected areas of your screen in real time. It is designed as a productivity tool mimicking the Windows 11 Snipping Tool, with enhanced AI capabilities.

## Features

- **Quick Capture:** Seamless screen dimming and region selection for capturing any part of your screen.
- **Instant OCR:** Automatically extracts text from captured images.
- **AI-Powered Insights:** Uses Google Gemini APIs to explain, summarize, or answer questions directly based on the capture.
- **Sleek UI:** Modern, dark-mode focused, glassmorphism interface built with CustomTkinter.

## Installation

1. Clone the repository.
2. Install the necessary dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. *(Optional)* Install Tesseract OCR on your system if you want the local OCR fallback. Ensure `tesseract.exe` is installed and the path is correctly set.

## Running the Application

To start the app, simply run:

```bash
python run.py
```

From the app, you can enter your Gemini API key securely in the Settings menu to enable advanced AI analysis features.

## Hotkeys (coming soon/when configured globally)
- `Win+S` equivalent (via UI configuration or system bindings).
