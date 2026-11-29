import flet as ft
import requests, urllib.parse

def main(page: ft.Page):
    page.title = "PRO-AI 7"
    page.theme_mode = ft.ThemeMode.DARK
    page.bgcolor = "#0a0a0f"
    page.padding = 15

    themes = ["#00ff88", "#00d4ff", "#b829ff", "#ff2a6d"]
    current = [0]

    chat = ft.ListView(expand=True, spacing=10, auto_scroll=True)
    status = ft.Text("СИСТЕМА АКТИВНА", size=12, color=themes[0])
    title = ft.Text("PRO-AI 7 ИИ", size=22, weight=ft.FontWeight.BOLD, color=themes[0])

    def change_theme(e):
        current[0] = (current[0] + 1) % len(themes)
        c = themes[current[0]]
        title.color = c
        status.color = c
        send_btn.bgcolor = c
        theme_btn.icon_color = c
        page.update()

    theme_btn = ft.IconButton(icon=ft.Icons.PALETTE, icon_color=themes[0], on_click=change_theme)

    def send_msg(e):
        txt = msg_input.value.strip()
        if not txt:
            return
        msg_input.value = ""
        c = themes[current[0]]
        chat.controls.append(ft.Container(content=ft.Text(f"Ты: {txt}", color="white"), bgcolor="#1a1a2e", padding=12, border_radius=12))
        status.value = "ОБРАБОТКА..."
        page.update()

        try:
            prompt = urllib.parse.quote(f"Ты бортовой ИИ PRO-AI 7. Отвечай кратко в 1-2 предложения. Вопрос: {txt}")
            url = "https://" + "text.pollinations.ai/" + prompt + "?model=openai"
            r = requests.get(url, timeout=15)
            reply = r.text.strip() if r.status_code == 200 else "Ошибка сервера ИИ."
        except:
            reply = "Нет связи с интернетом."
        reply = reply.replace("плейтинг", "")

        chat.controls.append(ft.Container(content=ft.Text(f"PRO-AI 7: {reply}", color=c), bgcolor="#12121f", border=ft.border.all(1, c), padding=12, border_radius=12))
        status.value = "СИСТЕМА АКТИВНА"
        page.update()

    msg_input = ft.TextField(hint_text="Введи запрос...", expand=True, border_radius=12, bgcolor="#161625", on_submit=send_msg)
    send_btn = ft.Container(
        content=ft.Text("OK", color="black", weight=ft.FontWeight.BOLD),
        bgcolor=themes[0],
        padding=ft.padding.symmetric(horizontal=18, vertical=14),
        border_radius=12,
        on_click=send_msg
    )

    page.add(ft.Row([ft.Column([title, status], expand=True), theme_btn]), ft.Divider(color="#222233"), chat, ft.Row([msg_input, send_btn]))

ft.run(main)
