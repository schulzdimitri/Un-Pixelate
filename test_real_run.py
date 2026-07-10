import os
from PIL import Image
from unpixelate.converter import PixelPerfectConverter

# Create a small pixel art image
img = Image.new("RGBA", (16, 16), (255, 255, 255, 255))
pixels = img.load()

# Draw a red smiley face
for x in range(4, 12):
    pixels[x, 3] = (0, 0, 0, 255)
    pixels[x, 12] = (0, 0, 0, 255)
for y in range(4, 12):
    pixels[3, y] = (0, 0, 0, 255)
    pixels[12, y] = (0, 0, 0, 255)

# Eyes
pixels[6, 6] = (0, 0, 255, 255)
pixels[9, 6] = (0, 0, 255, 255)

# Mouth
pixels[5, 9] = (255, 0, 0, 255)
pixels[10, 9] = (255, 0, 0, 255)
for x in range(6, 10):
    pixels[x, 10] = (255, 0, 0, 255)

os.makedirs("output", exist_ok=True)
img.save("output/smiley.png")

PixelPerfectConverter.convert("output/smiley.png", "output/smiley.svg")
print("Pixel-perfect smiley converted to output/smiley.svg")
