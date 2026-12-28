from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

out_dir = Path("assets")
out_dir.mkdir(exist_ok=True)

size = 256
img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
draw = ImageDraw.Draw(img)
draw.rounded_rectangle((12, 12, size - 12, size - 12), radius=52, fill=(15, 23, 42), outline=(56, 189, 248), width=14)
try:
    font = ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", size=112)
except Exception:
    font = ImageFont.load_default()
text = "LT"
bbox = draw.textbbox((0, 0), text, font=font)
tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
draw.text(((size - tw) / 2 - bbox[0], (size - th) / 2 - bbox[1]), text, font=font, fill=(56, 189, 248))

img.save(out_dir / "suite.ico", sizes=[(256, 256), (128, 128), (64, 64), (48, 48), (32, 32), (16, 16)])
print("Icono generado en assets/suite.ico")