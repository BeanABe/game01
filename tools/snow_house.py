# Author: Vu Le Minh
# Puts snow on the blue roof tiles of house.png. Usage: python tools/snow_house.py
from PIL import Image

im = Image.open('public/assets/house.png').convert('RGBA')
px = im.load()
for y in range(im.height):
    for x in range(im.width):
        r, g, b, a = px[x, y]
        if a and b > r + 12 and b >= g and r < 150 and max(r, g, b) > 60:
            k = min(1, 0.55 + (r + g + b) / 780)
            px[x, y] = (int(150 + 95 * k), int(165 + 84 * k), int(185 + 68 * k), a)
im.save('public/assets/house-snow.png')
