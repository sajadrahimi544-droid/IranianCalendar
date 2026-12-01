
import os
import json
import jdatetime
import arabic_reshaper
from bidi.algorithm import get_display

from kivy.app import App
from kivy.core.window import Window
from kivy.core.text import LabelBase
from kivy.utils import get_color_from_hex
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.button import Button


# -------------------------
# تنظیمات ظاهری
# -------------------------

BG = "#080F1E"
PANEL = "#111D32"
BLUE = "#168BFF"
WHITE = "#FFFFFF"
GRAY = "#9AAAC0"
RED = "#FF647C"
GREEN = "#087F70"

Window.clearcolor = get_color_from_hex(BG)
Window.size = (420, 780)

FONT = r"C:\Windows\Fonts\tahoma.ttf"
LabelBase.register(name="Persian", fn_regular=FONT)


def fa(text):
    return get_display(arabic_reshaper.reshape(str(text)))


def digits(number):
    return str(number).translate(
        str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")
    )


MONTHS = [
    "فروردین", "اردیبهشت", "خرداد",
    "تیر", "مرداد", "شهریور",
    "مهر", "آبان", "آذر",
    "دی", "بهمن", "اسفند"
]

WEEKDAYS = [
    "شنبه", "یکشنبه", "دوشنبه",
    "سه شنبه", "چهارشنبه", "پنجشنبه", "جمعه"
]


class CalendarApp(App):

    # -------------------------
    # خواندن مناسبت ها
    # -------------------------

    def load_events(self):

        self.events_by_date = {}
        self.holidays = set()
        self.holiday_names = {}

        folder = os.path.dirname(os.path.abspath(__file__))

        files = [
            ("events.json", False),
            ("holidays.json", True)
        ]

        important_categories = {
            "national", "cultural", "observance"
        }

        for filename, holiday_file in files:

            path = os.path.join(folder, filename)

            try:
                with open(path, "r", encoding="utf-8") as file:
                    data = json.load(file)

                items = data.get("items", [])

                for item in items:

                    date = str(item.get("date", "")).split("T")[0]

                    title_data = item.get("title", {})
                    if isinstance(title_data, dict):
                        title = title_data.get("fa", "")
                    else:
                        title = str(title_data)

                    categories = item.get("categories", [])
                    if not isinstance(categories, list):
                        categories = []

                    if not date or not title:
                        continue

                    if holiday_file:

                        if item.get("isHoliday"):
                            self.holidays.add(date)

                            self.holiday_names.setdefault(
                                date, []
                            ).append(title)

                    else:

                        if set(categories).intersection(
                            important_categories
                        ):
                            self.events_by_date.setdefault(
                                date, []
                            ).append(title)

                print(filename, "با موفقیت خوانده شد.")

            except FileNotFoundError:
                print("فایل پیدا نشد:", filename)

            except Exception as error:
                print("خطا در خواندن", filename, error)

    # -------------------------
    # ساخت برنامه
    # -------------------------

    def build(self):

        self.today = jdatetime.date.today()

        self.year = self.today.year
        self.month = self.today.month
        self.selected_day = self.today.day

        self.load_events()

        self.root = BoxLayout(
            orientation="vertical",
            padding=12,
            spacing=8
        )

        self.add_label("تقویم ایرانی", 30, BLUE, 45)
        self.add_label("تقویم هوشمند شمسی", 14, GRAY, 25)

        # کارت تاریخ امروز

        self.today_card = BoxLayout(
            orientation="vertical",
            size_hint_y=None,
            height=82,
            padding=8,
            spacing=3
        )

        self.today_text = Label(
            text=fa("امروز"),
            font_name="Persian",
            font_size=14,
            color=get_color_from_hex(GRAY)
        )

        self.today_date = Label(
            text="",
            font_name="Persian",
            font_size=23,
            bold=True,
            color=get_color_from_hex(WHITE)
        )

        self.today_card.add_widget(self.today_text)
        self.today_card.add_widget(self.today_date)
        self.root.add_widget(self.today_card)

        # کنترل ماه

        navigation = BoxLayout(
            size_hint_y=None,
            height=48,
            spacing=8
        )

        previous = self.make_button("❮", BLUE, 18)
        previous.bind(on_release=self.previous_month)

        self.month_title = Label(
            font_name="Persian",
            font_size=20,
            color=get_color_from_hex(WHITE)
        )

        following = self.make_button("❯", BLUE, 18)
        following.bind(on_release=self.next_month)

        navigation.add_widget(previous)
        navigation.add_widget(self.month_title)
        navigation.add_widget(following)

        self.root.add_widget(navigation)

        # جدول تقویم

        self.calendar_grid = GridLayout(
            cols=7,
            spacing=4,
            size_hint_y=None,
            height=310
        )

        self.root.add_widget(self.calendar_grid)

        # راهنمای رنگ ها

        legend = BoxLayout(
            size_hint_y=None,
            height=28,
            spacing=8
        )

        legend.add_widget(
            self.small_label("● تعطیل رسمی", RED)
        )

        legend.add_widget(
            self.small_label("● مناسبت", BLUE)
        )

        legend.add_widget(
            self.small_label("● جمعه", RED)
        )

        self.root.add_widget(legend)

        # تاریخ انتخاب شده

        self.selected_text = Label(
            text="",
            font_name="Persian",
            font_size=16,
            color=get_color_from_hex(BLUE),
            size_hint_y=None,
            height=35
        )

        self.root.add_widget(self.selected_text)

        # توضیحات مناسبت

        self.event_text = Label(
            text="",
            font_name="Persian",
            font_size=13,
            color=get_color_from_hex(WHITE),
            size_hint_y=None,
            height=85,
            halign="center",
            valign="middle"
        )

        self.event_text.bind(
            size=lambda instance, value:
            setattr(instance, "text_size", value)
        )

        self.root.add_widget(self.event_text)

        # دکمه بازگشت به امروز

        today_button = self.make_button(
            "بازگشت به امروز",
            BLUE,
            16
        )

        today_button.size_hint_y = None
        today_button.height = 45

        today_button.bind(on_release=self.go_today)

        self.root.add_widget(today_button)

        self.update_calendar()

        return self.root

    # -------------------------
    # ابزارهای ساخت رابط کاربری
    # -------------------------

    def add_label(self, text, size, color, height):

        label = Label(
            text=fa(text),
            font_name="Persian",
            font_size=size,
            color=get_color_from_hex(color),
            size_hint_y=None,
            height=height
        )

        self.root.add_widget(label)

    def small_label(self, text, color):

        return Label(
            text=fa(text),
            font_name="Persian",
            font_size=10,
            color=get_color_from_hex(color)
        )

    def make_button(self, text, color, size):

        return Button(
            text=fa(text),
            font_name="Persian",
            font_size=size,
            background_normal="",
            background_color=get_color_from_hex(color),
            color=get_color_from_hex(WHITE)
        )

    # -------------------------
    # تاریخ شمسی
    # -------------------------

    def get_date_key(self, day):

        return f"{self.year}-{self.month:02d}-{day:02d}"

    def get_month_days(self):

        if self.month <= 6:
            return 31

        elif self.month <= 11:
            return 30

        else:
            next_year = jdatetime.date(
                self.year + 1, 1, 1
            )

            current_month = jdatetime.date(
                self.year, 12, 1
            )

            return (next_year - current_month).days

    # -------------------------
    # به روزرسانی تقویم
    # -------------------------

    def update_calendar(self):

        self.month_title.text = fa(
            f"{MONTHS[self.month - 1]} {digits(self.year)}"
        )

        self.today_date.text = fa(
            f"{digits(self.today.day)} "
            f"{MONTHS[self.today.month - 1]} "
            f"{digits(self.today.year)}"
        )

        self.calendar_grid.clear_widgets()

        # نام روزهای هفته

        for weekday in WEEKDAYS:

            self.calendar_grid.add_widget(
                Label(
                    text=fa(weekday),
                    font_name="Persian",
                    font_size=10,
                    color=get_color_from_hex(BLUE)
                )
            )

        days = self.get_month_days()

        first_day = jdatetime.date(
            self.year, self.month, 1
        )

        # در jdatetime شنبه برابر صفر است
        offset = first_day.weekday()

        # خانه های خالی قبل از روز اول

        for _ in range(offset):
            self.calendar_grid.add_widget(
                Label(text="")
            )

        # ساخت دکمه های روزها

        for day in range(1, days + 1):

            date_key = self.get_date_key(day)

            is_friday = (
                (offset + day - 1) % 7 == 6
            )

            is_holiday = date_key in self.holidays

            has_event = (
                date_key in self.events_by_date
            )

            is_today = (
                self.year == self.today.year
                and self.month == self.today.month
                and day == self.today.day
            )

            is_selected = day == self.selected_day

            if is_holiday or is_friday:
                color = RED

            elif is_selected:
                color = BLUE

            elif is_today:
                color = GREEN

            else:
                color = PANEL

            day_text = digits(day)

            if has_event:
                day_text += "\n•"

            button = self.make_button(
                day_text,
                color,
                15
            )

            button.bind(
                on_release=lambda instance, d=day:
                self.select_day(d)
            )

            self.calendar_grid.add_widget(button)

        self.update_selected_text()

    # -------------------------
    # انتخاب روز
    # -------------------------

    def select_day(self, day):

        self.selected_day = day
        self.update_calendar()

    # -------------------------
    # نمایش اطلاعات روز انتخاب شده
    # -------------------------

    def update_selected_text(self):

        date_key = self.get_date_key(
            self.selected_day
        )

        self.selected_text.text = fa(
            f"{digits(self.selected_day)} "
            f"{MONTHS[self.month - 1]} "
            f"{digits(self.year)}"
        )

        messages = []

        events = self.events_by_date.get(
            date_key, []
        )

        for event in events:
            messages.append(event)

        holiday_names = self.holiday_names.get(
            date_key, []
        )

        for holiday in holiday_names:
            messages.append(holiday)

        selected_date = jdatetime.date(
            self.year,
            self.month,
            self.selected_day
        )

        if selected_date.weekday() == 6:
            messages.append("تعطیلی هفتگی جمعه")

        if messages:

            self.event_text.text = fa(
                "\n".join(messages)
            )

        else:

            self.event_text.text = fa(
                "برای این روز مناسبتی ثبت نشده است."
            )

    # -------------------------
    # ماه قبل
    # -------------------------

    def previous_month(self, instance):

        self.month -= 1

        if self.month == 0:
            self.month = 12
            self.year -= 1

        self.selected_day = 1

        self.update_calendar()

    # -------------------------
    # ماه بعد
    # -------------------------

    def next_month(self, instance):

        self.month += 1

        if self.month == 13:
            self.month = 1
            self.year += 1

        self.selected_day = 1

        self.update_calendar()

    # -------------------------
    # بازگشت به امروز
    # -------------------------

    def go_today(self, instance):

        self.year = self.today.year
        self.month = self.today.month
        self.selected_day = self.today.day

        self.update_calendar()


if __name__ == "__main__":
    CalendarApp().run()
