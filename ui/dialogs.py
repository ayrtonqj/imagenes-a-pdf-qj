"""
ui/dialogs.py
-------------
Módulo que contiene las ventanas emergentes y diálogos modales de la aplicación:
- Ventana de Configuración Predeterminada (⚙️ Ajustes)
- Ventana de Información y Acerca de (ℹ️ Info)
- Diálogo emergente para decidir cómo procesar subcarpetas (Independiente o Consolidado).
"""

import sys
import tkinter as tk
from tkinter import filedialog, messagebox
import customtkinter as ctk
from pathlib import Path
from PIL import Image, ImageTk

from config_app import (
    APP_NAME, APP_VERSION, APP_EDITION,
    DEVELOPER_NAME, DEVELOPER_HANDLE,
    GITHUB_REPO_URL, APP_DESCRIPTION
)


def get_resource_path(relative_path):
    """Obtiene la ruta absoluta de un recurso dentro del ejecutable o entorno de desarrollo."""
    if hasattr(sys, '_MEIPASS'):
        return Path(sys._MEIPASS) / relative_path
    return Path(__file__).parent.parent / relative_path


def open_settings_window(app):
    """Abre la ventana modal de ajustes predeterminados (guardado persistente en JSON)."""
    settings_win = ctk.CTkToplevel(app.root)
    settings_win.title("⚙️ Configuración Predeterminada")
    settings_win.geometry("480x400")
    settings_win.resizable(False, False)
    settings_win.grab_set()

    ctk.CTkLabel(
        settings_win, text="⚙️ Ajustes Predeterminados de la App",
        font=ctk.CTkFont(size=14, weight="bold")
    ).pack(pady=(15, 10))

    form_frame = ctk.CTkFrame(settings_win, fg_color="transparent")
    form_frame.pack(fill="both", expand=True, padx=20, pady=5)
    form_frame.columnconfigure(1, weight=1)

    # Page Size
    ctk.CTkLabel(form_frame, text="Tamaño Predeterminado:").grid(row=0, column=0, sticky="e", padx=5, pady=8)
    size_var = tk.StringVar(value=app.page_size_var.get())
    ctk.CTkOptionMenu(form_frame, variable=size_var, values=["A4", "Letter", "Legal", "Original"]).grid(row=0, column=1, sticky="w", padx=5, pady=8)

    # Modo Original Predeterminado
    orig_mode_display_values = ["Ajustar Ancho (100% Nativo)", "Máximo 1920px (Optimizado)", "Nativo Sin Ajuste"]
    code_to_display = {
        "fit_width": "Ajustar Ancho (100% Nativo)",
        "max_1920": "Máximo 1920px (Optimizado)",
        "raw": "Nativo Sin Ajuste"
    }
    display_to_code = {
        "Ajustar Ancho (100% Nativo)": "fit_width",
        "Máximo 1920px (Optimizado)": "max_1920",
        "Nativo Sin Ajuste": "raw"
    }

    current_orig = app.orig_mode_var.get()
    initial_orig_label = code_to_display.get(current_orig, current_orig if current_orig in orig_mode_display_values else "Ajustar Ancho (100% Nativo)")

    ctk.CTkLabel(form_frame, text="Modo Original Predeterminado:").grid(row=1, column=0, sticky="e", padx=5, pady=8)
    orig_var = tk.StringVar(value=initial_orig_label)
    ctk.CTkOptionMenu(form_frame, variable=orig_var, values=orig_mode_display_values).grid(row=1, column=1, sticky="w", padx=5, pady=8)

    # Orientation
    ctk.CTkLabel(form_frame, text="Orientación Predeterminada:").grid(row=2, column=0, sticky="e", padx=5, pady=8)
    current_ori = app.orientation_var.get()
    initial_ori_label = "Horizontal" if current_ori in ("Landscape", "Horizontal") else "Vertical"
    ori_var = tk.StringVar(value=initial_ori_label)
    ctk.CTkOptionMenu(form_frame, variable=ori_var, values=["Vertical", "Horizontal"]).grid(row=2, column=1, sticky="w", padx=5, pady=8)

    # Quality
    ctk.CTkLabel(form_frame, text="Calidad Predeterminada:").grid(row=3, column=0, sticky="e", padx=5, pady=8)
    quality_var = tk.IntVar(value=app.quality_var.get())
    q_frame = ctk.CTkFrame(form_frame, fg_color="transparent")
    q_frame.grid(row=3, column=1, sticky="ew", padx=5, pady=8)
    ctk.CTkSlider(q_frame, from_=10, to=100, number_of_steps=90, variable=quality_var, width=120).pack(side="left")
    ctk.CTkLabel(q_frame, textvariable=quality_var, width=30).pack(side="left", padx=5)

    # Output Dir
    ctk.CTkLabel(form_frame, text="Carpeta de Salida:").grid(row=4, column=0, sticky="e", padx=5, pady=8)
    out_frame = ctk.CTkFrame(form_frame, fg_color="transparent")
    out_frame.grid(row=4, column=1, sticky="ew", padx=5, pady=8)
    out_var = tk.StringVar(value=app.output_var.get())
    ctk.CTkEntry(out_frame, textvariable=out_var).pack(side="left", fill="x", expand=True)

    def browse_def():
        d = filedialog.askdirectory(initialdir=out_var.get())
        if d:
            out_var.set(d)

    ctk.CTkButton(out_frame, text="...", width=35, command=browse_def).pack(side="right", padx=(5, 0))

    # Auto-limpiar imágenes tras añadir a cola
    ctk.CTkLabel(form_frame, text="Al añadir a la Cola:").grid(row=5, column=0, sticky="e", padx=5, pady=8)
    auto_clear_var = tk.BooleanVar(value=app.auto_clear_on_queue_var.get())
    ctk.CTkSwitch(form_frame, text="Limpiar imágenes cargadas", variable=auto_clear_var).grid(row=5, column=1, sticky="w", padx=5, pady=8)

    def save_action():
        from core.settings_manager import save_user_config
        selected_label = orig_var.get()
        orig_code = display_to_code.get(selected_label, "fit_width")
        selected_ori_label = ori_var.get()
        ori_code = "Landscape" if selected_ori_label == "Horizontal" else "Portrait"

        cfg = {
            "PAGE_SIZE": size_var.get(),
            "ORIGINAL_MODE": orig_code,
            "ORIENTATION": ori_code,
            "QUALITY": quality_var.get(),
            "OUTPUT_DIR": out_var.get(),
            "OUTPUT_FILENAME": app.filename_var.get(),
            "AUTO_CLEAR_ON_QUEUE": auto_clear_var.get()
        }
        save_user_config(cfg)
        app.page_size_var.set(size_var.get())
        app.orig_mode_var.set(selected_label)
        app.orientation_var.set(selected_ori_label)
        app.quality_var.set(quality_var.get())
        app.output_var.set(out_var.get())
        app.auto_clear_on_queue_var.set(auto_clear_var.get())
        app.status_var.set("Ajustes predeterminados guardados")
        settings_win.destroy()

    def reset_action():
        confirm = messagebox.askyesno(
            "Confirmar Restablecimiento",
            "¿Estás seguro de que deseas restablecer todos los valores a los ajustes de fábrica?",
            parent=settings_win
        )
        if confirm:
            from core.settings_manager import get_default_output_dir, save_user_config
            default_path = get_default_output_dir()
            size_var.set("A4")
            orig_var.set("Ajustar Ancho (100% Nativo)")
            ori_var.set("Vertical")
            quality_var.set(95)
            out_var.set(default_path)

            app.page_size_var.set("A4")
            app.orig_mode_var.set("Ajustar Ancho (100% Nativo)")
            app.orientation_var.set("Vertical")
            app.quality_var.set(95)
            app.output_var.set(default_path)

            save_user_config({
                "PAGE_SIZE": "A4",
                "ORIGINAL_MODE": "fit_width",
                "ORIENTATION": "Portrait",
                "QUALITY": 95,
                "OUTPUT_DIR": default_path,
                "OUTPUT_FILENAME": "output"
            })
            app.status_var.set("Ajustes restablecidos por defecto")
            settings_win.destroy()

    btn_box = ctk.CTkFrame(settings_win, fg_color="transparent")
    btn_box.pack(fill="x", padx=20, pady=(10, 15))

    ctk.CTkButton(
        btn_box, text="🔄 Restablecer", width=120,
        fg_color="#475569", hover_color="#334155",
        command=reset_action
    ).pack(side="left", padx=5)

    ctk.CTkButton(
        btn_box, text="💾 Guardar", width=140,
        font=ctk.CTkFont(weight="bold"), fg_color="#2563eb", hover_color="#1d4ed8",
        command=save_action
    ).pack(side="right", padx=5)


def open_about_window(app):
    """Abre la ventana modal de información del programa, autor y enlace al repositorio de GitHub."""
    about_win = ctk.CTkToplevel(app.root)
    about_win.title(f"ℹ️ Acerca de - {APP_NAME}")
    about_win.geometry("450x420")
    about_win.resizable(False, False)
    about_win.grab_set()

    logo_path = get_resource_path("img/logo.png")
    if logo_path.exists():
        try:
            logo_img = Image.open(logo_path)
            logo_img.thumbnail((56, 56), Image.LANCZOS)
            photo = ImageTk.PhotoImage(logo_img)
            lbl_logo = tk.Label(about_win, image=photo, bg="#242424", bd=0)
            lbl_logo.image = photo
            lbl_logo.pack(pady=(12, 2))
        except Exception:
            pass

    ctk.CTkLabel(
        about_win, text=f"{APP_NAME}",
        font=ctk.CTkFont(size=16, weight="bold")
    ).pack(pady=(2, 2))

    ctk.CTkLabel(
        about_win, text=f"Versión {APP_VERSION} ({APP_EDITION})",
        font=ctk.CTkFont(size=12), text_color="#a1a1aa"
    ).pack(pady=(0, 10))

    info_frame = ctk.CTkFrame(about_win, fg_color="#18181b", corner_radius=8)
    info_frame.pack(fill="both", expand=True, padx=20, pady=5)

    ctk.CTkLabel(
        info_frame, text="👤 Desarrollador:",
        font=ctk.CTkFont(size=12, weight="bold"), text_color="#38bdf8"
    ).pack(anchor="w", padx=15, pady=(12, 2))

    ctk.CTkLabel(
        info_frame, text=f"{DEVELOPER_NAME} ({DEVELOPER_HANDLE})",
        font=ctk.CTkFont(size=13), text_color="#e4e4e7"
    ).pack(anchor="w", padx=25, pady=(0, 8))

    ctk.CTkLabel(
        info_frame, text="🌐 Repositorio GitHub:",
        font=ctk.CTkFont(size=12, weight="bold"), text_color="#38bdf8"
    ).pack(anchor="w", padx=15, pady=(4, 2))

    def open_repo():
        import webbrowser
        webbrowser.open(GITHUB_REPO_URL)

    repo_link = ctk.CTkLabel(
        info_frame, text=GITHUB_REPO_URL,
        font=ctk.CTkFont(size=12, underline=True), text_color="#60a5fa", cursor="hand2"
    )
    repo_link.pack(anchor="w", padx=25, pady=(0, 10))
    repo_link.bind("<Button-1>", lambda e: open_repo())

    ctk.CTkLabel(
        info_frame, text=APP_DESCRIPTION,
        font=ctk.CTkFont(size=11), text_color="#a1a1aa", justify="left"
    ).pack(anchor="w", padx=15, pady=(0, 12))

    ctk.CTkButton(
        about_win, text="Cerrar", width=100,
        command=about_win.destroy
    ).pack(pady=(5, 15))


def prompt_subfolder_mode(app, folder_name, count):
    """Muestra un diálogo modal para elegir si procesar subcarpetas como PDFs independientes o 1 PDF consolidado."""
    dialog = ctk.CTkToplevel(app.root)
    dialog.title("Subcarpetas Detectadas")
    dialog.geometry("460x220")
    dialog.resizable(False, False)
    dialog.grab_set()

    choice = {"val": "unified"}

    ctk.CTkLabel(
        dialog, text=f"📂 Se detectaron {count} subcarpetas en '{folder_name}'",
        font=ctk.CTkFont(size=14, weight="bold")
    ).pack(pady=(15, 5))

    ctk.CTkLabel(
        dialog, text="¿Cómo deseas procesar estas subcarpetas?",
        font=ctk.CTkFont(size=12), text_color="#a1a1aa"
    ).pack(pady=(0, 15))

    def select_indep():
        choice["val"] = "independent"
        dialog.destroy()

    def select_unif():
        choice["val"] = "unified"
        dialog.destroy()

    btn_indep = ctk.CTkButton(
        dialog, text=f"📂 Crear {count} PDFs Independientes (1 por Subcarpeta)",
        font=ctk.CTkFont(weight="bold"), fg_color="#059669", hover_color="#047857",
        command=select_indep
    )
    btn_indep.pack(fill="x", padx=25, pady=5)

    btn_unif = ctk.CTkButton(
        dialog, text="📄 Crear 1 PDF Único (Combinar todas las subcarpetas)",
        fg_color="#3f3f46", hover_color="#52525b",
        command=select_unif
    )
    btn_unif.pack(fill="x", padx=25, pady=5)

    app.root.wait_window(dialog)
    return choice["val"]
