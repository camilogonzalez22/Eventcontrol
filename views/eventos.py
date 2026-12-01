import flet as ft
import json
import os
from event_state import load_active_event_id, save_active_event_id

EVENTS_FILE = "data_eventos.json"

def load_events():
    if os.path.exists(EVENTS_FILE):
        try:
            with open(EVENTS_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    # Evento por defecto inicial si no existe el archivo
    return [
        {
            "id": "event_1",
            "nombre": "MasterCard Corporate Meeting",
            "fecha": "2026-09-15",
            "sede": "Ágora Bogotá - Salón Principal",
            "cliente": "MasterCard Colombia"
        },
        {
            "id": "event_2",
            "nombre": "Concierto Filarmónica al Parque",
            "fecha": "2026-11-20",
            "sede": "Parque Simón Bolívar",
            "cliente": "IDARTES"
        }
    ]

def save_events(events):
    with open(EVENTS_FILE, "w", encoding="utf-8") as f:
        json.dump(events, f, indent=4, ensure_ascii=False)

def get_view(navigate_to):
    state = {
        "events": load_events(),
        "active_id": load_active_event_id()
    }

    events_list_view = ft.ListView(expand=True, spacing=10, padding=ft.padding.symmetric(horizontal=20, vertical=5))

    def open_event_dialog(event_to_edit=None):
        page = events_list_view.page
        is_editing = event_to_edit is not None

        tf_nombre = ft.TextField(
            label="Nombre del Evento / Producción",
            value=event_to_edit["nombre"] if is_editing else "",
            bgcolor="#1E1E1E", border_color="#333333", color=ft.Colors.WHITE, autofocus=True
        )
        tf_fecha = ft.TextField(
            label="Fecha (YYYY-MM-DD)",
            value=event_to_edit["fecha"] if is_editing else "2026-12-01",
            bgcolor="#1E1E1E", border_color="#333333", color=ft.Colors.WHITE
        )
        tf_sede = ft.TextField(
            label="Sede / Lugar / Ciudad",
            value=event_to_edit["sede"] if is_editing else "",
            bgcolor="#1E1E1E", border_color="#333333", color=ft.Colors.WHITE
        )
        tf_cliente = ft.TextField(
            label="Cliente / Productora",
            value=event_to_edit["cliente"] if is_editing else "",
            bgcolor="#1E1E1E", border_color="#333333", color=ft.Colors.WHITE
        )

        def save_dlg(e):
            nombre = tf_nombre.value.strip()
            if not nombre:
                tf_nombre.error_text = "Ingresa el nombre del evento"
                tf_nombre.update()
                return

            if is_editing:
                event_to_edit["nombre"] = nombre
                event_to_edit["fecha"] = tf_fecha.value.strip() or "Fecha por definir"
                event_to_edit["sede"] = tf_sede.value.strip() or "Sede por definir"
                event_to_edit["cliente"] = tf_cliente.value.strip() or "Cliente general"
            else:
                new_id = f"event_{len(state['events']) + 1}_{int(os.urandom(2).hex(), 16)}"
                state["events"].append({
                    "id": new_id,
                    "nombre": nombre,
                    "fecha": tf_fecha.value.strip() or "Fecha por definir",
                    "sede": tf_sede.value.strip() or "Sede por definir",
                    "cliente": tf_cliente.value.strip() or "Cliente general"
                })

            save_events(state["events"])
            dlg.open = False
            page.update()
            refresh_ui(page)

        dlg = ft.AlertDialog(
            modal=True,
            title=ft.Text("Editar Evento" if is_editing else "Crear Nuevo Evento", weight="bold", color=ft.Colors.WHITE),
            bgcolor="#181A20",
            content=ft.Column([tf_nombre, tf_fecha, tf_sede, tf_cliente], tight=True, spacing=12, width=330),
            actions=[
                ft.TextButton("Cancelar", on_click=lambda _: setattr(dlg, "open", False) or page.update(), style=ft.ButtonStyle(color=ft.Colors.WHITE54)),
                ft.ElevatedButton("Guardar", on_click=save_dlg, style=ft.ButtonStyle(bgcolor="#8E24AA", color=ft.Colors.WHITE))
            ],
            actions_alignment=ft.MainAxisAlignment.END
        )
        page.overlay.append(dlg)
        dlg.open = True
        page.update()

    def set_active(event_id, e):
        save_active_event_id(event_id)
        state["active_id"] = event_id
        refresh_ui(e.page)
        e.page.snack_bar = ft.SnackBar(content=ft.Text("¡Evento activo actualizado con éxito!", color=ft.Colors.WHITE), bgcolor="#1B5E20")
        e.page.snack_bar.open = True
        e.page.update()

    def delete_event(event_id, e):
        if len(state["events"]) <= 1:
            e.page.snack_bar = ft.SnackBar(content=ft.Text("Debe existir al menos un evento en el sistema.", color=ft.Colors.WHITE), bgcolor="#B71C1C")
            e.page.snack_bar.open = True
            e.page.update()
            return
        
        state["events"] = [ev for ev in state["events"] if ev["id"] != event_id]
        save_events(state["events"])
        
        # Si borramos el activo, activamos el primero disponible
        if state["active_id"] == event_id:
            state["active_id"] = state["events"][0]["id"]
            save_active_event_id(state["active_id"])
            
        refresh_ui(e.page)

    def refresh_ui(page=None):
        events_list_view.controls.clear()
        
        for ev in state["events"]:
            is_active = (ev["id"] == state["active_id"])
            
            card = ft.Container(
                content=ft.Row([
                    ft.Row([
                        ft.Container(
                            content=ft.Icon(ft.Icons.EVENT_AVAILABLE if is_active else ft.Icons.EVENT, color=ft.Colors.GREEN_400 if is_active else ft.Colors.WHITE70, size=22),
                            bgcolor="#0B3C1E" if is_active else "#22252F",
                            padding=12,
                            border_radius=12
                        ),
                        ft.Column([
                            ft.Row([
                                ft.Text(ev["nombre"], size=13, weight="bold", color=ft.Colors.WHITE),
                                ft.Container(
                                    content=ft.Text("ACTIVO", size=9, weight="bold", color=ft.Colors.GREEN_400),
                                    bgcolor="#0B3C1E",
                                    padding=ft.padding.symmetric(horizontal=8, vertical=2),
                                    border_radius=6,
                                    visible=is_active
                                )
                            ], spacing=8),
                            ft.Text(f"📅 {ev['fecha']}  •  📍 {ev['sede']}", size=11, color=ft.Colors.WHITE60),
                            ft.Text(f"Cliente: {ev['cliente']}", size=10, color=ft.Colors.WHITE38)
                        ], spacing=3, expand=True)
                    ], spacing=12, expand=True),
                    
                    ft.Row([
                        ft.ElevatedButton(
                            "Seleccionar",
                            on_click=lambda e, eid=ev["id"]: set_active(eid, e),
                            style=ft.ButtonStyle(
                                bgcolor="#1E88E5" if not is_active else "#1B5E20",
                                color=ft.Colors.WHITE,
                                shape=ft.RoundedRectangleBorder(radius=8)
                            ),
                            disabled=is_active
                        ),
                        ft.IconButton(
                            icon=ft.Icons.EDIT_OUTLINED,
                            icon_color=ft.Colors.BLUE_400,
                            icon_size=18,
                            tooltip="Editar evento",
                            on_click=lambda e, ev_item=ev: open_event_dialog(ev_item)
                        ),
                        ft.IconButton(
                            icon=ft.Icons.DELETE_OUTLINE,
                            icon_color=ft.Colors.RED_400,
                            icon_size=18,
                            tooltip="Eliminar evento",
                            on_click=lambda e, eid=ev["id"]: delete_event(eid, e)
                        )
                    ], spacing=4)
                ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                bgcolor="#181A20",
                padding=12,
                border_radius=12,
                border=ft.border.all(1.5 if is_active else 1, "#2E7D32" if is_active else "#2B2D37")
            )
            events_list_view.controls.append(card)

        if page:
            page.update()

    refresh_ui()

    header = ft.Container(
        content=ft.Row([
            ft.Row([
                ft.IconButton(icon=ft.Icons.ARROW_BACK, icon_color=ft.Colors.WHITE, on_click=lambda _: navigate_to("home")),
                ft.Column([
                    ft.Text("Gestión de Eventos", size=16, weight="bold", color=ft.Colors.WHITE),
                    ft.Text("Lista de producciones y sedes registradas", size=11, color=ft.Colors.WHITE54)
                ], spacing=0)
            ], spacing=4),
            ft.IconButton(
                icon=ft.Icons.ADD_CIRCLE_OUTLINE,
                icon_color=ft.Colors.PURPLE_300,
                tooltip="Crear nuevo evento",
                on_click=lambda _: open_event_dialog(None)
            )
        ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
        padding=ft.padding.symmetric(horizontal=12, vertical=8)
    )

    bottom_action = ft.Container(
        content=ft.ElevatedButton(
            "Registrar Nuevo Evento",
            icon=ft.Icons.ADD,
            on_click=lambda _: open_event_dialog(None),
            style=ft.ButtonStyle(
                bgcolor="#8E24AA",
                color=ft.Colors.WHITE,
                shape=ft.RoundedRectangleBorder(radius=12),
                padding=ft.padding.symmetric(vertical=14)
            ),
            width=400
        ),
        padding=ft.padding.symmetric(horizontal=20, vertical=10),
        alignment=ft.alignment.center
    )

    return ft.Column([
        header,
        ft.Container(
            content=ft.Row([
                ft.Text("Eventos Registrados", size=12, weight="bold", color=ft.Colors.WHITE70),
                ft.Text("Selecciona el evento con el que deseas trabajar", size=10, color=ft.Colors.WHITE38)
            ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            padding=ft.padding.symmetric(horizontal=22, vertical=4)
        ),
        events_list_view,
        bottom_action
    ], expand=True, spacing=0)