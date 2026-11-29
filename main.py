import flet as ft, requests, urllib.parse, json, os, time

def main(page: ft.Page):
    page.title = "PRO-AI 7 ИИ"
    page.theme_mode = ft.ThemeMode.DARK
    page.bgcolor = "#0a0a0f"
    page.padding = 0

    db_file = os.path.join(os.getenv("FLET_APP_STORAGE_DATA") or ".", "db.json")
    def load():
        try: return json.load(open(db_file, encoding="utf-8"))
        except: return {"u": {}, "a": None, "c": {}}
    def save(d):
        try: json.dump(d, open(db_file, "w", encoding="utf-8"), ensure_ascii=False)
        except: pass

    themes = ["#00ff88", "#00d4ff", "#b829ff", "#ff2a6d"]
    st = {"t": 0, "cid": None, "voice": True}
    def chat_ui(user):
        page.controls.clear()
        c = themes[st["t"]]
        d = load()
        if user not in d["c"] or not d["c"][user]:
            d["c"][user] = {str(int(time.time())): {"t": "Чат 1", "m": []}}
            save(d)
        st["cid"] = list(d["c"][user].keys())[-1]

        chat = ft.ListView(expand=True, spacing=10, auto_scroll=True)
        status = ft.Text(f"АККАУНТ: {user}", size=11, color=c)
        title = ft.Text("PRO-AI 7 ИИ", size=19, weight="bold", color=c)
        dlist = ft.Column(spacing=6, scroll="auto", expand=True)

        def new_chat(e=None):
            dn = load()
            nid = str(int(time.time() * 1000))
            dn["c"][user][nid] = {"t": "Новый чат", "m": []}
            save(dn)
            st["cid"] = nid
            render()
            drawer.open = False
            page.update()

        drawer = ft.NavigationDrawer(bgcolor="#12121f", controls=[
            ft.Container(padding=15, expand=True, content=ft.Column([
                ft.Text("МОИ ЧАТЫ", size=18, weight="bold", color=c),
                ft.Container(content=ft.Text("+ НОВЫЙ ЧАТ", color="black", weight="bold", text_align="center"), bgcolor=c, padding=12, border_radius=10, on_click=new_chat),
                ft.Divider(color="#222"), dlist
            ], expand=True))
        ])
        page.drawer = drawer
        def render():
            chat.controls.clear()
            dlist.controls.clear()
            nc = themes[st["t"]]
            dn = load()
            cmap = dn["c"].get(user, {})
            if st["cid"] not in cmap: st["cid"] = list(cmap.keys())[-1]
            for cid, cd in reversed(list(cmap.items())):
                sel = (cid == st["cid"])
                dlist.controls.append(ft.Container(
                    bgcolor="#1a1a2e" if sel else "#0f0f18", padding=10, border_radius=10,
                    on_click=lambda e, i=cid: (st.update({"cid": i}), render(), setattr(drawer, "open", False), page.update()),
                    content=ft.Text(cd["t"], color=nc if sel else "white", weight="bold" if sel else "normal", max_lines=1)
                ))
            msgs = cmap[st["cid"]]["m"]
            if not msgs:
                chat.controls.append(ft.Container(content=ft.Text(f"PRO-AI 7: Привет, {user}! Жду вопрос.", color=nc), bgcolor="#12121f", padding=12, border_radius=12))
            for m in msgs:
                is_u = (m["r"] == "u")
                chat.controls.append(ft.Container(content=ft.Text(f"{'Ты' if is_u else 'PRO-AI 7'}: {m['x']}", color="white" if is_u else nc), bgcolor="#1a1a2e" if is_u else "#12121f", padding=12, border_radius=12))

        render()

        def theme_fn(e):
            st["t"] = (st["t"] + 1) % 4
            nc = themes[st["t"]]
            title.color = status.color = send_btn.bgcolor = bv.icon_color = b1.icon_color = b2.icon_color = b3.icon_color = nc
            render()
            page.update()

        def out_fn(e):
            dn = load()
            dn["a"] = None
            save(dn)
            auth_ui()

        b1 = ft.IconButton(ft.Icons.CHAT_BUBBLE_OUTLINE, icon_color=c, on_click=lambda e: (render(), setattr(drawer, "open", True), page.update()))
        bv = ft.IconButton(ft.Icons.VOLUME_UP, icon_color=c, on_click=lambda e: (st.update({"voice": not st["voice"]}), setattr(bv, "icon", ft.Icons.VOLUME_UP if st["voice"] else ft.Icons.VOLUME_OFF), page.update()))
        b2 = ft.IconButton(ft.Icons.PALETTE, icon_color=c, on_click=theme_fn)
        b3 = ft.IconButton(ft.Icons.LOGOUT, icon_color=c, on_click=out_fn)
        def send_fn(e):
            txt = inp.value.strip()
            if not txt: return
            inp.value = ""
            dn = load()
            co = dn["c"][user][st["cid"]]
            if not co["m"]: co["t"] = txt[:22]
            co["m"].append({"r": "u", "x": txt})
            save(dn)
            render()
            status.value = "ДУМАЮ..."
            page.update()
            try:
                q = urllib.parse.quote(f"Ты ИИ PRO-AI 7. Отвечай кратко. Вопрос: {txt}")
                ans = "Сервер занят, повтори."
                for m in ["openai", "mistral", "llama"]:
                    r = requests.get("https://" + "text.pollinations.ai/" + q + "?model=" + m, headers={"User-Agent": "Mozilla/5.0"}, timeout=15)
                    if r.status_code == 200 and r.text.strip():
                        ans = r.text.strip()
                        break
            except: ans = "Нет сети."
            dn = load()
            dn["c"][user][st["cid"]]["m"].append({"r": "b", "x": ans})
            save(dn)
            if st["voice"]:
                try:
                    vq = urllib.parse.quote(ans[:200])
                    page.overlay.clear()
                    page.overlay.append(ft.Audio(src="https://translate." + "://google.com" + vq, autoplay=True))
                except: pass
            status.value = f"АККАУНТ: {user}"
            render()
            page.update()

        inp = ft.TextField(hint_text="Запрос...", expand=True, border_radius=12, bgcolor="#161625", on_submit=send_fn)
        send_btn = ft.Container(content=ft.Text("OK", color="black", weight="bold"), bgcolor=c, padding=14, border_radius=12, on_click=send_fn)
        page.add(ft.SafeArea(expand=True, content=ft.Container(padding=15, expand=True, content=ft.Column([
            ft.Row([b1, ft.Column([title, status], expand=True), bv, b2, b3]),
            ft.Divider(color="#222"), chat, ft.Row([inp, send_btn])
        ], expand=True))))
        page.update()

    def auth_ui():
        page.controls.clear()
        page.drawer = None
        c = themes[0]
        msg = ft.Text("", color="#ff2a6d", size=13)
        u_in = ft.TextField(label="Логин", border_radius=12, bgcolor="#161625")
        p_in = ft.TextField(label="Пароль", password=True, border_radius=12, bgcolor="#161625")

        def reg(e):
            u, p = u_in.value.strip(), p_in.value.strip()
            if len(u) < 3 or len(p) < 4:
                msg.value = "Логин от 3, пароль от 4 символов"
                return page.update()
            dn = load()
            if u in dn["u"]:
                msg.value = "Логин занят"
                return page.update()
            dn["u"][u], dn["a"] = p, u
            save(dn)
            chat_ui(u)

        def log(e):
            u, p = u_in.value.strip(), p_in.value.strip()
            dn = load()
            if dn["u"].get(u) == p and u:
                dn["a"] = u
                save(dn)
                chat_ui(u)
            else:
                msg.value = "Неверные данные"
                page.update()

        card = ft.Container(bgcolor="#12121f", padding=24, border_radius=16, width=330, content=ft.Column([
            ft.Text("PRO-AI 7 ИИ", size=26, weight="bold", color=c),
            u_in, p_in, msg,
            ft.Container(content=ft.Text("ВОЙТИ", color="black", weight="bold", text_align="center"), bgcolor=c, padding=14, border_radius=12, on_click=log),
            ft.Container(content=ft.Text("РЕГИСТРАЦИЯ", color=c, weight="bold", text_align="center"), bgcolor="#1a1a2e", padding=14, border_radius=12, on_click=reg)
        ], horizontal_alignment="stretch", spacing=12))
        page.add(ft.SafeArea(expand=True, content=ft.Container(content=card, alignment=ft.Alignment.CENTER, expand=True)))
        page.update()

    d = load()
    chat_ui(d["a"]) if d.get("a") else auth_ui()

ft.run(main)
