import flet as ft
from views.home import get_view as get_home_view
from views.logistica import get_view as get_logistica_view
from views.cronograma import get_view as get_cronograma_view
from views.operacion import get_view as get_operacion_view
from views.incidencias import get_view as get_incidencias_view
from views.eventos import get_view as get_eventos_view
from views.reportes import get_view as get_reportes_view
from views.perfil import get_view as get_perfil_view

def main(page: ft.Page):
    page.title = "Event Control"
    page.theme_mode = ft.ThemeMode.DARK
    page.bgcolor = "#121212"
    page.padding = 0
    page.vertical_alignment = ft.MainAxisAlignment.START

    def navigate_to(view_name):
        page.clean()
        
        # Enrutar cada vista de forma segura
        if view_name == "home":
            view_content = get_home_view(navigate_to)
            active_tab = "inicio"
        elif view_name == "logistica":
            view_content = get_logistica_view(navigate_to)
            active_tab = "inicio"
        elif view_name == "cronograma":
            view_content = get_cronograma_view(navigate_to)
            active_tab = "eventos"
        elif view_name == "operacion":
            view_content = get_operacion_view(navigate_to)
            active_tab = "inicio"
        elif view_name == "incidencias":
            view_content = get_incidencias_view(navigate_to)
            active_tab = "reportes"
        elif view_name == "eventos":
            view_content = get_eventos_view(navigate_to)
            active_tab = "eventos"
        elif view_name == "reportes":
            view_content = get_reportes_view(navigate_to)
            active_tab = "reportes"
        elif view_name == "perfil":
            view_content = get_perfil_view(navigate_to)
            active_tab = "perfil"
        else:
            view_content = get_home_view(navigate_to)
            active_tab = "inicio"

        # Ensamblar la pantalla actual ocupando todo el alto disponible
        page.add(
            ft.Column([
                ft.Container(content=view_content, expand=True),
                create_bottom_nav(active_tab)
            ], expand=True, spacing=0)
        )
        page.update()

    # --- BARRA DE NAVEGACIÓN INFERIOR GLOBAL ---
    def create_bottom_nav(active_tab="inicio"):
        return ft.Container(
            content=ft.Row([
                ft.GestureDetector(
                    on_tap=lambda _: navigate_to("home"),
                    content=ft.Column([
                        ft.Icon(ft.Icons.HOME, color=ft.Colors.BLUE_400 if active_tab=="inicio" else ft.Colors.WHITE54, size=20),
                        ft.Text("Inicio", size=10, color=ft.Colors.BLUE_400 if active_tab=="inicio" else ft.Colors.WHITE54)
                    ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=2)
                ),
                ft.GestureDetector(
                    on_tap=lambda _: navigate_to("eventos"),
                    content=ft.Column([
                        ft.Icon(ft.Icons.CALENDAR_TODAY, color=ft.Colors.BLUE_400 if active_tab=="eventos" else ft.Colors.WHITE54, size=20),
                        ft.Text("Eventos", size=10, color=ft.Colors.BLUE_400 if active_tab=="eventos" else ft.Colors.WHITE54)
                    ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=2)
                ),
                ft.GestureDetector(
                    on_tap=lambda _: navigate_to("reportes"),
                    content=ft.Column([
                        ft.Icon(ft.Icons.BAR_CHART, color=ft.Colors.BLUE_400 if active_tab=="reportes" else ft.Colors.WHITE54, size=20),
                        ft.Text("Reportes", size=10, color=ft.Colors.BLUE_400 if active_tab=="reportes" else ft.Colors.WHITE54)
                    ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=2)
                ),
                ft.GestureDetector(
                    on_tap=lambda _: navigate_to("perfil"),
                    content=ft.Column([
                        ft.Icon(ft.Icons.PERSON_OUTLINE, color=ft.Colors.BLUE_400 if active_tab=="perfil" else ft.Colors.WHITE54, size=20),
                        ft.Text("Perfil", size=10, color=ft.Colors.BLUE_400 if active_tab=="perfil" else ft.Colors.WHITE54)
                    ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=2)
                ),
            ], alignment=ft.MainAxisAlignment.SPACE_AROUND),
            bgcolor="#181818",
            padding=ft.padding.symmetric(vertical=10),
            border=ft.border.only(top=ft.border.BorderSide(1, "#2C2C2C"))
        )

    # Iniciar app mostrando el Home
    navigate_to("home")

if __name__ == "__main__":
   ft.app(target=main, assets_dir="assets")