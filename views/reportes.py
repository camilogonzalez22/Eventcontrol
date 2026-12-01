import flet as ft
import json
import os
from event_state import load_active_event_id

def load_json_file(filename_prefix):
    active_id = load_active_event_id()
    filepath = f"{filename_prefix}_{active_id}.json"
    if os.path.exists(filepath):
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return []

def get_view(navigate_to):
    # Cargar datos independientes del evento activo
    logistica_items = load_json_file("data_logistica")
    cronograma_items = load_json_file("data_cronograma")
    incidencias_items = load_json_file("data_incidencias")

    # --- MÉTRICAS LOGÍSTICA ---
    total_equipos = sum(i.get("cantidad", 1) for i in logistica_items)
    verificados_eq = sum(i.get("cantidad", 1) for i in logistica_items if i.get("estado") == "Verificado")
    transito_eq = sum(i.get("cantidad", 1) for i in logistica_items if i.get("estado") == "En Tránsito")
    bodega_eq = sum(i.get("cantidad", 1) for i in logistica_items if i.get("estado") == "En Bodega")

    # --- MÉTRICAS CRONOGRAMA ---
    total_hitos = len(cronograma_items)
    completados_crono = sum(1 for i in cronograma_items if i.get("estado") == "Completado")
    en_curso_crono = sum(1 for i in cronograma_items if i.get("estado") == "En Curso")
    pendientes_crono = sum(1 for i in cronograma_items if i.get("estado") == "Pendiente")
    pct_progreso = int((completados_crono / total_hitos * 100)) if total_hitos > 0 else 0

    # --- MÉTRICAS INCIDENCIAS ---
    total_incs = len(incidencias_items)
    criticas_incs = sum(1 for i in incidencias_items if i.get("severidad") == "Crítica" and i.get("estado") != "Resuelta")
    resueltas_incs = sum(1 for i in incidencias_items if i.get("estado") == "Resuelta")

    # --- ENCABEZADO ---
    header = ft.Container(
        content=ft.Row([
            ft.Row([
                ft.IconButton(icon=ft.Icons.ARROW_BACK, icon_color=ft.Colors.WHITE, on_click=lambda _: navigate_to("home")),
                ft.Column([
                    ft.Text("Reportes y Estadísticas", size=16, weight="bold", color=ft.Colors.WHITE),
                    ft.Text("Resumen ejecutivo consolidado del evento activo", size=11, color=ft.Colors.WHITE54)
                ], spacing=0)
            ], spacing=4),
            ft.Icon(ft.Icons.BAR_CHART, color=ft.Colors.BLUE_400, size=22)
        ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
        padding=ft.padding.symmetric(horizontal=12, vertical=8)
    )

    def create_section_title(title, icon):
        return ft.Row([
            ft.Icon(icon, size=16, color=ft.Colors.BLUE_400),
            ft.Text(title, size=13, weight="bold", color=ft.Colors.WHITE)
        ], spacing=8)

    # 1. Tarjeta Logística
    logistica_card = ft.Container(
        content=ft.Column([
            create_section_title("Estado de Logística e Inventario", ft.Icons.INVENTORY_2_OUTLINED),
            ft.Divider(height=1, color="#2B2D37"),
            ft.Row([
                ft.Column([ft.Text(str(total_equipos), size=16, weight="bold", color=ft.Colors.WHITE), ft.Text("Total Unds", size=10, color=ft.Colors.WHITE60)], horizontal_alignment=ft.CrossAxisAlignment.CENTER),
                ft.Column([ft.Text(str(verificados_eq), size=16, weight="bold", color=ft.Colors.GREEN_400), ft.Text("Verificados", size=10, color=ft.Colors.WHITE60)], horizontal_alignment=ft.CrossAxisAlignment.CENTER),
                ft.Column([ft.Text(str(transito_eq), size=16, weight="bold", color=ft.Colors.AMBER_400), ft.Text("En Tránsito", size=10, color=ft.Colors.WHITE60)], horizontal_alignment=ft.CrossAxisAlignment.CENTER),
                ft.Column([ft.Text(str(bodega_eq), size=16, weight="bold", color=ft.Colors.BLUE_400), ft.Text("En Bodega", size=10, color=ft.Colors.WHITE60)], horizontal_alignment=ft.CrossAxisAlignment.CENTER),
            ], alignment=ft.MainAxisAlignment.SPACE_AROUND)
        ], spacing=10),
        bgcolor="#181A20",
        padding=15,
        border_radius=14,
        border=ft.border.all(1, "#2B2D37")
    )

    # 2. Tarjeta Cronograma
    cronograma_card = ft.Container(
        content=ft.Column([
            create_section_title("Progreso del Cronograma de Montaje", ft.Icons.CALENDAR_MONTH_OUTLINED),
            ft.Divider(height=1, color="#2B2D37"),
            ft.Row([
                ft.Column([
                    ft.Text(f"{pct_progreso}%", size=20, weight="bold", color=ft.Colors.PURPLE_300),
                    ft.Text("Completado", size=10, color=ft.Colors.WHITE60)
                ], horizontal_alignment=ft.CrossAxisAlignment.CENTER),
                ft.VerticalDivider(width=1, color="#2B2D37"),
                ft.Column([
                    ft.Row([ft.Text(f"Completados: {completados_crono}", size=11, color=ft.Colors.GREEN_400)]),
                    ft.Row([ft.Text(f"En Curso: {en_curso_crono}", size=11, color=ft.Colors.AMBER_400)]),
                    ft.Row([ft.Text(f"Pendientes: {pendientes_crono}", size=11, color=ft.Colors.WHITE60)]),
                ], spacing=3)
            ], alignment=ft.MainAxisAlignment.SPACE_AROUND)
        ], spacing=10),
        bgcolor="#181A20",
        padding=15,
        border_radius=14,
        border=ft.border.all(1, "#2B2D37")
    )

    # 3. Tarjeta Incidencias
    incidencias_card = ft.Container(
        content=ft.Column([
            create_section_title("Control de Fallas e Incidencias", ft.Icons.WARNING_AMBER_ROUNDED),
            ft.Divider(height=1, color="#2B2D37"),
            ft.Row([
                ft.Column([ft.Text(str(total_incs), size=16, weight="bold", color=ft.Colors.WHITE), ft.Text("Reportadas", size=10, color=ft.Colors.WHITE60)], horizontal_alignment=ft.CrossAxisAlignment.CENTER),
                ft.Column([ft.Text(str(criticas_incs), size=16, weight="bold", color=ft.Colors.RED_400), ft.Text("Críticas Activas", size=10, color=ft.Colors.WHITE60)], horizontal_alignment=ft.CrossAxisAlignment.CENTER),
                ft.Column([ft.Text(str(resueltas_incs), size=16, weight="bold", color=ft.Colors.GREEN_400), ft.Text("Resueltas", size=10, color=ft.Colors.WHITE60)], horizontal_alignment=ft.CrossAxisAlignment.CENTER),
            ], alignment=ft.MainAxisAlignment.SPACE_AROUND)
        ], spacing=10),
        bgcolor="#181A20",
        padding=15,
        border_radius=14,
        border=ft.border.all(1, "#2B2D37")
    )

    scrollable_body = ft.ListView(
        controls=[
            logistica_card,
            cronograma_card,
            incidencias_card
        ],
        expand=True,
        spacing=12,
        padding=ft.padding.symmetric(horizontal=20, vertical=6)
    )

    return ft.Column([
        header,
        scrollable_body
    ], expand=True, spacing=0)