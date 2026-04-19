import flet as ft
from datetime import datetime
import json
import os

# Die Datei wird direkt auf dem Handy/PC erstellt
LOCAL_DB = "beedata.json"

def main(page: ft.Page):
    page.title = "MyBeeHive"
    page.theme_mode = ft.ThemeMode.DARK
    page.bgcolor = "#121212"
    
    state = {"user_name": "", "entries": []}

    # --- DATEN-FUNKTIONEN ---
    def save_locally(data):
        with open(LOCAL_DB, "w") as f:
            json.dump(data, f)

    def load_locally():
        if os.path.exists(LOCAL_DB):
            with open(LOCAL_DB, "r") as f:
                try: return json.load(f)
                except: return {}
        return {}

    # --- DATUM-WAHL ---
    selected_date_text = ft.Text(datetime.now().strftime("%d.%m.%Y"), color="amber")

    def handle_date_change(e):
        if date_picker.value:
            selected_date_text.value = date_picker.value.strftime("%d.%m.%Y")
            page.update()

    date_picker = ft.DatePicker(on_change=handle_date_change)
    page.overlay.append(date_picker)

    # --- NAVIGATION ---
    def show_menu():
        page.controls.clear()
        all_users = load_locally()
        user_data = all_users.get(state["user_name"], {"logs": []})
        
        card_list = ft.Column(scroll="auto", expand=True)
        for i in reversed(user_data["logs"]):
            card_list.controls.append(
                ft.Container(
                    content=ft.Column([
                        ft.Text(f"{i['titel']} ({i['stimmung']})", weight="bold", color="amber"),
                        ft.Text(f"{i['datum']} - {i['notiz']}", size=12)
                    ]),
                    padding=10, bgcolor="#1e1e1e", border_radius=5
                )
            )
        
        page.add(
            ft.Text(f"Hallo {state['user_name']}", size=20, color="amber"),
            ft.ElevatedButton("NEUER EINTRAG", on_click=lambda _: show_create()),
            card_list,
            ft.TextButton("Abmelden", on_click=lambda _: start_screen())
        )
        page.update()

    def show_create():
        page.controls.clear()
        t_in = ft.TextField(label="Was wurde gemacht?")
        n_in = ft.TextField(label="Notiz", multiline=True)
        
        def save_and_back(e):
            all_users = load_locally()
            new_log = {
                "titel": t_in.value,
                "notiz": n_in.value,
                "stimmung": "🐝",
                "datum": selected_date_text.value
            }
            all_users[state["user_name"]]["logs"].append(new_log)
            save_locally(all_users)
            show_menu()

        page.add(
            ft.Text("Neuer Eintrag", size=20, color="amber"),
            ft.Row([selected_date_text, ft.TextButton("DATUM ÄNDERN", on_click=lambda _: setattr(date_picker, "open", True))]),
            t_in, n_in,
            ft.ElevatedButton("SPEICHERN", on_click=save_and_back),
            ft.TextButton("ABBRECHEN", on_click=lambda _: show_menu())
        )
        page.update()

    def handle_login(e):
        name = user_input.value.lower()
        if not name: return
        all_users = load_locally()
        if name not in all_users:
            all_users[name] = {"pw": "123", "logs": []}
            save_locally(all_users)
        state["user_name"] = name
        show_menu()

    def start_screen():
        page.controls.clear()
        global user_input
        user_input = ft.TextField(label="Dein Name")
        page.add(
            ft.Text("Bienen App", size=30, color="amber", weight="bold"),
            user_input,
            ft.ElevatedButton("STARTEN", on_click=handle_login)
        )
        page.update()

    start_screen()

ft.app(target=main)