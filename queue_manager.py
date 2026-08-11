"""
Compatibilidad raíz para queue_manager. Re-exporta desde core.queue_manager.
"""
from core.queue_manager import (
    QueueTask,
    QueueManager
)

__all__ = [
    'QueueTask',
    'QueueManager',
]
