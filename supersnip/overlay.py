import customtkinter as ctk
from PIL import ImageGrab
import time
import threading

class CaptureOverlay(ctk.CTkToplevel):
    def __init__(self, master, on_capture_callback, delay_seconds=0):
        super().__init__(master)
        
        self.on_capture = on_capture_callback
        self.delay = delay_seconds
        
        # Multi-Monitor Support
        from ctypes import windll
        user32 = windll.user32
        # SM_XVIRTUALSCREEN, SM_YVIRTUALSCREEN, SM_CXVIRTUALSCREEN, SM_CYVIRTUALSCREEN
        x = user32.GetSystemMetrics(76)
        y = user32.GetSystemMetrics(77)
        w = user32.GetSystemMetrics(78)
        h = user32.GetSystemMetrics(79)
        
        self.geometry(f"{w}x{h}+{x}+{y}")
        self.overrideredirect(True)
        self.attributes("-topmost", True)
        self.attributes("-alpha", 0.01) # Start almost invisible for delay countdown
        
        self.configure(bg="black", cursor="arrow")
        
        self.canvas = ctk.CTkCanvas(self, cursor="cross", bg="black", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)

        self.start_x = None
        self.start_y = None
        self.rect_id = None
        
        # State
        self.is_capturing = False
        
        if self.delay > 0:
            self.start_countdown()
        else:
            self.activate_overlay()

    def start_countdown(self):
        # Could show a countdown UI here
        # For now, just wait
        threading.Thread(target=self._wait_and_activate, daemon=True).start()

    def _wait_and_activate(self):
        time.sleep(self.delay)
        self.after(0, self.activate_overlay)

    def activate_overlay(self):
        self.attributes("-alpha", 0.3) # Dim screen
        self.configure(cursor="cross")
        
        self.canvas.bind("<ButtonPress-1>", self.on_press)
        self.canvas.bind("<B1-Motion>", self.on_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_release)
        self.bind("<Escape>", self.cancel)
        self.focus_force()

    def on_press(self, event):
        self.start_x = event.x
        self.start_y = event.y
        self.rect_id = self.canvas.create_rectangle(
            self.start_x, self.start_y, self.start_x, self.start_y, 
            outline="#0A84FF", width=2, dash=(4, 4) # Portfolio Blue, Dashed
        )

    def on_drag(self, event):
        if self.rect_id:
            self.canvas.coords(self.rect_id, self.start_x, self.start_y, event.x, event.y)

    def on_release(self, event):
        if not self.start_x or not self.start_y:
            return

        x1 = min(self.start_x, event.x)
        y1 = min(self.start_y, event.y)
        x2 = max(self.start_x, event.x)
        y2 = max(self.start_y, event.y)

        # Coordinate Fix: Calculate Absolute BEFORE Destroy
        abs_x1 = self.winfo_rootx() + x1
        abs_y1 = self.winfo_rooty() + y1
        abs_x2 = self.winfo_rootx() + x2
        abs_y2 = self.winfo_rooty() + y2

        self.destroy()

        if (x2 - x1) < 10 or (y2 - y1) < 10:
            self.master.on_snip_cancelled() # Too small
            return

        # Slight delay to ensure overlay is gone
        self.master.after(150, lambda: self.capture(abs_x1, abs_y1, abs_x2, abs_y2))

    def capture(self, x1, y1, x2, y2):
        try:
            # bbox = (left, top, right, bottom)
            # x1, y1, x2, y2 are already absolute coordinates now
            image = ImageGrab.grab(bbox=(x1, y1, x2, y2))
            self.on_capture(image)
        except Exception as e:
            print(f"Capture failed: {e}")
            self.master.on_snip_cancelled()

    def cancel(self, event=None):
        self.destroy()
        self.master.on_snip_cancelled()
