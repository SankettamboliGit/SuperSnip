import customtkinter as ctk
from .theme import *

class CTkToolTip:
    """
    Hover-based tooltip for any widget.
    """
    def __init__(self, widget, text=""):
        self.widget = widget
        self.text = text
        self.tooltip_window = None
        self.id = None
        self.x = self.y = 0

        self.widget.bind("<Enter>", self.enter)
        self.widget.bind("<Leave>", self.leave)
        self.widget.bind("<ButtonPress>", self.leave)

    def enter(self, event=None):
        self.schedule()

    def leave(self, event=None):
        self.unschedule()
        self.hide_tooltip()

    def schedule(self):
        self.unschedule()
        self.id = self.widget.after(500, self.show_tooltip)

    def unschedule(self):
        id = self.id
        self.id = None
        if id:
            self.widget.after_cancel(id)

    def show_tooltip(self, event=None):
        x = y = 0
        x, y, cx, cy = self.widget.bbox("insert")
        x += self.widget.winfo_rootx() + 25
        y += self.widget.winfo_rooty() + 25
        
        # Create a Toplevel window
        self.tooltip_window = ctk.CTkToplevel(self.widget)
        self.tooltip_window.wm_overrideredirect(True)
        self.tooltip_window.wm_geometry(f"+{x}+{y}")
        self.tooltip_window.attributes("-topmost", True)
        self.tooltip_window.attributes("-transparentcolor", "black") # Hack for shape if needed

        label = ctk.CTkLabel(
            self.tooltip_window, 
            text=self.text, 
            justify="left",
            fg_color="#111111",
            text_color="#E0E0E0",
            corner_radius=4,
            font=("Segoe UI", 10),
            padx=8,
            pady=4
        )
        label.pack()

    def hide_tooltip(self):
        tw = self.tooltip_window
        self.tooltip_window = None
        if tw:
            tw.destroy()

class HoverButton(ctk.CTkButton):
    """
    A specific button style that mimics Windows 11 toolbars.
    Transparent background by default, slight grey on hover.
    """
    def __init__(self, master, text="", command=None, width=64, height=36, icon=None, tooltip="", accent=False, **kwargs):
        
        fg = kwargs.pop("fg_color", "transparent")
        hover = kwargs.pop("hover_color", HOVER_SURFACE)
        txt_col = kwargs.pop("text_color", TEXT_COLOR)
        
        if accent:
            fg = ACCENT_COLOR
            hover = ACCENT_HOVER
            
        # Handle font priority
        if "font" in kwargs:
            font_to_use = kwargs.pop("font")
        else:
            font_to_use = FONT_ICON if not text or len(text) < 3 else FONT_BOLD
            
        super().__init__(
            master,
            text=text,
            command=command,
            width=width,
            height=height,
            corner_radius=BUTTON_CORNER, 
            fg_color=fg,
            hover_color=hover,
            text_color=txt_col,
            font=font_to_use,
            border_width=0,
            **kwargs
        )
        
        if tooltip:
            CTkToolTip(self, tooltip)

class GlassFrame(ctk.CTkFrame):
    """
    Premium container with subtle border and glass feel.
    """
    def __init__(self, master, corner_radius=12, **kwargs):
        super().__init__(
            master, 
            fg_color=BG_COLOR, 
            bg_color="transparent",
            corner_radius=corner_radius,
            border_width=1,
            border_color=BORDER_COLOR,
            **kwargs
        )
