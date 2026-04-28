from PIL import ImageDraw, ImageFont

def add_watermark(image, text="OWNER"):
    image = image.convert("RGB")
    draw = ImageDraw.Draw(image)

    width, height = image.size

    try:
        font = ImageFont.truetype("arial.ttf", 28)
    except:
        font = ImageFont.load_default()

    position = (width - 180, height - 50)
    draw.text(position, text, fill=(255, 255, 255), font=font)

    return image