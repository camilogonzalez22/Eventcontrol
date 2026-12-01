import flet as ft
import json
import os

USERS_FILE = "data_usuarios.json"
SESSION_FILE = "data_sesion.json"

DEFAULT_USERS = [
    {
        "username": "admin",
        "password": "123",
        "nombre": "Administrador General",
        "email": "admin@eventcontrol.com",
        "telefono": "+57 300 111 2233",
        "empresa": "Event Control Pro",
        "rol": "Admin"
    },
    {
        "username": "camilo",
        "password": "123",
        "nombre": "Camilo Alexander González",
        "email": "camilo.gonzalez@etitc.edu.co",
        "telefono": "+57 300 444 5566",
        "empresa": "ETITC Systems",
        "rol": "Ingeniero"
    },
    {
        "username": "carlos",
        "password": "123",
        "nombre": "Carlos Rigging",
        "email": "carlos.rigging@live.com",
        "telefono": "+57 300 777 8899",
        "empresa": "Staff Terreno",
        "rol": "Técnico"
    }
]

def load_users():
    if os.path.exists(USERS_FILE):
        try:
            with open(USERS_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    save_users(DEFAULT_USERS)
    return DEFAULT_USERS

def save_users(users):
    with open(USERS_FILE, "w", encoding="utf-8") as f:
        json.dump(users, f, indent=4, ensure_ascii=False)

def load_session():
    if os.path.exists(SESSION_FILE):
        try:
            with open(SESSION_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return None  # Por defecto no hay nadie logueado al arrancar

def save_session(user_data):
    if user_data is None:
        if os.path.exists(SESSION_FILE):
            try:
                os.remove(SESSION_FILE)
            except Exception:
                pass
    else:
        with open(SESSION_FILE, "w", encoding="utf-8") as f:
            json.dump(user_data, f, indent=4, ensure_ascii=False)

def load_profile():
    session = load_session()
    if session:
        return session
    return DEFAULT_USERS[2]  # Fallback técnico seguro si algún módulo lo requiere sin sesión

def get_view(navigate_to):
    users = load_users()
    content_column = ft.Column(spacing=15)

    def do_logout(e):
        save_session(None)
        refresh_view(e.page)

    def do_login(username, password, page):
        found = next((u for u in users if u["username"] == username and u["password"] == password), None)
        if found:
            save_session(found)
            if page and page.snack_bar:
                page.snack_bar.content = ft.Text(f"¡Bienvenido, {found['nombre']} ({found['rol']})!", color=ft.Colors.WHITE)
                page.snack_bar.bgcolor = "#1B5E20"
                page.snack_bar.open = True
            refresh_view(page)
        else:
            if page and page.snack_bar:
                page.snack_bar.content = ft.Text("Usuario o contraseña incorrectos.", color=ft.Colors.WHITE)
                page.snack_bar.bgcolor = "#B71C1C"
                page.snack_bar.open = True
                page.update()

    def open_add_user_dialog(page):
        tf_user = ft.TextField(label="Usuario (Login)", bgcolor="#1E1E1E", border_color="#333333", color=ft.Colors.WHITE)
        tf_pass = ft.TextField(label="Contraseña", password=True, can_reveal_password=True, bgcolor="#1E1E1E", border_color="#333333", color=ft.Colors.WHITE)
        tf_nombre = ft.TextField(label="Nombre Completo", bgcolor="#1E1E1E", border_color="#333333", color=ft.Colors.WHITE)
        tf_email = ft.TextField(label="Correo Electrónico", bgcolor="#1E1E1E", border_color="#333333", color=ft.Colors.WHITE)
        tf_tel = ft.TextField(label="Teléfono", bgcolor="#1E1E1E", border_color="#333333", color=ft.Colors.WHITE)
        tf_emp = ft.TextField(label="Empresa / Productora", bgcolor="#1E1E1E", border_color="#333333", color=ft.Colors.WHITE)
        dd_rol = ft.Dropdown(
            label="Rol Asignado",
            value="Técnico",
            options=[
                ft.dropdown.Option("Ingeniero"),
                ft.dropdown.Option("Técnico"),
            ],
            bgcolor="#1E1E1E", border_color="#333333", color=ft.Colors.WHITE
        )

        def save_new_user(ev):
            u_name = tf_user.value.strip()
            if not u_name or not tf_pass.value.strip():
                return
            if any(u["username"] == u_name for u in users):
                tf_user.error_text = "El usuario ya existe"
                tf_user.update()
                return

            new_u = {
                "username": u_name,
                "password": tf_pass.value.strip(),
                "nombre": tf_nombre.value.strip() or "Nuevo Operador",
                "email": tf_email.value.strip() or "sin@correo.com",
                "telefono": tf_tel.value.strip() or "Sin teléfono",
                "empresa": tf_emp.value.strip() or "Productora",
                "rol": dd_rol.value
            }
            users.append(new_u)
            save_users(users)
            dlg.open = False
            page.update()
            refresh_view(page)

        dlg = ft.AlertDialog(
            modal=True,
            title=ft.Text("Registrar Nuevo Personal", weight="bold", color=ft.Colors.WHITE),
            bgcolor="#181A20",
            content=ft.Column([tf_user, tf_pass, tf_nombre, tf_email, tf_tel, tf_emp, dd_rol], tight=True, spacing=10, width=320),
            actions=[
                ft.TextButton("Cancelar", on_click=lambda _: setattr(dlg, "open", False) or page.update(), style=ft.ButtonStyle(color=ft.Colors.WHITE54)),
                ft.ElevatedButton("Crear Usuario", on_click=save_new_user, style=ft.ButtonStyle(bgcolor="#1E88E5", color=ft.Colors.WHITE))
            ]
        )
        page.overlay.append(dlg)
        dlg.open = True
        page.update()

    def delete_user(username, page):
        nonlocal users
        if username == "admin":
            return
        users = [u for u in users if u["username"] != username]
        save_users(users)
        refresh_view(page)

    def refresh_view(page):
        current_user = load_session()
        content_column.controls.clear()

        # Si NO hay sesión activa, mostramos ÚNICAMENTE la pantalla de Login
        if current_user is None:
            login_box_user = ft.TextField(label="Usuario", hint_text="Ej: admin, camilo, carlos", bgcolor="#1E1E1E", border_color="#333333", color=ft.Colors.WHITE)
            login_box_pass = ft.TextField(label="Contraseña", password=True, can_reveal_password=True, bgcolor="#1E1E1E", border_color="#333333", color=ft.Colors.WHITE)

            login_card = ft.Container(
                content=ft.Column([
                    ft.Row([
                        ft.IconButton(icon=ft.Icons.ARROW_BACK, icon_color=ft.Colors.WHITE, on_click=lambda _: navigate_to("home")),
                        ft.Text("Iniciar Sesión • Event Control", size=16, weight="bold", color=ft.Colors.WHITE)
                    ], spacing=4),
                    ft.Divider(height=5, color="transparent"),
                    ft.Text("Ingresa tus credenciales asignadas para acceder al sistema.", size=11, color=ft.Colors.WHITE60),
                    login_box_user,
                    login_box_pass,
                    ft.Divider(height=5, color="transparent"),
                    ft.ElevatedButton(
                        "Acceder al Sistema",
                        icon=ft.Icons.LOGIN,
                        on_click=lambda e: do_login(login_box_user.value.strip(), login_box_pass.value.strip(), e.page),
                        style=ft.ButtonStyle(bgcolor="#8E24AA", color=ft.Colors.WHITE, shape=ft.RoundedRectangleBorder(radius=10), padding=ft.padding.symmetric(vertical=14)),
                        width=400
                    ),
                    ft.Divider(height=10, color="transparent"),
                    ft.Container(
                        content=ft.Column([
                            ft.Text("Cuentas de prueba predeterminadas:", size=10, weight="bold", color=ft.Colors.WHITE54),
                            ft.Text("• Admin: admin / 123", size=10, color=ft.Colors.WHITE38),
                            ft.Text("• Ingeniero: camilo / 123", size=10, color=ft.Colors.WHITE38),
                            ft.Text("• Técnico: carlos / 123", size=10, color=ft.Colors.WHITE38),
                        ], spacing=2),
                        padding=10, bgcolor="#14161B", border_radius=8, border=ft.border.all(1, "#2B2D37")
                    )
                ], spacing=12),
                bgcolor="#181A20", padding=20, border_radius=14, border=ft.border.all(1, "#2B2D37")
            )
            content_column.controls.append(login_card)
        else:
            # Si SÍ hay una sesión activa, mostramos la cabecera y el perfil del usuario
            header = ft.Container(
                content=ft.Row([
                    ft.Row([
                        ft.IconButton(icon=ft.Icons.ARROW_BACK, icon_color=ft.Colors.WHITE, on_click=lambda _: navigate_to("home")),
                        ft.Column([
                            ft.Text("Perfil de Usuario", size=16, weight="bold", color=ft.Colors.WHITE),
                            ft.Text(f"Conectado como: {current_user['nombre']} ({current_user['rol']})", size=11, color=ft.Colors.GREEN_400)
                        ], spacing=0)
                    ], spacing=4),
                    ft.IconButton(icon=ft.Icons.LOGOUT, icon_color=ft.Colors.RED_400, tooltip="Cerrar Sesión", on_click=do_logout)
                ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                padding=ft.padding.symmetric(horizontal=12, vertical=8)
            )
            content_column.controls.append(header)

            # Tarjeta de información del usuario actual
            user_info_card = ft.Container(
                content=ft.Column([
                    ft.Row([
                        ft.Icon(ft.Icons.ACCOUNT_CIRCLE, color=ft.Colors.PURPLE_300, size=22),
                        ft.Text("Información de la Cuenta", size=13, weight="bold", color=ft.Colors.WHITE)
                    ], spacing=8),
                    ft.Divider(height=1, color="#2B2D37"),
                    ft.Text(f"Nombre: {current_user['nombre']}", size=12, color=ft.Colors.WHITE70),
                    ft.Text(f"Usuario: {current_user['username']}", size=12, color=ft.Colors.WHITE70),
                    ft.Text(f"Correo: {current_user['email']}", size=12, color=ft.Colors.WHITE70),
                    ft.Text(f"Empresa: {current_user['empresa']}", size=12, color=ft.Colors.WHITE70),
                    ft.Text(f"Rol Operativo: {current_user['rol']}", size=12, weight="bold", color=ft.Colors.GREEN_400),
                ], spacing=8),
                bgcolor="#181A20", padding=15, border_radius=14, border=ft.border.all(1, "#2B2D37")
            )
            content_column.controls.append(user_info_card)

            # Si el usuario actual es ADMIN, mostramos el panel de gestión de personal
            if current_user["rol"] == "Admin":
                users_list = ft.Column(spacing=8)
                for u in users:
                    is_me = (u["username"] == current_user["username"])
                    users_list.controls.append(
                        ft.Container(
                            content=ft.Row([
                                ft.Column([
                                    ft.Row([
                                        ft.Text(u["nombre"], size=13, weight="bold", color=ft.Colors.WHITE),
                                        ft.Container(
                                            content=ft.Text(u["rol"], size=9, weight="bold", color=ft.Colors.BLUE_400 if u["rol"]=="Ingeniero" else (ft.Colors.GREEN_400 if u["rol"]=="Técnico" else ft.Colors.RED_400)),
                                            bgcolor="#1E293B", padding=ft.padding.symmetric(horizontal=6, vertical=2), border_radius=6
                                        )
                                    ], spacing=8),
                                    ft.Text(f"👤 User: {u['username']}  •  🔑 Pass: {u['password']}", size=11, color=ft.Colors.WHITE60),
                                    ft.Text(f"📧 {u['email']}  •  📞 {u['telefono']}", size=10, color=ft.Colors.WHITE38)
                                ], spacing=2, expand=True),
                                
                                ft.IconButton(
                                    icon=ft.Icons.DELETE_OUTLINE,
                                    icon_color=ft.Colors.RED_400,
                                    tooltip="Eliminar usuario",
                                    visible=not is_me,
                                    on_click=lambda e, un=u["username"]: delete_user(un, e.page)
                                )
                            ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                            bgcolor="#1F232B", padding=10, border_radius=10, border=ft.border.all(1, "#2B2D37")
                        )
                    )

                admin_panel = ft.Container(
                    content=ft.Column([
                        ft.Row([
                            ft.Icon(ft.Icons.ADMIN_PANEL_SETTINGS, color=ft.Colors.RED_400, size=20),
                            ft.Text("Panel de Administración • Gestión de Personal", size=13, weight="bold", color=ft.Colors.WHITE)
                        ], spacing=8),
                        ft.Text("Control general de accesos para ingenieros y técnicos de la productora.", size=11, color=ft.Colors.WHITE60),
                        ft.Divider(height=10, color="transparent"),
                        users_list,
                        ft.Divider(height=10, color="transparent"),
                        ft.ElevatedButton(
                            "Registrar Nuevo Trabajador",
                            icon=ft.Icons.PERSON_ADD,
                            on_click=lambda e: open_add_user_dialog(e.page),
                            style=ft.ButtonStyle(bgcolor="#1E88E5", color=ft.Colors.WHITE, shape=ft.RoundedRectangleBorder(radius=10)),
                            width=400
                        )
                    ], spacing=8),
                    bgcolor="#14161B", padding=15, border_radius=14, border=ft.border.all(1, "#2B2D37")
                )
                content_column.controls.append(admin_panel)

        if page:
            page.update()

    # Carga inicial de elementos
    refresh_view(None)

    scrollable_body = ft.ListView(
        controls=[content_column],
        expand=True,
        spacing=10,
        padding=ft.padding.symmetric(horizontal=20, vertical=10)
    )

    return ft.Column([
        scrollable_body
    ], expand=True, spacing=0)