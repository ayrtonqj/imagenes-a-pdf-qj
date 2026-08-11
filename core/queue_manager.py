"""
core/queue_manager.py
---------------------
Gestor de Cola de Tareas de conversión en segundo plano.
Permite encolar múltiples conversiones, ejecutarlas secuencialmente en un hilo de trabajo (worker thread),
pausar, reordenar y eliminar tareas de la cola sin congelar la ventana del programa.
"""

import os
import queue
import threading
import uuid
from pathlib import Path
from core.file_handler import collect_from_sources
from core.pdf_generator import generate_pdf, TaskCancelledException


class QueueTask:
    """Representa una tarea de conversión individual dentro de la cola."""
    def __init__(self, name, sources, output_dir, page_size="A4", orientation="Portrait", quality=95, original_mode="fit_width"):
        self.id = str(uuid.uuid4())[:8]
        self.name = name
        self.sources = sources if isinstance(sources, list) else [sources]
        self.output_dir = output_dir
        self.page_size = page_size
        self.orientation = orientation
        self.quality = quality
        self.original_mode = original_mode

        self.status = "pending"  # Estado: "pending", "processing", "completed", "failed"
        self.progress_value = 0.0
        self.progress_message = "En cola"
        self.saved_path = None
        self.error_message = None


class QueueManager:
    """Gestor principal de la cola de tareas asíncronas."""
    def __init__(self):
        self.tasks = []
        self.is_running = False
        self.target_task_id = None
        self.single_task_only = False
        self.cancelled_task_ids = set()
        self._worker_thread = None

        # Callbacks para notificar cambios a la interfaz gráfica (GUI)
        self.on_task_updated = None
        self.on_queue_finished = None

    def add_task(self, task):
        """Añade una nueva tarea a la cola."""
        self.tasks.append(task)
        if self.on_task_updated:
            self.on_task_updated(None)
        return task

    def remove_task(self, task_id):
        """Cancela y elimina una tarea de la cola mediante su ID."""
        self.cancelled_task_ids.add(task_id)
        self.tasks = [t for t in self.tasks if t.id != task_id]
        if self.on_task_updated:
            self.on_task_updated(None)

    def move_task_up(self, task_id):
        """Mueve una tarea un posición hacia arriba en la cola."""
        idx = next((i for i, t in enumerate(self.tasks) if t.id == task_id), None)
        if idx is not None and idx > 0:
            self.tasks[idx], self.tasks[idx - 1] = self.tasks[idx - 1], self.tasks[idx]
            if self.on_task_updated:
                self.on_task_updated(None)

    def move_task_down(self, task_id):
        """Mueve una tarea una posición hacia abajo en la cola."""
        idx = next((i for i, t in enumerate(self.tasks) if t.id == task_id), None)
        if idx is not None and idx < len(self.tasks) - 1:
            self.tasks[idx], self.tasks[idx + 1] = self.tasks[idx + 1], self.tasks[idx]
            if self.on_task_updated:
                self.on_task_updated(None)

    def clear(self):
        """Limpia todas las tareas pendientes de la cola."""
        for task in self.tasks:
            self.cancelled_task_ids.add(task.id)
        self.tasks.clear()
        if self.on_task_updated:
            self.on_task_updated(None)

    def start(self, single_task_only=False):
        """Inicia el hilo de trabajo de procesamiento de la cola."""
        if self.is_running:
            return

        self.is_running = True
        if not single_task_only:
            self.single_task_only = False

        self._worker_thread = threading.Thread(target=self._process_queue, daemon=True)
        self._worker_thread.start()

    def start_single_task(self, task_id):
        """Ejecuta únicamente la tarea seleccionada al hacer clic en Play individual."""
        task = next((t for t in self.tasks if t.id == task_id), None)
        if task and task.status != "processing":
            task.status = "pending"
            task.progress_message = "En cola"
            self.target_task_id = task_id
            self.single_task_only = True
            if self.on_task_updated:
                self.on_task_updated(task)
            self.start(single_task_only=True)

    def _process_queue(self):
        """Bucle continuo del hilo secundario que procesa cada tarea secuencialmente."""
        while self.is_running:
            task = None
            if self.target_task_id:
                task = next((t for t in self.tasks if t.id == self.target_task_id and t.status in ("pending", "paused")), None)
                self.target_task_id = None

            if not task:
                if self.single_task_only:
                    self.single_task_only = False
                    break
                task = next((t for t in self.tasks if t.status == "pending"), None)

            if not task or task.id in self.cancelled_task_ids:
                break

            task.status = "processing"
            task.progress_message = "Recolectando imágenes..."
            if self.on_task_updated:
                self.on_task_updated(task)

            try:
                images, temp_dirs = collect_from_sources(task.sources)
                if not images:
                    raise Exception("No se encontraron imágenes válidas en la tarea.")

                output_file = os.path.join(task.output_dir, task.name + ".pdf")

                def progress_cb(current, total, msg):
                    if task.id in self.cancelled_task_ids:
                        raise TaskCancelledException("Tarea cancelada por el usuario.")
                    task.progress_value = current / max(total, 1)
                    task.progress_message = msg
                    if self.on_task_updated:
                        self.on_task_updated(task)

                def is_cancelled():
                    return task.id in self.cancelled_task_ids

                saved_path = generate_pdf(
                    images,
                    output_file,
                    page_size=task.page_size,
                    orientation=task.orientation,
                    quality=task.quality,
                    original_mode=task.original_mode,
                    progress_callback=progress_cb,
                    cancel_check=is_cancelled
                )

                task.status = "completed"
                task.saved_path = saved_path
                task.progress_value = 1.0
                task.progress_message = f"Guardado: {Path(saved_path).name}"

                if task in self.tasks:
                    self.tasks.remove(task)

            except TaskCancelledException:
                print(f"Tarea '{task.name}' cancelada exitosamente.")
                if task in self.tasks:
                    self.tasks.remove(task)

            except Exception as e:
                task.status = "failed"
                task.error_message = str(e)
                task.progress_message = f"Error: {e}"

            finally:
                for td in temp_dirs:
                    try:
                        import shutil
                        shutil.rmtree(td, ignore_errors=True)
                    except Exception:
                        pass

            if self.on_task_updated:
                self.on_task_updated(None)

            if self.single_task_only:
                self.single_task_only = False
                break

        self.is_running = False
        if self.on_queue_finished:
            self.on_queue_finished()
