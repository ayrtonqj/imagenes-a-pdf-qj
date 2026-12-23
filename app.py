import sys
import os
import queue
import shutil
import threading
from concurrent.futures import ThreadPoolExecutor
import tkinter as tk
from tkinter import filedialog, messagebox
import customtkinter as ctk
from pathlib import Path
from PIL import Image, ImageTk

def get_resource_path(relative_path):
    if hasattr(sys, '_MEIPASS'):
        return Path(sys._MEIPASS) / relative_path
    return Path(__file__).parent / relative_path

# Importaciones de la capa Core
from core.file_handler import collect_from_sources, scan_subfolders
from core.pdf_generator import generate_pdf
from core.queue_manager import QueueManager, QueueTask
from core.settings_manager import load_user_config, save_user_config, get_default_output_dir

from config_app import (
    APP_NAME, APP_VERSION, APP_EDITION,
    DEVELOPER_NAME, DEVELOPER_HANDLE,
    GITHUB_REPO_URL, APP_DESCRIPTION
)

# Importaciones de la capa UI
from ui.preview_panel import PreviewPanel
from ui.dialogs import open_settings_window, open_about_window, prompt_subfolder_mode
from ui.queue_view import build_queue_view_ui, refresh_queue_ui
from ui.components.header_bar import build_header_bar
from ui.components.controls_panel import build_controls_panel
from ui.components.status_bar import build_status_bar


class ImageToPDFApp:
    def __init__(self, root):
        self.root = root

        self.files = []
        self.filtered_files = []
        self.temp_dirs = []
        self.selected_index = None
        self._thumb_cache = {}
        self._thumb_errors = set()
        self._thumb_pending = set()
        self._thumb_queue = queue.Queue()
        self._thumb_poll_after_id = None
        self._row_widgets = []
        self._row_paths = []
        self._filter_after_id = None
        self._render_after_id = None
        self._render_generation = 0

        self.queue_manager = QueueManager()
        self.queue_manager.on_task_updated = lambda t: self.root.after(0, self._on_queue_task_updated, t)
        self.queue_manager.on_queue_finished = lambda: self.root.after(0, self._on_queue_finished)
        self.queue_win = None

        self._load_config()
        self._build_ui()

    def _load_config(self):
        cfg = load_user_config()
        self.saved_config = cfg

        self.page_size_default = cfg.get("PAGE_SIZE") or os.getenv("PAGE_SIZE") or "A4"
        self.orientation_default = cfg.get("ORIENTATION") or os.getenv("ORIENTATION") or "Portrait"

        q_val = cfg.get("QUALITY")
        if q_val is None:
            q_val = os.getenv("QUALITY", "95")
        self.quality_default = int(q_val)

        out_dir = cfg.get("OUTPUT_DIR")
        if not out_dir or out_dir == ".":
            out_dir = get_default_output_dir()
        self.output_dir_default = out_dir
        self.filename_default = cfg.get("OUTPUT_FILENAME") or os.getenv("OUTPUT_FILENAME") or "output"
        self.original_mode_default = cfg.get("ORIGINAL_MODE") or os.getenv("ORIGINAL_MODE") or "fit_width"
        self.auto_clear_on_queue_default = cfg.get("AUTO_CLEAR_ON_QUEUE", False)

    def _build_ui(self):
        # Configuración del grid principal de la ventana
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(1, weight=1)

        # Variables para la GUI
        self.output_var = tk.StringVar(value=self.output_dir_default)
        self.filename_var = tk.StringVar(value=self.filename_default)
        self.auto_clear_on_queue_var = tk.BooleanVar(value=self.auto_clear_on_queue_default)

        # 1. Barra Superior (Header Bar Component)
        self.header_bar = build_header_bar(self, self.root)
        self.header_bar.grid(row=0, column=0, sticky="ew", padx=10, pady=(8, 4))

        # 2. Área Contenedora Principal
        self.main_content = ctk.CTkFrame(self.root, fg_color="transparent")
        self.main_content.grid(row=1, column=0, sticky="nsew", padx=10, pady=4)
        self.main_content.columnconfigure(0, weight=1)
        self.main_content.columnconfigure(1, weight=1)
        self.main_content.rowconfigure(0, weight=1)

        # Container para la vista interactiva de la cola de tareas
        self.queue_view_frame = ctk.CTkFrame(self.root, fg_color="transparent")
        self.queue_view_frame.columnconfigure(0, weight=1)
        self.queue_view_frame.rowconfigure(1, weight=1)
        self._build_queue_view_ui()

        # Columna Izquierda: Búsqueda y Lista de Imágenes con Thumbnails
        left_frame = ctk.CTkFrame(self.main_content, fg_color="#18181b", corner_radius=10)
        left_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 5), pady=0)
        left_frame.rowconfigure(2, weight=1)
        left_frame.columnconfigure(0, weight=1)

        # Acciones de Lista de Archivos
        toolbar_frame = ctk.CTkFrame(left_frame, fg_color="transparent")
        toolbar_frame.grid(row=0, column=0, sticky="ew", padx=10, pady=(10, 4))

        ctk.CTkButton(toolbar_frame, text="+ Archivos", width=85, command=self.add_files).pack(side="left", padx=2)
        ctk.CTkButton(toolbar_frame, text="+ Carpeta", width=85, command=self.add_folder).pack(side="left", padx=2)
        ctk.CTkButton(toolbar_frame, text="▲", width=32, fg_color="#3f3f46", hover_color="#52525b", command=self.move_up).pack(side="left", padx=2)
        ctk.CTkButton(toolbar_frame, text="▼", width=32, fg_color="#3f3f46", hover_color="#52525b", command=self.move_down).pack(side="left", padx=2)
        ctk.CTkButton(toolbar_frame, text="A-Z", width=42, fg_color="#3f3f46", hover_color="#52525b", command=self.sort_files).pack(side="left", padx=2)

        # Filtro de Búsqueda
        filter_frame = ctk.CTkFrame(left_frame, fg_color="transparent")
        filter_frame.grid(row=1, column=0, sticky="ew", padx=10, pady=(0, 4))
        self.filter_var = tk.StringVar()
        self.filter_var.trace_add("write", lambda *a: self._schedule_filter())
        filter_entry = ctk.CTkEntry(filter_frame, placeholder_text="🔍 Buscar imagen...", textvariable=self.filter_var)
        filter_entry.pack(fill="x", expand=True)

        self.counter_var = tk.StringVar(value="0 imágenes")
        ctk.CTkLabel(left_frame, textvariable=self.counter_var, text_color="#a1a1aa", font=ctk.CTkFont(size=12)).grid(row=3, column=0, sticky="w", padx=12, pady=(0, 4))

        self.thumb_container = ctk.CTkScrollableFrame(left_frame, fg_color="#09090b", corner_radius=8)
        self.thumb_container.grid(row=2, column=0, sticky="nsew", padx=8, pady=(0, 8))
        self.thumb_container.columnconfigure(0, weight=1)

        # Columna Derecha: Vista Previa & Panel de Opciones
        right_frame = ctk.CTkFrame(self.main_content, fg_color="transparent")
        right_frame.grid(row=0, column=1, sticky="nsew", padx=(5, 0), pady=0)
        right_frame.rowconfigure(0, weight=3)  # Mayor peso vertical para la vista previa
        right_frame.rowconfigure(1, weight=0)  # Opciones compactas abajo
        right_frame.columnconfigure(0, weight=1)

        # Panel de Vista Previa Proporcional
        preview_outer = ctk.CTkFrame(right_frame, fg_color="#18181b", corner_radius=10)
        preview_outer.grid(row=0, column=0, sticky="nsew", pady=(0, 6))
        preview_outer.rowconfigure(1, weight=1)
        preview_outer.columnconfigure(0, weight=1)

        ctk.CTkLabel(preview_outer, text="Vista Previa", font=ctk.CTkFont(size=14, weight="bold")).grid(row=0, column=0, sticky="w", padx=12, pady=(8, 2))
        self.preview_panel = PreviewPanel(preview_outer, fg_color="transparent")
        self.preview_panel.grid(row=1, column=0, sticky="nsew", padx=6, pady=(0, 6))

        # Panel de Controles (Controls Panel Component - Compacto)
        self.controls_panel = build_controls_panel(self, right_frame)
        self.controls_panel.grid(row=1, column=0, sticky="ew")

        # 3. Barra de Estado (Status Bar Component)
        self.status_bar = build_status_bar(self, self.root)
        self.status_bar.grid(row=2, column=0, sticky="ew", padx=10, pady=(0, 6))

        self.root.after(100, self._on_setting_changed)

    def _on_setting_changed(self, *args):
        ps = self.page_size_var.get()
        om = self._get_current_original_mode_code()
        ori = self.orientation_var.get()
        q = self.quality_var.get()

        if hasattr(self, "preview_panel"):
            self.preview_panel.set_config(ps, ori)

        if ps == "Original":
            self.orig_menu.configure(state="normal")
            if om == "fit_width":
                size_info = (
                    "📐 Tamaño: Original\n"
                    "   Modo: Ajustar Ancho (100% Nativo)\n"
                    "   Ancho 600pt parejo para lectura fluida."
                )
            elif om == "max_1920":
                size_info = (
                    "📐 Tamaño: Original\n"
                    "   Modo: Máximo 1920px (Optimizado)\n"
                    "   Redimensiona imágenes 4K/6K a 1080p."
                )
            else:
                size_info = (
                    "📐 Tamaño: Original\n"
                    "   Modo: Nativo Sin Ajuste\n"
                    "   Mantiene píxeles crudos sin escala."
                )
        else:
            self.orig_menu.configure(state="disabled")
            size_info = {
                "A4": "📐 Tamaño: A4 (210 × 297 mm)\n   Estándar internacional.",
                "Letter": "📐 Tamaño: Carta (8.5 × 11 in)\n   Estándar común en América.",
                "Legal": "📐 Tamaño: Oficio (8.5 × 14 in)\n   Formato extendido para oficina."
            }.get(ps, "")

        ori_code = self._get_current_orientation_code()
        ori_info = "🔄 Orientación: Vertical (Portrait)" if ori_code == "Portrait" else "🔄 Orientación: Horizontal (Landscape)"
        q_info = f"🗜️ Calidad JPG: {q}%\n   (" + ("Menor tamaño de archivo" if q < 85 else "Excelente fidelidad visual") + ")"

        self.desc_size_label.configure(text=size_info)
        self.desc_ori_label.configure(text=ori_info)
        self.desc_q_label.configure(text=q_info)

    def open_settings_window(self):
        open_settings_window(self)

    def open_about_window(self):
        open_about_window(self)

    def _prompt_subfolder_mode(self, folder_name, count):
        return prompt_subfolder_mode(self, folder_name, count)

    def _build_queue_view_ui(self):
        build_queue_view_ui(self)

    def _refresh_queue_ui(self, target_task=None):
        refresh_queue_ui(self, target_task)

    def add_files(self):
        paths = filedialog.askopenfilenames(
            title="Seleccionar imágenes o comprimidos",
            filetypes=[
                ("Todos los soportados", "*.jpg *.jpeg *.png *.bmp *.gif *.tiff *.tif *.webp *.zip *.rar"),
                ("Imágenes", "*.jpg *.jpeg *.png *.bmp *.gif *.tiff *.tif *.webp"),
                ("Comprimidos", "*.zip *.rar"),
                ("Todos los archivos", "*.*"),
            ],
        )
        if paths:
            first_stem = Path(paths[0]).stem
            if first_stem:
                self.filename_var.set(first_stem)
            self._process_sources(list(paths))

    def _get_current_original_mode_code(self):
        val = self.orig_mode_var.get()
        mapping = {
            "Ajustar Ancho (100% Nativo)": "fit_width",
            "Máximo 1920px (Optimizado)": "max_1920",
            "Nativo Sin Ajuste": "raw",
            "fit_width": "fit_width",
            "max_1920": "max_1920",
            "raw": "raw"
        }
        return mapping.get(val, "fit_width")

    def _get_current_orientation_code(self):
        val = self.orientation_var.get()
        return "Landscape" if val in ("Landscape", "Horizontal") else "Portrait"

    def _update_queue_counter(self):
        count = len(self.queue_manager.tasks)
        if hasattr(self, "btn_tab_queue"):
            self.btn_tab_queue.configure(text=f"📋 Cola ({count})")

    def _on_queue_task_updated(self, task):
        self._update_queue_counter()
        if hasattr(self, "_refresh_queue_ui"):
            self._refresh_queue_ui(task)

    def _on_queue_finished(self):
        self.status_var.set("Cola de conversión completada")
        if hasattr(self, "_refresh_queue_ui"):
            self._refresh_queue_ui()

    def show_main_view(self):
        if hasattr(self, "queue_view_frame"):
            self.queue_view_frame.grid_remove()
        if hasattr(self, "main_content"):
            self.main_content.grid(row=1, column=0, sticky="nsew", padx=10, pady=4)
        if hasattr(self, "btn_tab_main"):
            self.btn_tab_main.configure(fg_color="#2563eb")
        if hasattr(self, "btn_tab_queue"):
            self.btn_tab_queue.configure(fg_color="#374151")

    def show_queue_view(self):
        if hasattr(self, "main_content"):
            self.main_content.grid_remove()
        if hasattr(self, "queue_view_frame"):
            self.queue_view_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=4)
        if hasattr(self, "btn_tab_main"):
            self.btn_tab_main.configure(fg_color="#374151")
        if hasattr(self, "btn_tab_queue"):
            self.btn_tab_queue.configure(fg_color="#2563eb")
        self._refresh_queue_ui()

    def add_current_to_queue(self):
        if not self.files:
            messagebox.showwarning("Sin archivos", "Agrega imágenes o carpetas primero antes de añadir a la cola.")
            return

        name = self.filename_var.get() or "PDF_Tarea"
        task = QueueTask(
            name=name,
            sources=list(self.files),
            output_dir=self.output_var.get(),
            page_size=self.page_size_var.get(),
            orientation=self._get_current_orientation_code(),
            quality=self.quality_var.get(),
            original_mode=self._get_current_original_mode_code()
        )
        self.queue_manager.add_task(task)
        self._update_queue_counter()
        self.status_var.set(f"Tarea '{name}' añadida a la cola ({len(self.queue_manager.tasks)} en total)")
        if self.auto_clear_on_queue_var.get():
            self.clear_files()

    def add_folder(self):
        path = filedialog.askdirectory(title="Seleccionar carpeta")
        if not path:
            return

        folder_name = Path(path).name
        subfolders = scan_subfolders(path)

        if subfolders:
            mode = self._prompt_subfolder_mode(folder_name, len(subfolders))
            if mode == "independent":
                for sub_name, sub_path in subfolders:
                    task = QueueTask(
                        name=f"{folder_name}_{sub_name}",
                        sources=[sub_path],
                        output_dir=self.output_var.get(),
                        page_size=self.page_size_var.get(),
                        orientation=self._get_current_orientation_code(),
                        quality=self.quality_var.get(),
                        original_mode=self._get_current_original_mode_code()
                    )
                    self.queue_manager.add_task(task)
                self._update_queue_counter()
                self.status_var.set(f"{len(subfolders)} subcarpetas añadidas a la cola ({len(self.queue_manager.tasks)} en total)")
                return

        if folder_name:
            self.filename_var.set(folder_name)
        self._process_sources([path])

    def _play_all_queue(self):
        if not self.queue_manager.tasks:
            self.status_var.set("No hay tareas en la cola")
            return
        self.queue_manager.start()
        self.status_var.set("Procesando cola de tareas...")
        self._refresh_queue_ui()

    def _clear_all_queue(self):
        self.queue_manager.clear()
        self._update_queue_counter()
        self.status_var.set("Cola de tareas limpiada")
        self._refresh_queue_ui()

    def _move_queue_task_up(self, task_id):
        self.queue_manager.move_task_up(task_id)
        self._refresh_queue_ui()

    def _move_queue_task_down(self, task_id):
        self.queue_manager.move_task_down(task_id)
        self._refresh_queue_ui()

    def _play_single_queue_task(self, task_id):
        self.queue_manager.start_single_task(task_id)
        self.status_var.set("Iniciando tarea seleccionada...")
        self._refresh_queue_ui()

    def _remove_queue_task(self, task_id):
        self.queue_manager.remove_task(task_id)
        self._update_queue_counter()
        self.status_var.set("Tarea eliminada / cancelada")
        self._refresh_queue_ui()

    def _process_sources(self, sources):
        self.status_var.set("Escaneando...")
        self.progress.set(0)

        def task():
            def pc(current, total, msg):
                val = current / max(total, 1)
                self.root.after(0, lambda: self.progress.set(val))
                self.root.after(0, lambda: self.status_var.set(msg))

            try:
                new_images, new_temp_dirs = collect_from_sources(sources, pc)
                self.root.after(0, lambda: self._add_images(new_images))
                self.temp_dirs.extend(new_temp_dirs)
                self.root.after(0, lambda: self.status_var.set(f"{len(new_images)} imágenes agregadas"))
                self.root.after(0, lambda: self.progress.set(0))
            except Exception as e:
                self.root.after(0, lambda: messagebox.showerror("Error", str(e)))
                self.root.after(0, lambda: self.status_var.set("Error"))

        threading.Thread(target=task, daemon=True).start()

    def _add_images(self, new_images):
        existing = set(self.files)
        for img in new_images:
            if img not in existing:
                self.files.append(img)
                existing.add(img)
        self._apply_filter()

    def _schedule_filter(self, delay_ms=150):
        if self._filter_after_id is not None:
            try:
                self.root.after_cancel(self._filter_after_id)
            except Exception:
                pass
        self._filter_after_id = self.root.after(delay_ms, self._apply_filter)

    def _apply_filter(self):
        self._filter_after_id = None
        text = self.filter_var.get().lower()
        if text:
            self.filtered_files = [f for f in self.files if text in Path(f).name.lower()]
        else:
            self.filtered_files = list(self.files)
        self._rebuild_thumbnails()

    def _decode_thumbnail_pil(self, filepath):
        try:
            with Image.open(filepath) as img:
                if img.format == "JPEG":
                    img.draft("RGB", (42, 42))
                img.thumbnail((42, 42), Image.BILINEAR)
                return img.copy()
        except Exception:
            return None

    def _apply_decoded_thumbnails(self, generation, results):
        if generation != self._render_generation:
            return
        # Mapear ruta -> lista de índices actualmente visibles en pantalla
        path_to_indices = {}
        for idx, p in enumerate(self._row_paths):
            path_to_indices.setdefault(p, []).append(idx)

        for filepath, pil_img in results:
            self._thumb_pending.discard(filepath)
            if pil_img is None:
                self._thumb_errors.add(filepath)
                for idx in path_to_indices.get(filepath, ()):
                    _, _, thumb_label, _ = self._row_widgets[idx]
                    thumb_label.config(image="", text="[ERR]", fg="#ef4444")
                    thumb_label.image = None
            else:
                try:
                    photo = ImageTk.PhotoImage(pil_img)
                    self._thumb_cache[filepath] = photo
                    for idx in path_to_indices.get(filepath, ()):
                        _, _, thumb_label, _ = self._row_widgets[idx]
                        thumb_label.config(image=photo, text="")
                        thumb_label.image = photo
                except Exception:
                    pass

    def _drain_thumb_queue(self):
        self._thumb_poll_after_id = None
        results = []
        while True:
            try:
                gen, item = self._thumb_queue.get_nowait()
            except queue.Empty:
                break
            if gen == self._render_generation:
                results.append(item)
        if results:
            self._apply_decoded_thumbnails(self._render_generation, results)
        if self._thumb_pending:
            self._thumb_poll_after_id = self.root.after(15, self._drain_thumb_queue)

    def _load_thumbnails_async(self, filepaths, generation):
        missing = [
            p for p in filepaths
            if p not in self._thumb_cache and p not in self._thumb_errors and p not in self._thumb_pending
        ]
        if not missing:
            return
        for p in missing:
            self._thumb_pending.add(p)

        if self._thumb_poll_after_id is None:
            self._thumb_poll_after_id = self.root.after(15, self._drain_thumb_queue)

        def worker():
            max_workers = min(os.cpu_count() or 4, 6, len(missing))
            with ThreadPoolExecutor(max_workers=max_workers) as executor:
                for filepath, pil_img in zip(missing, executor.map(self._decode_thumbnail_pil, missing)):
                    if generation != self._render_generation:
                        return
                    self._thumb_queue.put((generation, (filepath, pil_img)))

        threading.Thread(target=worker, daemon=True).start()

    def _update_row_content(self, index, filepath):
        _, num_label, thumb_label, name_label = self._row_widgets[index]
        num_label.configure(text=str(index + 1))
        name_label.configure(text=Path(filepath).name)
        photo = self._thumb_cache.get(filepath)
        if photo is not None:
            thumb_label.config(image=photo, text="")
            thumb_label.image = photo
        elif filepath in self._thumb_errors:
            thumb_label.config(image="", text="[ERR]", fg="#ef4444")
            thumb_label.image = None
        else:
            thumb_label.config(image="", text="...", fg="#71717a")
            thumb_label.image = None
        self._row_paths[index] = filepath

    def _rebuild_thumbnails(self):
        self._render_generation += 1
        generation = self._render_generation
        if self._render_after_id is not None:
            try:
                self.root.after_cancel(self._render_after_id)
            except Exception:
                pass
            self._render_after_id = None

        target_len = len(self.filtered_files)
        current_len = len(self._row_widgets)

        # Eliminar solo filas sobrantes
        while current_len > target_len:
            frame, _, _, _ = self._row_widgets.pop()
            self._row_paths.pop()
            frame.destroy()
            current_len -= 1

        # Reutilizar filas existentes actualizando solo las que cambiaron
        for idx in range(min(current_len, target_len)):
            filepath = self.filtered_files[idx]
            if self._row_paths[idx] != filepath:
                self._update_row_content(idx, filepath)

        self._select_item(None)
        self.counter_var.set(f"{len(self.files)} imágenes ({target_len} visibles)")

        # Decodificar miniaturas faltantes en segundo plano
        self._load_thumbnails_async(list(self.filtered_files), generation)

        # Crear filas nuevas en lotes para evitar congelar la UI ("No responde")
        if current_len < target_len:
            self._create_rows_in_chunks(current_len, target_len, generation)

    def _create_rows_in_chunks(self, start_idx, target_len, generation, chunk_size=12):
        if generation != self._render_generation:
            return
        end_idx = min(start_idx + chunk_size, target_len)
        for idx in range(start_idx, end_idx):
            self._create_thumbnail_item(self.filtered_files[idx], idx)
        if end_idx < target_len:
            self._render_after_id = self.root.after(
                1, self._create_rows_in_chunks, end_idx, target_len, generation, chunk_size
            )
        else:
            self._render_after_id = None

    def _create_thumbnail_item(self, filepath, index):
        frame = ctk.CTkFrame(self.thumb_container, fg_color="#18181b", corner_radius=6, cursor="hand2")
        frame.pack(fill="x", padx=2, pady=2)

        num_label = ctk.CTkLabel(frame, text=str(index + 1), width=24, text_color="#71717a", font=ctk.CTkFont(size=11, weight="bold"))
        num_label.pack(side="left", padx=(6, 2))

        thumb_label = tk.Label(frame, bg="#18181b", bd=0)
        thumb_label.pack(side="left", padx=4)

        name_label = ctk.CTkLabel(frame, text="", anchor="w", font=ctk.CTkFont(size=12))
        name_label.pack(side="left", fill="x", expand=True, padx=4)

        self._row_widgets.append((frame, num_label, thumb_label, name_label))
        self._row_paths.append(None)
        self._update_row_content(index, filepath)

        for widget in (frame, num_label, thumb_label, name_label):
            widget.bind("<Button-1>", lambda e, i=index: self._on_item_click(i))
            widget.bind("<Double-Button-1>", lambda e, i=index: self._on_item_double_click(i))

    def _on_item_click(self, index):
        if 0 <= index < len(self.filtered_files):
            self._select_item(index)
            self.preview_panel.show_image(self.filtered_files[index])

    def _on_item_double_click(self, index):
        if 0 <= index < len(self.filtered_files):
            self.preview_panel.show_image(self.filtered_files[index])

    def _select_item(self, index):
        prev = self.selected_index
        if prev is not None and 0 <= prev < len(self._row_widgets):
            self._row_widgets[prev][0].configure(fg_color="#18181b", border_width=0)
        if index is not None and 0 <= index < len(self._row_widgets):
            self._row_widgets[index][0].configure(fg_color="#27272a", border_width=1, border_color="#3b82f6")
            self.selected_index = index
        else:
            self.selected_index = None

    def _swap_rows_in_place(self, i, j):
        fp_i = self.filtered_files[i]
        fp_j = self.filtered_files[j]
        idx_i = self.files.index(fp_i)
        idx_j = self.files.index(fp_j)
        self.files[idx_i], self.files[idx_j] = self.files[idx_j], self.files[idx_i]
        self.filtered_files[i], self.filtered_files[j] = fp_j, fp_i
        self._update_row_content(i, fp_j)
        self._update_row_content(j, fp_i)
        self._select_item(j)

    def move_up(self):
        if self.selected_index is None or self.selected_index == 0:
            return
        self._swap_rows_in_place(self.selected_index, self.selected_index - 1)

    def move_down(self):
        if self.selected_index is None or self.selected_index >= len(self.filtered_files) - 1:
            return
        self._swap_rows_in_place(self.selected_index, self.selected_index + 1)

    def sort_files(self):
        self.files.sort(key=lambda x: Path(x).name.lower())
        self._apply_filter()
        if self.filtered_files:
            self._select_item(0)
        self.status_var.set("Archivos ordenados A-Z")

    def clear_files(self):
        self._render_generation += 1
        if self._render_after_id is not None:
            try:
                self.root.after_cancel(self._render_after_id)
            except Exception:
                pass
            self._render_after_id = None
        if self._thumb_poll_after_id is not None:
            try:
                self.root.after_cancel(self._thumb_poll_after_id)
            except Exception:
                pass
            self._thumb_poll_after_id = None
        while not self._thumb_queue.empty():
            try:
                self._thumb_queue.get_nowait()
            except queue.Empty:
                break
        self.files.clear()
        self.filtered_files.clear()
        self._thumb_cache.clear()
        self._thumb_errors.clear()
        self._thumb_pending.clear()
        self.selected_index = None
        self._rebuild_thumbnails()
        self.preview_panel.clear()
        for d in self.temp_dirs:
            try:
                shutil.rmtree(d, ignore_errors=True)
            except Exception:
                pass
        self.temp_dirs.clear()
        self.status_var.set("Limpiado")

    def browse_output(self):
        path = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("Archivos PDF", "*.pdf")],
            initialdir=self.output_var.get(),
            initialfile=self.filename_var.get() + ".pdf",
        )
        if path:
            self.output_var.set(os.path.dirname(path))
            self.filename_var.set(Path(path).stem)

    def start_generate_pdf(self):
        if not self.files:
            messagebox.showwarning("Sin imágenes", "No hay imágenes para convertir. Agrega archivos primero.")
            return

        output_dir = self.output_var.get()
        filename = self.filename_var.get()
        try:
            os.makedirs(output_dir, exist_ok=True)
        except Exception as e:
            messagebox.showerror("Error", f"No se puede crear la carpeta de salida:\n{e}")
            return

        output_path = os.path.join(output_dir, filename + ".pdf")
        page_size = self.page_size_var.get()
        orientation = self._get_current_orientation_code()
        quality = self.quality_var.get()
        original_mode = self._get_current_original_mode_code()

        self.status_var.set("Generando PDF...")
        self.progress.set(0)

        def task():
            def pc(current, total, msg):
                val = current / max(total, 1)
                self.root.after(0, lambda: self.progress.set(val))
                self.root.after(0, lambda: self.status_var.set(msg))

            try:
                saved_path = generate_pdf(self.files, output_path, page_size, orientation, quality, original_mode=original_mode, progress_callback=pc)
                self.root.after(0, lambda: self.status_var.set(f"Guardado: {Path(saved_path).name}"))
                self.root.after(0, lambda: self.progress.set(0))
                self.root.after(0, lambda: messagebox.showinfo("Éxito", f"PDF generado correctamente:\n{saved_path}"))
            except Exception as e:
                self.root.after(0, lambda: messagebox.showerror("Error", str(e)))
                self.root.after(0, lambda: self.status_var.set("Error"))

        threading.Thread(target=task, daemon=True).start()

    def on_close(self):
        self._render_generation += 1
        for attr in ("_render_after_id", "_thumb_poll_after_id", "_filter_after_id"):
            after_id = getattr(self, attr, None)
            if after_id is not None:
                try:
                    self.root.after_cancel(after_id)
                except Exception:
                    pass
                setattr(self, attr, None)
        for d in self.temp_dirs:
            try:
                shutil.rmtree(d, ignore_errors=True)
            except Exception:
                pass
        self.root.destroy()
