"""
cli.py
------
Módulo de la interfaz de línea de comandos (CLI).
Permite ejecutar conversiones automáticas de imágenes y archivos comprimidos a PDF
desde la consola o scripts sin abrir la interfaz gráfica.
"""

import sys
import argparse
from pathlib import Path
from core.file_handler import collect_from_sources
from core.pdf_generator import generate_pdf


def parse_size(val):
    """Convierte el tamaño de página a formato estándar aceptando minúsculas y mayúsculas (a4 -> A4)."""
    mapping = {'a4': 'A4', 'letter': 'Letter', 'legal': 'Legal', 'original': 'Original'}
    v = str(val).strip().lower()
    if v in mapping:
        return mapping[v]
    raise argparse.ArgumentTypeError(f"Opción inválida '{val}'. Opciones permitidas: A4, Letter, Legal, Original")


def parse_orientation(val):
    """Convierte la orientación a formato estándar aceptando minúsculas y mayúsculas (portrait -> Portrait)."""
    mapping = {'portrait': 'Portrait', 'landscape': 'Landscape'}
    v = str(val).strip().lower()
    if v in mapping:
        return mapping[v]
    raise argparse.ArgumentTypeError(f"Opción inválida '{val}'. Opciones permitidas: Portrait, Landscape")


def parse_original_mode(val):
    """Valida el modo de escalado para tamaño Original aceptando minúsculas y mayúsculas (fit_width, max_1920, raw)."""
    mapping = {'fit_width': 'fit_width', 'max_1920': 'max_1920', 'raw': 'raw'}
    v = str(val).strip().lower()
    if v in mapping:
        return mapping[v]
    raise argparse.ArgumentTypeError(f"Opción inválida '{val}'. Opciones permitidas: fit_width, max_1920, raw")


class HelpFormatter(argparse.ArgumentDefaultsHelpFormatter, argparse.RawTextHelpFormatter):
    """Formateador personalizado para mostrar los valores por defecto y saltos de línea en el menú --help."""
    pass


def run_cli():
    """
    Parsea los argumentos pasados por consola y ejecuta el flujo de conversión en modo CLI.
    """
    parser = argparse.ArgumentParser(
        description="Conversor de Imágenes a PDF - CLI",
        formatter_class=HelpFormatter
    )
    parser.add_argument("--cli", action="store_true", help="Activa el modo línea de comandos")
    parser.add_argument("-i", "--input", required=True, help="Ruta de la carpeta, imagen o archivo comprimido (ZIP/RAR)")
    parser.add_argument("-o", "--output", help="Ruta o nombre del archivo PDF de salida")
    parser.add_argument(
        "-s", "--size",
        type=parse_size,
        default="A4",
        metavar="{A4,Letter,Legal,Original}",
        help="Tamaño de página (insensible a mayúsculas). Si eliges 'Original', usará por defecto 'fit_width' de -m."
    )
    parser.add_argument(
        "-r", "--orientation",
        type=parse_orientation,
        default="Portrait",
        metavar="{Portrait,Landscape}",
        help="Orientación de página (insensible a mayúsculas)."
    )
    parser.add_argument("-q", "--quality", type=int, default=95, help="Calidad JPEG (1-100)")
    parser.add_argument(
        "-m", "--original-mode",
        type=parse_original_mode,
        default="fit_width",
        metavar="{fit_width,max_1920,raw}",
        help=(
            "Modo de escalado para Tamaño Original (insensible a mayúsculas, por defecto: fit_width):\n"
            "  fit_width : Píxeles nativos y ancho uniforme de 600pt (lectura fluida sin zoom)\n"
            "  max_1920  : Redimensiona a máximo 1920px (optimizado para pantallas 1080p/4K)\n"
            "  raw       : Píxeles crudos sin ningún ajuste de dimensión"
        )
    )

    args = parser.parse_args()

    input_path = Path(args.input)
    if not input_path.exists():
        print(f"[!] Error: La ruta de entrada '{args.input}' no existe.")
        sys.exit(1)

    print(f"[*] Iniciando conversion en CLI para: {input_path.name}")
    images, temp_dirs = collect_from_sources([str(input_path)])

    if not images:
        for td in temp_dirs:
            try:
                import shutil
                shutil.rmtree(td, ignore_errors=True)
            except Exception:
                pass
        print("[!] Error: No se encontraron imagenes validas.")
        sys.exit(1)

    if args.output:
        output_file = args.output
        if not output_file.endswith(".pdf"):
            output_file += ".pdf"
    else:
        output_file = str(input_path.parent / f"{input_path.stem}.pdf")

    def progress_cb(current, total, msg):
        pct = (current / max(total, 1)) * 100
        print(f"  [{pct:5.1f}%] {msg}")

    try:
        saved_path = generate_pdf(
            images,
            output_file,
            page_size=args.size,
            orientation=args.orientation,
            quality=args.quality,
            original_mode=args.original_mode,
            progress_callback=progress_cb
        )
        print(f"[+] PDF generado con exito: {saved_path}")
    except Exception as e:
        print(f"[!] Error durante la generacion del PDF: {e}")
        sys.exit(1)
    finally:
        for td in temp_dirs:
            try:
                import shutil
                shutil.rmtree(td, ignore_errors=True)
            except Exception:
                pass
