import flet as ft
import json
import os
from event_state import load_active_event_id
from views.perfil import load_profile

def get_data_file():
    active_id = load_active_event_id()
    return f"data_cronograma_{active_id}.json"

def load_data():
    DATA_FILE = get_data_file()
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    # Hitos iniciales de ejemplo con responsable asignado
    return [
        {"id": 1, "hora": "08:00", "titulo": "Acceso a recinto y descarga de cases", "area": "Logística", "estado": "Completado", "responsable": "Carlos Rigging"},
        {"id": 2, "hora": "10:30", "titulo": "Montaje de estructura y motores", "area": "Estructura", "estado": "En Curso", "responsable": "Carlos Rigging"},
        {"id": 3, "hora": "13:00", "titulo": "Colgar pantallas LED P3.9", "area": "Video", "estado": "Pendiente", "responsable": "Camilo (Ingeniero)"},
        {"id": 4, "hora": "15:00", "titulo": "Cercado de audio FOH y PA", "area": "Audio", "estado": "Pendiente", "responsable": "Andrés Audio"},
        {"id": 5, "hora": "17:00", "titulo": "Pruebas de luces y DMX", "area": "Iluminación", "estado": "Pendiente", "responsable": "Felipe Luces"}
    ]

def save_data(items):
    DATA_FILE = get_data_file()
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(items, f, indent=4, ensure_ascii=False)

def get_view(navigate_to):
    user_profile = load_profile()
    user_rol = user_profile.get("rol", "Técnico")
    es_tecnico = (user_rol == "Técnico")

    state = {
        "items": load_data(),
        "edit_mode": False,
        "filter": "Todos"
    }

    # --- REFERENCIAS DE UI ---
    txt_total = ft.Text("0", size=18, weight="bold", color=ft.Colors.WHITE)
    txt_completados = ft.Text("0", size=18, weight="bold", color=ft.Colors.GREEN_400)
    txt_pendientes = ft.Text("0", size=18, weight="bold", color=ft.Colors.AMBER_400)
    
    items_list_view = ft.ListView(expand=True, spacing=10, padding=ft.padding.symmetric(horizontal=20, vertical=5))
    
    edit_btn = ft.IconButton(
        icon=ft.Icons.EDIT_OUTLINED,
        icon_color=ft.Colors.WHITE70,
        tooltip="Activar/Desactivar modo edición",
        visible=not es_tecnico
    )

    # --- HELPERS ---
    def get_status_style(estado):
        if estado == "Completado":
            return ft.Colors.GREEN_400, "#0B3C1E", ft.Icons.CHECK_CIRCLE_OUTLINE
        elif estado == "En Curso":
            return ft.Colors.AMBER_400, "#332608", ft.Icons.PLAY_CIRCLE_OUTLINE
        else:
            return ft.Colors.BLUE_400, "#122036", ft.Icons.SCHEDULE

    def get_area_icon(area):
        icons = {
            "Video": ft.Icons.TV,
            "Audio": ft.Icons.SPEAKER,
            "Iluminación": ft.Icons.LIGHTBULB_OUTLINE,
            "Estructura": ft.Icons.ARCHITECTURE,
            "Logística": ft.Icons.LOCAL_SHIPPING
        }
        return icons.get(area, ft.Icons.EVENT)

    def cycle_status(item_id, e):
        order = ["Pendiente", "En Curso", "Completado"]
        for item in state["items"]:
            if item["id"] == item_id:
                curr = item.get("estado", "Pendiente")
                current_idx = order.index(curr) if curr in order else 0
                item["estado"] = order[(current_idx + 1) % len(order)]
                break
        save_data(state["items"])
        refresh_ui(e.page)

    def delete_item(item_id, e):
        if es_tecnico:
            return
        state["items"] = [i for i in state["items"] if i["id"] != item_id]
        save_data(state["items"])
        refresh_ui(e.page)

    def open_item_dialog(e, item_to_edit=None):
        if es_tecnico:
            return
        page = e.page
        is_editing = item_to_edit is not None

        tf_hora = ft.TextField(
            label="Hora (Ej: 08:30)",
            value=item_to_edit["hora"] if is_editing else "09:00",
            bgcolor="#1E1E1E", border_color="#333333", color=ft.Colors.WHITE, autofocus=True
        )
        tf_titulo = ft.TextField(
            label="Descripción del hito / tarea",
            value=item_to_edit["titulo"] if is_editing else "",
            bgcolor="#1E1E1E", border_color="#333333", color=ft.Colors.WHITE
        )
        dd_area = ft.Dropdown(
            label="Área / Departamento",
            value=item_to_edit["area"] if is_editing else "Video",
            options=[
                ft.dropdown.Option("Video"),
                ft.dropdown.Option("Audio"),
                ft.dropdown.Option("Iluminación"),
                ft.dropdown.Option("Estructura"),
                ft.dropdown.Option("Logística"),
            ],
            bgcolor="#1E1E1E", border_color="#333333", color=ft.Colors.WHITE
        )
        dd_estado = ft.Dropdown(
            label="Estado",
            value=item_to_edit["estado"] if is_editing else "Pendiente",
            options=[
                ft.dropdown.Option("Pendiente"),
                ft.dropdown.Option("En Curso"),
                ft.dropdown.Option("Completado"),
            ],
            bgcolor="#1E1E1E", border_color="#333333", color=ft.Colors.WHITE
        )
        tf_responsable = ft.TextField(
            label="Responsable Asignado",
            value=item_to_edit.get("responsable", user_profile["nombre"]) if is_editing else user_profile["nombre"],
            bgcolor="#1E1E1E", border_color="#333333", color=ft.Colors.WHITE
        )

        def save_dialog(ev):
            titulo = tf_titulo.value.strip()
            if not titulo:
                tf_titulo.error_text = "Ingresa la descripción de la tarea"
                tf_titulo.update()
                return

            if is_editing:
                item_to_edit["hora"] = tf_hora.value.strip() or "00:00"
                item_to_edit["titulo"] = titulo
                item_to_edit["area"] = dd_area.value
                item_to_edit["estado"] = dd_estado.value
                item_to_edit["responsable"] = tf_responsable.value.strip() or "Sin asignar"
            else:
                new_id = max([i["id"] for i in state["items"]], default=0) + 1
                state["items"].append({
                    "id": new_id,
                    "hora": tf_hora.value.strip() or "00:00",
                    "titulo": titulo,
                    "area": dd_area.value,
                    "estado": dd_estado.value,
                    "responsable": tf_responsable.value.strip() or "Sin asignar"
                })

            save_data(state["items"])
            dialog.open = False
            page.update()
            refresh_ui(page)

        def close_dialog(ev):
            dialog.open = False
            page.update()

        dialog = ft.AlertDialog(
            modal=True,
            title=ft.Text("Editar Hito" if is_editing else "Agregar Nuevo Hito", weight="bold", color=ft.Colors.WHITE),
            bgcolor="#181A20",
            content=ft.Column([tf_hora, tf_titulo, dd_area, dd_estado, tf_responsable], tight=True, spacing=12, width=320),
            actions=[
                ft.TextButton("Cancelar", on_click=close_dialog, style=ft.ButtonStyle(color=ft.Colors.WHITE54)),
                ft.ElevatedButton("Guardar", on_click=save_dialog, style=ft.ButtonStyle(bgcolor="#1E88E5", color=ft.Colors.WHITE))
            ],
            actions_alignment=ft.MainAxisAlignment.END
        )

        page.overlay.append(dialog)
        dialog.open = True
        page.update()

    def toggle_edit_mode(e):
        if es_tecnico:
            return
        state["edit_mode"] = not state["edit_mode"]
        edit_btn.icon = ft.Icons.CHECK if state["edit_mode"] else ft.Icons.EDIT_OUTLINED
        edit_btn.icon_color = ft.Colors.GREEN_400 if state["edit_mode"] else ft.Colors.WHITE70
        refresh_ui(e.page)

    edit_btn.on_click = toggle_edit_mode

    def set_filter(filter_name, e):
        state["filter"] = filter_name
        refresh_ui(e.page)

    def refresh_ui(page=None):
        items = state["items"]
        
        total_hitos = len(items)
        completados = sum(1 for i in items if i.get("estado") == "Completado")
        pendientes = sum(1 for i in items if i.get("estado") != "Completado")

        txt_total.value = str(total_hitos)
        txt_completados.value = str(completados)
        txt_pendientes.value = str(pendientes)

        filtered = items if state["filter"] == "Todos" else [i for i in items if i.get("estado") == state["filter"]]

        items_list_view.controls.clear()

        if not filtered:
            items_list_view.controls.append(
                ft.Container(
                    content=ft.Column([
                        ft.Icon(ft.Icons.CALENDAR_TODAY, size=40, color=ft.Colors.WHITE24),
                        ft.Text(f"No hay hitos en '{state['filter']}'", color=ft.Colors.WHITE54, size=13)
                    ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=8),
                    padding=40,
                    alignment=ft.alignment.center
                )
            )
        else:
            for item in filtered:
                estado = item.get("estado", "Pendiente")
                st_color, st_bg, st_icon = get_status_style(estado)
                resp = item.get("responsable", "Sin asignar")
                
                right_controls = [
                    ft.GestureDetector(
                        on_tap=lambda e, i_id=item["id"]: cycle_status(i_id, e),
                        content=ft.Container(
                            content=ft.Row([
                                ft.Icon(st_icon, size=13, color=st_color),
                                ft.Text(estado, size=11, weight="bold", color=st_color)
                            ], spacing=4),
                            bgcolor=st_bg,
                            padding=ft.padding.symmetric(horizontal=10, vertical=6),
                            border_radius=10,
                            border=ft.border.all(1, st_color),
                            tooltip="Toca para cambiar estado"
                        )
                    )
                ]

                if not es_tecnico and state["edit_mode"]:
                    right_controls.append(
                        ft.IconButton(
                            icon=ft.Icons.EDIT,
                            icon_color=ft.Colors.BLUE_400,
                            icon_size=18,
                            tooltip="Editar hito",
                            on_click=lambda e, it=item: open_item_dialog(e, it)
                        )
                    )
                    right_controls.append(
                        ft.IconButton(
                            icon=ft.Icons.DELETE_OUTLINE,
                            icon_color=ft.Colors.RED_400,
                            icon_size=18,
                            tooltip="Eliminar hito",
                            on_click=lambda e, i_id=item["id"]: delete_item(i_id, e)
                        )
                    )

                card = ft.Container(
                    content=ft.Row([
                        ft.Row([
                            ft.Container(
                                content=ft.Icon(get_area_icon(item["area"]), color=ft.Colors.PURPLE_300, size=20),
                                bgcolor="#2A1B38",
                                padding=10,
                                border_radius=10
                            ),
                            ft.Column([
                                ft.Text(f"⏰ {item['hora']} • {item['area']}", size=11, color=ft.Colors.PURPLE_300, weight="bold"),
                                ft.Text(item["titulo"], size=13, weight="bold", color=ft.Colors.WHITE),
                                ft.Text(f"👤 Resp: {resp}", size=10, color=ft.Colors.CYAN_300)
                            ], spacing=2)
                        ], spacing=12, expand=True),
                        ft.Row(right_controls, spacing=2)
                    ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                    bgcolor="#181A20",
                    padding=12,
                    border_radius=12,
                    border=ft.border.all(1, "#2B2D37")
                )
                items_list_view.controls.append(card)

        if page:
            page.update()

    refresh_ui()

    # --- ENCABEZADO ---
    header = ft.Container(
        content=ft.Row([
            ft.Row([
                ft.IconButton(icon=ft.Icons.ARROW_BACK, icon_color=ft.Colors.WHITE, on_click=lambda _: navigate_to("home")),
                ft.Column([
                    ft.Text("Cronograma de Montaje", size=16, weight="bold", color=ft.Colors.WHITE),
                    ft.Text(f"Modo: {user_rol} • Hitos y agenda de montaje", size=11, color=ft.Colors.WHITE54)
                ], spacing=0)
            ], spacing=4),
            edit_btn
        ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
        padding=ft.padding.symmetric(horizontal=12, vertical=8)
    )

    # --- TARJETAS DE RESUMEN (FILTROS) ---
    def create_stat_box(title, text_control, filter_key, border_color):
        return ft.GestureDetector(
            on_tap=lambda e: set_filter(filter_key, e),
            content=ft.Container(
                content=ft.Column([
                    text_control,
                    ft.Text(title, size=11, color=ft.Colors.WHITE70)
                ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=2),
                bgcolor="#181A20",
                padding=12,
                border_radius=12,
                border=ft.border.all(1, border_color),
                expand=True
            )
        )

    stats_bar = ft.Container(
        content=ft.Row([
            create_stat_box("Total Hitos", txt_total, "Todos", "#8E24AA"),
            create_stat_box("Completados", txt_completados, "Completado", "#2E7D32"),
            create_stat_box("Pendientes", txt_pendientes, "Pendiente", "#F57F17"),
        ], spacing=10),
        padding=ft.padding.symmetric(horizontal=20, vertical=5)
    )

    bottom_action = ft.Container(
        content=ft.ElevatedButton(
            "Agregar Hito al Cronograma",
            icon=ft.Icons.ADD,
            on_click=lambda e: open_item_dialog(e, None),
            style=ft.ButtonStyle(
                bgcolor="#8E24AA",
                color=ft.Colors.WHITE,
                shape=ft.RoundedRectangleBorder(radius=12),
                padding=ft.padding.symmetric(vertical=14)
            ),
            width=400
        ),
        padding=ft.padding.symmetric(horizontal=20, vertical=10),
        alignment=ft.alignment.center,
        visible=not es_tecnico
    )

    return ft.Column([
        header,
        stats_bar,
        ft.Container(
            content=ft.Row([
                ft.Text("Listado de Fases y Tareas", size=12, weight="bold", color=ft.Colors.WHITE70),
                ft.Text("Toca el estado para cambiarlo" if es_tecnico else "Toca el estado • Lápiz para editar", size=10, color=ft.Colors.WHITE38)
            ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            padding=ft.padding.symmetric(horizontal=22, vertical=4)
        ),
        items_list_view,
        bottom_action
    ], expand=True, spacing=0)