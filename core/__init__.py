"""
Core package for img_to_pdf containing file handling, PDF generation,
queue management, and settings persistence.
"""

from core.file_handler import collect_from_sources, scan_directory, scan_subfolders, is_image, is_archive
from core.pdf_generator import generate_pdf, get_unique_filepath, TaskCancelledException
from core.queue_manager import QueueManager, QueueTask
from core.settings_manager import load_user_config, save_user_config, get_default_output_dir

__all__ = [
    'collect_from_sources',
    'scan_directory',
    'scan_subfolders',
    'is_image',
    'is_archive',
    'generate_pdf',
    'get_unique_filepath',
    'TaskCancelledException',
    'QueueManager',
    'QueueTask',
    'load_user_config',
    'save_user_config',
    'get_default_output_dir',
]
