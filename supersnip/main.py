import customtkinter as ctk
import threading
import sys
import json
from ctypes import windll

# Local Imports
from .theme import *
from .ui_components import HoverButton, GlassFrame, CTkToolTip
from .overlay import CaptureOverlay
from .theme import *
from .ui_components import HoverButton, GlassFrame, CTkToolTip
from .overlay import CaptureOverlay
from .theme import *
from .ui_components import HoverButton, GlassFrame, CTkToolTip
from .overlay import CaptureOverlay
from .ocr_engine import OCREngine
from .ai_engine import LLMEngine, PromptRouter
import webbrowser
import urllib.parse
import io
import subprocess

import os

# --- Configuration Management (Merged) ---
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SETTINGS_FILE = os.path.join(BASE_DIR, "settings.json")
API_KEY_FILE = os.path.join(BASE_DIR, "api_key.json")

class SettingsManager:
    def __init__(self):
        self.settings = self.load_settings()
        self.api_key = self.load_api_key()

    def load_settings(self):
        try:
            with open(SETTINGS_FILE, "r") as f:
                return json.load(f)
        except FileNotFoundError:
            return {"delay": 0, "mode": "rect", "ai_visible": False}

    def save_settings(self):
        with open(SETTINGS_FILE, "w") as f:
            json.dump(self.settings, f)

    def load_api_key(self):
        try:
            with open(API_KEY_FILE, "r") as f:
                data = json.load(f)
                return data.get("api_key", "")
        except FileNotFoundError:
            return ""

    def save_api_key(self, key):
        self.api_key = key
        with open(API_KEY_FILE, "w") as f:
            json.dump({"api_key": key}, f)

    def get(self, key, default=None):
        return self.settings.get(key, default)

    def set(self, key, value):
        self.settings[key] = value
        self.save_settings()

# --- Toolbar Class (Merged) ---
# --- Toolbar Class (Merged) ---
class SnipToolbar(ctk.CTkToplevel):
    def __init__(self, master, settings_manager: SettingsManager, on_snip_start, on_settings_open, trigger_ai_callback):
        super().__init__(master)
        self.settings = settings_manager
        self.on_snip_start = on_snip_start
        self.on_settings_open = on_settings_open
        self.trigger_ai_callback = trigger_ai_callback
        
        # 1. FIXED WINDOW SIZE (Non-Negotiable)
        self.overrideredirect(True)
        self.attributes("-topmost", True)
        self.attributes("-alpha", GLASS_ALPHA) 
        
        # Width: 520px (Tighter layout). Height: 220px (Fixed). Toolbar (48) + Preview (84) + AI (84) + Padding (~4)
        WIDTH = 520
        HEIGHT = 220
        sw = self.winfo_screenwidth()
        sw = self.winfo_screenwidth()
        self.geometry(f"{WIDTH}x{HEIGHT}+{sw//2 - WIDTH//2}+100")
        
        # Standard Window Configuration
        self.configure(fg_color=BG_COLOR)
        
        # 2. MAIN CONTAINER (Glass Frame)
        # Restore standard pack layout for stability
        self.container = GlassFrame(self, corner_radius=CORNER_RADIUS)
        self.container.pack(fill="both", expand=True, padx=0, pady=0)
        self.container.pack_propagate(False) # LOCK SIZE
        
        # --- ROW 1: TOOLBAR (Fixed 48px) ---
        self.top_bar = ctk.CTkFrame(self.container, fg_color="transparent", height=48)
        self.top_bar.pack(fill="x", padx=GRID, pady=0)
        self.top_bar.pack_propagate(False) # LOCK HEIGHT

        # [New]
        self.btn_new = HoverButton(
            self.top_bar, text="＋ New", width=72, height=36,
            accent=True, command=self.trigger_snip, tooltip="Start (Win+S)", font=FONT_BOLD
        )
        self.btn_new.pack(side="left", padx=(0, GRID), pady=6)

        # [Mode Dropdown] (Removed per user request)
        self.settings.set("mode", "rect") # Enforce rect mode
        # self.combo_mode removed

        # [Copy Image]
        self.btn_copy = HoverButton(
            self.top_bar, text="Copy Img", width=70, height=36,
            command=self.copy_to_clipboard, tooltip="Copy Image", font=FONT_MAIN
        )
        self.btn_copy.pack(side="left", padx=(0, GRID), pady=6)

        # [Copy AI Text] (New Button replacing Dropdown)
        self.btn_copy_ai = HoverButton(
            self.top_bar, text="Copy AI", width=70, height=36,
            command=self.copy_ai_text, tooltip="Copy AI Explanation", font=FONT_MAIN
        )
        self.btn_copy_ai.pack(side="left", padx=(0, 0), pady=6)

        # [Reset]
        self.btn_reset = HoverButton(
            self.top_bar, text="Reset", width=60, height=36,
            command=self.reset_all, tooltip="Clear All", font=FONT_MAIN
        )
        self.btn_reset.pack(side="left", padx=(GRID, 0), pady=6)

        # [Spacer] (Only One)
        ctk.CTkLabel(self.top_bar, text="").pack(side="left", expand=True, fill="x")

        # [Close] (Rightmost)
        self.btn_close = HoverButton(
            self.top_bar, text="✕", width=36, height=36, 
            command=self.quit_app, tooltip="Close", font=FONT_BOLD
        )
        self.btn_close.pack(side="right", padx=(GRID, 0), pady=6)

        # [Settings]
        self.btn_settings = HoverButton(
            self.top_bar, text="⚙", width=36, height=36, 
            command=self.on_settings_open, tooltip="Settings", font=FONT_ICON
        )
        self.btn_settings.pack(side="right", padx=(0, 0), pady=6)

        # --- ROW 2: CONTENT AREA (Fixed Grid) ---
        self.content_area = ctk.CTkFrame(self.container, fg_color="transparent")
        self.content_area.pack(fill="both", expand=True, padx=GRID, pady=(0, GRID))
        
        # A. PREVIEW PANEL (Top Half)
        # Fixed height for OCR (Small)
        # Fixed height for OCR (Small)
        self.preview_frame = ctk.CTkFrame(self.content_area, fg_color=SURFACE_COLOR, corner_radius=6, border_width=1, border_color=BORDER_COLOR, height=90)
        self.preview_frame.pack(fill="x", expand=False, pady=(0, GRID))
        self.preview_frame.pack_propagate(False) # Enforce height
        self.preview_label = ctk.CTkLabel(self.preview_frame, text="Ready to Snip", text_color=TEXT_DIM, font=FONT_MAIN)
        self.preview_label.place(relx=0.5, rely=0.5, anchor="center")
        # Textbox for OCR content
        self.preview_textbox = ctk.CTkTextbox(self.preview_frame, height=80, fg_color=SURFACE_COLOR, text_color=TEXT_COLOR, wrap="word", font=FONT_MAIN, border_width=1, border_color=BORDER_COLOR, corner_radius=4)
        self.preview_textbox.pack(fill="both", expand=True, padx=4, pady=4)
        self.preview_textbox.configure(state="disabled")

        # B. AI PANEL (Bottom Half)
        # Takes remaining space
        self.ai_frame = ctk.CTkFrame(self.content_area, fg_color=SURFACE_COLOR, corner_radius=6, border_width=1, border_color=BORDER_COLOR)
        # Pack with expand=True so it shares space
        self.ai_frame.pack(fill="both", expand=True, pady=(GRID, 0))
        
        # AI Output (Textbox for selection support)
        # AI Output (Textbox for selection support)
        # Consistent borders and spacing
        self.ai_textbox = ctk.CTkTextbox(self.ai_frame, height=80, fg_color=SURFACE_COLOR, text_color=TEXT_DIM, wrap="word", font=FONT_MAIN, border_width=1, border_color=BORDER_COLOR, corner_radius=4)
        # Use pack like preview_textbox
        self.ai_textbox.pack(fill="both", expand=True, padx=4, pady=4)
        self.ai_textbox.insert("0.0", "AI insights will appear here...")
        self.ai_textbox.configure(state="disabled")

        # Dragging (Bind to ALL top bar elements to ensure it works)
        for w in [self.container, self.top_bar, self.btn_new, self.btn_copy, self.btn_copy_ai, self.btn_reset,
                  self.btn_settings, self.btn_close, self.ai_frame, self.preview_frame]:
             try:
                w.bind("<ButtonPress-1>", self.start_drag)
                w.bind("<B1-Motion>", self.do_drag)
             except:
                pass

    def trigger_snip(self):
        # Reset preview UI for new snip
        self.preview_label.configure(text="Ready to Snip", text_color=TEXT_DIM)
        self.preview_label.place(relx=0.5, rely=0.5, anchor="center")
        self.preview_textbox.configure(state="normal")
        self.preview_textbox.delete("0.0", "end")
        self.preview_textbox.configure(state="disabled")
        self.preview_textbox.configure(state="disabled")
        # Do not force hide AI panel; allow it to persist
        # if self.ai_panel_visible:
        #    self.toggle_ai_panel(False)
        self.on_snip_start()

    def set_mode(self, choice):
        mapping = {"Rect": "rect", "Window": "window", "Full": "full", "Free": "free"}
        self.settings.set("mode", mapping.get(choice, "rect"))

    def set_delay(self, choice):
        mapping = {"No delay": 0, "3s": 3, "5s": 5, "10s": 10}
        val = mapping.get(choice, 0)
        self.settings.set("delay", val)




    def handle_ai_command(self, choice):
        # Deprecated logic kept for safety or remove? 
        # User removed dropdown, but logic might be called elsewhere.
        pass

    def copy_to_clipboard(self):
        # Trigger copy callback via main app
        self.master.copy_last_image()

    def copy_ai_text(self):
        try:
            text = self.ai_textbox.get("0.0", "end").strip()
            if text and text != "AI insights will appear here...":
                self.master.clipboard_clear()
                self.master.clipboard_append(text)
                self.master.update()
                self.update_preview_text("AI Text Copied!")
        except Exception as e:
            print(f"Copy AI failed: {e}")

    def reset_all(self):
        # Clear UI
        self.preview_label.configure(text="Ready to Snip", text_color=TEXT_DIM)
        self.preview_textbox.configure(state="normal")
        self.preview_textbox.delete("0.0", "end")
        self.preview_textbox.configure(state="disabled")
        
        self.ai_textbox.configure(state="normal")
        self.ai_textbox.delete("0.0", "end")
        self.ai_textbox.insert("0.0", "AI insights will appear here...")
        self.ai_textbox.configure(text_color=TEXT_DIM, state="disabled")
        
        # Clear Data in Master
        self.master.last_image = None
        self.master.last_ocr_text = None
        
        self.update_preview_text("Reset Complete")

    def update_preview_text(self, text):
        self.preview_label.configure(text=text)

    def update_ai_text(self, text, append=False):
        self.ai_textbox.configure(state="normal")
        current = self.ai_textbox.get("0.0", "end").strip()
        
        if not append or current == "AI insights will appear here..." or current == "":
             self.ai_textbox.delete("0.0", "end")
             self.ai_textbox.insert("0.0", text)
        else:
             self.ai_textbox.insert("end", text)
            
        self.ai_textbox.configure(text_color=TEXT_COLOR if text != "AI insights will appear here..." else TEXT_DIM)
        self.ai_textbox.configure(state="disabled")

    def toggle_ai_panel(self, show: bool):
        if show:
            # Expand window significantly (vertical) for massive AI box
            # Expand window significantly (vertical) for massive AI box
            self.geometry(f"520x700")
            self.content_area.pack(fill="both", expand=True, padx=GRID, pady=(0, GRID))
            
            # Pack AI frame to share space
            if not self.ai_frame.winfo_ismapped():
                 self.ai_frame.pack(fill="both", expand=True, pady=(GRID, 0))

            self.update_ai_text("AI will explain the selected area...", append=False)
            self.settings.set("ai_visible", True)
            if hasattr(self, 'last_ocr_text'):
                self.trigger_ai_callback()
        else:
            # Collapse window to toolbar only
            self.content_area.pack_forget()
            self.geometry(f"520x48")
            self.settings.set("ai_visible", False)

    def start_drag(self, event):
        self.x = event.x
        self.y = event.y

    def do_drag(self, event):
        x_delta = event.x - self.x
        y_delta = event.y - self.y
        new_x = self.winfo_x() + x_delta
        new_y = self.winfo_y() + y_delta
        self.geometry(f"+{new_x}+{new_y}")

    def quit_app(self):
        self.master.quit_app()


# --- Main Application Class (Merged) ---
class SuperSnipApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        try:
            windll.shcore.SetProcessDpiAwareness(1)
        except Exception:
            pass

        self.withdraw() 
        
        # Managers
        # Managers
        self.settings = SettingsManager()
        self.ocr_engine = OCREngine(self.settings)
        self.llm_engine = LLMEngine(self.settings.api_key)
        
        # Components
        self.toolbar_window = None
        self.overlay_window = None
        self.last_image = None
        
        # Show initial toolbar
        self.show_toolbar()

    def show_toolbar(self):
        if self.toolbar_window and self.toolbar_window.winfo_exists():
            self.toolbar_window.deiconify()
            self.toolbar_window.lift()
            self.toolbar_window.focus_force()
        else:
            self.toolbar_window = SnipToolbar(
                self, 
                self.settings, 
                on_snip_start=self.start_snip_flow,
                on_settings_open=self.open_settings,
                trigger_ai_callback=self.run_ai_analysis
            )
            self.toolbar_window.protocol("WM_DELETE_WINDOW", self.quit_app)

    def start_snip_flow(self):
        delay = self.settings.get("delay")
        if self.toolbar_window:
            self.toolbar_window.withdraw()
        self.overlay_window = CaptureOverlay(
            self, 
            on_capture_callback=self.on_snip_captured,
            delay_seconds=delay
        )

    def on_snip_cancelled(self):
        if self.toolbar_window:
            self.toolbar_window.deiconify()

    def on_snip_captured(self, image):
        self.last_image = image
        # Do not copy to clipboard automatically based on user request "do not save the screen shot"
        if self.toolbar_window:
            self.toolbar_window.deiconify()
            self.toolbar_window.update_preview_text("Processing...")
            # If panels were hidden, auto-show them for results per "live conversation" request
            if not self.settings.get("ai_visible", True):
                self.toolbar_window.toggle_ai_panel(True)
        
        threading.Thread(target=self.process_ocr_only, args=(image,), daemon=True).start()

    def copy_last_image(self):
        if self.last_image:
            # Copy to clipboard using PowerShell for robustness without extra deps
            try:
                output = io.BytesIO()
                self.last_image.save(output, format="PNG")
                # Save to temp file
                temp_path = os.path.join(os.getenv('TEMP'), 'supersnip_clip.png')
                self.last_image.save(temp_path, "PNG")
                # PowerShell command
                cmd = f"powershell -command \"Add-Type -AssemblyName System.Windows.Forms; [System.Windows.Forms.Clipboard]::SetImage([System.Drawing.Image]::FromFile('{temp_path}'))\""
                subprocess.run(cmd, shell=True)
                self.toolbar_window.update_preview_text("Copied to Clipboard!")
            except Exception as e:
                print(f"Copy failed: {e}")
                self.toolbar_window.update_preview_text("Copy failed.")

    def process_ocr_only(self, image):
        try:
            text = self.ocr_engine.extract_text(image)
        except Exception as e:
            # Capture OCR failure message
            text = f"OCR Failed. {str(e)}"
        self.toolbar_window.after(0, lambda: self.on_ocr_done(text))

    def on_ocr_done(self, text):
        self.last_ocr_text = text
        # Hide placeholder label and show OCR textbox
        self.toolbar_window.preview_label.place_forget()
        self.toolbar_window.preview_textbox.configure(state="normal")
        self.toolbar_window.preview_textbox.delete("0.0", "end")
        self.toolbar_window.preview_textbox.insert("0.0", text)
        self.toolbar_window.preview_textbox.configure(state="disabled")
        # If OCR failed, display error in AI panel as well
        if text.startswith("OCR Failed"):
            self.toolbar_window.update_ai_text(text, append=False)
        else:
            # Update AI panel with placeholder awaiting analysis
            # Update AI panel with placeholder or trigger analysis
            self.toolbar_window.update_ai_text("AI will explain the selected area using OCR text.", append=False)
            # Fix: Check settings instead of missing attribute
            if self.settings.get("ai_visible", True):
                self.run_ai_analysis()

    def run_ai_analysis(self):
        if not hasattr(self, 'last_ocr_text') or not self.last_ocr_text:
            self.toolbar_window.update_ai_text("No snip to analyze.")
            return

        text_to_search = self.last_ocr_text.strip()
        if not text_to_search or text_to_search.startswith("OCR Failed"):
             self.toolbar_window.update_ai_text("OCR Failed. Cannot analyze.")
             return
             
        # Start AI Stream (Restored)
        threading.Thread(target=self.process_ai, args=(self.last_image, text_to_search), daemon=True).start()

    def process_ai(self, image, text):
        self.toolbar_window.after(0, lambda: self.toolbar_window.update_ai_text("Thinking...", append=False))
        
        prompt = PromptRouter.route(text, mode="auto")
        try:
            stream = self.llm_engine.generate_stream(prompt, image)
            # Clear previous AI text
            self.toolbar_window.after(0, lambda: self.toolbar_window.update_ai_text("", append=False))
            
            for chunk in stream:
                self.toolbar_window.after(0, lambda t=chunk: self.toolbar_window.update_ai_text(t, append=True))
        except Exception as e:
            self.toolbar_window.after(0, lambda: self.toolbar_window.update_ai_text(f"Error: {e}", append=False))

    def open_settings(self):
        dialog = ctk.CTkInputDialog(text="Enter Google Gemini API Key:", title="Settings")
        key = dialog.get_input()
        if key:
            self.settings.save_api_key(key)
            self.llm_engine.api_key = key

    def quit_app(self):
        self.quit()
        sys.exit()

if __name__ == "__main__":
    app = SuperSnipApp()
    app.mainloop()
