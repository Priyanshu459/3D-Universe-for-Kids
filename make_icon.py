from PIL import Image

def create_icon():
    try:
        img = Image.open('assets/earth_texture.png')
        img.save('assets/icon.ico', format='ICO', sizes=[(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
        print("Successfully created icon at assets/icon.ico")
    except Exception as e:
        print(f"Error creating icon: {e}")

if __name__ == "__main__":
    create_icon()
