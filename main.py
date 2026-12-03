
import json
import os

from kivy.app import App
from kivy.lang import Builder
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.popup import Popup
from kivy.uix.gridlayout import GridLayout
from kivy.core.window import Window

Window.clearcolor = (0.04, 0.12, 0.08, 1)

FILE = "lancets_data.json"

def default_data():
    return {
        "budget": 10000000,
        "players": [
            {"name": "Damián Rodríguez", "number": 8,
             "position": "MID", "goals": 0}
        ],
        "matches": [],
        "missions": [
            {"name": "Win a match", "done": False, "reward": 50000},
            {"name": "Score 10 goals", "done": False, "reward": 100000},
            {"name": "Buy 3 players", "done": False, "reward": 150000}
        ],
        "market": [
            {"name": "Young Striker", "position": "ST", "price": 250000},
            {"name": "Fast Winger", "position": "RW", "price": 300000},
            {"name": "Strong Defender", "position": "CB", "price": 200000},
            {"name": "Creative Midfielder", "position": "CM", "price": 350000},
            {"name": "Goalkeeper", "position": "GK", "price": 180000}
        ],
        "formation": "4-3-3"
    }

def load_data():
    if os.path.exists(FILE):
        try:
            with open(FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            base = default_data()
            base.update(data)
            return base
        except:
            pass
    return default_data()

data = load_data()

def save():
    with open(FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

def popup(title, message):
    box = BoxLayout(orientation="vertical", padding=10)
    box.add_widget(Label(text=message))
    close = Button(text="OK", size_hint_y=None, height=45)
    box.add_widget(close)
    p = Popup(title=title, content=box, size_hint=(0.85, 0.4))
    close.bind(on_release=p.dismiss)
    p.open()

class MainScreen(Screen):
    pass

class ManagerApp(App):

    def build(self):
        self.sm = Builder.load_string("""
ScreenManager:
    MainScreen:
        name: "home"

<MainScreen>:
    BoxLayout:
        orientation: "vertical"
        padding: 12
        spacing: 8

        Label:
            text: "[b]LANCETS FC[/b]"
            markup: True
            font_size: "30sp"
            size_hint_y: None
            height: "65dp"

        Label:
            text: "FOOTBALL CLUB MANAGER"
            font_size: "16sp"
            size_hint_y: None
            height: "35dp"

        Button:
            text: "MATCHES"
            on_release: app.show_matches()

        Button:
            text: "PLAYERS"
            on_release: app.show_players()

        Button:
            text: "TACTICS & FORMATION"
            on_release: app.show_tactics()

        Button:
            text: "TRANSFER MARKET"
            on_release: app.show_market()

        Button:
            text: "MISSIONS"
            on_release: app.show_missions()

        Button:
            text: "CLUB FINANCES"
            on_release: app.show_finances()

        Label:
            id: status
            text: "LANCETS FC - READY"
            size_hint_y: None
            height: "35dp"
""")
        return self.sm

    def page(self, title):
        screen = Screen(name="page")
        layout = BoxLayout(orientation="vertical", padding=12, spacing=8)

        layout.add_widget(Label(
            text=title, font_size="25sp",
            size_hint_y=None, height="50dp"
        ))

        self.content = BoxLayout(
            orientation="vertical", spacing=8
        )
        layout.add_widget(self.content)

        back = Button(text="BACK TO HOME",
                      size_hint_y=None, height="50dp")
        back.bind(on_release=lambda x: self.home())
        layout.add_widget(back)

        screen.add_widget(layout)

        if self.sm.has_screen("page"):
            self.sm.remove_widget(self.sm.get_screen("page"))

        self.sm.add_widget(screen)
        self.sm.current = "page"

    def add_label(self, text):
        self.content.add_widget(Label(
            text=text, size_hint_y=None, height="38dp"
        ))

    def add_button(self, text, action):
        b = Button(text=text, size_hint_y=None, height="48dp")
        b.bind(on_release=action)
        self.content.add_widget(b)

    def add_input(self, hint):
        field = TextInput(
            hint_text=hint, multiline=False,
            size_hint_y=None, height="48dp"
        )
        self.content.add_widget(field)
        return field

    def home(self):
        self.sm.current = "home"

    def show_matches(self):
        self.page("MATCHES")

        self.add_label("YOUR MATCHES")
        for m in data["matches"]:
            self.add_label(
                f'{m["home"]} {m["score1"]} - '
                f'{m["score2"]} {m["away"]}'
            )

        home = self.add_input("Home team")
        away = self.add_input("Away team")
        s1 = self.add_input("Home score")
        s2 = self.add_input("Away score")

        def add_match(instance):
            try:
                data["matches"].append({
                    "home": home.text,
                    "away": away.text,
                    "score1": int(s1.text),
                    "score2": int(s2.text)
                })
                save()
                popup("Success", "Match added!")
                self.show_matches()
            except ValueError:
                popup("Error", "Enter valid scores.")

        self.add_button("ADD MATCH", add_match)

    def show_players(self):
        self.page("PLAYERS")

        for p in data["players"]:
            self.add_label(
                f'{p["number"]} - {p["name"]} '
                f'({p["position"]}) Goals: {p["goals"]}'
            )

        name = self.add_input("Player name")
        number = self.add_input("Shirt number")
        position = self.add_input("Position")

        def add_player(instance):
            try:
                data["players"].append({
                    "name": name.text,
                    "number": int(number.text),
                    "position": position.text,
                    "goals": 0
                })
                save()
                self.show_players()
            except ValueError:
                popup("Error", "Invalid shirt number.")

        self.add_button("ADD PLAYER", add_player)

        for p in list(data["players"]):
            self.add_button(
                "Delete " + p["name"],
                lambda x, player=p: self.delete_player(player)
            )

    def delete_player(self, player):
        data["players"].remove(player)
        save()
        self.show_players()

    def show_tactics(self):
        self.page("TACTICS & FORMATION")
        self.add_label("Choose your formation")

        for formation in ["4-3-3", "4-4-2", "3-5-2"]:
            self.add_button(
                formation,
                lambda x, f=formation: self.set_formation(f)
            )

        self.add_label("Current formation: " + data["formation"])
        self.add_label("Your players:")
        for p in data["players"]:
            self.add_label(p["name"] + " - " + p["position"])

    def set_formation(self, formation):
        data["formation"] = formation
        save()
        self.show_tactics()

    def show_market(self):
        self.page("TRANSFER MARKET")
        self.add_label("Budget: {:,} TND".format(data["budget"]))

        for player in data["market"]:
            self.add_label(
                "{} - {} - {:,} TND".format(
                    player["name"],
                    player["position"],
                    player["price"]
                )
            )
            self.add_button(
                "BUY " + player["name"],
                lambda x, p=player: self.buy_player(p)
            )

    def buy_player(self, player):
        if data["budget"] < player["price"]:
            popup("Transfer", "Not enough money!")
            return

        data["budget"] -= player["price"]
        data["players"].append({
            "name": player["name"],
            "number": len(data["players"]) + 1,
            "position": player["position"],
            "goals": 0
        })
        data["market"].remove(player)
        save()
        popup("Transfer", "Player signed!")
        self.show_market()

    def show_missions(self):
        self.page("MISSIONS")

        for mission in data["missions"]:
            status = "COMPLETED" if mission["done"] else "NOT COMPLETED"
            self.add_label(
                mission["name"] + " - " + status
            )
            if not mission["done"]:
                self.add_button(
                    "CLAIM " + mission["name"],
                    lambda x, m=mission: self.claim_mission(m)
                )

    def claim_mission(self, mission):
        mission["done"] = True
        data["budget"] += mission["reward"]
        save()
        popup("Mission", "Reward received!")
        self.show_missions()

    def show_finances(self):
        self.page("CLUB FINANCES")
        self.add_label(
            "Transfer budget: {:,} TND".format(data["budget"])
        )
        self.add_label(
            "Players: " + str(len(data["players"]))
        )
        self.add_label(
            "Matches: " + str(len(data["matches"]))
        )

ManagerApp().run()
''