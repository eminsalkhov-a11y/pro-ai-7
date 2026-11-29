import flet as ft
import requests, urllib.parse, json, os, time

def main(page: ft.Page):
    page.title = "PRO-AI 7 ИИ"
    page.theme_mode = ft.ThemeMode.DARK
    page.bgcolor = "#0a0a0f"
    page.padding = 0

    data_dir = os.getenv("FLET_APP_STORAGE_DATA") or "."
    db_file = os.path.join(data_dir, "pro_ai_7_v2.json")

    def load_db():
        try:
            if os.path.exists(db_file):
                with open(db_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    if "user_chats" not in data:
                        data["user_chats"] = {}
                    return data
        except:
            pass
        return {"users": {}, "active": None, "user_chats": {}}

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

    def open_chat(username):
        page.controls.clear()
        c = themes[current[0]]

        db = load_db()
        if username not in db["user_chats"] or not db["user_chats"][username]:
            first_id = str(int(time.time()))
            db["user_chats"][username] = {
                first_id: {"title": "Новый чат", "messages": []}
            }
            save_db(db)

        active_chat_id = [list(db["user_chats"][username].keys())[-1]]

        chat = ft.ListView(expand=True, spacing=10, auto_scroll=True)
        status = ft.Text(f"АККАУНТ: {username}", size=11, color=c)
        title = ft.Text("PRO-AI 7 ИИ", size=19, weight=ft.FontWeight.BOLD, color=c)

        drawer_list = ft.Column(spacing=6, scroll=ft.ScrollMode.AUTO, expand=True)
        drawer = ft.NavigationDrawer(
            bgcolor="#12121f",
            controls=[
                ft.Container(
                    content=ft.Column([
                        ft.Text("МОИ ЧАТЫ", size=18, weight=ft.FontWeight.BOLD, color=c),
                        ft.Container(
                            content=ft.Text("+ НОВЫЙ ЧАТ", color="black", weight=ft.FontWeight.BOLD, text_align=ft.TextAlign.CENTER),
                            bgcolor=c,
                            padding=12,
                            border_radius=10,
                            on_click=lambda e: create_new_chat()
                        ),
                        ft.Divider(color="#222233"),
                        drawer_list
                    ], expand=True),
                    padding=15,
                    expand=True
                )
            ]
        )
        page.drawer = drawer

        def rebuild_drawer():
            drawer_list.controls.clear()
            nc = themes[current[0]]
            db_now = load_db()
            chats_map = db_now.get("user_chats", {}).get(username, {})
            for cid, cdata in reversed(list(chats_map.items())):
                is_sel = (cid == active_chat_id[0])
                row = ft.Container(
                    content=ft.Row([
                        ft.Text(
                            cdata.get("title", "Чат"),
                            color=nc if is_sel else "white",
                            weight=ft.FontWeight.BOLD if is_sel else ft.FontWeight.NORMAL,
                            expand=True,
                            max_lines=1,
                            overflow=ft.TextOverflow.ELLIPSIS
                        ),
                        ft.IconButton(
                            icon=ft.Icons.DELETE_OUTLINE,
                            icon_size=18,
                            icon_color="#ff2a6d",
                            on_click=lambda e, target_id=cid: delete_chat(target_id)
                        )
                    ]),
                    bgcolor="#1a1a2e" if is_sel else "#0f0f18",
                    padding=ft.Padding.only(left=12, right=4, top=4, bottom=4),
                    border_radius=10,
                    on_click=lambda e, target_id=cid: select_chat(target_id)
                )
                drawer_list.controls.append(row)

        def render_history():
            chat.controls.clear()
            nc = themes[current[0]]
            db_now = load_db()
            chats_map = db_now.get("user_chats", {}).get(username, {})
            if active_chat_id[0] not in chats_map:
                if chats_map:
                    active_chat_id[0] = list(chats_map.keys())[-1]
                else:
                    create_new_chat()
                    return
            history = chats_map[active_chat_id[0]].get("messages", [])
            if not history:
                chat.controls.append(
                    ft.Container(
                        content=ft.Text(f"PRO-AI 7: Привет, {username}! Новый чат готов. Задай вопрос.", color=nc),
                        bgcolor="#12121f",
                        padding=12,
                        border_radius=12,
                    )
                )
            else:
                for item in history:
                    if item["role"] == "user":
                        chat.controls.append(
                            ft.Container(content=ft.Text(f"Ты: {item['text']}", color="white"), bgcolor="#1a1a2e", padding=12, border_radius=12)
                        )
                    else:
                        chat.controls.append(
                            ft.Container(content=ft.Text(f"PRO-AI 7: {item['text']}", color=nc), bgcolor="#12121f", padding=12, border_radius=12)
                        )
            rebuild_drawer()

        def close_drawer():
            drawer.open = False
            page.update()

        def select_chat(cid):
            active_chat_id[0] = cid
            render_history()
            close_drawer()

        def create_new_chat():
            db_now = load_db()
            new_id = str(int(time.time() * 1000))
            db_now["user_chats"][username][new_id] = {"title": "Новый чат", "messages": []}
            save_db(db_now)
            active_chat_id[0] = new_id
            render_history()
            close_drawer()

        def delete_chat(cid):
            db_now = load_db()
            chats_map = db_now.get("user_chats", {}).get(username, {})
            if cid in chats_map:
                del chats_map[cid]
            if not chats_map:
                new_id = str(int(time.time() * 1000))
                chats_map[new_id] = {"title": "Новый чат", "messages": []}
                active_chat_id[0] = new_id
            elif active_chat_id[0] == cid:
                active_chat_id[0] = list(chats_map.keys())[-1]
            save_db(db_now)
            render_history()
            page.update()

        def open_drawer(e):
            rebuild_drawer()
            drawer.open = True
            page.update()

        render_history()

        def change_theme(e):
            current[0] = (current[0] + 1) % len(themes)
            nc = themes[current[0]]
            title.color = nc
            status.color = nc
            send_btn.bgcolor = nc
            chats_btn.icon_color = nc
            theme_btn.icon_color = nc
            logout_btn.icon_color = nc
            render_history()
            page.update()

        def logout(e):
            db_now = load_db()
            db_now["active"] = None
            save_db(db_now)
            show_auth()

        chats_btn = ft.IconButton(icon=ft.Icons.CHAT_BUBBLE_OUTLINE, icon_color=c, on_click=open_drawer)
        theme_btn = ft.IconButton(icon=ft.Icons.PALETTE, icon_color=c, on_click=change_theme)
        logout_btn = ft.IconButton(icon=ft.Icons.LOGOUT, icon_color=c, on_click=logout)

        def send_msg(e):
            txt = msg_input.value.strip()
            if not txt:
                return
            msg_input.value = ""
            nc = themes[current[0]]

            db_now = load_db()
            chat_obj = db_now["user_chats"][username][active_chat_id[0]]
            if not chat_obj["messages"]:
                chat_obj["title"] = txt[:24] + ("..." if len(txt) > 24 else "")
            chat_obj["messages"].append({"role": "user", "text": txt})
            save_db(db_now)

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

            db_now = load_db()
            db_now["user_chats"][username][active_chat_id[0]]["messages"].append({"role": "bot", "text": reply})
            save_db(db_now)

            chat.controls.append(
                ft.Container(content=ft.Text(f"PRO-AI 7: {reply}", color=nc), bgcolor="#12121f", padding=12, border_radius=12)
            )
            status.value = f"АККАУНТ: {username}"
cd ~/pro-ai-7

cat << 'EOF' > main.py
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
                    data = json.load(f)
                    if "chats" not in data:
                        data["chats"] = {}
                    return data
        except:
            pass
        return {"users": {}, "active": None, "chats": {}}

    def save_db(data):
        try:
            with open(db_file, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False)
        except:
            pass

    themes = ["#00ff88", "#00d4ff", "#b829ff", "#ff2a6d"]
    current =

    auth_title = ft.Text("PRO-AI 7 ИИ", size=26, weight=ft.FontWeight.BOLD, color=themes)
    auth_sub = ft.Text("Авторизация в системе", size=14, color="#888899")
    auth_msg = ft.Text("", size=13, color="#ff2a6d")

    login_inp = ft.TextField(label="Логин или Email", border_radius=12, bgcolor="#161625")
    pass_inp = ft.TextField(label="Пароль", password=True, can_reveal_password=True, border_radius=12, bgcolor="#161625")

    def open_chat(username):
        page.controls.clear()
        c = themes[current]

        chat = ft.ListView(expand=True, spacing=10, auto_scroll=True)
        status = ft.Text(f"АККАУНТ: {username}", size=12, color=c)
        title = ft.Text("PRO-AI 7 ИИ", size=20, weight=ft.FontWeight.BOLD, color=c)

        def render_history():
            chat.controls.clear()
            nc = themes[current]
            db = load_db()
            history = db.get("chats", {}).get(username, [])
            if not history:
                chat.controls.append(
                    ft.Container(
                        content=ft.Text(f"PRO-AI 7: Привет, {username}! Система активна. Жду команду.", color=nc),
                        bgcolor="#12121f",
                        padding=12,
                        border_radius=12,
                    )
                )
            else:
                for item in history:
                    if item["role"] == "user":
                        chat.controls.append(
                            ft.Container(content=ft.Text(f"Ты: {item['text']}", color="white"), bgcolor="#1a1a2e", padding=12, border_radius=12)
                        )
                    else:
                        chat.controls.append(
                            ft.Container(content=ft.Text(f"PRO-AI 7: {item['text']}", color=nc), bgcolor="#12121f", padding=12, border_radius=12)
                        )

        render_history()

        def clear_history(e):
            db = load_db()
            if "chats" not in db:
                db["chats"] = {}
            db["chats"][username] = []
            save_db(db)
            render_history()
            page.update()

        def change_theme(e):
            current = (current + 1) % len(themes)
            nc = themes[current]
            title.color = nc
            status.color = nc
            send_btn.bgcolor = nc
            clear_btn.icon_color = nc
            theme_btn.icon_color = nc
            logout_btn.icon_color = nc
            render_history()
            page.update()

        def logout(e):
            db = load_db()
            db["active"] = None
            save_db(db)
            show_auth()

        clear_btn = ft.IconButton(icon=ft.Icons.DELETE_OUTLINE, icon_color=c, on_click=clear_history, tooltip="Очистить историю")
        theme_btn = ft.IconButton(icon=ft.Icons.PALETTE, icon_color=c, on_click=change_theme, tooltip="Сменить цвет")
        logout_btn = ft.IconButton(icon=ft.Icons.LOGOUT, icon_color=c, on_click=logout, tooltip="Выйти")

        def send_msg(e):
            txt = msg_input.value.strip()
            if not txt:
                return
            msg_input.value = ""
            nc = themes[current]

            db = load_db()
            if "chats" not in db:
                db["chats"] = {}
            if username not in db["chats"]:
                db["chats"][username] = []
            db["chats"][username].append({"role": "user", "text": txt})
            save_db(db)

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

            db = load_db()
            db["chats"][username].append({"role": "bot", "text": reply})
            save_db(db)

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
                ft.Row([ft.Column([title, status], expand=True), clear_btn, theme_btn, logout_btn]),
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
            bgcolor=themes,
            padding=14,
            border_radius=12,
            on_click=do_login
        )
        btn_reg = ft.Container(
            content=ft.Text("РЕГИСТРАЦИЯ", color=themes, weight=ft.FontWeight.BOLD, text_align=ft.TextAlign.CENTER),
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
