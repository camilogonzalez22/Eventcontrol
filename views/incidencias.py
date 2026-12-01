import flet as ft
import json
import os
from datetime import datetime
from event_state import load_active_event_id
from views.perfil import load_profile

def get_data_file():
    active_id = load_active_event_id()
    return f"data_incidencias_{active_id}.json"

def load_data():
    DATA_FILE = get_data_file()
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return [
        {
            "id": 1,
            "hora": "19:42",
            "titulo": "Falla en un cable HDMI de respaldo",
            "area": "Video",
            "severidad": "Crítica",
            "estado": "Pendiente",
            "notas": "Se cambió a línea principal SDI mientras se reemplaza el cable."
        },
        {
            "id": 2,
            "hora": "16:15",
            "titulo": "Interferencia RF en micrófono inalámbrico 3",
            "area": "Audio",
            "severidad": "Media",
            "estado": "Resuelta",
            "notas": "Se cambió de canal en el receptor Shure ULXD y se eliminó el ruido."
        }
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
    txt_pendientes = ft.Text("0", size=18, weight="bold", color=ft.Colors.AMBER_400)
    txt_criticas = ft.Text("0", size=18, weight="bold", color=ft.Colors.RED_400)
    txt_resueltas = ft.Text("0", size=18, weight="bold", color=ft.Colors.GREEN_400)

    incidents_list_view = ft.ListView(expand=True, spacing=10, padding=ft.padding.symmetric(horizontal=20, vertical=5))

    edit_btn = ft.IconButton(
        icon=ft.Icons.EDIT_OUTLINED,
        icon_color=ft.Colors.WHITE70,
        tooltip="Activar/Desactivar modo edición",
        visible=not es_tecnico
    )

    # --- HELPERS ---
    def get_sev_style(severidad):
        if severidad == "Crítica":
            return ft.Colors.WHITE, "#C62828", ft.Icons.WARNING_ROUNDED
        elif severidad == "Media":
            return ft.Colors.BLACK, "#F59E0B", ft.Icons.REPORT_OUTLINED
        else:
            return ft.Colors.WHITE, "#1E88E5", ft.Icons.INFO_OUTLINE

    def get_area_icon(area):
        icons = {
            "Video": ft.Icons.TV,
            "Audio": ft.Icons.SPEAKER,
            "Iluminación": ft.Icons.LIGHTBULB_OUTLINE,
            "Energía": ft.Icons.ELECTRIC_BOLT,
            "Red / Control": ft.Icons.LAN
        }
        return icons.get(area, ft.Icons.REPORT)

    def toggle_status(item_id, e):
        for item in state["items"]:
            if item["id"] == item_id:
                item["estado"] = "Resuelta" if item["estado"] != "Resuelta" else "Pendiente"
                break
        save_data(state["items"])
        refresh_ui(e.page)

    def delete_item(item_id, e):
        if es_tecnico:
            return
        state["items"] = [i for i in state["items"] if i["id"] != item_id]
        save_data(state["items"])
        refresh_ui(e.page)

    def open_incident_dialog(e, item_to_edit=None):
        if es_tecnico and item_to_edit is not None:
            # Los técnicos pueden reportar nuevas, pero no editar las existentes a fondo si se prefiere restringir, 
            # aunque permitirles reportar nuevas es clave.
            pass

        page = e.page
        is_editing = item_to_edit is not None

        tf_titulo = ft.TextField(
            label="Título o descripción del fallo",
            value=item_to_edit["titulo"] if is_editing else "",
            bgcolor="#1E1E1E", border_color="#333333", color=ft.Colors.WHITE, autofocus=True
        )
        dd_area = ft.Dropdown(
            label="Área afectada",
            value=item_to_edit["area"] if is_editing else "Video",
            options=[
                ft.dropdown.Option("Video"),
                ft.dropdown.Option("Audio"),
                ft.dropdown.Option("Iluminación"),
                ft.dropdown.Option("Energía"),
                ft.dropdown.Option("Red / Control"),
            ],
            bgcolor="#1E1E1E", border_color="#333333", color=ft.Colors.WHITE
        )
        dd_sev = ft.Dropdown(
            label="Severidad",
            value=item_to_edit["severidad"] if is_editing else "Crítica",
            options=[
                ft.dropdown.Option("Crítica"),
                ft.dropdown.Option("Media"),
                ft.dropdown.Option("Leve"),
            ],
            bgcolor="#1E1E1E", border_color="#333333", color=ft.Colors.WHITE
        )
        dd_estado = ft.Dropdown(
            label="Estado",
            value=item_to_edit["estado"] if is_editing else "Pendiente",
            options=[
                ft.dropdown.Option("Pendiente"),
                ft.dropdown.Option("Resuelta"),
            ],
            bgcolor="#1E1E1E", border_color="#333333", color=ft.Colors.WHITE
        )
        tf_notas = ft.TextField(
            label="Notas de solución / Contingencia",
            value=item_to_edit["notas"] if is_editing else "",
            multiline=True, min_lines=2, max_lines=4,
            bgcolor="#1E1E1E", border_color="#333333", color=ft.Colors.WHITE
        )

        def save_dialog(ev):
            titulo = tf_titulo.value.strip()
            if not titulo:
                tf_titulo.error_text = "Ingresa la descripción del fallo"
                tf_titulo.update()
                return

            if is_editing:
                if es_tecnico:
                    # Técnico solo edita notas rápidas o estado
                    item_to_edit["estado"] = dd_estado.value
                    item_to_edit["notas"] = tf_notas.value.strip()
                else:
                    item_to_edit["titulo"] = titulo
                    item_to_edit["area"] = dd_area.value
                    item_to_edit["severidad"] = dd_sev.value
                    item_to_edit["estado"] = dd_estado.value
                    item_to_edit["notas"] = tf_notas.value.strip()
            else:
                hora_actual = datetime.now().strftime("%H:%M")
                new_id = max([i["id"] for i in state["items"]], default=0) + 1
                state["items"].insert(0, {
                    "id": new_id,
                    "hora": hora_actual,
                    "titulo": titulo,
                    "area": dd_area.value,
                    "severidad": dd_sev.value,
                    "estado": dd_estado.value,
                    "notas": tf_notas.value.strip() or f"Reportado por {user_profile['nombre']}."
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
            title=ft.Text("Editar Incidencia" if is_editing else "Reportar Nueva Incidencia", weight="bold", color=ft.Colors.WHITE),
            bgcolor="#181A20",
            content=ft.Column([tf_titulo, dd_area, dd_sev, dd_estado, tf_notas], tight=True, spacing=12, width=330),
            actions=[
                ft.TextButton("Cancelar", on_click=close_dialog, style=ft.ButtonStyle(color=ft.Colors.WHITE54)),
                ft.ElevatedButton("Guardar", on_click=save_dialog, style=ft.ButtonStyle(bgcolor="#E53935", color=ft.Colors.WHITE))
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
        state["filter"] = "Todos" if state["filter"] == filter_name else filter_name
        refresh_ui(e.page)

    def refresh_ui(page=None):
        items = state["items"]
        pendientes = sum(1 for i in items if i["estado"] != "Resuelta")
        criticas = sum(1 for i in items if i["severidad"] == "Crítica" and i["estado"] != "Resuelta")
        resueltas = sum(1 for i in items if i["estado"] == "Resuelta")

        txt_pendientes.value = str(pendientes)
        txt_criticas.value = str(criticas)
        txt_resueltas.value = str(resueltas)

        if state["filter"] == "Todos":
            filtered = items
        elif state["filter"] == "Pendiente":
            filtered = [i for i in items if i["estado"] != "Resuelta"]
        elif state["filter"] == "Crítica":
            filtered = [i for i in items if i["severidad"] == "Crítica"]
        else:
            filtered = [i for i in items if i["estado"] == "Resuelta"]

        incidents_list_view.controls.clear()

        if not filtered:
            incidents_list_view.controls.append(
                ft.Container(
                    content=ft.Column([
                        ft.Icon(ft.Icons.CHECK_CIRCLE_OUTLINE, size=40, color=ft.Colors.GREEN_400),
                        ft.Text(f"No hay incidencias en '{state['filter']}'", color=ft.Colors.WHITE54, size=13)
                    ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=8),
                    padding=40,
                    alignment=ft.alignment.center
                )
            )
        else:
            for item in filtered:
                sev_fg, sev_bg, sev_icon = get_sev_style(item["severidad"])
                is_resuelta = item["estado"] == "Resuelta"

                right_controls = [
                    ft.IconButton(
                        icon=ft.Icons.CHECK_CIRCLE if is_resuelta else ft.Icons.CHECK_CIRCLE_OUTLINE,
                        icon_color=ft.Colors.GREEN_400 if is_resuelta else ft.Colors.WHITE54,
                        tooltip="Marcar resuelta / pendiente",
                        on_click=lambda e, iid=item["id"]: toggle_status(iid, e)
                    )
                ]

                if not es_tecnico and state["edit_mode"]:
                    right_controls.append(
                        ft.IconButton(
                            icon=ft.Icons.EDIT,
                            icon_color=ft.Colors.BLUE_400,
                            icon_size=18,
                            tooltip="Editar incidencia",
                            on_click=lambda e, it=item: open_incident_dialog(e, it)
                        )
                    )
                    right_controls.append(
                        ft.IconButton(
                            icon=ft.Icons.DELETE_OUTLINE,
                            icon_color=ft.Colors.RED_400,
                            icon_size=18,
                            tooltip="Eliminar",
                            on_click=lambda e, iid=item["id"]: delete_item(iid, e)
                        )
                    )

                card = ft.Container(
                    content=ft.Row([
                        ft.Row([
                            ft.Container(
                                content=ft.Icon(get_area_icon(item["area"]), color=ft.Colors.WHITE70, size=20),
                                bgcolor="#22252F",
                                padding=10,
                                border_radius=10
                            ),
                            ft.Column([
                                ft.Row([
                                    ft.Container(
                                        content=ft.Text(item["severidad"], size=9, weight="bold", color=sev_fg),
                                        bgcolor=sev_bg,
                                        padding=ft.padding.symmetric(horizontal=8, vertical=2),
                                        border_radius=6
                                    ),
                                    ft.Text(f"{item['hora']} • {item['area']}", size=11, color=ft.Colors.WHITE60)
                                ], spacing=6),
                                ft.Text(item["titulo"], size=13, weight="bold", color=ft.Colors.WHITE54 if is_resuelta else ft.Colors.WHITE),
                                ft.Text(item["notas"], size=11, color=ft.Colors.WHITE60)
                            ], spacing=3, expand=True)
                        ], spacing=12, expand=True),
                        ft.Row(right_controls, spacing=0)
                    ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                    bgcolor="#181A20",
                    padding=12,
                    border_radius=12,
                    border=ft.border.all(1, "#2B2D37")
                )
                incidents_list_view.controls.append(card)

        if page:
            page.update()

    refresh_ui()

    # --- ENCABEZADO ---
    header = ft.Container(
        content=ft.Row([
            ft.Row([
                ft.IconButton(icon=ft.Icons.ARROW_BACK, icon_color=ft.Colors.WHITE, on_click=lambda _: navigate_to("home")),
                ft.Column([
                    ft.Text("Reporte de Incidencias", size=16, weight="bold", color=ft.Colors.WHITE),
                    ft.Text(f"Modo: {user_rol} • Bitácora de fallas", size=11, color=ft.Colors.WHITE54)
                ], spacing=0)
            ], spacing=4),
            edit_btn
        ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
        padding=ft.padding.symmetric(horizontal=12, vertical=8)
    )

    # --- TARJETAS DE MÉTRICAS FILTRABLES ---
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
            create_stat_box("Pendientes", txt_pendientes, "Pendiente", "#F59E0B"),
            create_stat_box("Críticas", txt_criticas, "Crítica", "#C62828"),
            create_stat_box("Resueltas", txt_resueltas, "Resuelta", "#2E7D32"),
        ], spacing=10),
        padding=ft.padding.symmetric(horizontal=20, vertical=5)
    )

    # --- BOTÓN INFERIOR ---
    bottom_action = ft.Container(
        content=ft.ElevatedButton(
            "Reportar Nueva Incidencia",
            icon=ft.Icons.WARNING_AMBER_ROUNDED,
            on_click=lambda e: open_incident_dialog(e, None),
            style=ft.ButtonStyle(
                bgcolor="#E53935",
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
        stats_bar,
        ft.Container(
            content=ft.Row([
                ft.Text("Bitácora de Fallas", size=12, weight="bold", color=ft.Colors.WHITE70),
                ft.Text("Toca el check para resolver" if es_tecnico else "Toca filtro arriba • Lápiz para editar", size=10, color=ft.Colors.WHITE38)
            ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            padding=ft.padding.symmetric(horizontal=22, vertical=4)
        ),
        incidents_list_view,
        bottom_action
    ], expand=True, spacing=0)