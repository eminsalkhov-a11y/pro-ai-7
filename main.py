import flet as ft
import requests, urllib.parse, json, os

def main(page: ft.Page):
    page.title = "PRO-AI 7 ИИ"
    page.theme_mode = ft.ThemeMode.DARK
    page.bgcolor = "#0a0a0f"
    page.padding = 0

    data_dir = os.getenv("FLET_APP_STORAGE_DATA") or "."
    db_file = os.path.join(data_dir, "pro_ai_7_db.json")

    def load_db():
        try:
            if os.path.exists(db_file):
                with open(db_file, "r", encoding="utf-8") as f:
                    return json.load(f)
        except:
            pass
        return {"users": {}, "active": None}

    def save_db(data):
        try:
            with open(db_file, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False)
        except:
            pass

    themes = ["#00ff88", "#00d4ff", "#b829ff", "#ff2a6d"]
    current = [0]

    auth_title = ft.Text("PRO-AI 7 ИИ", size=26, weight=ft.FontWeight.BOLD, color=themes[0])
    auth_sub = ft.Text("Авторизация в системе", size=14, color="#888899")
    auth_msg = ft.Text("", size=13, color="#ff2a6d")

    login_inp = ft.TextField(label="Логин или Email", border_radius=12, bgcolor="#161625")
    pass_inp = ft.TextField(label="Пароль", password=True, can_reveal_password=True, border_radius=12, bgcolor="#161625")

    def open_help(e):
        c = themes[current[0]]
        dlg = ft.AlertDialog(
            title=ft.Text("Инструкция PRO-AI 7 ИИ", color=c, weight=ft.FontWeight.BOLD),
            content=ft.Column(
                [
                    ft.Text("1. Аккаунт: данные сохраняются на вашем устройстве автоматически.", size=13),
                    ft.Text("2. Чат с ИИ: введите вопрос внизу и нажмите OK (требуется интернет).", size=13),
                    ft.Text("3. Смена цвета: нажмите иконку палитры вверху для выбора темы.", size=13),
                    ft.Text("4. Выход: кнопка со стрелкой вверху позволяет сменить аккаунт.", size=13),
                ],
                tight=True,
                spacing=8
            ),
            actions=[
                ft.TextButton("Понятно", on_click=lambda ev: page.close(dlg))
            ],
            bgcolor="#12121f"
        )
        page.open(dlg)

    def open_chat(username):
        def show_help_msg(e):
            nc = themes[current]
            help_txt = (
                "ИНСТРУКЦИЯ PRO-AI 7 ИИ:\n"
                "1. Аккаунт сохраняется на устройстве автоматически.\n"
                "2. Введите запрос внизу и нажмите OK (нужен интернет).\n"
                "3. Иконка палитры вверху меняет неоновый цвет темы.\n"
                "4. Кнопка выхода вверху позволяет сменить аккаунт."
            )
            chat.controls.append(ft.Container(content=ft.Text(help_txt, color=nc), bgcolor="#12121f", padding=12, border_radius=12))
            page.update()
        page.controls.clear()
        c = themes[current[0]]

        chat = ft.ListView(expand=True, spacing=10, auto_scroll=True)
        chat.controls.append(
            ft.Container(
                content=ft.Text(f"PRO-AI 7: Привет, {username}! Система активна. Нажми «?» вверху, если нужна инструкция.", color=c),
                bgcolor="#12121f",
                padding=12,
                border_radius=12,
            )
        )

        status = ft.Text(f"АККАУНТ: {username}", size=12, color=c)
        title = ft.Text("PRO-AI 7 ИИ", size=20, weight=ft.FontWeight.BOLD, color=c)

        def change_theme(e):
            current[0] = (current[0] + 1) % len(themes)
            nc = themes[current[0]]
            title.color = nc
            status.color = nc
            send_btn.bgcolor = nc
            help_btn.icon_color = nc
            theme_btn.icon_color = nc
            logout_btn.icon_color = nc
            page.update()

        def logout(e):
            db = load_db()
            db["active"] = None
            save_db(db)
            show_auth()

        help_btn = ft.IconButton(icon=ft.Icons.HELP_OUTLINE, icon_color=c, on_click=show_help_msg)
        theme_btn = ft.IconButton(icon=ft.Icons.PALETTE, icon_color=c, on_click=change_theme)
        logout_btn = ft.IconButton(icon=ft.Icons.LOGOUT, icon_color=c, on_click=logout)

        def send_msg(e):
            txt = msg_input.value.strip()
            if not txt:
                return
            msg_input.value = ""
            nc = themes[current[0]]
            chat.controls.append(
                ft.Container(content=ft.Text(f"Ты: {txt}", color="white"), bgcolor="#1a1a2e", padding=12, border_radius=12)
            )
            status.value = "ОБРАБОТКА ЗАПРОСА..."
            page.update()

            try:
                prompt = urllib.parse.quote(f"Ты бортовой ИИ PRO-AI 7. Отвечай кратко в 1-2 предложения. Вопрос: {txt}")
                reply = "Сервер перегружен, повтори запрос."
                for m in ["openai", "mistral", "llama"]:
                    url = "https://" + "text.pollinations.ai/" + prompt + "?model=" + m
                    r = requests.get(url, timeout=15)
                    if r.status_code == 200 and r.text.strip():
                        reply = r.text.strip()
                        break
            except:
                reply = "Нет связи с интернетом."
            reply = reply.replace("плейтинг", "")

            chat.controls.append(
                ft.Container(content=ft.Text(f"PRO-AI 7: {reply}", color=nc), bgcolor="#12121f", padding=12, border_radius=12)
            )
            status.value = f"АККАУНТ: {username}"
            page.update()

        msg_input = ft.TextField(hint_text="Введи запрос...", expand=True, border_radius=12, bgcolor="#161625", on_submit=send_msg)
        send_btn = ft.Container(
            content=ft.Text("OK", color="black", weight=ft.FontWeight.BOLD),
            bgcolor=c,
            padding=14,
            border_radius=12,
            on_click=send_msg
        )

        layout = ft.Column(
            [
                ft.Row([ft.Column([title, status], expand=True), help_btn, theme_btn, logout_btn]),
                ft.Divider(color="#222233"),
                chat,
                ft.Row([msg_input, send_btn])
            ],
            expand=True
        )
        page.add(ft.SafeArea(ft.Container(content=layout, padding=15, expand=True), expand=True))
        page.update()

    def do_register(e):
        u = login_inp.value.strip()
        p = pass_inp.value.strip()
        if len(u) < 3 or len(p) < 4:
            auth_msg.value = "Логин от 3 символов, пароль от 4!"
            page.update()
            return
        db = load_db()
        if u in db["users"]:
            auth_msg.value = "Этот логин уже занят!"
            page.update()
            return
        db["users"][u] = p
        db["active"] = u
        save_db(db)
        open_chat(u)

    def do_login(e):
        u = login_inp.value.strip()
        p = pass_inp.value.strip()
        db = load_db()
        if db["users"].get(u) == p and u != "":
            db["active"] = u
            save_db(db)
            open_chat(u)
        else:
            auth_msg.value = "Неверный логин или пароль!"
            page.update()

    def show_auth():
        page.controls.clear()
        auth_msg.value = ""
        login_inp.value = ""
        pass_inp.value = ""

        btn_in = ft.Container(
            content=ft.Text("ВОЙТИ", color="black", weight=ft.FontWeight.BOLD, text_align=ft.TextAlign.CENTER),
            bgcolor=themes[0],
            padding=14,
            border_radius=12,
            on_click=do_login
        )
        btn_reg = ft.Container(
            content=ft.Text("РЕГИСТРАЦИЯ", color=themes[0], weight=ft.FontWeight.BOLD, text_align=ft.TextAlign.CENTER),
            bgcolor="#1a1a2e",
            padding=14,
            border_radius=12,
            on_click=do_register
        )

        card = ft.Container(
            content=ft.Column(
                [auth_title, auth_sub, login_inp, pass_inp, auth_msg, btn_in, btn_reg],
                horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
                spacing=12
            ),
            bgcolor="#12121f",
            padding=24,
            border_radius=16,
            width=340
        )
        page.add(ft.SafeArea(ft.Container(content=card, alignment=ft.Alignment.CENTER, expand=True), expand=True))
        page.update()

    db = load_db()
    if db.get("active"):
        open_chat(db["active"])
    else:
        show_auth()

ft.run(main)
