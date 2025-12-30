import os
import json
import shutil
from player import play_gif
import tkinter as tk
from tkinter import filedialog


GIF_FOLDER = "gifs"
CONFIG_FILE = "config.json"

# ============================================================
#   CONFIG
# ============================================================
def cargar_config():
    if not os.path.exists(CONFIG_FILE):
        data = {"favoritos": [], "configs": {}}
        guardar_config(data)
        return data
        
    with open(CONFIG_FILE, "r") as f:
        return json.load(f)

def guardar_config(data):
    with open(CONFIG_FILE, "w") as f:
        json.dump(data, f, indent=4)

config = cargar_config()

# ============================================================
#   SISTEMA
# ============================================================
def listar_gifs():
    if not os.path.exists(GIF_FOLDER):
        os.makedirs(GIF_FOLDER)
    return [f for f in os.listdir(GIF_FOLDER) if f.lower().endswith(".gif")]

def titulo_hacker():
    os.system("cls")
    print("""
 ██████╗  █████╗ ███████╗ █████╗  ██████╗ 
██╔════╝ ██╔══██╗╚══███╔╝██╔══██╗██╔════╝
██║  ███╗███████║  ███╔╝ ███████║██║     
██║   ██║██╔══██║ ███╔╝  ██╔══██║██║     
╚██████╔╝██║  ██║███████╗██║  ██║╚██████╗
 ╚═════╝ ╚═╝  ╚═╝╚══════╝╚═╝  ╚═╝ ╚═════╝
     ASCII GIF PLAYER  —  CMD EDITION
""")

# ============================================================
#   IMPORTAR GIF
# ============================================================
def agregar_gif():
    root = tk.Tk()
    root.withdraw()  # Oculta ventana de Tkinter

    print("\nSelecciona un GIF para importar...")
    ruta = filedialog.askopenfilename(
        title="Seleccionar GIF",
        filetypes=[("GIF Files", "*.gif")]
    )

    if not ruta:
        print("❌ No seleccionaste ningún archivo.")
        input("Enter para continuar...")
        return

    nombre = os.path.basename(ruta)
    destino = os.path.join(GIF_FOLDER, nombre)

    try:
        shutil.copy(ruta, destino)
        print(f"\n✔️ GIF importado exitosamente como: {nombre}")
    except Exception as e:
        print(f"❌ Error al copiar: {e}")

    input("\nEnter para continuar...")


# ============================================================
#   FAVORITOS
# ============================================================
def marcar_favorito(nombre):
    if nombre not in config["favoritos"]:
        config["favoritos"].append(nombre)
        guardar_config(config)
        print("⭐ Agregado a favoritos!")
    else:
        config["favoritos"].remove(nombre)
        guardar_config(config)
        print("❌ Quitado de favoritos!")
    input("Enter para continuar...")

# ============================================================
#   MENU PRINCIPAL
# ============================================================
def menu():
    while True:
        titulo_hacker()
        gifs = listar_gifs()

        print("\n🎬 GIFS DISPONIBLES:\n")

        if not gifs:
            print("No hay GIFs. Agrega uno desde el menú.")
        else:
            for i, gif in enumerate(gifs):
                star = "⭐" if gif in config["favoritos"] else " "
                print(f"[{i+1}] {star} {gif}")

        print("""
====================================
[1] Reproducir GIF
[2] Marcar / Desmarcar Favorito
[3] Agregar nuevo GIF a la librería
[0] Salir
====================================
""")

        op = input("Selecciona opción: ")

        if op == "0":
            break

        if op == "1":
            try:
                n = int(input("\nNúmero de GIF: ")) - 1
                if n < 0 or n >= len(gifs):
                    print("❌ Opción inválida")
                    continue

                gif = gifs[n]
                path = os.path.join(GIF_FOLDER, gif)

                color = input("1 = Color | 2 = Blanco/negro → ")
                color = False if color == "2" else True

                ancho = input("Ancho (Enter = auto): ")
                ancho = int(ancho) if ancho else None

                velocidad = input("Velocidad extra (Enter normal): ")
                velocidad = float(velocidad) if velocidad else None

                play_gif(path, velocidad, ancho, color)

            except:
                print("Entrada no válida")

        elif op == "2":
            try:
                n = int(input("Número de GIF: ")) - 1
                gif = gifs[n]
                marcar_favorito(gif)
            except:
                print("Opción inválida")

        elif op == "3":
            agregar_gif()

        else:
            print("Opción inválida")


if __name__ == "__main__":
    menu()
