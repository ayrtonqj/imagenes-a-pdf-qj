"""
ui/components/header_bar.py
---------------------------
Componente de interfaz gráfica para la barra superior de la aplicación.
Muestra el título de la aplicación, las pestañas de navegación (Conversor / Cola) y botones de Ajustes y Acerca de.
"""

import customtkinter as ctk
from config_app import APP_NAME, APP_VERSION


def build_header_bar(app, parent_frame):
    """
    Construye la barra superior con el título de la app, versión y pestañas de navegación (Conversor / Cola).
    """
    header_frame = ctk.CTkFrame(parent_frame, fg_color="transparent")

    # Título principal y versión
    title_label = ctk.CTkLabel(
        header_frame,
        text=f"🖼️ {APP_NAME}",
        font=ctk.CTkFont(size=20, weight="bold")
    )
    title_label.pack(side="left", padx=5)

    ver_label = ctk.CTkLabel(
        header_frame,
        text=f"v{APP_VERSION}",
        font=ctk.CTkFont(size=12),
        text_color="#9ca3af"
    )
    ver_label.pack(side="left", padx=5, pady=(4, 0))

    # Pestañas y botones de navegación a la derecha
    btn_frame = ctk.CTkFrame(header_frame, fg_color="transparent")
    btn_frame.pack(side="right")

    # Tab 1: Conversor principal
    app.btn_tab_main = ctk.CTkButton(
        btn_frame,
        text="🖼️ Conversor",
        font=ctk.CTkFont(size=12, weight="bold"),
        fg_color="#2563eb",
        hover_color="#1d4ed8",
        height=32,
        width=110,
        command=app.show_main_view
    )
    app.btn_tab_main.pack(side="left", padx=4)

    # Tab 2: Cola de Tareas
    app.btn_tab_queue = ctk.CTkButton(
        btn_frame,
        text="📋 Cola (0)",
        font=ctk.CTkFont(size=12, weight="bold"),
        fg_color="#374151",
        hover_color="#4b5563",
        height=32,
        width=110,
        command=app.show_queue_view
    )
    app.btn_tab_queue.pack(side="left", padx=4)

    # Alias para compatibilidad con _update_queue_counter
    app.queue_btn = app.btn_tab_queue

    ctk.CTkLabel(btn_frame, text="|", text_color="#4b5563").pack(side="left", padx=4)

    settings_btn = ctk.CTkButton(
        btn_frame,
        text="⚙️ Ajustes",
        font=ctk.CTkFont(size=12),
        fg_color="#374151",
        hover_color="#4b5563",
        width=90,
        height=32,
        command=app.open_settings_window
    )
    settings_btn.pack(side="left", padx=4)

    about_btn = ctk.CTkButton(
        btn_frame,
        text="ℹ️",
        font=ctk.CTkFont(size=14, weight="bold"),
        fg_color="#374151",
        hover_color="#4b5563",
        width=36,
        height=32,
        command=app.open_about_window
    )
    about_btn.pack(side="left", padx=4)

    return header_frame
