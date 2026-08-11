"""
core/file_handler.py
--------------------
Módulo encargado del escaneo de archivos y carpetas.
Soporta imágenes individuales (JPG, PNG, WEBP, etc.) y archivos comprimidos (.zip, .rar).
Detecta archivos protegidos por contraseña para evitar cuelgues o bloqueos.
Utiliza ordenamiento natural numérico (1, 2, 10 en lugar de 1, 10, 2).
"""

import os
import re
import zipfile
import tempfile
from pathlib import Path

# Formatos de imagen y archivos comprimidos soportados
SUPPORTED_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.bmp', '.gif', '.tiff', '.tif', '.webp'}
ARCHIVE_EXTENSIONS = {'.zip', '.rar'}


class ArchivePasswordProtectedError(Exception):
    """Excepción lanzada cuando un archivo ZIP o RAR requiere contraseña para su extracción."""
    pass


def _natural_key(text):
    """
    Función de clave para ordenamiento numérico natural.
    Ejemplo: '2.jpg' irá antes que '10.jpg'.
    """
    return [int(part) if part.isdigit() else part.lower()
            for part in re.split(r'(\d+)', text)]


def is_image(filepath):
    """Verifica si el archivo dado tiene una extensión de imagen válida."""
    return Path(filepath).suffix.lower() in SUPPORTED_EXTENSIONS


def is_archive(filepath):
    """Verifica si el archivo dado es un archivo comprimido (.zip o .rar)."""
    return Path(filepath).suffix.lower() in ARCHIVE_EXTENSIONS


def scan_directory(directory):
    """
    Escanea un directorio buscando imágenes y archivos comprimidos.
    Retorna un diccionario con las listas de 'images' y 'archives' encontradas.
    """
    results = {'images': [], 'archives': []}
    directory = Path(directory)
    if not directory.exists():
        return results
    for root, dirs, files in os.walk(directory):
        for f in sorted(files, key=_natural_key):
            fpath = os.path.join(root, f)
            if is_image(fpath):
                results['images'].append(fpath)
            elif is_archive(fpath):
                results['archives'].append(fpath)
    return results


def scan_subfolders(directory):
    """
    Escanea las subcarpetas inmediatas dentro de un directorio.
    Retorna una lista de tuplas (nombre_subcarpeta, ruta_completa) que contienen imágenes o comprimidos.
    """
    directory = Path(directory)
    subfolders = []
    if not directory.exists() or not directory.is_dir():
        return subfolders
    for item in sorted(os.listdir(directory), key=_natural_key):
        item_path = directory / item
        if item_path.is_dir():
            res = scan_directory(item_path)
            if res['images'] or res['archives']:
                subfolders.append((item_path.name, str(item_path)))
    return subfolders


def extract_archive(archive_path, extract_dir):
    """
    Descomprime un archivo ZIP o RAR en un directorio temporal y extrae todas sus imágenes ordenadas.
    Lanza ArchivePasswordProtectedError si el archivo requiere contraseña.
    """
    extracted = []
    archive_path = Path(archive_path)
    ext = archive_path.suffix.lower()

    if ext == '.zip':
        try:
            with zipfile.ZipFile(str(archive_path), 'r') as zf:
                # Comprobar si algún elemento dentro del ZIP está cifrado con contraseña
                for member in zf.infolist():
                    if member.flag_bits & 0x1:
                        raise ArchivePasswordProtectedError(f"El archivo ZIP '{archive_path.name}' está protegido con contraseña.")
                
                # Extraer de forma segura evitando ataques de Path Traversal (Zip Slip)
                try:
                    zf.extractall(extract_dir, filter='data')
                except TypeError:
                    zf.extractall(extract_dir)
        except RuntimeError as e:
            if "encrypted" in str(e).lower() or "password" in str(e).lower():
                raise ArchivePasswordProtectedError(f"El archivo ZIP '{archive_path.name}' está protegido con contraseña.")
            raise
    elif ext == '.rar':
        import rarfile
        try:
            with rarfile.RarFile(str(archive_path), 'r') as rf:
                if hasattr(rf, "needs_password") and rf.needs_password():
                    raise ArchivePasswordProtectedError(f"El archivo RAR '{archive_path.name}' está protegido con contraseña.")
                rf.extractall(extract_dir)
        except Exception as e:
            if "password" in str(e).lower() or "encrypted" in str(e).lower():
                raise ArchivePasswordProtectedError(f"El archivo RAR '{archive_path.name}' está protegido con contraseña.")
            raise

    for root, dirs, files in os.walk(extract_dir):
        for f in sorted(files, key=_natural_key):
            if is_image(f):
                extracted.append(os.path.join(root, f))

    extracted.sort(key=lambda x: _natural_key(Path(x).name))
    return extracted


def collect_from_sources(sources, progress_callback=None):
    """
    Recolecta y procesa imágenes desde múltiples fuentes (carpetas, imágenes sueltas o .zip/.rar).
    Maneja excepciones de contraseñas u omisiones sin congelar la aplicación.
    Retorna una tupla (lista_de_rutas_de_imagenes, lista_de_directorios_temporales_creados).
    """
    image_entries = []
    temp_dirs = []
    total = len(sources)

    for i, source in enumerate(sources):
        if progress_callback:
            progress_callback(i, total, f"Procesando: {Path(source).name}")

        if os.path.isdir(source):
            group = Path(source).name
            results = scan_directory(source)
            for img in results['images']:
                image_entries.append((group, img))
            for archive in results['archives']:
                temp_dir = tempfile.mkdtemp(prefix='img2pdf_')
                temp_dirs.append(temp_dir)
                try:
                    extracted = extract_archive(archive, temp_dir)
                    archive_group = Path(archive).stem
                    for img in extracted:
                        image_entries.append((archive_group, img))
                except ArchivePasswordProtectedError as e:
                    print(f"[!] Archivo omitido por clave: {e}")
                except ImportError:
                    print(f"No se puede extraer {Path(archive).name}: rarfile no está instalado")
                except Exception as e:
                    print(f"No se puede extraer {Path(archive).name}: {e}")

        elif is_archive(source):
            group = Path(source).stem
            temp_dir = tempfile.mkdtemp(prefix='img2pdf_')
            temp_dirs.append(temp_dir)
            try:
                extracted = extract_archive(source, temp_dir)
                for img in extracted:
                    image_entries.append((group, img))
            except ArchivePasswordProtectedError as e:
                print(f"[!] Archivo omitido por clave: {e}")
            except ImportError:
                print(f"No se puede extraer {Path(source).name}: rarfile no está instalado")
            except Exception as e:
                print(f"No se puede extraer {Path(source).name}: {e}")

        elif is_image(source):
            image_entries.append((Path(source).parent.name or "root", source))

    image_entries.sort(key=lambda x: (_natural_key(x[0]), _natural_key(Path(x[1]).name)))
    all_images = [img for _, img in image_entries]

    if progress_callback:
        progress_callback(total, total, f"Encontradas {len(all_images)} imágenes")

    return all_images, temp_dirs
