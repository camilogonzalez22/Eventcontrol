import flet as ft
import json
import os
from datetime import datetime
from event_state import load_active_event_id
from views.perfil import load_profile

def get_op_file():
    return f"data_operacion_{load_active_event_id()}.json"

def get_inc_file():
    return f"data_incidencias_{load_active_event_id()}.json"

DEFAULT_SYSTEMS = {
    "Video": {
        "ip_info": "IP Red Video: 192.168.10.10 • NDI / Art-Net",
        "presets": [
            "Preset 1: Show Principal (Full LED)",
            "Preset 2: PC Presentador + PIP",
            "Preset 3: Logo Corporativo / Espera",
            "Preset 4: Blackout / Contingencia"
        ],
        "preset_idx": 0,
        "ultima_sincronia": "Genlock 60Hz OK • 19:30",
        "nodos": [
            {"id": 1, "nombre": "Resolume / Cámaras", "detalle": "HDMI 1 / SDI Main", "tipo": "fuente"},
            {"id": 2, "nombre": "Procesador NovaStar", "detalle": "VX1000 • 192.168.10.20", "tipo": "proceso"},
            {"id": 3, "nombre": "Pantallas LED P3.9", "detalle": "24 Gabinetes • 100%", "tipo": "salida"}
        ]
    },
    "Audio": {
        "ip_info": "IP Dante / Red Audio: 192.168.20.10 • 48kHz",
        "presets": [
            "Escena 1: Conferencia / Panel",
            "Escena 2: Banda en Vivo + Voces",
            "Escena 3: Música Ambiental / Playback",
            "Escena 4: Mute General / Pausa"
        ],
        "preset_idx": 0,
        "ultima_sincronia": "WordClock Dante OK • 19:30",
        "nodos": [
            {"id": 1, "nombre": "Micrófonos / Escenario", "detalle": "Shure ULXD + Stagebox", "tipo": "fuente"},
            {"id": 2, "nombre": "Consola Digital FOH", "detalle": "Behringer X32 • .20.15", "tipo": "proceso"},
            {"id": 3, "nombre": "Sistema PA y Monitores", "detalle": "L/R + Sub + 4 Envíos", "tipo": "salida"}
        ]
    },
    "Iluminación": {
        "ip_info": "IP Art-Net / sACN: 2.0.0.10 • Universos 1-4",
        "presets": [
            "Cue 1: Iluminación General Escenario",
            "Cue 2: Show Dinámico / Beams",
            "Cue 3: Luz Sala / Público",
            "Cue 4: Blackout Total"
        ],
        "preset_idx": 0,
        "ultima_sincronia": "DMX / Art-Net OK • 19:30",
        "nodos": [
            {"id": 1, "nombre": "Consola / Software DMX", "detalle": "MA / Chamsys • 2.0.0.10", "tipo": "fuente"},
            {"id": 2, "nombre": "Nodo Art-Net / Splitter", "detalle": "4 Universos Ópticos", "tipo": "proceso"},
            {"id": 3, "nombre": "Luminarias Escenario", "detalle": "8 Beams + 12 Wash LED", "tipo": "salida"}
        ]
    }
}

def load_operacion():
    OP_FILE = get_op_file()
    if os.path.exists(OP_FILE):
        try:
            with open(OP_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                if "sistemas" in data:
                    return data
        except Exception:
            pass
    return {
        "en_vivo": True,
        "video": "OK",
        "audio": "OK",
        "energia": "OK",
        "gpu_temp": 68,
        "area_activa": "Video",
        "sistemas": DEFAULT_SYSTEMS
    }

def save_operacion(data):
    with open(get_op_file(), "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

def load_incidencias():
    INC_FILE = get_inc_file()
    if os.path.exists(INC_FILE):
        try:
            with open(INC_FILE, "r", encoding="utf-8") as f:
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
        }
    ]

def save_incidencias(items):
    with open(get_inc_file(), "w", encoding="utf-8") as f:
        json.dump(items, f, indent=4, ensure_ascii=False)

def get_view(navigate_to):
    user_profile = load_profile()
    user_rol = user_profile.get("rol", "Técnico")
    es_tecnico = (user_rol == "Técnico")

    state = {
        "op": load_operacion(),
        "incidencias": load_incidencias(),
        "edit_nodes": False
    }

    # --- HELPERS DE ESTILO ---
    def get_telemetry_style(status):
        if status == "OK":
            return ft.Colors.GREEN_400, "✓ OK"
        elif status == "Inestable":
            return ft.Colors.AMBER_400, "⚠ Inestable"
        else:
            return ft.Colors.RED_400, "✕ Fallo"

    def get_sev_style(severidad):
        if severidad == "Crítica":
            return ft.Colors.WHITE, "#C62828"
        elif severidad == "Media":
            return ft.Colors.BLACK, "#F59E0B"
        else:
            return ft.Colors.WHITE, "#1E88E5"

    def get_area_accent(area):
        return {
            "Video": "#3B82F6",
            "Audio": "#22C55E",
            "Iluminación": "#EAB308"
        }.get(area, "#3B82F6")

    # --- REFERENCIAS DE UI ---
    live_badge_text = ft.Text("", size=10, weight="bold")
    live_badge_dot = ft.Container(width=7, height=7, border_radius=4)
    live_badge_box = ft.Container(
        content=ft.Row([live_badge_dot, live_badge_text], spacing=6),
        padding=ft.padding.symmetric(horizontal=12, vertical=6),
        border_radius=12,
        tooltip="Estado del sistema"
    )

    txt_video_st = ft.Text("", size=12, weight="bold")
    txt_audio_st = ft.Text("", size=12, weight="bold")
    txt_energia_st = ft.Text("", size=12, weight="bold")
    txt_gpu_st = ft.Text("", size=12, weight="bold")

    tabs_row = ft.Row(spacing=8)
    txt_ip_red = ft.Text("", size=11, weight="w_500", color=ft.Colors.CYAN_300)
    txt_preset_actual = ft.Text("", size=11, weight="bold", color=ft.Colors.WHITE)
    txt_sincronia = ft.Text("", size=11, color=ft.Colors.GREEN_400)
    nodes_flow_row = ft.Row(spacing=8, scroll=ft.ScrollMode.AUTO, vertical_alignment=ft.CrossAxisAlignment.CENTER)
    
    # Ocultar botón de editar nodos si es técnico
    btn_edit_nodes = ft.IconButton(
        icon=ft.Icons.EDIT_OUTLINED,
        icon_size=18,
        icon_color=ft.Colors.WHITE70,
        tooltip="Editar pasos de la cadena",
        visible=not es_tecnico
    )

    incidencias_list = ft.Column(spacing=8)

    # --- ACCIONES INTERACTIVAS ---
    def toggle_live_status(e):
        if es_tecnico:
            return
        state["op"]["en_vivo"] = not state["op"]["en_vivo"]
        save_operacion(state["op"])
        refresh_ui(e.page)

    def cycle_telemetry(key, e):
        order = ["OK", "Inestable", "Fallo"]
        curr = state["op"].get(key, "OK")
        nxt = order[(order.index(curr) + 1) % len(order)] if curr in order else "OK"
        state["op"][key] = nxt
        save_operacion(state["op"])
        refresh_ui(e.page)

    def open_gpu_dialog(e):
        page = e.page
        slider = ft.Slider(
            min=35, max=95, divisions=60,
            value=state["op"]["gpu_temp"],
            label="{value}°C",
            active_color=ft.Colors.AMBER_400
        )
        lbl_val = ft.Text(f"Temperatura actual: {state['op']['gpu_temp']}°C", size=13, color=ft.Colors.WHITE)

        def on_slide(ev):
            lbl_val.value = f"Temperatura actual: {int(slider.value)}°C"
            lbl_val.update()

        slider.on_change = on_slide

        def save_temp(ev):
            state["op"]["gpu_temp"] = int(slider.value)
            save_operacion(state["op"])
            dlg.open = False
            page.update()
            refresh_ui(page)

        dlg = ft.AlertDialog(
            modal=True,
            title=ft.Text("Monitoreo Térmico GPU / Servidor", weight="bold", color=ft.Colors.WHITE),
            bgcolor="#181A20",
            content=ft.Column([lbl_val, slider], tight=True, spacing=10, width=300),
            actions=[
                ft.TextButton("Cancelar", on_click=lambda _: setattr(dlg, "open", False) or page.update(), style=ft.ButtonStyle(color=ft.Colors.WHITE54)),
                ft.ElevatedButton("Actualizar", on_click=save_temp, style=ft.ButtonStyle(bgcolor="#22C55E", color=ft.Colors.WHITE))
            ]
        )
        page.overlay.append(dlg)
        dlg.open = True
        page.update()

    def select_area(area_name, e):
        state["op"]["area_activa"] = area_name
        save_operacion(state["op"])
        refresh_ui(e.page)

    def edit_ip_dialog(e):
        if es_tecnico:
            e.page.snack_bar = ft.SnackBar(content=ft.Text("Permiso denegado: Solo Ingenieros pueden cambiar IPs.", color=ft.Colors.WHITE), bgcolor="#B71C1C")
            e.page.snack_bar.open = True
            e.page.update()
            return
        
        page = e.page
        area = state["op"]["area_activa"]
        sys_data = state["op"]["sistemas"][area]
        tf_ip = ft.TextField(
            label=f"Configuración IP / Red ({area})",
            value=sys_data["ip_info"],
            bgcolor="#1E1E1E", border_color="#333333", color=ft.Colors.WHITE, autofocus=True
        )

        def save_ip(ev):
            if tf_ip.value.strip():
                sys_data["ip_info"] = tf_ip.value.strip()
                save_operacion(state["op"])
            dlg.open = False
            page.update()
            refresh_ui(page)

        dlg = ft.AlertDialog(
            modal=True,
            title=ft.Text(f"Red e IP • {area}", weight="bold", color=ft.Colors.WHITE),
            bgcolor="#181A20",
            content=ft.Column([tf_ip], tight=True, width=330),
            actions=[
                ft.TextButton("Cancelar", on_click=lambda _: setattr(dlg, "open", False) or page.update(), style=ft.ButtonStyle(color=ft.Colors.WHITE54)),
                ft.ElevatedButton("Guardar IP", on_click=save_ip, style=ft.ButtonStyle(bgcolor="#1E88E5", color=ft.Colors.WHITE))
            ]
        )
        page.overlay.append(dlg)
        dlg.open = True
        page.update()

    def open_node_dialog(e, node_to_edit=None):
        if es_tecnico:
            return
        page = e.page
        area = state["op"]["area_activa"]
        sys_data = state["op"]["sistemas"][area]
        is_editing = node_to_edit is not None

        tf_name = ft.TextField(
            label="Nombre del Equipo / Paso",
            value=node_to_edit["nombre"] if is_editing else "",
            bgcolor="#1E1E1E", border_color="#333333", color=ft.Colors.WHITE, autofocus=True
        )
        tf_det = ft.TextField(
            label="IP / Puerto / Detalle técnico",
            value=node_to_edit["detalle"] if is_editing else "",
            bgcolor="#1E1E1E", border_color="#333333", color=ft.Colors.WHITE
        )
        dd_tipo = ft.Dropdown(
            label="Rol en la cadena",
            value=node_to_edit["tipo"] if is_editing else "proceso",
            options=[
                ft.dropdown.Option("fuente", "Fuente / Entrada"),
                ft.dropdown.Option("proceso", "Procesamiento / Intermedio"),
                ft.dropdown.Option("salida", "Salida / Destino Final"),
            ],
            bgcolor="#1E1E1E", border_color="#333333", color=ft.Colors.WHITE
        )

        nodos = sys_data["nodos"]
        pos_options = [ft.dropdown.Option(str(i), f"Posición {i+1}") for i, n in enumerate(nodos)]
        pos_options.append(ft.dropdown.Option(str(len(nodos)), "Al final"))
        dd_pos = ft.Dropdown(
            label="Ubicación en el flujo",
            value=str(len(nodos)),
            options=pos_options,
            bgcolor="#1E1E1E", border_color="#333333", color=ft.Colors.WHITE,
            visible=not is_editing
        )

        def save_node(ev):
            nombre = tf_name.value.strip()
            if not nombre:
                return
            if is_editing:
                node_to_edit["nombre"] = nombre
                node_to_edit["detalle"] = tf_det.value.strip() or "Conectado"
                node_to_edit["tipo"] = dd_tipo.value
            else:
                new_id = max([n["id"] for n in nodos], default=0) + 1
                nodos.insert(int(dd_pos.value), {"id": new_id, "nombre": nombre, "detalle": tf_det.value.strip() or "Conectado", "tipo": dd_tipo.value})
            save_operacion(state["op"])
            dlg.open = False
            page.update()
            refresh_ui(page)

        dlg = ft.AlertDialog(
            modal=True,
            title=ft.Text(f"{'Editar' if is_editing else 'Agregar'} Nodo", weight="bold", color=ft.Colors.WHITE),
            bgcolor="#181A20",
            content=ft.Column([tf_name, tf_det, dd_tipo, dd_pos], tight=True, spacing=12, width=320),
            actions=[
                ft.TextButton("Cancelar", on_click=lambda _: setattr(dlg, "open", False) or page.update(), style=ft.ButtonStyle(color=ft.Colors.WHITE54)),
                ft.ElevatedButton("Guardar", on_click=save_node, style=ft.ButtonStyle(bgcolor="#1E88E5", color=ft.Colors.WHITE))
            ]
        )
        page.overlay.append(dlg)
        dlg.open = True
        page.update()

    def delete_node(node_id, e):
        if es_tecnico:
            return
        area = state["op"]["area_activa"]
        nodos = state["op"]["sistemas"][area]["nodos"]
        if len(nodos) <= 1:
            return
        state["op"]["sistemas"][area]["nodos"] = [n for n in nodos if n["id"] != node_id]
        save_operacion(state["op"])
        refresh_ui(e.page)

    def move_node(idx, direction, e):
        if es_tecnico:
            return
        area = state["op"]["area_activa"]
        nodos = state["op"]["sistemas"][area]["nodos"]
        new_idx = idx + direction
        if 0 <= new_idx < len(nodos):
            nodos[idx], nodos[new_idx] = nodos[new_idx], nodos[idx]
            save_operacion(state["op"])
            refresh_ui(e.page)

    def toggle_edit_nodes(e):
        if es_tecnico:
            return
        state["edit_nodes"] = not state["edit_nodes"]
        btn_edit_nodes.icon = ft.Icons.CHECK if state["edit_nodes"] else ft.Icons.EDIT_OUTLINED
        refresh_ui(e.page)

    btn_edit_nodes.on_click = toggle_edit_nodes

    def next_preset(e):
        if es_tecnico:
            e.page.snack_bar = ft.SnackBar(content=ft.Text("Permiso denegado: Solo Ingenieros cambian presets principales.", color=ft.Colors.WHITE), bgcolor="#B71C1C")
            e.page.snack_bar.open = True
            e.page.update()
            return
        area = state["op"]["area_activa"]
        sys_data = state["op"]["sistemas"][area]
        presets = sys_data["presets"]
        sys_data["preset_idx"] = (sys_data["preset_idx"] + 1) % len(presets)
        save_operacion(state["op"])
        refresh_ui(e.page)

    def verify_sync(e):
        area = state["op"]["area_activa"]
        sys_data = state["op"]["sistemas"][area]
        ahora = datetime.now().strftime("%H:%M:%S")
        sys_data["ultima_sincronia"] = f"Enlace {area} OK • {ahora}"
        save_operacion(state["op"])
        refresh_ui(e.page)
        e.page.snack_bar = ft.SnackBar(content=ft.Text(f"Sincronía de {area} verificada a las {ahora}", color=ft.Colors.WHITE), bgcolor="#1B5E20")
        e.page.snack_bar.open = True
        e.page.update()

    def open_quick_incident(e):
        page = e.page
        tf_titulo = ft.TextField(
            label="Descripción rápida de la falla",
            hint_text="Ej: Interferencia RF o caída de señal",
            bgcolor="#1E1E1E", border_color="#333333", color=ft.Colors.WHITE, autofocus=True
        )
        dd_area = ft.Dropdown(
            label="Área afectada",
            value=state["op"]["area_activa"],
            options=[ft.dropdown.Option("Video"), ft.dropdown.Option("Audio"), ft.dropdown.Option("Iluminación"), ft.dropdown.Option("Energía")],
            bgcolor="#1E1E1E", border_color="#333333", color=ft.Colors.WHITE
        )
        dd_sev = ft.Dropdown(
            label="Severidad",
            value="Crítica",
            options=[ft.dropdown.Option("Crítica"), ft.dropdown.Option("Media"), ft.dropdown.Option("Leve")],
            bgcolor="#1E1E1E", border_color="#333333", color=ft.Colors.WHITE
        )

        def save_inc(ev):
            if not tf_titulo.value.strip():
                return
            hora_actual = datetime.now().strftime("%H:%M")
            new_id = max([i["id"] for i in state["incidencias"]], default=0) + 1
            state["incidencias"].insert(0, {
                "id": new_id,
                "hora": hora_actual,
                "titulo": tf_titulo.value.strip(),
                "area": dd_area.value,
                "severidad": dd_sev.value,
                "estado": "Pendiente",
                "notas": f"Reportado por {user_profile['nombre']} ({user_rol})."
            })
            save_incidencias(state["incidencias"])
            dlg.open = False
            page.update()
            refresh_ui(page)

        dlg = ft.AlertDialog(
            modal=True,
            title=ft.Text("Reporte Rápido de Falla", weight="bold", color=ft.Colors.WHITE),
            bgcolor="#181A20",
            content=ft.Column([tf_titulo, dd_area, dd_sev], tight=True, spacing=12, width=320),
            actions=[
                ft.TextButton("Cancelar", on_click=lambda _: setattr(dlg, "open", False) or page.update(), style=ft.ButtonStyle(color=ft.Colors.WHITE54)),
                ft.ElevatedButton("Reportar", on_click=save_inc, style=ft.ButtonStyle(bgcolor="#E53935", color=ft.Colors.WHITE))
            ]
        )
        page.overlay.append(dlg)
        dlg.open = True
        page.update()

    def resolve_incident_quick(inc_id, e):
        for inc in state["incidencias"]:
            if inc["id"] == inc_id:
                inc["estado"] = "Resuelta" if inc["estado"] != "Resuelta" else "Pendiente"
                break
        save_incidencias(state["incidencias"])
        refresh_ui(e.page)

    def refresh_ui(page=None):
        op = state["op"]
        area_activa = op["area_activa"]
        sys_data = op["sistemas"][area_activa]
        accent = get_area_accent(area_activa)

        if op["en_vivo"]:
            live_badge_text.value = "EN VIVO"
            live_badge_text.color = ft.Colors.GREEN_400
            live_badge_dot.bgcolor = ft.Colors.GREEN_ACCENT
            live_badge_box.bgcolor = "#0B3C1E"
            live_badge_box.border = ft.border.all(1, "#145A28")
        else:
            live_badge_text.value = "MODO PRUEBAS"
            live_badge_text.color = ft.Colors.AMBER_400
            live_badge_dot.bgcolor = ft.Colors.AMBER_400
            live_badge_box.bgcolor = "#332608"
            live_badge_box.border = ft.border.all(1, "#664D10")

        v_col, v_txt = get_telemetry_style(op["video"])
        txt_video_st.value = v_txt
        txt_video_st.color = v_col

        a_col, a_txt = get_telemetry_style(op["audio"])
        txt_audio_st.value = a_txt
        txt_audio_st.color = a_col

        e_col, e_txt = get_telemetry_style(op["energia"])
        txt_energia_st.value = e_txt
        txt_energia_st.color = e_col

        temp = op["gpu_temp"]
        txt_gpu_st.value = f"{temp}°C"
        txt_gpu_st.color = ft.Colors.RED_400 if temp >= 82 else ft.Colors.GREEN_400

        tabs_row.controls.clear()
        for area_name, area_icon in [("Video", ft.Icons.TV), ("Audio", ft.Icons.SPEAKER), ("Iluminación", ft.Icons.LIGHTBULB_OUTLINE)]:
            is_sel = (area_name == area_activa)
            tabs_row.controls.append(
                ft.Container(
                    content=ft.GestureDetector(
                        on_tap=lambda e, an=area_name: select_area(an, e),
                        content=ft.Row([
                            ft.Icon(area_icon, size=15, color=ft.Colors.WHITE if is_sel else ft.Colors.WHITE54),
                            ft.Text(area_name, size=12, weight="bold" if is_sel else "normal", color=ft.Colors.WHITE if is_sel else ft.Colors.WHITE60)
                        ], spacing=6, alignment=ft.MainAxisAlignment.CENTER)
                    ),
                    bgcolor="#232836" if is_sel else "#14161B",
                    padding=ft.padding.symmetric(horizontal=14, vertical=8),
                    border_radius=10,
                    border=ft.border.all(1.5 if is_sel else 1, get_area_accent(area_name) if is_sel else "#2B2D37"),
                    expand=True
                )
            )

        txt_ip_red.value = sys_data["ip_info"]
        presets = sys_data["presets"]
        txt_preset_actual.value = presets[sys_data["preset_idx"] % len(presets)]
        txt_sincronia.value = sys_data["ultima_sincronia"]

        nodes_flow_row.controls.clear()
        nodos = sys_data["nodos"]

        for idx_n, nodo in enumerate(nodos):
            tipo = nodo.get("tipo", "proceso")
            n_icon = ft.Icons.INPUT if tipo == "fuente" else (ft.Icons.GRID_VIEW_ROUNDED if tipo == "salida" else ft.Icons.HUB)
            n_border = "#3B82F6" if tipo == "fuente" else ("#22C55E" if tipo == "salida" else accent)

            node_footer_controls = []
            if not es_tecnico and state["edit_nodes"]:
                node_footer_controls.append(
                    ft.Row([
                        ft.IconButton(icon=ft.Icons.ARROW_BACK_IOS_NEW, icon_size=12, icon_color=ft.Colors.WHITE70, on_click=lambda e, i=idx_n: move_node(i, -1, e)),
                        ft.IconButton(icon=ft.Icons.DELETE_OUTLINE, icon_size=15, icon_color=ft.Colors.RED_400, on_click=lambda e, nid=nodo["id"]: delete_node(nid, e)),
                        ft.IconButton(icon=ft.Icons.ARROW_FORWARD_IOS, icon_size=12, icon_color=ft.Colors.WHITE70, on_click=lambda e, i=idx_n: move_node(i, 1, e)),
                    ], alignment=ft.MainAxisAlignment.CENTER, spacing=0)
                )

            card_content = ft.Column([
                ft.Icon(n_icon, color=n_border, size=20),
                ft.Text(nodo["nombre"], size=12, weight="bold", color=ft.Colors.WHITE, text_align=ft.TextAlign.CENTER),
                ft.Text(nodo["detalle"], size=10, color=ft.Colors.WHITE60, text_align=ft.TextAlign.CENTER),
                *node_footer_controls
            ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=3)

            nodes_flow_row.controls.append(
                ft.Container(
                    content=ft.GestureDetector(
                        on_tap=lambda e, nd=nodo: open_node_dialog(e, nd) if not es_tecnico else None,
                        content=card_content
                    ),
                    bgcolor="#22252F",
                    padding=12,
                    border_radius=12,
                    border=ft.border.all(1.2, n_border),
                    width=165
                )
            )

            if idx_n < len(nodos) - 1:
                nodes_flow_row.controls.append(ft.Icon(ft.Icons.ARROW_FORWARD, color=accent, size=18))

        if not es_tecnico:
            nodes_flow_row.controls.append(
                ft.Container(
                    content=ft.GestureDetector(
                        on_tap=lambda e: open_node_dialog(e, None),
                        content=ft.Column([
                            ft.Icon(ft.Icons.ADD_CIRCLE_OUTLINE, color=accent, size=24),
                            ft.Text("Agregar\nPaso", size=10, weight="bold", color=ft.Colors.WHITE70, text_align=ft.TextAlign.CENTER)
                        ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, alignment=ft.MainAxisAlignment.CENTER, spacing=4)
                    ),
                    bgcolor="#14161B",
                    padding=12,
                    border_radius=12,
                    border=ft.border.all(1, "#343846"),
                    width=95,
                    height=92
                )
            )

        incidencias_list.controls.clear()
        activas = [i for i in state["incidencias"] if i["estado"] != "Resuelta"]
        mostrar = activas if activas else state["incidencias"][:2]

        if not mostrar:
            incidencias_list.controls.append(
                ft.Container(
                    content=ft.Text("Sin incidencias activas en este momento.", size=12, color=ft.Colors.WHITE54),
                    padding=12,
                    alignment=ft.alignment.center
                )
            )
        else:
            for inc in mostrar[:4]:
                sev_fg, sev_bg = get_sev_style(inc["severidad"])
                is_resuelta = inc["estado"] == "Resuelta"
                incidencias_list.controls.append(
                    ft.Container(
                        content=ft.Row([
                            ft.Row([
                                ft.Container(
                                    content=ft.Text(inc["severidad"], size=10, weight="bold", color=sev_fg),
                                    bgcolor=sev_bg,
                                    padding=ft.padding.symmetric(horizontal=10, vertical=4),
                                    border_radius=8
                                ),
                                ft.Column([
                                    ft.Text(f"{inc['hora']} • {inc['titulo']}", size=12, weight="bold", color=ft.Colors.WHITE54 if is_resuelta else ft.Colors.WHITE),
                                    ft.Text(f"{inc['area']} • {'Resuelta' if is_resuelta else 'Pendiente'}", size=10, color=ft.Colors.GREEN_400 if is_resuelta else ft.Colors.AMBER_400)
                                ], spacing=1, expand=True)
                            ], spacing=10, expand=True),
                            ft.IconButton(
                                icon=ft.Icons.CHECK_CIRCLE if is_resuelta else ft.Icons.CHECK_CIRCLE_OUTLINE,
                                icon_color=ft.Colors.GREEN_400 if is_resuelta else ft.Colors.WHITE54,
                                on_click=lambda e, iid=inc["id"]: resolve_incident_quick(iid, e)
                            )
                        ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                        bgcolor="#1F222B",
                        padding=ft.padding.symmetric(horizontal=12, vertical=8),
                        border_radius=10,
                        border=ft.border.all(1, "#2E323E")
                    )
                )

        if page:
            page.update()

    refresh_ui()

    header = ft.Container(
        content=ft.Row([
            ft.Row([
                ft.IconButton(icon=ft.Icons.ARROW_BACK, icon_color=ft.Colors.WHITE, on_click=lambda _: navigate_to("home")),
                ft.Column([
                    ft.Text("Operación en Vivo", size=16, weight="bold", color=ft.Colors.WHITE),
                    ft.Text(f"Modo: {user_rol} • Consola y Telemetría", size=11, color=ft.Colors.WHITE54)
                ], spacing=0)
            ], spacing=4),
            ft.GestureDetector(
                on_tap=toggle_live_status,
                content=live_badge_box
            )
        ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
        padding=ft.padding.symmetric(horizontal=12, vertical=8)
    )

    def telemetry_item(icon, label, status_text, on_tap_fn):
        return ft.GestureDetector(
            on_tap=on_tap_fn,
            content=ft.Container(
                content=ft.Column([
                    ft.Icon(icon, color=ft.Colors.WHITE70, size=18),
                    ft.Text(label, size=10, color=ft.Colors.WHITE60),
                    status_text
                ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=3),
                padding=ft.padding.symmetric(vertical=8, horizontal=6),
                border_radius=10
            )
        )

    telemetry_panel = ft.Container(
        content=ft.Row([
            telemetry_item(ft.Icons.TV, "Video", txt_video_st, lambda e: cycle_telemetry("video", e)),
            telemetry_item(ft.Icons.VOLUME_UP, "Audio", txt_audio_st, lambda e: cycle_telemetry("audio", e)),
            telemetry_item(ft.Icons.ELECTRIC_BOLT, "Energía", txt_energia_st, lambda e: cycle_telemetry("energia", e)),
            telemetry_item(ft.Icons.THERMOSTAT, "Temp. GPU", txt_gpu_st, open_gpu_dialog),
        ], alignment=ft.MainAxisAlignment.SPACE_AROUND),
        bgcolor="#181A20",
        padding=8,
        border_radius=14,
        border=ft.border.all(1, "#2B2D37")
    )

    signal_map_panel = ft.Container(
        content=ft.Column([
            ft.Row([
                ft.Text("Mapa de Señales por Área", size=13, weight="bold", color=ft.Colors.WHITE),
                ft.Row([
                    ft.Container(
                        content=txt_preset_actual,
                        bgcolor="#1F2430",
                        padding=ft.padding.symmetric(horizontal=10, vertical=5),
                        border_radius=8,
                        border=ft.border.all(1, "#343B4D")
                    ),
                    btn_edit_nodes
                ], spacing=4)
            ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),

            tabs_row,

            ft.Container(
                content=ft.GestureDetector(
                    on_tap=edit_ip_dialog,
                    content=ft.Row([
                        ft.Row([
                            ft.Icon(ft.Icons.LAN_OUTLINED, size=15, color=ft.Colors.CYAN_300),
                            txt_ip_red
                        ], spacing=8),
                        ft.Row([
                            ft.Text("Configurar IP" if not es_tecnico else "Ver IP", size=10, color=ft.Colors.WHITE54),
                            ft.Icon(ft.Icons.EDIT if not es_tecnico else ft.Icons.VISIBILITY, size=12, color=ft.Colors.WHITE54)
                        ], spacing=4)
                    ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN)
                ),
                bgcolor="#121D26",
                padding=ft.padding.symmetric(horizontal=12, vertical=8),
                border_radius=8,
                border=ft.border.all(1, "#1E3A4C")
            ),

            ft.Divider(height=4, color="transparent"),
            nodes_flow_row,
            ft.Divider(height=4, color="transparent"),

            ft.Row([
                ft.ElevatedButton(
                    "Cambiar Preset / Escena",
                    icon=ft.Icons.REFRESH,
                    on_click=next_preset,
                    style=ft.ButtonStyle(bgcolor="#252834", color=ft.Colors.WHITE, shape=ft.RoundedRectangleBorder(radius=10))
                ),
                txt_sincronia,
                ft.ElevatedButton(
                    "Verificar Sincronía",
                    icon=ft.Icons.CHECK,
                    on_click=verify_sync,
                    style=ft.ButtonStyle(bgcolor="#1B5E20", color=ft.Colors.WHITE, shape=ft.RoundedRectangleBorder(radius=10))
                )
            ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN)
        ], spacing=8),
        bgcolor="#181A20",
        padding=15,
        border_radius=14,
        border=ft.border.all(1, "#2B2D37")
    )

    incidents_panel = ft.Container(
        content=ft.Column([
            ft.Row([
                ft.Text("Bitácora de Incidencias en Vivo", size=13, weight="bold", color=ft.Colors.WHITE),
                ft.Row([
                    ft.TextButton("Ver historial", on_click=lambda _: navigate_to("incidencias"), style=ft.ButtonStyle(color=ft.Colors.WHITE54)),
                    ft.TextButton("Nuevo Reporte +", on_click=open_quick_incident, style=ft.ButtonStyle(color=ft.Colors.BLUE_400))
                ], spacing=4)
            ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            incidencias_list
        ], spacing=8),
        bgcolor="#181A20",
        padding=15,
        border_radius=14,
        border=ft.border.all(1, "#2B2D37")
    )

    scrollable_body = ft.ListView(
        controls=[
            telemetry_panel,
            signal_map_panel,
            incidents_panel
        ],
        expand=True,
        spacing=12,
        padding=ft.padding.symmetric(horizontal=20, vertical=6)
    )

    return ft.Column([
        header,
        scrollable_body
    ], expand=True, spacing=0)