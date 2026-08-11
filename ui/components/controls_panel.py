"""
ui/components/controls_panel.py
-------------------------------
Componente de interfaz gráfica compacto para las Opciones de Salida del PDF.
Organizado en un diseño eficiente de 2 columnas para maximizar la altura del panel de Vista Previa.
Incluye el nombre del archivo PDF personalizado, carpeta de salida, tamaño, orientación y calidad.
"""

import customtkinter as ctk


def build_controls_panel(app, parent_frame):
    """
    Construye el panel de controles de conversión de forma compacta (grid de 2 columnas).
    """
    controls_frame = ctk.CTkFrame(parent_frame, corner_radius=10)

    # Título de Configuración
    cfg_title = ctk.CTkLabel(
        controls_frame,
        text="⚙️ Opciones de Salida del PDF",
        font=ctk.CTkFont(size=13, weight="bold")
    )
    cfg_title.grid(row=0, column=0, columnspan=2, sticky="w", padx=12, pady=(6, 4))

    # Fila 1: Nombre del PDF (Columna 0) y Carpeta de Salida (Columna 1)
    f_name = ctk.CTkFrame(controls_frame, fg_color="transparent")
    f_name.grid(row=1, column=0, sticky="ew", padx=8, pady=2)
    ctk.CTkLabel(f_name, text="📝 Nombre PDF:", font=ctk.CTkFont(size=12, weight="bold")).pack(side="left", padx=(0, 4))
    app.name_entry = ctk.CTkEntry(
        f_name,
        textvariable=app.filename_var,
        placeholder_text="Nombre del PDF...",
        height=28
    )
    app.name_entry.pack(side="right", fill="x", expand=True)

    f_out = ctk.CTkFrame(controls_frame, fg_color="transparent")
    f_out.grid(row=1, column=1, sticky="ew", padx=8, pady=2)
    ctk.CTkLabel(f_out, text="📁 Carpeta:", font=ctk.CTkFont(size=12, weight="bold")).pack(side="left", padx=(0, 4))
    
    ctk.CTkButton(
        f_out,
        text="📁 Buscar...",
        width=70,
        height=28,
        fg_color="#374151",
        hover_color="#4b5563",
        command=app.browse_output
    ).pack(side="right", padx=(4, 0))

    app.out_entry = ctk.CTkEntry(
        f_out,
        textvariable=app.output_var,
        placeholder_text="Carpeta de destino...",
        height=28
    )
    app.out_entry.pack(side="right", fill="x", expand=True)

    # Fila 2: Tamaño de Página (Columna 0) y Orientación (Columna 1)
    f_size = ctk.CTkFrame(controls_frame, fg_color="transparent")
    f_size.grid(row=2, column=0, sticky="ew", padx=8, pady=2)
    ctk.CTkLabel(f_size, text="📐 Tamaño:", font=ctk.CTkFont(size=12, weight="bold")).pack(side="left", padx=(0, 4))
    app.page_size_var = ctk.StringVar(value=app.saved_config.get("PAGE_SIZE", "A4"))
    app.page_size_menu = ctk.CTkOptionMenu(
        f_size,
        values=["A4", "Letter", "Legal", "Original"],
        variable=app.page_size_var,
        height=28,
        command=lambda _: app._on_setting_changed()
    )
    app.page_size_menu.pack(side="right", fill="x", expand=True)

    f_ori = ctk.CTkFrame(controls_frame, fg_color="transparent")
    f_ori.grid(row=2, column=1, sticky="ew", padx=8, pady=2)
    ctk.CTkLabel(f_ori, text="🔄 Orientación:", font=ctk.CTkFont(size=12, weight="bold")).pack(side="left", padx=(0, 4))
    
    saved_ori = app.saved_config.get("ORIENTATION", "Portrait")
    initial_ori_display = "Horizontal" if saved_ori in ("Landscape", "Horizontal") else "Vertical"

    app.orientation_var = ctk.StringVar(value=initial_ori_display)
    app.orientation_menu = ctk.CTkOptionMenu(
        f_ori,
        values=["Vertical", "Horizontal"],
        variable=app.orientation_var,
        height=28,
        command=lambda _: app._on_setting_changed()
    )
    app.orientation_menu.pack(side="right", fill="x", expand=True)

    # Mapeo de opciones para el modo original
    orig_mode_display_values = ["Ajustar Ancho (100% Nativo)", "Máximo 1920px (Optimizado)", "Nativo Sin Ajuste"]
    saved_orig = app.saved_config.get("ORIGINAL_MODE", "fit_width")
    initial_orig_display = {
        "fit_width": "Ajustar Ancho (100% Nativo)",
        "max_1920": "Máximo 1920px (Optimizado)",
        "raw": "Nativo Sin Ajuste"
    }.get(saved_orig, saved_orig if saved_orig in orig_mode_display_values else "Ajustar Ancho (100% Nativo)")

    # Fila 3: Modo Original (Columna 0) y Calidad JPEG (Columna 1)
    f_orig = ctk.CTkFrame(controls_frame, fg_color="transparent")
    f_orig.grid(row=3, column=0, sticky="ew", padx=8, pady=3)
    app.orig_mode_label = ctk.CTkLabel(f_orig, text="🎛️ Modo Original:", font=ctk.CTkFont(size=12, weight="bold"))
    app.orig_mode_label.pack(side="left", padx=(0, 4))
    app.orig_mode_var = ctk.StringVar(value=initial_orig_display)
    app.orig_menu = ctk.CTkOptionMenu(
        f_orig,
        values=orig_mode_display_values,
        variable=app.orig_mode_var,
        height=28,
        command=lambda _: app._on_setting_changed()
    )
    app.orig_menu.pack(side="right", fill="x", expand=True)

    f_q = ctk.CTkFrame(controls_frame, fg_color="transparent")
    f_q.grid(row=3, column=1, sticky="ew", padx=8, pady=3)
    ctk.CTkLabel(f_q, text="🗜️ Calidad:", font=ctk.CTkFont(size=12, weight="bold")).pack(side="left", padx=(0, 4))
    app.quality_var = ctk.IntVar(value=app.saved_config.get("QUALITY", 95))
    app.quality_slider = ctk.CTkSlider(
        f_q,
        from_=10,
        to=100,
        number_of_steps=90,
        variable=app.quality_var,
        height=16,
        command=lambda _: app._on_setting_changed()
    )
    app.quality_slider.pack(side="left", fill="x", expand=True, padx=(4, 4))
    app.quality_val_label = ctk.CTkLabel(
        f_q,
        textvariable=app.quality_var,
        font=ctk.CTkFont(size=12, weight="bold"),
        width=30
    )
    app.quality_val_label.pack(side="right")

    # Configuración del grid del contenedor
    controls_frame.columnconfigure(0, weight=1)
    controls_frame.columnconfigure(1, weight=1)

    # Fila 4: Tarjeta compacta informativa
    info_card = ctk.CTkFrame(controls_frame, fg_color="#1e293b", corner_radius=6)
    info_card.grid(row=4, column=0, columnspan=2, sticky="ew", padx=8, pady=(4, 6))

    app.desc_size_label = ctk.CTkLabel(
        info_card,
        text="",
        font=ctk.CTkFont(size=11),
        text_color="#94a3b8",
        justify="left",
        anchor="w"
    )
    app.desc_size_label.pack(anchor="w", padx=8, pady=1)

    app.desc_ori_label = ctk.CTkLabel(
        info_card,
        text="",
        font=ctk.CTkFont(size=11),
        text_color="#94a3b8",
        justify="left",
        anchor="w"
    )
    app.desc_ori_label.pack(anchor="w", padx=8, pady=1)

    app.desc_q_label = ctk.CTkLabel(
        info_card,
        text="",
        font=ctk.CTkFont(size=11),
        text_color="#94a3b8",
        justify="left",
        anchor="w"
    )
    app.desc_q_label.pack(anchor="w", padx=8, pady=(1, 3))

    return controls_frame
