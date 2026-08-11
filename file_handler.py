"""
Compatibilidad raíz para file_handler. Re-exporta desde core.file_handler.
"""
from core.file_handler import (
    SUPPORTED_EXTENSIONS,
    ARCHIVE_EXTENSIONS,
    is_image,
    is_archive,
    scan_directory,
    scan_subfolders,
    extract_archive,
    collect_from_sources
)

__all__ = [
    'SUPPORTED_EXTENSIONS',
    'ARCHIVE_EXTENSIONS',
    'is_image',
    'is_archive',
    'scan_directory',
    'scan_subfolders',
    'extract_archive',
    'collect_from_sources',
]
