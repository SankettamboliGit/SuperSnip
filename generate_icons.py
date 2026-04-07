from PIL import Image, ImageDraw
import os

def create_icon(name, filename):
    size = (64, 64) # High res for alias
    img = Image.new("RGBA", size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    white = (255, 255, 255, 255)
    w = 4 # stroke width

    if name == "new":
        draw.line((32, 10, 32, 54), fill=white, width=w)
        draw.line((10, 32, 54, 32), fill=white, width=w)
    
    elif name == "copy":
        # Front
        draw.rectangle((24, 24, 54, 54), outline=white, width=w)
        # Back (partial)
        draw.line((24, 18, 50, 18), fill=white, width=w)
        draw.line((54, 24, 54, 20), fill=white, width=w)
        draw.line((18, 24, 18, 50), fill=white, width=w)
        draw.line((24, 54, 20, 54), fill=white, width=w)
        # Corner
        draw.line((18, 18, 24, 18), fill=white, width=w)
        draw.line((18, 18, 18, 24), fill=white, width=w)

    elif name == "ai":
        # Stars
        def star(cx, cy, r):
            draw.line((cx, cy-r, cx, cy+r), fill=white, width=w-1)
            draw.line((cx-r, cy, cx+r, cy), fill=white, width=w-1)
        star(32, 32, 20)
        star(12, 12, 8)
        star(52, 52, 8)

    elif name == "reset":
        draw.arc((10, 10, 54, 54), start=30, end=330, fill=white, width=w)
        # Arrowhead
        draw.polygon([(54, 32), (64, 22), (48, 22)], fill=white)

    elif name == "settings":
        draw.ellipse((16, 16, 48, 48), outline=white, width=w)
        draw.ellipse((28, 28, 36, 36), fill=white)

    elif name == "close":
        draw.line((16, 16, 48, 48), fill=white, width=w)
        draw.line((16, 48, 48, 16), fill=white, width=w)

    img.save(f"d:/AntiGravity Project/assets/icons/{filename}")

os.makedirs("d:/AntiGravity Project/assets/icons", exist_ok=True)
create_icon("new", "new.png")
create_icon("copy", "copy.png")
create_icon("ai", "ai.png")
create_icon("reset", "reset.png")
create_icon("settings", "settings.png")
create_icon("close", "close.png")
print("Icons generated.")
