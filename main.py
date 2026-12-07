# main.py — «Наследие Шиноби» (полный играбельный прототип)
import json, os
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.tabbedpanel import TabbedPanel, TabbedPanelItem
from kivy.core.window import Window
from kivy.metrics import dp
from kivy.clock import Clock
from kivy.utils import platform

from game_data import ITEMS, TECHNIQUES, NPCS, SCENES, ENDINGS

SAVE_PATH = "savegame.json"

# ---------- СОСТОЯНИЕ ----------
def default_state():
    return {
        "scene": "start",
        "day": 1, "hour": 7,
        "stats": {
            "hp": 100, "max_hp": 100,
            "chakra": 20, "max_chakra": 20,
            "control": 2, "strength": 3, "intellect": 3,
            "reputation": 0, "level": 1, "xp": 0
        },
        "money": 1500,
        "inventory": {"bread": 1, "water": 1},
        "techniques": {},
        "relations": {"aigerim": 0, "azamat": 0, "nurse": 0},
        "flags": {},
        "log": [],
        "ending": None
    }

class Game:
    def __init__(self):
        self.s = self.load() or default_state()

    def save(self):
        try:
            with open(SAVE_PATH, "w", encoding="utf-8") as f:
                json.dump(self.s, f, ensure_ascii=False, indent=1)
        except Exception as e:
            print("Save error:", e)

    def load(self):
        if os.path.exists(SAVE_PATH):
            try:
                with open(SAVE_PATH, encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                return None
        return None

    def apply(self, effects):
        s = self.s
        for k, v in effects.items():
            if k == "money":
                s["money"] = max(0, s["money"] + v)
            elif k == "hour":
                s["hour"] += v
            elif k == "sleep":
                s["day"] += 1
                s["hour"] = 7
                s["money"] = max(0, s["money"] - 700)
                s["stats"]["hp"] = s["stats"]["max_hp"]
                s["stats"]["chakra"] = s["stats"]["max_chakra"]
            elif k == "learn":
                if v not in s["techniques"]:
                    s["techniques"][v] = 0
            elif k == "inventory":
                for iid, qty in v.items():
                    s["inventory"][iid] = s["inventory"].get(iid, 0) + qty
            elif k == "flags":
                s["flags"].update(v)
            elif k.startswith("flags."):
                key = k.split(".", 1)[1]
                s["flags"][key] = v
            elif k.startswith("stats."):
                stat = k.split(".", 1)[1]
                if stat == "hp":
                    s["stats"]["hp"] = max(0, min(s["stats"]["max_hp"], s["stats"]["hp"] + v))
                elif stat == "chakra":
                    s["stats"]["chakra"] = max(0, min(s["stats"]["max_chakra"], s["stats"]["chakra"] + v))
                elif stat == "max_chakra":
                    s["stats"]["max_chakra"] += v
                    s["stats"]["chakra"] += v
                elif stat == "max_hp":
                    s["stats"]["max_hp"] += v
                    s["stats"]["hp"] += v
                else:
                    s["stats"][stat] = s["stats"].get(stat, 0) + v
            elif k.startswith("relations."):
                npc = k.split(".", 1)[1]
                s["relations"][npc] = s["relations"].get(npc, 0) + v
        s["log"].append(f"День {s['day']}: выбор сделан")

    def use_item(self, iid):
        if self.s["inventory"].get(iid, 0) <= 0:
            return "Нет предмета"
        item = ITEMS[iid]
        self.s["inventory"][iid] -= 1
        if self.s["inventory"][iid] <= 0:
            del self.s["inventory"][iid]
        if item["type"] in ("food", "med"):
            self.s["stats"]["hp"] = min(self.s["stats"]["max_hp"],
                                        self.s["stats"]["hp"] + item["hp"])
        return f"Использовано: {item['name']}"

    def buy_item(self, iid):
        item = ITEMS[iid]
        if self.s["money"] < item["price"]:
            return "Недостаточно денег"
        self.s["money"] -= item["price"]
        self.s["inventory"][iid] = self.s["inventory"].get(iid, 0) + 1
        return f"Куплено: {item['name']}"

    def sell_item(self, iid):
        if self.s["inventory"].get(iid, 0) <= 0:
            return "Нет предмета"
        price = ITEMS[iid]["price"] // 2
        self.s["inventory"][iid] -= 1
        if self.s["inventory"][iid] <= 0:
            del self.s["inventory"][iid]
        self.s["money"] += price
        return f"Продано: {ITEMS[iid]['name']} за {price}"

    def learn_tech(self, tid):
        t = TECHNIQUES[tid]
        st = self.s["stats"]
        if tid in self.s["techniques"]:
            return "Уже изучено"
        for r, v in t["req"].items():
            if st.get(r, 0) < v:
                return f"Нужно {r} >= {v}"
        self.s["techniques"][tid] = 0
        if t["type"] == "passive" and tid == "chakra_control":
            self.apply({"stats.max_chakra": 10})
        return f"Изучено: {t['name']}"

    def use_tech(self, tid):
        t = TECHNIQUES[tid]
        st = self.s["stats"]
        if tid not in self.s["techniques"]:
            return "Не изучено"
        if st["chakra"] < t["cost"]:
            return "Мало чакры"
        st["chakra"] -= t["cost"]
        return f"Применено: {t['name']}"

# ---------- UI ----------
class GameUI(BoxLayout):
    def __init__(self, game, **kw):
        super().__init__(orientation="vertical", **kw)
        self.g = game
        self.tabs = TabbedPanel(do_default_tab=False, tab_pos="bottom")
        self._build_tabs()
        self.add_widget(self.tabs)
        self.refresh()

    def _build_tabs(self):
        # История
        hist = TabbedPanelItem(text="История")
        hist.content = BoxLayout(orientation="vertical")
        self.story_label = Label(text="", size_hint_y=None, halign="left", valign="top")
        self.story_label.bind(texture_size=lambda i, v: setattr(i, "height", v[1]))
        sv = ScrollView()
        sv.add_widget(self.story_label)
        hist.content.add_widget(sv)
        self.choices_box = BoxLayout(orientation="vertical", size_hint_y=None)
        self.choices_box.bind(minimum_height=self.choices_box.setter("height"))
        hist.content.add_widget(self.choices_box)
        self.tabs.add_widget(hist)

        # Персонаж
        ch = TabbedPanelItem(text="Персонаж")
        ch.content = Label()
        self.char_label = ch.content
        self.tabs.add_widget(ch)

        # Способности
        sp = TabbedPanelItem(text="Способности")
        sp.content = BoxLayout(orientation="vertical")
        self.tech_box = sp.content
        self.tabs.add_widget(sp)

        # Инвентарь
        inv = TabbedPanelItem(text="Инвентарь")
        inv.content = BoxLayout(orientation="vertical")
        self.inv_box = inv.content
        self.tabs.add_widget(inv)

        # Финансы
        fin = TabbedPanelItem(text="Финансы")
        fin.content = BoxLayout(orientation="vertical")
        self.fin_box = fin.content
        self.tabs.add_widget(fin)

        # Карта
        mp = TabbedPanelItem(text="Карта")
        mp.content = Label(text="Бишкек — открыт\nОш — закрыт\nКаракол — закрыт", halign="center")
        self.tabs.add_widget(mp)

    def refresh(self):
        s = self.g.s
        scene = SCENES.get(s["scene"])
        if scene:
            loc = scene.get("location", s["scene"])
            self.story_label.text = f"[День {s['day']}, {s['hour']}:00]  {loc}\n\n{scene['text']}"
            self.choices_box.clear_widgets()
            for ch in scene["choices"]:
                b = Button(text=ch["t"], size_hint_y=None, height=dp(50))
                b.bind(on_release=lambda inst, c=ch: self.on_choice(c))
                self.choices_box.add_widget(b)

        st = s["stats"]
        self.char_label.text = (
            f"Ур.{st['level']}  XP:{st['xp']}\n"
            f"HP: {st['hp']}/{st['max_hp']}\n"
            f"Чакра: {st['chakra']}/{st['max_chakra']}\n"
            f"Контроль: {st['control']}  Сила: {st['strength']}\n"
            f"Интеллект: {st['intellect']}  Репутация: {st['reputation']}\n"
            f"Деньги: {s['money']} сом\n\n"
            f"Отношения:\n"
            f"  Айгерим: {s['relations'].get('aigerim', 0)}\n"
            f"  Азамат: {s['relations'].get('azamat', 0)}\n"
            f"  Мээрим: {s['relations'].get('nurse', 0)}"
        )

        self.tech_box.clear_widgets()
        for tid, t in TECHNIQUES.items():
            learned = tid in s["techniques"]
            lbl = f"{t['name']} ({'изучено' if learned else 'нет'}) — {t['desc']}"
            row = BoxLayout(size_hint_y=None, height=dp(60))
            row.add_widget(Label(text=lbl, size_hint_x=0.6))
            if not learned:
                b = Button(text="Изучить", size_hint_x=None, width=dp(100))
                b.bind(on_release=lambda i, tid=tid: self.msg(self.g.learn_tech(tid)))
                row.add_widget(b)
            else:
                b = Button(text="Применить", size_hint_x=None, width=dp(100))
                b.bind(on_release=lambda i, tid=tid: self.msg(self.g.use_tech(tid)))
                row.add_widget(b)
            self.tech_box.add_widget(row)

        self.inv_box.clear_widgets()
        if not s["inventory"]:
            self.inv_box.add_widget(Label(text="Инвентарь пуст"))
        for iid, qty in list(s["inventory"].items()):
            it = ITEMS[iid]
            row = BoxLayout(size_hint_y=None, height=dp(50))
            row.add_widget(Label(text=f"{it['name']} x{qty} — {it['desc']}", size_hint_x=0.6))
            b1 = Button(text="Исп.", size_hint_x=None, width=dp(70))
            b1.bind(on_release=lambda i, iid=iid: self.msg(self.g.use_item(iid)))
            row.add_widget(b1)
            b2 = Button(text="Прод.", size_hint_x=None, width=dp(70))
            b2.bind(on_release=lambda i, iid=iid: self.msg(self.g.sell_item(iid)))
            row.add_widget(b2)
            self.inv_box.add_widget(row)

        self.inv_box.add_widget(Label(text="— Магазин —", size_hint_y=None, height=dp(30)))
        for iid, it in ITEMS.items():
            row = BoxLayout(size_hint_y=None, height=dp(50))
            row.add_widget(Label(text=f"{it['name']} — {it['price']} сом", size_hint_x=0.6))
            b = Button(text="Купить", size_hint_x=None, width=dp(100))
            b.bind(on_release=lambda i, iid=iid: self.msg(self.g.buy_item(iid)))
            row.add_widget(b)
            self.inv_box.add_widget(row)

        self.fin_box.clear_widgets()
        self.fin_box.add_widget(Label(text=f"Наличные: {s['money']} сом\nДень: {s['day']}"))
        bs = Button(text="Сохранить игру", size_hint_y=None, height=dp(50))
        bs.bind(on_release=lambda i: (self.g.save(), self.msg("Сохранено")))
        self.fin_box.add_widget(bs)
        bl = Button(text="Загрузить игру", size_hint_y=None, height=dp(50))
        bl.bind(on_release=lambda i: self.on_load())
        self.fin_box.add_widget(bl)
        bn = Button(text="Начать заново", size_hint_y=None, height=dp(50))
        bn.bind(on_release=lambda i: self.on_new())
        self.fin_box.add_widget(bn)

    def on_choice(self, ch):
        self.g.apply(ch.get("effects", {}))
        self.g.s["scene"] = ch["next"]
        self.g.save()
        self.refresh()

    def on_load(self):
        loaded = self.g.load()
        if loaded:
            self.g.s = loaded
            self.refresh()
            self.msg("Загружено")
        else:
            self.msg("Нет сохранения")

    def on_new(self):
        self.g.s = default_state()
        self.g.save()
        self.refresh()
        self.msg("Новая игра")

    def msg(self, text):
        pop = Label(text=text, size_hint=(None, None), size=(dp(280), dp(60)),
                    pos=(Window.width / 2 - dp(140), Window.height / 2))
        Window.add_widget(pop)
        Clock.schedule_once(lambda dt: Window.remove_widget(pop), 1.5)

class ShinobiApp(App):
    def build(self):
        if platform not in ("android", "ios"):
            Window.size = (400, 800)

        # Стартовая заставка Beknur Game Studio
        splash = BoxLayout(orientation="vertical", padding=dp(24), spacing=dp(12))
        splash.add_widget(Label(text="Beknur", font_size="38sp", bold=True,
                                color=(1, 1, 1, 1), size_hint_y=0.38))
        splash.add_widget(Label(text="GAME STUDIO", font_size="22sp", bold=True,
                                color=(0.82, 0.70, 0.46, 1), size_hint_y=0.18))
        splash.add_widget(Label(text="P R E S E N T S", font_size="12sp",
                                color=(0.58, 0.61, 0.65, 1), size_hint_y=0.12))
        splash.add_widget(Label(text="НАСЛЕДИЕ ШИНОБИ", font_size="20sp", bold=True,
                                color=(1, 1, 1, 1), size_hint_y=0.22))
        splash.add_widget(Label(text="", size_hint_y=0.10))
        Window.clearcolor = (0.06, 0.09, 0.12, 1)
        Clock.schedule_once(self.open_game, 2.0)
        return splash

    def open_game(self, dt):
        self.root = GameUI(Game())

if __name__ == "__main__":
    ShinobiApp().run()