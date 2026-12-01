import flet as ft
import json
import os
import time
import uuid

EVENTS_FILE = "data_eventos.json"
ACTIVE_EVENT_FILE = "data_evento_activo.json"


def load_events():
    if os.path.exists(EVENTS_FILE):
        try:
            with open(EVENTS_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, list):
                    return data
        except Exception:
            pass
    # Eventos por defecto iniciales
    return [
        {
            "id": "event_1",
            "nombre": "Festival Tech 2026",
            "ubicacion": "Bogotá • Escenario Principal",
            "fecha": "16 OCT 2026"
        },
        {
            "id": "event_2",
            "nombre": "Concierto Universidad Nacional",
            "ubicacion": "Auditorio León de Greiff",
            "fecha": "20 NOV 2026"
        }
    ]


def save_events(events):
    with open(EVENTS_FILE, "w", encoding="utf-8") as f:
        json.dump(events, f, indent=4, ensure_ascii=False)


def load_active_event_id():
    if os.path.exists(ACTIVE_EVENT_FILE):
        try:
            with open(ACTIVE_EVENT_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, dict):
                    return data.get("active_id", None)
        except Exception:
            pass
    return "event_1"


def save_active_event_id(event_id):
    with open(ACTIVE_EVENT_FILE, "w", encoding="utf-8") as f:
        json.dump({"active_id": event_id}, f, indent=4)


def get_view(navigate_to):
    events = load_events()
    active_id = load_active_event_id()
    active_event = next(
        (ev for ev in events if isinstance(ev, dict) and ev.get("id") == active_id),
        events[0] if events and isinstance(events[0], dict) else None
    )

    # --- REFERENCIAS DE UI ---
    modules_container = ft.Column(spacing=15)
    event_card_container = ft.Container()
    initial_fecha = active_event.get("fecha") if isinstance(active_event, dict) else None
    txt_fecha_activa = ft.Text(
        initial_fecha or "SIN SELECCIONAR",
        size=11,
        weight="bold",
        color=ft.Colors.WHITE
    )

    def close_dialog(dlg, p):
        dlg.open = False
        if p:
            p.update()

    def open_event_selector(e):
        page = e.page
        events_list_col = ft.Column(spacing=8, scroll=ft.ScrollMode.AUTO, height=220)

        def refresh_dialog_list():
            events_list_col.controls.clear()
            evs = [ev for ev in load_events() if isinstance(ev, dict)]
            act_id = load_active_event_id()

            if not evs:
                events_list_col.controls.append(
                    ft.Text("No hay eventos creados.", color=ft.Colors.WHITE54, size=12)
                )
            else:
                for idx, ev in enumerate(evs):
                    ev_id = ev.get("id") or f"event_{idx}"
                    ev_nombre = ev.get("nombre") or "Evento sin nombre"
                    ev_ubicacion = ev.get("ubicacion") or "Sin ubicación"
                    is_selected = (ev_id == act_id)

                    events_list_col.controls.append(
                        ft.Container(
                            content=ft.Row([
                                ft.Column([
                                    ft.Text(ev_nombre, size=13, weight="bold", color=ft.Colors.WHITE),
                                    ft.Text(ev_ubicacion, size=10, color=ft.Colors.WHITE60)
                                ], spacing=2, expand=True),
                                ft.ElevatedButton(
                                    "Seleccionado" if is_selected else "Elegir",
                                    disabled=is_selected,
                                    style=ft.ButtonStyle(
                                        bgcolor="#1B5E20" if is_selected else "#1E88E5",
                                        color=ft.Colors.WHITE,
                                        shape=ft.RoundedRectangleBorder(radius=8)
                                    ),
                                    on_click=lambda _, target_id=ev_id: select_event(target_id, page, dialog)
                                )
                            ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                            bgcolor="#14161B",
                            padding=12,
                            border_radius=12,
                            border=ft.border.all(1.5, "#2E7D32" if is_selected else "#2B2D37")
                        )
                    )
            if page:
                page.update()

        def select_event(evid, p, dlg):
            save_active_event_id(evid)
            dlg.open = False
            if p:
                p.update()
            refresh_ui(p)

        def open_new_event_dialog(ev_page):
            tf_nombre = ft.TextField(
                label="Nombre del Evento",
                bgcolor="#1E1E1E",
                border_color="#333333",
                color=ft.Colors.WHITE,
                autofocus=True
            )
            tf_ubicacion = ft.TextField(
                label="Ubicación / Escenario",
                bgcolor="#1E1E1E",
                border_color="#333333",
                color=ft.Colors.WHITE
            )
            tf_fecha = ft.TextField(
                label="Fecha (Ej: 25 DIC 2026)",
                bgcolor="#1E1E1E",
                border_color="#333333",
                color=ft.Colors.WHITE
            )

            def save_new_ev(ev_e):
                nom = (tf_nombre.value or "").strip()
                if not nom:
                    tf_nombre.error_text = "Ingresa el nombre del evento"
                    tf_nombre.update()
                    return

                evs = [ev for ev in load_events() if isinstance(ev, dict)]
                new_id = f"event_{int(time.time())}_{uuid.uuid4().hex[:6]}"
                evs.append({
                    "id": new_id,
                    "nombre": nom,
                    "ubicacion": (tf_ubicacion.value or "").strip() or "Por definir",
                    "fecha": (tf_fecha.value or "").strip() or "Próximamente"
                })
                save_events(evs)
                save_active_event_id(new_id)

                new_dlg.open = False
                if ev_page:
                    ev_page.update()
                refresh_dialog_list()
                refresh_ui(ev_page)

            new_dlg = ft.AlertDialog(
                modal=True,
                title=ft.Text("Crear Nuevo Evento", weight="bold", color=ft.Colors.WHITE),
                bgcolor="#181A20",
                content=ft.Column(
                    [tf_nombre, tf_ubicacion, tf_fecha],
                    tight=True,
                    spacing=12,
                    width=320
                ),
                actions=[
                    ft.TextButton(
                        "Cancelar",
                        on_click=lambda _: close_dialog(new_dlg, ev_page),
                        style=ft.ButtonStyle(color=ft.Colors.WHITE54)
                    ),
                    ft.ElevatedButton(
                        "Crear y Activar",
                        on_click=save_new_ev,
                        style=ft.ButtonStyle(bgcolor="#2E7D32", color=ft.Colors.WHITE)
                    )
                ]
            )
            ev_page.overlay.append(new_dlg)
            new_dlg.open = True
            ev_page.update()

        refresh_dialog_list()

        dialog = ft.AlertDialog(
            modal=True,
            title=ft.Row([
                ft.Text("Gestión de Eventos", weight="bold", color=ft.Colors.WHITE),
                ft.IconButton(
                    icon=ft.Icons.ADD,
                    icon_color=ft.Colors.GREEN_400,
                    tooltip="Crear nuevo evento",
                    on_click=lambda _: open_new_event_dialog(page)
                )
            ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            bgcolor="#181A20",
            content=ft.Column([
                ft.Text(
                    "Selecciona el evento activo para configurar su logística, cronograma y operación:",
                    size=11,
                    color=ft.Colors.WHITE60
                ),
                events_list_col
            ], tight=True, spacing=10, width=360),
            actions=[
                ft.ElevatedButton(
                    "Cerrar",
                    on_click=lambda _: close_dialog(dialog, page),
                    style=ft.ButtonStyle(bgcolor="#333333", color=ft.Colors.WHITE)
                )
            ]
        )

        page.overlay.append(dialog)
        dialog.open = True
        page.update()

    def refresh_ui(page=None):
        nonlocal active_event
        events = [ev for ev in load_events() if isinstance(ev, dict)]
        active_id = load_active_event_id()
        active_event = next((ev for ev in events if ev.get("id") == active_id), None)

        if active_event:
            ev_nombre = active_event.get("nombre") or "Evento sin nombre"
            ev_ubicacion = active_event.get("ubicacion") or "Sin ubicación"
            ev_fecha = active_event.get("fecha") or "SIN FECHA"

            txt_fecha_activa.value = ev_fecha
            event_card_container.content = ft.GestureDetector(
                on_tap=open_event_selector,
                content=ft.Container(
                    content=ft.Row([
                        ft.Row([
                            ft.Container(
                                content=ft.Icon(ft.Icons.EVENT_AVAILABLE, color=ft.Colors.BLUE_400, size=22),
                                bgcolor="#1A2634",
                                padding=10,
                                border_radius=10
                            ),
                            ft.Column([
                                ft.Text(ev_nombre, size=13, weight="bold", color=ft.Colors.WHITE),
                                ft.Text(f"Ubicación: {ev_ubicacion}", size=11, color=ft.Colors.WHITE60)
                            ], spacing=2)
                        ], spacing=12),
                        ft.Container(
                            content=ft.Row([
                                ft.Container(width=6, height=6, bgcolor=ft.Colors.GREEN_ACCENT, border_radius=3),
                                ft.Text("ACTIVO", size=9, weight="bold", color=ft.Colors.GREEN_400),
                                ft.Icon(ft.Icons.SWAP_HORIZ, size=16, color=ft.Colors.WHITE54)
                            ], spacing=6),
                            bgcolor="#0B3C1E",
                            padding=ft.padding.symmetric(horizontal=12, vertical=6),
                            border_radius=12,
                            border=ft.border.all(1, "#145A28")
                        )
                    ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                    bgcolor="#14161BE6",
                    padding=16,
                    border_radius=16,
                    border=ft.border.all(1, "#333333"),
                    tooltip="Toca para cambiar o gestionar eventos"
                )
            )

            # Habilitar módulos
            modules_content = [
                ft.Row([
                    create_module_card(
                        "Pre-Producción\ny Logística",
                        "Control de bodega y equipos",
                        ft.Icons.INVENTORY_2_OUTLINED,
                        "#3B82F6",
                        "#122036",
                        "logistica"
                    ),
                    create_module_card(
                        "Cronograma\nde Montaje",
                        "Línea de tiempo y hitos",
                        ft.Icons.CALENDAR_MONTH_OUTLINED,
                        "#A855F7",
                        "#271738",
                        "cronograma"
                    )
                ], spacing=15),
                ft.Row([
                    create_module_card(
                        "Operación en Vivo\ny Mapa de Señales",
                        "Monitoreo de show y enlaces",
                        ft.Icons.TV,
                        "#22C55E",
                        "#112C1E",
                        "operacion"
                    ),
                    create_module_card(
                        "Reporte de Incidencias",
                        "Control de fallas en terreno",
                        ft.Icons.WARNING_AMBER_ROUNDED,
                        "#EF4444",
                        "#331618",
                        "incidencias"
                    )
                ], spacing=15)
            ]
        else:
            txt_fecha_activa.value = "NINGUNO"
            event_card_container.content = ft.GestureDetector(
                on_tap=open_event_selector,
                content=ft.Container(
                    content=ft.Row([
                        ft.Row([
                            ft.Container(
                                content=ft.Icon(ft.Icons.WARNING_AMBER, color=ft.Colors.AMBER_400, size=22),
                                bgcolor="#332608",
                                padding=10,
                                border_radius=10
                            ),
                            ft.Column([
                                ft.Text("Sin Evento Seleccionado", size=13, weight="bold", color=ft.Colors.WHITE),
                                ft.Text("Toca aquí para elegir o crear un evento", size=11, color=ft.Colors.AMBER_400)
                            ], spacing=2)
                        ], spacing=12),
                        ft.Icon(ft.Icons.ARROW_FORWARD_IOS, size=16, color=ft.Colors.WHITE54)
                    ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                    bgcolor="#14161BE6",
                    padding=16,
                    border_radius=16,
                    border=ft.border.all(1, "#F59E0B")
                )
            )

            # Bloquear módulos si no hay evento seleccionado
            modules_content = [
                ft.Container(
                    content=ft.Column([
                        ft.Icon(ft.Icons.LOCK_OUTLINE, size=36, color=ft.Colors.WHITE38),
                        ft.Text(
                            "Selecciona un evento activo para habilitar los módulos de control",
                            size=12,
                            color=ft.Colors.WHITE60,
                            text_align=ft.TextAlign.CENTER
                        ),
                        ft.ElevatedButton(
                            "Elegir o Crear Evento",
                            icon=ft.Icons.EVENT,
                            on_click=open_event_selector,
                            style=ft.ButtonStyle(bgcolor="#1E88E5", color=ft.Colors.WHITE)
                        )
                    ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=10),
                    padding=40,
                    bgcolor="#14161BE6",
                    border_radius=16,
                    border=ft.border.all(1, "#333333"),
                    alignment=ft.alignment.center
                )
            ]

        modules_container.controls = modules_content
        if page:
            page.update()

    # --- ENCABEZADO ---
    header = ft.Container(
        content=ft.Row([
            ft.Row([
                ft.Container(
                    content=ft.Image(src="logoevent.jpg", width=44, height=44, fit=ft.ImageFit.COVER),
                    width=42,
                    height=42,
                    border_radius=12,
                    alignment=ft.alignment.center,
                    bgcolor="#181A20",
                    border=ft.border.all(1, "#333333"),
                    clip_behavior=ft.ClipBehavior.ANTI_ALIAS
                ),
                ft.Column([
                    ft.Text("EVENT CONTROL", size=13, weight="bold", color=ft.Colors.WHITE),
                    ft.Row([
                        ft.Container(width=6, height=6, bgcolor=ft.Colors.GREEN_ACCENT, border_radius=3),
                        ft.Text("SISTEMA OPERATIVO ACTIVO", size=9, color=ft.Colors.GREEN_400, weight="w_500")
                    ], spacing=4)
                ], spacing=1)
            ], spacing=12),
            # Tuerca de configuración superior conectada al selector de eventos
            ft.Container(
                content=ft.IconButton(
                    icon=ft.Icons.SETTINGS_OUTLINED,
                    icon_color=ft.Colors.WHITE70,
                    icon_size=20,
                    tooltip="Gestión de Eventos y Configuración",
                    on_click=open_event_selector
                ),
                bgcolor="#181A20",
                border_radius=10,
                border=ft.border.all(1, "#333333")
            )
        ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
        padding=ft.padding.symmetric(horizontal=25, vertical=15)
    )

    banner = ft.Container(
        content=ft.Row([
            ft.Column([
                ft.Text("Panel de Control General", size=20, weight="bold", color=ft.Colors.WHITE),
                ft.Text("Monitoreo en tiempo real de infraestructura, tiempos y operaciones.", size=12, color=ft.Colors.WHITE60),
            ], spacing=3, expand=True),
            ft.Container(
                content=ft.Column([
                    ft.Text("FECHA ACTIVA", size=8, color=ft.Colors.BLUE_400, weight="bold"),
                    txt_fecha_activa
                ], spacing=1, horizontal_alignment=ft.CrossAxisAlignment.CENTER),
                bgcolor="#181A20",
                padding=ft.padding.symmetric(horizontal=12, vertical=8),
                border_radius=10,
                border=ft.border.all(1, "#333333")
            )
        ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
        padding=ft.padding.symmetric(horizontal=25, vertical=10)
    )

    def create_module_card(title, subtitle, icon, accent_color, icon_bg, target_view):
        return ft.GestureDetector(
            on_tap=lambda _: navigate_to(target_view),
            content=ft.Container(
                content=ft.Column([
                    ft.Row([
                        ft.Container(content=ft.Icon(icon, color=accent_color, size=22), bgcolor=icon_bg, padding=10, border_radius=12),
                        ft.Container(content=ft.Icon(ft.Icons.ARROW_FORWARD, color=ft.Colors.WHITE54, size=16), bgcolor="#1F222B", padding=8, border_radius=8)
                    ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                    ft.Column([
                        ft.Text(title, size=14, weight="bold", color=ft.Colors.WHITE),
                        ft.Text(subtitle, size=11, color=ft.Colors.WHITE60)
                    ], spacing=2)
                ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN, expand=True),
                bgcolor="#14161BE6",
                padding=18,
                border_radius=16,
                border=ft.border.all(1, "#333333"),
                expand=True,
                height=135,
                shadow=ft.BoxShadow(spread_radius=0, blur_radius=12, color=ft.Colors.BLACK87, offset=ft.Offset(0, 6))
            )
        )

    grid_modules = ft.Container(content=modules_container, padding=ft.padding.symmetric(horizontal=25))

    event_card_wrapper = ft.Container(
        content=event_card_container,
        margin=ft.margin.symmetric(horizontal=25, vertical=10)
    )

    refresh_ui()

    return ft.Container(
        content=ft.Column([
            header,
            banner,
            ft.Divider(height=10, color="transparent"),
            grid_modules,
            event_card_wrapper
        ], expand=True, spacing=0),
        image_src="fondohome.png",
        image_fit=ft.ImageFit.COVER,
        expand=True,
        bgcolor="#0E1013"
    )