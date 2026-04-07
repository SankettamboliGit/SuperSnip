from PIL import Image, ImageDraw
import customtkinter as ctk

class IconFactory:
    @staticmethod
    def create_icon(name, size=(24, 24), color="white"):
        # Create transparent image
        img = Image.new("RGBA", size, (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        
        # Grid helper (assume 24x24)
        c = size[0] // 2
        s = size[0]
        
        # Line width
        w = 2

        if name == "new":
            # Plus
            draw.line((c, 4, c, s-4), fill=color, width=w)
            draw.line((4, c, s-4, c), fill=color, width=w)

        elif name == "copy":
            # Front rect
            draw.rectangle((8, 8, 20, 20), outline=color, width=w)
            # Back rect (partial)
            draw.line((8, 5, 17, 5), fill=color, width=w) # top
            draw.line((20, 8, 23, 8), fill=color, width=w) # Right top stub ? 
            # Simplified: just 2 rects offset
            # Back
            draw.rectangle((4, 4, 14, 14), outline=color, width=w)
            # Front (filled center to hide back?)
            # No, wireframe. 
            # Front Overlap
            draw.rectangle((9, 9, 21, 21), outline=color, width=w) # fill=(0,0,0,0)
            
        elif name == "ai":
            # Sparkles / Stars
            # Big star
            def draw_star(cx, cy, r):
                draw.line((cx, cy-r, cx, cy+r), fill=color, width=w-1)
                draw.line((cx-r, cy, cx+r, cy), fill=color, width=w-1)
            
            draw_star(12, 12, 8)
            draw_star(4, 4, 3)
            draw_star(20, 20, 3)

        elif name == "reset":
            # Circle arrow
            draw.arc((4, 4, 20, 20), start=30, end=330, fill=color, width=w)
            draw.polygon([(20, 12), (24, 8), (16, 8)], fill=color) # Arrowhead roughly

        elif name == "settings":
            # Gear-ish (Circle with knubs?)
            # Simplified: Hexagon?? 
            draw.ellipse((6, 6, 18, 18), outline=color, width=w)
            draw.ellipse((10, 10, 14, 14), fill=color) # dot

        elif name == "close":
            # X
            draw.line((6, 6, 18, 18), fill=color, width=w)
            draw.line((6, 18, 18, 6), fill=color, width=w)

        return ctk.CTkImage(light_image=img, dark_image=img, size=size)
