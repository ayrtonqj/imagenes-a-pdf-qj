"""
ui/components/status_bar.py
---------------------------
Componente de interfaz gráfica para la barra inferior de estado.
Contiene el mensaje de estado en tiempo real, el contador de imágenes cargadas,
la barra de progreso de conversión y los botones de acción ("Limpiar Lista", "➕ Añadir a la Cola" y "🚀 Convertir Directo").
"""

import customtkinter as ctk


def build_status_bar(app, parent_frame):
    """
    Construye la barra inferior de estado con:
    - Estado en tiempo real y contador de imágenes
    - Barra de progreso de conversión
    - Botones de acción separados (Limpiar, Añadir a la Cola, Convertir Directo)
    """
    status_bar_frame = ctk.CTkFrame(parent_frame, corner_radius=10)

    # Top row: Mensaje de estado y contador
    top_row = ctk.CTkFrame(status_bar_frame, fg_color="transparent")
    top_row.pack(fill="x", padx=15, pady=(8, 4))

    app.status_var = ctk.StringVar(value="Listo para seleccionar archivos o carpetas.")
    app.status_label = ctk.CTkLabel(
        top_row,
        textvariable=app.status_var,
        font=ctk.CTkFont(size=12),
        anchor="w"
    )
    app.status_label.pack(side="left", fill="x", expand=True)

    app.count_var = ctk.StringVar(value="0 imágenes")
    app.count_label = ctk.CTkLabel(
        top_row,
        textvariable=app.count_var,
        font=ctk.CTkFont(size=12, weight="bold"),
        text_color="#38bdf8"
    )
    app.count_label.pack(side="right", padx=(10, 0))

    # Middle row: Barra de progreso de conversión
    app.progress = ctk.CTkProgressBar(status_bar_frame, height=8)
    app.progress.set(0)
    app.progress.pack(fill="x", padx=15, pady=(0, 8))

    # Bottom row: Botones de Acción Separados
    bot_row = ctk.CTkFrame(status_bar_frame, fg_color="transparent")
    bot_row.pack(fill="x", padx=15, pady=(0, 8))

    # Botón 1: Limpiar Lista (Izquierda)
    app.clear_btn = ctk.CTkButton(
        bot_row,
        text="🗑️ Limpiar Lista",
        font=ctk.CTkFont(size=12),
        fg_color="#ef4444",
        hover_color="#dc2626",
        width=120,
        height=34,
        command=app.clear_files
    )
    app.clear_btn.pack(side="left")

    # Botón 3: Convertir Directamente (Derecha)
    app.convert_direct_btn = ctk.CTkButton(
        bot_row,
        text="🚀 Convertir Directo",
        font=ctk.CTkFont(size=13, weight="bold"),
        fg_color="#10b981",
        hover_color="#059669",
        height=34,
        command=app.start_generate_pdf
    )
    app.convert_direct_btn.pack(side="right", padx=(6, 0))

    # Botón 2: Añadir a la Cola (Derecha)
    app.add_queue_btn = ctk.CTkButton(
        bot_row,
        text="➕ Añadir a la Cola",
        font=ctk.CTkFont(size=13, weight="bold"),
        fg_color="#4f46e5",
        hover_color="#4338ca",
        height=34,
        command=app.add_current_to_queue
    )
    app.add_queue_btn.pack(side="right", padx=(6, 0))

    return status_bar_frame
