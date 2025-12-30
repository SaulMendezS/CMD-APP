import sys
import os
import json
import shutil
from PyQt6.QtWidgets import *
from PyQt6.QtCore import *
from PyQt6.QtGui import *
from PIL import Image, ImageSequence
import numpy as np


# ========= RUTAS CORRECTAS PARA .EXE =========
def resource_path(file):
    if hasattr(sys, "_MEIPASS"):
        return os.path.join(sys._MEIPASS, file)
    return os.path.join(os.path.dirname(sys.argv[0]), file)


# ======= CONFIG ========
GIF_FOLDER = r"C:\Users\saul.mendez\Downloads\mamadas\gifs"
CONFIG_FILE = os.path.join(os.path.dirname(sys.argv[0]), "config.json")
ICON_PATH = resource_path("icon.ico")
APP_NAME = "CYBER ASCII GIF PLAYER"

ASCII_CHARS = " .:-=+*#%@"


# ====== CONFIG AUTO REPARABLE ======
def cargar_config():
    default = {"favoritos": [], "configs": {}, "theme": "Cyberpunk"}

    # si no existe se crea
    if not os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, "w") as f:
            json.dump(default, f, indent=4)
        return default

    # cargar
    with open(CONFIG_FILE, "r") as f:
        try:
            data = json.load(f)
        except:
            data = default

    # asegurar claves obligatorias
    for k, v in default.items():
        if k not in data:
            data[k] = v

    # guardar reparado
    with open(CONFIG_FILE, "w") as f:
        json.dump(data, f, indent=4)

    return data


config = cargar_config()



def frame_to_ascii(img, width=100, color=False):
    img = img.convert("RGB")
    w, h = img.size
    aspect = h / w
    new_h = int(width * aspect * 0.55)
    img = img.resize((width, new_h))

    pixels = np.array(img)
    frame = ""

    for row in pixels:
        for r, g, b in row:
            brightness = int((r + g + b) / 3)
            char = ASCII_CHARS[brightness * len(ASCII_CHARS) // 256]

            if color:
                frame += f'<span style="color: rgb({r},{g},{b})">{char}</span>'
            else:
                frame += char

        frame += "<br>" if color else "\n"

    return frame




class App(QMainWindow):
    def __init__(self):
        super().__init__()

        # ===== WINDOW SETTINGS =====
        self.setWindowTitle(APP_NAME)
        self.setFixedSize(1200, 760)

        if os.path.exists(ICON_PATH):
            self.setWindowIcon(QIcon(ICON_PATH))

        # ===== THEME =====
        self.aplicar_tema(config["theme"])

        layout = QHBoxLayout()
        container = QWidget()
        container.setLayout(layout)
        self.setCentralWidget(container)

        # LISTA
        self.lista = QListWidget()
        layout.addWidget(self.lista, 2)

        # PANEL DERECHA
        right = QVBoxLayout()
        layout.addLayout(right, 5)

        # ASCII VIEW
        self.ascii_area = QTextEdit()
        self.ascii_area.setReadOnly(True)
        right.addWidget(self.ascii_area)

        # === OPTIONS PANEL ===
        options = QHBoxLayout()
        right.addLayout(options)

        self.check_color = QCheckBox("Color 🎨")
        self.check_color.setStyleSheet("color:white; font-size:16px;")
        options.addWidget(self.check_color)

        self.speed_label = QLabel("Velocidad 🔥")
        self.speed_label.setStyleSheet("color:white; font-size:16px;")
        options.addWidget(self.speed_label)

        self.speed_slider = QSlider(Qt.Orientation.Horizontal)
        self.speed_slider.setMinimum(10)
        self.speed_slider.setMaximum(300)
        self.speed_slider.setValue(80)
        options.addWidget(self.speed_slider)

        # THEME SELECT
        self.theme = QComboBox()
        self.theme.addItems(["Cyberpunk", "Modern Dark"])
        self.theme.setCurrentText(config["theme"])
        self.theme.currentTextChanged.connect(self.cambiar_tema)
        options.addWidget(self.theme)

        # BUTTONS
        botones = QHBoxLayout()
        right.addLayout(botones)

        self.btn_add = QPushButton("Subir GIF ⬆️")
        self.btn_play = QPushButton("Reproducir ▶️")
        self.btn_fav = QPushButton("⭐ Favorito")
        self.btn_exit = QPushButton("Cerrar ❌")

        botones.addWidget(self.btn_add)
        botones.addWidget(self.btn_play)
        botones.addWidget(self.btn_fav)
        botones.addWidget(self.btn_exit)

        # EVENTS
        self.btn_add.clicked.connect(self.agregar_gif)
        self.btn_play.clicked.connect(self.reproducir)
        self.btn_fav.clicked.connect(self.favorito)
        self.btn_exit.clicked.connect(self.close)

        self.timer = QTimer()
        self.timer.timeout.connect(self.loop)

        self.speed_slider.valueChanged.connect(self.actualizar_velocidad)

        self.cargar_gifs()



    # THEME
    def aplicar_tema(self, theme):
        if theme == "Cyberpunk":
            self.setStyleSheet("""
            QMainWindow { background:#020617; }

            QListWidget {
                background:#020617;
                color:#00ffea;
                border:2px solid #d946ef;
                font-size:16px;
            }

            QPushButton {
                background:#7c3aed;
                color:white;
                padding:10px;
                border-radius:10px;
                font-size:16px;
                border:2px solid #22c55e;
            }

            QPushButton:hover {
                background:#a855f7;
            }

            QTextEdit {
                background:black;
                color:#00FFAA;
                font-family:Consolas;
                font-size:12px;
                border:2px solid #22c55e;
            }

            QLabel { color:#ffffff; }
            QComboBox { background:#7c3aed; color:white; }
            QCheckBox { color:white; }
            """)

        else:
            self.setStyleSheet("""
            QMainWindow { background:#0F172A; }

            QListWidget {
                background:#020617;
                color:white;
                border:2px solid #4f46e5;
                font-size:16px;
            }

            QPushButton {
                background:#4f46e5;
                color:white;
                padding:10px;
                border-radius:10px;
            }

            QPushButton:hover { background:#6366f1; }

            QTextEdit {
                background:black;
                color:#00FFAA;
                font-family:Consolas;
                border:2px solid #22c55e;
            }

            QLabel { color:white; }
            QComboBox { background:#4f46e5; color:white; }
            QCheckBox { color:white; }
            """)

    def cambiar_tema(self):
        theme = self.theme.currentText()
        config["theme"] = theme
        with open(CONFIG_FILE, "w") as f:
            json.dump(config, f, indent=4)
        self.aplicar_tema(theme)



    # GIFS
    def cargar_gifs(self):
        self.lista.clear()
        if not os.path.exists(GIF_FOLDER):
            os.makedirs(GIF_FOLDER)

        for gif in os.listdir(GIF_FOLDER):
            if gif.endswith(".gif"):
                txt = gif
                if gif in config["favoritos"]:
                    txt = "⭐ " + txt
                self.lista.addItem(txt)


    def agregar_gif(self):
        archivo, _ = QFileDialog.getOpenFileName(
            self,
            "Seleccionar GIF",
            "",
            "GIF Files (*.gif)"
        )

        if archivo:
            nombre = os.path.basename(archivo)
            destino = os.path.join(GIF_FOLDER, nombre)
            shutil.copy(archivo, destino)
            QMessageBox.information(self, "OK", "GIF Subido Correctamente 😎")
            self.cargar_gifs()


    def favorito(self):
        item = self.lista.currentItem()
        if not item:
            return

        name = item.text().replace("⭐ ", "")

        if name not in config["favoritos"]:
            config["favoritos"].append(name)
        else:
            config["favoritos"].remove(name)

        with open(CONFIG_FILE, "w") as f:
            json.dump(config, f, indent=4)

        self.cargar_gifs()


    def reproducir(self):
        item = self.lista.currentItem()
        if not item:
            return

        name = item.text().replace("⭐ ", "")
        path = os.path.join(GIF_FOLDER, name)

        gif = Image.open(path)
        self.frames = []

        show_color = self.check_color.isChecked()

        for frame in ImageSequence.Iterator(gif):
            ascii_frame = frame_to_ascii(frame, 115, show_color)
            self.frames.append(ascii_frame)

        self.index = 0
        self.timer.start(self.speed_slider.value())


    def actualizar_velocidad(self):
        if self.timer.isActive():
            self.timer.setInterval(self.speed_slider.value())


    def loop(self):
        if self.check_color.isChecked():
            self.ascii_area.setHtml(self.frames[self.index])
        else:
            self.ascii_area.setPlainText(self.frames[self.index])

        self.index = (self.index + 1) % len(self.frames)



app = QApplication(sys.argv)
window = App()
window.show()
sys.exit(app.exec())
