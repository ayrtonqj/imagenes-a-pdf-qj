"""
ui/queue_view.py
----------------
Componente de interfaz gráfica para la vista interactiva de la Cola de Tareas.
Construye la lista de tarjetas de tareas encoladas y gestiona las actualizaciones en tiempo real
de progreso, estados (En Cola, Procesando, Completado, Error) y controles individuales (Play, Mover, Eliminar).
"""

import customtkinter as ctk


def build_queue_view_ui(app):
    """Construye el contenedor principal y la barra de controles globales de la cola de tareas."""
    # Header Controls Bar
    ctrl_frame = ctk.CTkFrame(app.queue_view_frame, fg_color="#18181b", corner_radius=10)
    ctrl_frame.grid(row=0, column=0, sticky="ew", padx=0, pady=(0, 6))

    ctk.CTkLabel(
        ctrl_frame, text="📋 Gestor de Cola de Conversión",
        font=ctk.CTkFont(size=14, weight="bold")
    ).pack(side="left", padx=15, pady=10)

    ctk.CTkButton(
        ctrl_frame, text="▶️ Iniciar Todo (Play)", width=150,
        font=ctk.CTkFont(weight="bold"), fg_color="#059669", hover_color="#047857",
        command=app._play_all_queue
    ).pack(side="left", padx=6)

    ctk.CTkButton(
        ctrl_frame, text="🗑️ Limpiar Cola", width=120,
        fg_color="#ef4444", hover_color="#dc2626",
        command=app._clear_all_queue
    ).pack(side="right", padx=15)

    # Lista desplazable de tarjetas de tareas
    app.queue_task_scroll = ctk.CTkScrollableFrame(app.queue_view_frame, fg_color="#18181b", corner_radius=10)
    app.queue_task_scroll.grid(row=1, column=0, sticky="nsew", padx=0, pady=0)
    app.queue_task_scroll.columnconfigure(0, weight=1)


def refresh_queue_ui(app, target_task=None):
    """
    Actualiza la interfaz de la cola en tiempo real.
    Si se pasa 'target_task', actualiza solo esa tarjeta dinámicamente sin parpadeos.
    Si es None, reconstruye la lista completa de tareas.
    """
    if not hasattr(app, "queue_task_scroll"):
        return

    if not hasattr(app, "queue_card_map"):
        app.queue_card_map = {}

    # Actualización fluida en tiempo real de una tarea individual
    if target_task and target_task.id in app.queue_card_map:
        widgets = app.queue_card_map[target_task.id]

        badge_color = {
            "pending": "#71717a",
            "processing": "#3b82f6",
            "completed": "#10b981",
            "failed": "#ef4444"
        }.get(target_task.status, "#71717a")

        badge_text = {
            "pending": "En Cola",
            "processing": "Procesando...",
            "completed": "Completado",
            "failed": "Error"
        }.get(target_task.status, target_task.status)

        widgets["badge"].configure(text=badge_text, text_color=badge_color)
        widgets["pbar"].set(target_task.progress_value)
        widgets["msg"].configure(text=target_task.progress_message)
        return

    # Reconstrucción al agregar, eliminar o reordenar tareas
    for w in app.queue_task_scroll.winfo_children():
        w.destroy()

    app.queue_card_map.clear()

    if not app.queue_manager.tasks:
        ctk.CTkLabel(
            app.queue_task_scroll, text="No hay tareas en la cola de conversión.\nAñade tareas usando el botón '➕ A la Cola' en la vista Conversor.",
            text_color="#71717a", font=ctk.CTkFont(size=13)
        ).pack(pady=60)
        return

    for task in app.queue_manager.tasks:
        card = ctk.CTkFrame(app.queue_task_scroll, fg_color="#27272a", corner_radius=8)
        card.pack(fill="x", padx=8, pady=5)

        top_row = ctk.CTkFrame(card, fg_color="transparent")
        top_row.pack(fill="x", padx=10, pady=(8, 2))

        ctk.CTkLabel(
            top_row, text=f"📄 {task.name}.pdf",
            font=ctk.CTkFont(size=13, weight="bold")
        ).pack(side="left")

        badge_color = {
            "pending": "#71717a",
            "processing": "#3b82f6",
            "completed": "#10b981",
            "failed": "#ef4444"
        }.get(task.status, "#71717a")

        badge_text = {
            "pending": "En Cola",
            "processing": "Procesando...",
            "completed": "Completado",
            "failed": "Error"
        }.get(task.status, task.status)

        badge_lbl = ctk.CTkLabel(
            top_row, text=badge_text,
            text_color=badge_color, font=ctk.CTkFont(size=12, weight="bold")
        )
        badge_lbl.pack(side="right")

        pbar = ctk.CTkProgressBar(card, height=6)
        pbar.pack(fill="x", padx=10, pady=4)
        pbar.set(task.progress_value)

        mid_row = ctk.CTkFrame(card, fg_color="transparent")
        mid_row.pack(fill="x", padx=10, pady=(0, 4))

        msg_lbl = ctk.CTkLabel(
            mid_row, text=task.progress_message,
            font=ctk.CTkFont(size=11), text_color="#a1a1aa"
        )
        msg_lbl.pack(side="left")

        app.queue_card_map[task.id] = {
            "badge": badge_lbl,
            "pbar": pbar,
            "msg": msg_lbl
        }

        # Controles individuales por tarea (▲, ▼, Play, Eliminar)
        bot_row = ctk.CTkFrame(card, fg_color="transparent")
        bot_row.pack(fill="x", padx=10, pady=(2, 8))

        ctk.CTkButton(
            bot_row, text="▲", width=34, height=24, fg_color="#3f3f46", hover_color="#52525b",
            command=lambda tid=task.id: app._move_queue_task_up(tid)
        ).pack(side="left", padx=2)

        ctk.CTkButton(
            bot_row, text="▼", width=34, height=24, fg_color="#3f3f46", hover_color="#52525b",
            command=lambda tid=task.id: app._move_queue_task_down(tid)
        ).pack(side="left", padx=2)

        ctk.CTkButton(
            bot_row, text="▶️ Play", width=70, height=24, fg_color="#059669", hover_color="#047857",
            command=lambda tid=task.id: app._play_single_queue_task(tid)
        ).pack(side="right", padx=2)

        ctk.CTkButton(
            bot_row, text="🗑️ Eliminar", width=80, height=24, fg_color="#ef4444", hover_color="#dc2626",
            command=lambda tid=task.id: app._remove_queue_task(tid)
        ).pack(side="right", padx=2)
