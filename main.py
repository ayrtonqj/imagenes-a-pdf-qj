"""
main.py
-------
Punto de entrada principal de la aplicación.
Detecta si el usuario quiere ejecutar el modo consola (CLI) o abrir la interfaz gráfica (GUI).
"""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

from config_app import APP_NAME, APP_VERSION


def get_resource_path(relative_path):
    """
    Obtiene la ruta absoluta de un recurso (imágenes, íconos).
    Funciona tanto en desarrollo como dentro del ejecutable compilado con PyInstaller.
    """
    if hasattr(sys, '_MEIPASS'):
        return Path(sys._MEIPASS) / relative_path
    return Path(__file__).parent / relative_path


def main():
    """
    Función principal:
    1. Si se pasan argumentos de consola (-i / --cli), inicia el modo CLI.
    2. De lo contrario, configura e inicia la ventana principal de la interfaz gráfica.
    """
    if len(sys.argv) > 1 and ("--cli" in sys.argv or "-i" in sys.argv or "--input" in sys.argv):
        from cli import run_cli
        run_cli()
        return

    # Carga diferida (lazy import) para mantener el modo CLI rápido y ligero
    import customtkinter as ctk
    from app import ImageToPDFApp

    # Configuración del tema visual oscuro
    ctk.set_appearance_mode("Dark")
    ctk.set_default_color_theme("blue")

    root = ctk.CTk()
    root.title(f"{APP_NAME} v{APP_VERSION}")
    root.geometry("1180x740")
    root.minsize(900, 580)

    # Cargar ícono de la ventana (.ico y .png)
    icon_ico = get_resource_path("img/logo.ico")
    icon_png = get_resource_path("img/logo.png")

    if icon_ico.exists():
        try:
            root.iconbitmap(str(icon_ico))
            root.after(200, lambda: root.iconbitmap(str(icon_ico)))
        except Exception:
            pass

    if icon_png.exists():
        try:
            from PIL import Image, ImageTk
            img_obj = Image.open(icon_png)
            photo = ImageTk.PhotoImage(img_obj)
            root.wm_iconphoto(True, photo)
        except Exception:
            pass

    # Inicializar la aplicación gráfica
    app = ImageToPDFApp(root)
    root.protocol("WM_DELETE_WINDOW", app.on_close)
    root.mainloop()


if __name__ == "__main__":
    main()
