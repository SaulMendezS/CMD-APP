from PIL import Image, ImageSequence
import numpy as np
import os
import time
import shutil
from colorama import init
import msvcrt

init()

ASCII_CHARS = " .:-=+*#%@"

def clear():
    os.system("cls" if os.name == "nt" else "clear")

def rgb_to_ansi(r, g, b):
    return f"\033[38;2;{r};{g};{b}m"

def frame_to_ascii(img, width=80, color=True):
    img = img.convert("RGB")
    w, h = img.size
    aspect_ratio = h / w
    new_height = int(width * aspect_ratio * 0.55)
    img = img.resize((width, new_height))

    pixels = np.array(img)
    ascii_frame = ""

    for row in pixels:
        for r, g, b in row:
            brightness = int((r + g + b) / 3)
            char = ASCII_CHARS[brightness * len(ASCII_CHARS) // 256]

            if color:
                ascii_frame += rgb_to_ansi(r, g, b) + char
            else:
                ascii_frame += char
        ascii_frame += "\033[0m\n"

    return ascii_frame


def play_gif(path, speed=None, width=None, color=True):
    if width is None:
        cols = shutil.get_terminal_size().columns
        width = int(cols * 0.75)

    try:
        gif = Image.open(path)
    except:
        print("❌ Error: No se pudo abrir el GIF")
        input("Presiona Enter para volver al menú...")
        return

    frames = []
    print("\nConvirtiendo GIF a ASCII, espera...\n")

    for frame in ImageSequence.Iterator(gif):
        frames.append(frame_to_ascii(frame, width, color))

    if len(frames) == 0:
        print("❌ El GIF no contiene frames válidos")
        return

    print(f"✔️ {len(frames)} frames convertidos. Reproduciendo... (Presiona Q para salir)")
    time.sleep(1)

    delay = gif.info.get("duration", 20) / 1000
    if speed:
        delay = speed

    while True:
        for f in frames:
            clear()
            print(f)

            if msvcrt.kbhit():
                key = msvcrt.getch()
                if key == b'q':
                    return

            time.sleep(delay)
