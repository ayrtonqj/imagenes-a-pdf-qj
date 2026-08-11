"""
Compatibilidad raíz para pdf_generator. Re-exporta desde core.pdf_generator.
"""
from core.pdf_generator import (
    TaskCancelledException,
    get_unique_filepath,
    generate_pdf
)

__all__ = [
    'TaskCancelledException',
    'get_unique_filepath',
    'generate_pdf',
]
