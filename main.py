# WHAT'S MY PROFIT? - DEMO VERSION
# Kivy / Pydroid 3. No registration, login, free trial or payment screen.
# COGS = Starting Goods Value + Additional Goods Bought - Remaining Goods Value
# Total Sales (System) = COGS * (1 + Markup% / 100)
# Gross Profit = Total Sales - COGS
# Net Profit / Loss = Gross Profit - Other business expenses
# Data is saved locally in business_app_records.db.

import os
import sqlite3
from datetime import datetime, date, timedelta

from kivy.app import App
from kivy.lang import Builder
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.popup import Popup
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.animation import Animation
from kivy.clock import Clock
from kivy.metrics import dp, sp
from kivy.utils import get_color_from_hex
from kivy.core.window import Window

DB_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       "business_app_records.db")
DEMO_USERNAME = "__business_manager_demo__"
DEFAULT_MARKUP_PCT = 20.0


def amount(value, label, allow_blank_default=None):
    raw = str(value).replace(",", "").strip()
    if raw == "" and allow_blank_default is not None:
        return round(float(allow_blank_default), 2)
    try:
        number = float(raw or "0")
    except (TypeError, ValueError):
        raise ValueError(label + " must be a valid number.")
    if number < 0:
        raise ValueError(label + " cannot be negative.")
    return round(number, 2)


class Database:
    def __init__(self):
        self.create_tables()
        self.ensure_demo_profile()

    def connect(self):
        con = sqlite3.connect(DB_FILE)
        con.row_factory = sqlite3.Row
        return con

    def create_tables(self):
        with self.connect() as con:
            con.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT UNIQUE COLLATE NOCASE NOT NULL, business_name TEXT NOT NULL, salt BLOB NOT NULL, password_hash BLOB NOT NULL, plan TEXT, expires_at TEXT, created_at TEXT NOT NULL)")
            con.execute("CREATE TABLE IF NOT EXISTS records (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL, record_date TEXT NOT NULL, opening_stock REAL NOT NULL, purchases REAL NOT NULL, closing_stock REAL NOT NULL, sales REAL NOT NULL, expenses REAL NOT NULL, cogs REAL NOT NULL, gross_profit REAL NOT NULL, net_profit REAL NOT NULL, notes TEXT DEFAULT '', created_at TEXT NOT NULL, FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE)")
            con.execute("CREATE INDEX IF NOT EXISTS record_user_date ON records(user_id, record_date)")

    def ensure_demo_profile(self):
        with self.connect() as con:
            row = con.execute(
                "SELECT id FROM users WHERE username=?", (DEMO_USERNAME,)
            ).fetchone()
            if row:
                self.demo_id = row["id"]
                return
            cur = con.execute(
                "INSERT INTO users (username, business_name, salt, password_hash, plan, expires_at, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (DEMO_USERNAME, "My Business", b"demo", b"demo",
                 "demo", None, datetime.now().isoformat())
            )
            self.demo_id = cur.lastrowid

    def add_record(self, opening, purchases, closing, expenses, markup_pct, notes):
        opening = amount(opening, "Starting Goods Value")
        purchases = amount(purchases, "Additional Goods Bought")
        closing = amount(closing, "Remaining Goods Value")
        expenses = amount(expenses, "Other business expenses")
        markup_pct = amount(markup_pct, "Markup %", allow_blank_default=DEFAULT_MARKUP_PCT)
        cogs = round(opening + purchases - closing, 2)
        if cogs < 0:
            raise ValueError(
                "Remaining Goods Value cannot exceed Starting Goods Value plus Additional Goods Bought."
            )
        sales = round(cogs * (1.0 + markup_pct / 100.0), 2)
        gross = round(sales - cogs, 2)
        net = round(gross - expenses, 2)
        with self.connect() as con:
            cur = con.execute(
                "INSERT INTO records (user_id, record_date, opening_stock, purchases, closing_stock, sales, expenses, cogs, gross_profit, net_profit, notes, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (self.demo_id, date.today().isoformat(), opening, purchases,
                 closing, sales, expenses, cogs, gross, net, notes.strip(),
                 datetime.now().isoformat(timespec="seconds"))
            )
            return cur.lastrowid, sales, cogs, gross, net

    def records(self):
        with self.connect() as con:
            rows = con.execute(
                "SELECT * FROM records WHERE user_id=? ORDER BY record_date DESC, id DESC LIMIT 300",
                (self.demo_id,)
            ).fetchall()
        return [dict(row) for row in rows]

    def summary(self):
        today = date.today()
        week_start = (today - timedelta(days=today.weekday())).isoformat()
        month_start = today.replace(day=1).isoformat()
        year_start = today.replace(month=1, day=1).isoformat()
        with self.connect() as con:
            row = con.execute(
                "SELECT COUNT(*) AS count, COALESCE(SUM(sales),0) AS sales, COALESCE(SUM(net_profit),0) AS profit FROM records WHERE user_id=?",
                (self.demo_id,)
            ).fetchone()
            weekly_row = con.execute(
                "SELECT COALESCE(SUM(net_profit),0) AS net FROM records WHERE user_id=? AND record_date>=?",
                (self.demo_id, week_start)
            ).fetchone()
            monthly_row = con.execute(
                "SELECT COALESCE(SUM(net_profit),0) AS net FROM records WHERE user_id=? AND record_date>=?",
                (self.demo_id, month_start)
            ).fetchone()
            yearly_row = con.execute(
                "SELECT COALESCE(SUM(net_profit),0) AS net FROM records WHERE user_id=? AND record_date>=?",
                (self.demo_id, year_start)
            ).fetchone()
        data = dict(row)
        data["weekly_net"] = float(weekly_row["net"])
        data["monthly_net"] = float(monthly_row["net"])
        data["yearly_net"] = float(yearly_row["net"])
        return data


KV = r'''
<WelcomeScreen>:
    FloatLayout:
        canvas.before:
            Color:
                rgba: app.splash_bg
            Rectangle:
                pos: self.pos
                size: self.size

        Label:
            id: welcome_title
            text: "HOW MARKET???"
            font_size: sp(30)
            bold: True
            halign: "center"
            valign: "middle"
            size_hint: 0.9, None
            height: dp(160)
            text_size: self.width, None
            pos_hint: {"center_x": 0.5, "center_y": 0.52}
            color: app.accent_gold

        Button:
            text: "Skip >>"
            size_hint: None, None
            size: dp(85), dp(36)
            pos_hint: {"right": 0.96, "y": 0.03}
            background_normal: ""
            background_color: 0, 0, 0, 0
            color: 0.85, 0.95, 0.88, 0.8
            font_size: sp(13)
            on_release: root.finish_welcome()


<DashboardScreen>:
    BoxLayout:
        orientation: "vertical"
        padding: dp(12)
        spacing: dp(7)
        canvas.before:
            Color:
                rgba: app.bg_color
            Rectangle:
                pos: self.pos
                size: self.size

        BoxLayout:
            orientation: "vertical"
            size_hint_y: None
            height: dp(52)
            Label:
                text: "WHAT'S MY PROFIT?"
                font_size: sp(22)
                bold: True
                color: app.green
            Label:
                text: "Business record and profit tracker  |  DEMO"
                font_size: sp(11)
                color: app.muted

        GridLayout:
            cols: 2
            size_hint_y: None
            height: dp(86)
            spacing: dp(7)
            BoxLayout:
                orientation: "vertical"
                padding: dp(6)
                canvas.before:
                    Color:
                        rgba: 0.90, 0.96, 0.92, 1
                    RoundedRectangle:
                        pos: self.pos
                        size: self.size
                        radius: [dp(8)]
                Label:
                    text: "CUMULATIVE SALES"
                    color: app.muted
                    font_size: sp(10)
                Label:
                    id: total_sales
                    text: "₦0.00"
                    color: app.dark
                    bold: True
                    font_size: sp(17)
            BoxLayout:
                orientation: "vertical"
                padding: dp(6)
                canvas.before:
                    Color:
                        rgba: 0.90, 0.96, 0.92, 1
                    RoundedRectangle:
                        pos: self.pos
                        size: self.size
                        radius: [dp(8)]
                Label:
                    text: "CUMULATIVE NET"
                    color: app.muted
                    font_size: sp(10)
                Label:
                    id: total_profit
                    text: "₦0.00"
                    color: app.green
                    bold: True
                    font_size: sp(17)

        GridLayout:
            cols: 3
            size_hint_y: None
            height: dp(66)
            spacing: dp(6)
            BoxLayout:
                orientation: "vertical"
                padding: dp(5)
                canvas.before:
                    Color:
                        rgba: 0.93, 0.96, 0.94, 1
                    RoundedRectangle:
                        pos: self.pos
                        size: self.size
                        radius: [dp(7)]
                Label:
                    text: "WEEKLY"
                    color: app.muted
                    font_size: sp(9)
                    bold: True
                Label:
                    id: weekly_net
                    text: "₦200.00"
                    color: app.green
                    bold: True
                    font_size: sp(11.5)
            BoxLayout:
                orientation: "vertical"
                padding: dp(5)
                canvas.before:
                    Color:
                        rgba: 0.93, 0.96, 0.94, 1
                    RoundedRectangle:
                        pos: self.pos
                        size: self.size
                        radius: [dp(7)]
                Label:
                    text: "MONTHLY"
                    color: app.muted
                    font_size: sp(9)
                    bold: True
                Label:
                    id: monthly_net
                    text: "₦800.00"
                    color: app.green
                    bold: True
                    font_size: sp(11.5)
            BoxLayout:
                orientation: "vertical"
                padding: dp(5)
                canvas.before:
                    Color:
                        rgba: 0.93, 0.96, 0.94, 1
                    RoundedRectangle:
                        pos: self.pos
                        size: self.size
                        radius: [dp(7)]
                Label:
                    text: "YEARLY"
                    color: app.muted
                    font_size: sp(9)
                    bold: True
                Label:
                    id: yearly_net
                    text: "₦6,000.00"
                    color: app.green
                    bold: True
                    font_size: sp(11.5)

        Label:
            text: "ENTER BUSINESS FIGURES"
            size_hint_y: None
            height: dp(22)
            color: app.dark
            bold: True
            halign: "left"
            font_size: sp(12)
            text_size: self.size

        ScrollView:
            do_scroll_x: False
            GridLayout:
                cols: 1
                spacing: dp(7)
                size_hint_y: None
                height: self.minimum_height
                TextInput:
                    id: opening
                    hint_text: "Starting Goods Value (₦)"
                    input_filter: "float"
                    input_type: "number"
                    multiline: False
                    size_hint_y: None
                    height: dp(46)
                TextInput:
                    id: purchases
                    hint_text: "Additional Goods Bought (₦)"
                    input_filter: "float"
                    input_type: "number"
                    multiline: False
                    size_hint_y: None
                    height: dp(46)
                TextInput:
                    id: closing
                    hint_text: "Remaining Goods Value (₦)"
                    input_filter: "float"
                    input_type: "number"
                    multiline: False
                    size_hint_y: None
                    height: dp(46)
                TextInput:
                    id: expenses
                    hint_text: "Other business expenses (₦)"
                    input_filter: "float"
                    input_type: "number"
                    multiline: False
                    size_hint_y: None
                    height: dp(46)
                TextInput:
                    id: markup
                    hint_text: "Markup % (optional, default 20%)"
                    input_filter: "float"
                    input_type: "number"
                    multiline: False
                    size_hint_y: None
                    height: dp(46)
                # Dedicated Total Sales column/box provided by the system
                BoxLayout:
                    orientation: "horizontal"
                    padding: [dp(10), dp(4)]
                    size_hint_y: None
                    height: dp(46)
                    canvas.before:
                        Color:
                            rgba: 0.86, 0.93, 0.99, 1
                        RoundedRectangle:
                            pos: self.pos
                            size: self.size
                            radius: [dp(6)]
                    Label:
                        text: "Total Sales (System):"
                        color: app.dark
                        bold: True
                        font_size: sp(12)
                        halign: "left"
                        valign: "middle"
                        text_size: self.size
                    Label:
                        id: computed_total_sales
                        text: "₦0.00"
                        color: app.blue
                        bold: True
                        font_size: sp(14)
                        halign: "right"
                        valign: "middle"
                        text_size: self.size
                TextInput:
                    id: notes
                    hint_text: "Notes (optional)"
                    multiline: True
                    size_hint_y: None
                    height: dp(60)

        Label:
            id: result
            text: "Enter figures, then tap Calculate Profit."
            size_hint_y: None
            height: dp(86)
            text_size: self.width, self.height
            halign: "left"
            valign: "middle"
            color: app.dark
            font_size: sp(12)

        GridLayout:
            cols: 2
            size_hint_y: None
            height: dp(47)
            spacing: dp(7)
            Button:
                text: "Calculate Profit"
                background_normal: ""
                background_color: app.green
                on_release: app.calculate()
            Button:
                text: "Save Record"
                background_normal: ""
                background_color: app.blue
                on_release: app.save_record()

        Button:
            text: "View Business History"
            size_hint_y: None
            height: dp(43)
            background_normal: ""
            background_color: app.dark
            on_release: app.show_history()


<HistoryScreen>:
    BoxLayout:
        orientation: "vertical"
        padding: dp(12)
        spacing: dp(8)
        Label:
            text: "BUSINESS HISTORY"
            size_hint_y: None
            height: dp(42)
            font_size: sp(20)
            bold: True
            color: app.green
        ScrollView:
            Label:
                id: history
                text: "No records saved yet."
                size_hint_y: None
                height: max(self.texture_size[1] + dp(20), self.parent.height if self.parent else dp(100))
                text_size: self.width, None
                halign: "left"
                valign: "top"
                color: app.dark
        Button:
            text: "Back to Dashboard"
            size_hint_y: None
            height: dp(45)
            background_normal: ""
            background_color: app.green
            on_release: app.back_to_dashboard()
'''


class WelcomeScreen(Screen):
    SLIDES = [
        ("HOW MARKET???", 30, 35, (1.0, 0.86, 0.35, 1), 2.6, True),
        ("No de sell blind, know wetin you gain", 23, 25, (0.88, 0.99, 0.91, 1), 2.2, True),
        ("Everyday Calculate Your Profit", 20, 22, (1.0, 1.0, 1.0, 1), 2.2, True),
        ("OYA, MAKE WE RUN AM!!!", 27, 30, (1.0, 0.86, 0.35, 1), 1.8, True),
    ]

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.index = 0
        self._timer = None
        self._finished = False
        self._base_pos_hint = None

    def on_enter(self):
        self.index = 0
        self._finished = False
        lbl = self.ids.welcome_title
        if self._base_pos_hint is None:
            self._base_pos_hint = dict(lbl.pos_hint)
        self._show_current()

    def _show_current(self):
        if self._finished:
            return
        if self.index >= len(self.SLIDES):
            self.finish_welcome()
            return

        lbl = self.ids.welcome_title
        Animation.cancel_all(lbl)
        if self._timer:
            self._timer.cancel()

        text, base_sp, peak_sp, color, hold_time, pulse = self.SLIDES[self.index]
        center_x = self._base_pos_hint.get("center_x", 0.5)
        center_y = self._base_pos_hint.get("center_y", 0.52)

        lbl.text = text
        lbl.font_size = sp(base_sp)
        lbl.color = color
        lbl.opacity = 0
        lbl.pos_hint = {"center_x": center_x, "center_y": center_y - 0.08}

        # 1. Entrance: Float in (slide up + fade in)
        float_in = Animation(
            pos_hint={"center_x": center_x, "center_y": center_y},
            opacity=1,
            duration=0.5,
            t="out_cubic",
        )

        # 2. Emphasis: Pulse
        pulse_anim = (
            Animation(font_size=sp(peak_sp), duration=0.25, t="out_quad")
            + Animation(font_size=sp(base_sp), duration=0.25, t="in_quad")
            + Animation(font_size=sp(peak_sp - 1), duration=0.25, t="out_quad")
            + Animation(font_size=sp(base_sp), duration=0.25, t="in_quad")
        )

        def start_fly_out(*_):
            if self._finished:
                return
            # 3. Exit: Fly out (slide up + fade out)
            is_last = (self.index >= len(self.SLIDES) - 1)
            fly_out = Animation(
                pos_hint={"center_x": center_x, "center_y": center_y + 0.14},
                opacity=0,
                duration=0.45,
                t="in_cubic",
            )
            if is_last:
                fly_out.bind(on_complete=lambda *_: self.finish_welcome())
            else:
                fly_out.bind(on_complete=lambda *_: self._advance_slide())
            fly_out.start(lbl)

        def on_float_in_done(*_):
            if self._finished:
                return
            if pulse:
                pulse_anim.start(lbl)
            self._timer = Clock.schedule_once(start_fly_out, hold_time)

        float_in.bind(on_complete=on_float_in_done)
        float_in.start(lbl)

    def _advance_slide(self):
        if self._finished:
            return
        self.index += 1
        self._show_current()

    def finish_welcome(self, *args):
        if self._finished:
            return
        self._finished = True
        if self._timer:
            self._timer.cancel()
        lbl = self.ids.welcome_title
        Animation.cancel_all(lbl)
        if self._base_pos_hint is not None:
            lbl.pos_hint = dict(self._base_pos_hint)
        lbl.opacity = 1
        self.manager.current = "dashboard"


class DashboardScreen(Screen):
    pass


class HistoryScreen(Screen):
    pass


class BusinessApp(App):
    splash_bg = get_color_from_hex("#0E542E")
    accent_gold = get_color_from_hex("#FFDC59")
    green = get_color_from_hex("#168447")
    blue = get_color_from_hex("#2463A6")
    dark = get_color_from_hex("#26332B")
    muted = get_color_from_hex("#66736A")
    bg_color = get_color_from_hex("#F4F8F4")

    def build(self):
        Window.softinput_mode = "below_target"
        self.db = Database()
        Builder.load_string(KV)
        sm = ScreenManager()
        sm.add_widget(WelcomeScreen(name="welcome"))
        sm.add_widget(DashboardScreen(name="dashboard"))
        sm.add_widget(HistoryScreen(name="history"))
        self.refresh_summary(sm)
        return sm

    def popup(self, title, message):
        box = BoxLayout(orientation="vertical", padding=dp(12), spacing=dp(10))
        label = Label(text=str(message), halign="center", valign="middle")
        label.bind(size=lambda obj, size: setattr(obj, "text_size", size))
        box.add_widget(label)
        btn = Button(text="OK", size_hint_y=None, height=dp(44))
        box.add_widget(btn)
        pop = Popup(title=title, content=box, size_hint=(0.88, 0.42))
        btn.bind(on_release=pop.dismiss)
        pop.open()

    def figures(self):
        s = self.root.get_screen("dashboard")
        opening = amount(s.ids.opening.text, "Starting Goods Value")
        purchases = amount(s.ids.purchases.text, "Additional Goods Bought")
        closing = amount(s.ids.closing.text, "Remaining Goods Value")
        expenses = amount(s.ids.expenses.text, "Other business expenses")
        markup_pct = amount(s.ids.markup.text, "Markup %", allow_blank_default=DEFAULT_MARKUP_PCT)
        cogs = round(opening + purchases - closing, 2)
        if cogs < 0:
            raise ValueError(
                "Remaining Goods Value cannot exceed Starting Goods Value plus Additional Goods Bought."
            )
        sales = round(cogs * (1.0 + markup_pct / 100.0), 2)
        gross = round(sales - cogs, 2)
        net = round(gross - expenses, 2)
        return sales, cogs, gross, net, expenses, markup_pct

    def _outcome_lines(self, net):
        if net < 0:
            return (
                "Status: YOU ARE MAKING A LOSS",
                "Net Loss: ₦{:,.2f}".format(abs(net))
            )
        if net > 0:
            return (
                "Status: YOU ARE MAKING A PROFIT (NO LOSS)",
                "Net Profit: ₦{:,.2f}".format(net)
            )
        return (
            "Status: BREAK EVEN (NO PROFIT, NO LOSS)",
            "Net Loss: ₦0.00"
        )

    def _format_period_net(self, val):
        if val < 0:
            return "-₦{:,.2f}".format(abs(val))
        return "₦{:,.2f}".format(val)

    def calculate(self):
        s = self.root.get_screen("dashboard")
        try:
            sales, cogs, gross, net, expenses, markup_pct = self.figures()
            s.ids.computed_total_sales.text = "₦{:,.2f}".format(sales)
            status_line, net_line = self._outcome_lines(net)
            s.ids.result.text = (
                "This is your Total Sales: ₦{:,.2f} (at {:.1f}% markup)\n"
                "Expenses: ₦{:,.2f} | {}\n{}"
            ).format(sales, markup_pct, expenses, status_line, net_line)
        except Exception as e:
            self.popup("Check your figures", str(e))

    def save_record(self):
        s = self.root.get_screen("dashboard")
        try:
            self.figures()
            rid, sales, cogs, gross, net = self.db.add_record(
                s.ids.opening.text, s.ids.purchases.text, s.ids.closing.text,
                s.ids.expenses.text, s.ids.markup.text, s.ids.notes.text
            )
            s.ids.computed_total_sales.text = "₦{:,.2f}".format(sales)
            expenses = amount(s.ids.expenses.text, "Other business expenses")
            status_line, net_line = self._outcome_lines(net)
            s.ids.result.text = (
                "RECORD SAVED #{} | This is your Total Sales: ₦{:,.2f}\n"
                "Expenses: ₦{:,.2f} | {}\n{}"
            ).format(rid, sales, expenses, status_line, net_line)
            self.refresh_summary()
            self.popup("Saved", "Your business record has been saved on this device.")
        except Exception as e:
            self.popup("Could not save record", str(e))

    def refresh_summary(self, manager=None):
        manager = manager or self.root
        summary = self.db.summary()
        s = manager.get_screen("dashboard")
        s.ids.total_sales.text = "₦{:,.2f}".format(summary["sales"])
        s.ids.total_profit.text = "₦{:,.2f}".format(summary["profit"])
        s.ids.weekly_net.text = self._format_period_net(summary["weekly_net"])
        s.ids.monthly_net.text = self._format_period_net(summary["monthly_net"])
        s.ids.yearly_net.text = self._format_period_net(summary["yearly_net"])

    def show_history(self):
        rows = self.db.records()
        if not rows:
            result = "No records saved yet."
        else:
            sections = []
            for r in rows:
                net = r["net_profit"]
                status_line, net_line = self._outcome_lines(net)
                sections.append(
                    "{} | Record #{}\nThis is your Total Sales: ₦{:,.2f}\n"
                    "Starting Goods Value: ₦{:,.2f}\nAdditional Goods Bought: ₦{:,.2f}\n"
                    "Remaining Goods Value: ₦{:,.2f}\nOther business expenses: ₦{:,.2f}\n"
                    "{}\n{}\nNotes: {}\n------------------------------".format(
                        r["record_date"], r["id"], r["sales"],
                        r["opening_stock"], r["purchases"], r["closing_stock"],
                        r["expenses"], status_line, net_line, r["notes"] or "-"
                    )
                )
            result = "\n\n".join(sections)
        self.root.get_screen("history").ids.history.text = result
        self.root.current = "history"

    def back_to_dashboard(self):
        self.refresh_summary()
        self.root.current = "dashboard"


if __name__ == "__main__":
    BusinessApp().run()
