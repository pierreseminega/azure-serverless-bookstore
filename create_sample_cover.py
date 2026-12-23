
from PIL import Image, ImageDraw

image = Image.new(
    "RGB",
    (1200, 1800),
    color="white"
)

draw = ImageDraw.Draw(image)

draw.rectangle(
    (40, 40, 1160, 1760),
    outline="black",
    width=8
)

draw.text(
    (300, 650),
    "AZURE SERVERLESS",
    fill="black"
)

draw.text(
    (350, 750),
    "APPLICATIONS",
    fill="black"
)

draw.text(
    (400, 1000),
    "BOOK COVER",
    fill="black"
)

image.save("sample_book_cover.jpg", quality=95)

print("Sample book cover created successfully.")
print("Image dimensions: 1200 x 1800")