"""
core/settings_manager.py
------------------------
Gestor de persistencia de configuración del usuario.
Se encarga de guardar y cargar las preferencias del usuario (tamaño de página, orientación, calidad, directorio de salida)
en un archivo JSON guardado en la carpeta del usuario (`.img_to_pdf_config.json`).
"""

import json
from pathlib import Path

# Ruta del archivo de configuración persistente en el directorio home del usuario
CONFIG_FILE = Path.home() / ".img_to_pdf_config.json"


def get_default_output_dir():
    """
    Obtiene la ruta predeterminada para guardar los archivos PDF generados.
    En Windows utiliza la carpeta 'Documentos/Imágenes a PDF' del usuario.
    """
    try:
        import ctypes
        from ctypes import wintypes
        buf = ctypes.create_unicode_buffer(wintypes.MAX_PATH)
        # CSIDL_PERSONAL = 5 (Ruta real a Documentos / OneDrive Documentos)
        ctypes.windll.shell32.SHGetFolderPathW(None, 5, None, 0, buf)
        if buf.value:
            doc_path = Path(buf.value) / "Imágenes a PDF"
        else:
            doc_path = Path.home() / "Documents" / "Imágenes a PDF"
    except Exception:
        doc_path = Path.home() / "Documents" / "Imágenes a PDF"

    try:
        doc_path.mkdir(parents=True, exist_ok=True)
    except Exception:
        pass
    return str(doc_path)


def load_user_config():
    """
    Carga los ajustes guardados por el usuario desde el archivo JSON.
    Si el archivo no existe o falla la lectura, retorna un diccionario con valores por defecto.
    """
    default_docs = get_default_output_dir()
    defaults = {
        "PAGE_SIZE": "A4",
        "ORIENTATION": "Portrait",
        "QUALITY": 95,
        "OUTPUT_DIR": default_docs,
        "OUTPUT_FILENAME": "output"
    }
    if CONFIG_FILE.exists():
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                defaults.update(data)
        except Exception as e:
            print(f"Error cargando configuración: {e}")
    return defaults


def save_user_config(config_dict):
    """
    Guarda el diccionario de ajustes del usuario en el archivo JSON persistente.
    """
    try:
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(config_dict, f, indent=2, ensure_ascii=False)
    except Exception as e:
        print(f"Error guardando configuración: {e}")
