from PIL import Image, ImageDraw
import os

os.makedirs("test_images", exist_ok=True)

def create_image(filename, color, text=None):
    img = Image.new('RGB', (300, 300), color=color)
    if text:
        d = ImageDraw.Draw(img)
        # minimal text drawing
        try:
            d.text((10, 10), text, fill=(0, 0, 0))
        except:
            pass
    img.save(os.path.join("test_images", filename))

# Create dummy images that might trigger CLIP (classification might be weak on these but better than nothing)
create_image("test_nature.jpg", (34, 139, 34), "Forest Tree Nature Scenery")
create_image("test_human.jpg", (255, 200, 180), "Human Person Face")
create_image("test_doc.png", (255, 255, 255), "Generic Document Text Page")
create_image("test_screenshot.png", (50, 50, 50), "Screenshot Window Interface Button")

# Advanced Document Tests
create_image("test_passport_gov.png", (240, 240, 255), "PASSPORT REPUBLIC GOVERNMENT ID CARD")
create_image("test_invoice_fin.png", (255, 255, 250), "INVOICE TOTAL AMOUNT DUE TAX PAYMENT")
create_image("test_contract_legal.png", (255, 255, 240), "AGREEMENT CONTRACT TERMS AND CONDITIONS SIGNATURE")

# Advanced Document Tests
create_image("test_passport_gov.png", (240, 240, 255), "PASSPORT REPUBLIC GOVERNMENT ID CARD")
create_image("test_invoice_fin.png", (255, 255, 250), "INVOICE TOTAL AMOUNT DUE TAX PAYMENT")
create_image("test_contract_legal.png", (255, 255, 240), "AGREEMENT CONTRACT TERMS AND CONDITIONS SIGNATURE")

print("Created test images in test_images/")
