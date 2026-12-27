"""Инфографика досье "Воздухан". Нужен только matplotlib.

Как пользоваться: заполни словарь по образцу DEMO и вызови render(data, "dossier.png").
Нет данных - ставь None, цифры не придумывай.
story=True - карточка для сторис: без имени, города, денег, опыта и находок.
"""
import textwrap

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyBboxPatch, Rectangle

INK, GREY, LINE, PAPER, CARD = "#111111", "#7A7A7A", "#DDDDDD", "#F4F3EF", "#FFFFFF"
GREEN, YELLOW, ORANGE, RED = "#2F9E5B", "#E3B341", "#E07B39", "#C9433B"
ZONES = [(0, 20, "скала"), (20, 40, "слегка надут"), (40, 60, "с примесью"), (60, 80, "воздухан"), (80, 100, "дирижабль")]
ZONE_COLORS = [GREEN, "#8DBB5A", YELLOW, ORANGE, RED]
STATUS = {"ok": GREEN, "words": YELLOW, "conflict": RED}

DEMO = {  # выдуманный человек
    "name": "Марк, 32", "city": "Тбилиси", "date": "27.12.2026",
    "verdict": "Прибедняется",
    "summary": "Говорит \"занимаюсь сайтами\". На деле агентство на 30 человек с клиентами в США.",
    "index": 12, "caliber": 70, "perspective": 75, "stability": 55, "risk": 40,
    "layout": "Сильная позиция",
    "money": "$8-20 тыс.", "money_note": "в месяц, оценка",
    "color": "Белый", "ethics": "Полезное", "niche": "Растёт", "safety": "Тревог не нашёл",
    "story_text": "Скромный рассказ, крепкое дело.",  # без деталей, по которым его узнают
    "experience": [  # от старого к новому, до 5; ok / words / conflict
        ("2016", "Верстальщик", "ok"), ("2018", "SEO в найме", "ok"),
        ("2021", "Своя студия, закрыл", "words"), ("2023", "Агентство гео", "ok")],
    "good": "Клиенты подтверждают работу, команда растёт третий год.",
    "bad": "Половина выручки держится на одном клиенте.",
}


def _num(v):
    """Оценка 0-100 или None. Чужие значения - ошибка, а не кривой график."""
    if v is None:
        return None
    v = float(v)
    if not 0 <= v <= 100:
        raise ValueError(f"оценка должна быть от 0 до 100, а не {v}")
    return v


def _wrap(text, width, lines):
    out = textwrap.wrap(str(text or "не найдено"), width) or [""]
    if len(out) > lines:
        out = out[:lines]
        out[-1] = out[-1][: width - 1].rstrip(" ,.") + "…"
    return "\n".join(out)


def render(d, path="dossier.png", story=False):
    height = 1350 if story else 1920
    fig = plt.figure(figsize=(10.8, height / 100), dpi=100, facecolor=PAPER)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 1080)
    ax.set_ylim(height, 0)
    ax.axis("off")

    def text(x, y, s, size=20, color=INK, weight="normal", ha="left", va="center"):
        if va == "center" and "\n" not in str(s):  # ровная строка независимо от букв с хвостами
            y, va = y + size * 0.5, "baseline"
        ax.text(x, y, s, fontsize=size, color=color, fontweight=weight, ha=ha, va=va,
                family="DejaVu Sans", linespacing=1.35)

    def card(x, y, w, h, color=CARD):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=26", fc=color, ec="none"))

    # шапка
    text(60, 78, "ДОСЬЕ" if not story else "ИНДЕКС ВОЗДУХАНСТВА", 17, GREY, "bold")
    if not story:
        text(1020, 78, d.get("date", ""), 17, GREY, ha="right")
        text(60, 142, _wrap(f'{d.get("name", "")} · {d.get("city", "")}', 34, 1), 28, weight="bold")
    text(60, 222 if not story else 170, _wrap(d.get("verdict"), 24, 1), 42, weight="bold")
    lead = d.get("story_text") if story else d.get("summary")
    if lead:
        text(60, 278 if not story else 240, _wrap(lead, 58, 2), 19, GREY, va="top")

    # индекс
    card(40, 370, 1000, 270)
    idx = _num(d.get("index"))
    text(80, 420, "Индекс воздуханства", 20, weight="bold")
    text(1000, 432, "нет данных" if idx is None else f"{idx:.0f}", 24 if idx is None else 46, weight="bold", ha="right")
    x0, w = 80, 920
    for (a, b, label), c in zip(ZONES, ZONE_COLORS):
        ax.add_patch(Rectangle((x0 + w * a / 100, 520), w * (b - a) / 100 - 5, 34, fc=c, ec="none"))
        text(x0 + w * (a + b) / 200, 592, label, 14.5, GREY, ha="center")
    if idx is not None:
        cx = x0 + w * idx / 100
        ax.add_patch(Circle((cx, 537), 27, fc=INK, ec=CARD, lw=5, zorder=5))

    # шкалы
    card(40, 665, 490, 430)
    for i, (key, label, bad_high) in enumerate([("caliber", "Калибр", False), ("perspective", "Перспектива", False),
                                                ("stability", "Стабильность", False), ("risk", "Риск", True)]):
        y, v = 720 + i * 96, _num(d.get(key))
        text(80, y, label, 19, weight="bold")
        text(490, y, "нет данных" if v is None else f"{v:.0f}", 15 if v is None else 21, GREY if v is None else INK, "bold", ha="right")
        ax.add_patch(Rectangle((80, y + 28), 410, 16, fc=LINE, ec="none"))
        if v:
            q = 100 - v if bad_high else v
            ax.add_patch(Rectangle((80, y + 28), 4.1 * v, 16, fc=GREEN if q >= 60 else YELLOW if q >= 35 else RED, ec="none"))

    # расклад
    card(550, 665, 490, 430)
    text(590, 715, "Расклад", 20, weight="bold")
    qx, qy, qw, qh = 590, 750, 410, 250
    ax.add_patch(Rectangle((qx, qy), qw, qh, fc="#FAFAF8", ec=LINE, lw=2))
    ax.plot([qx + qw / 2] * 2, [qy, qy + qh], color=LINE, lw=2)
    ax.plot([qx, qx + qw], [qy + qh * 0.4] * 2, color=LINE, lw=2)
    for fx, fy, s in [(0.25, 0.12, "сильная\nпозиция"), (0.75, 0.12, "большая\nставка"),
                      (0.25, 0.86, "немного,\nно спокойно"), (0.75, 0.86, "риск\nбез выигрыша")]:
        text(qx + qw * fx, qy + qh * fy, s, 13, GREY, ha="center")
    text(qx + qw / 2, qy + qh + 22, "риск →", 13.5, GREY, ha="center")
    r, p = _num(d.get("risk")), _num(d.get("perspective"))
    if r is not None and p is not None:
        ax.add_patch(Circle((qx + qw * r / 100, qy + qh * (1 - p / 100)), 17, fc=INK, ec=CARD, lw=4, zorder=5))
    text(795, 1058, _wrap(d.get("layout") or "не хватает данных", 26, 1), 19, weight="bold", ha="center")

    # плашки
    for i, (label, key) in enumerate([("Бизнес", "color"), ("Этичность", "ethics"), ("Ниша", "niche"), ("Безопасность", "safety")]):
        x = 40 + i * 252
        card(x, 1120, 244, 130)
        text(x + 122, 1146, label, 15, GREY, ha="center")
        text(x + 122, 1203, _wrap(d.get(key) or "Не ясно", 13, 2), 17, weight="bold", ha="center")

    if story:
        text(540, 1302, "Только открытые данные. Оценка дела, а не человека.", 13, GREY, ha="center")
        fig.savefig(path, facecolor=PAPER)
        plt.close(fig)
        return path

    # деньги
    card(40, 1275, 1000, 120, INK)
    text(80, 1335, "Деньги", 21, CARD, "bold")
    text(1000, 1320, _wrap(d.get("money") or "не найдено", 24, 1), 30, CARD, "bold", ha="right")
    text(1000, 1366, d.get("money_note") or "", 15, "#BBBBBB", ha="right")

    # опыт
    card(40, 1420, 1000, 210)
    text(80, 1460, "Опыт", 20, weight="bold")
    for x, c, s in [(560, GREEN, "проверено"), (720, YELLOW, "с его слов"), (880, RED, "расходится")]:
        ax.add_patch(Circle((x, 1460), 8, fc=c, ec="none"))
        text(x + 16, 1460, s, 13, GREY)
    jobs = (d.get("experience") or [])[-5:]
    if jobs:
        step = 920 / len(jobs)
        ax.plot([80 + step / 2, 1000 - step / 2], [1532] * 2, color=LINE, lw=5, zorder=1)
        for i, (year, what, status) in enumerate(jobs):
            cx = 80 + step * (i + 0.5)
            ax.add_patch(Circle((cx, 1532), 14, fc=STATUS[status], ec=CARD, lw=3, zorder=3))
            text(cx, 1502, str(year), 15, weight="bold", ha="center")
            text(cx, 1556, _wrap(what, int(step / 12), 2), 14, ha="center", va="top")
    else:
        text(80, 1540, "не найдено", 18, GREY)

    # хорошо / плохо
    y, h = 1655, 215
    for x, label, key, c in [(40, "Хорошо", "good", GREEN), (550, "Плохо", "bad", RED)]:
        card(x, y, 490, h)
        ax.add_patch(Circle((x + 48, y + 44), 11, fc=c, ec="none"))
        text(x + 72, y + 44, label, 20, weight="bold")
        text(x + 38, y + 82, _wrap(d.get(key), 32, 4), 17, va="top")
    text(540, 1895, "Только открытые данные. Оценка дела, а не человека.", 13, GREY, ha="center")

    fig.savefig(path, facecolor=PAPER)
    plt.close(fig)
    return path


if __name__ == "__main__":
    render(DEMO, "example.png")
    render(DEMO, "example-story.png", story=True)
    render({"name": "Дима", "city": "Москва", "verdict": "Недостаточно данных"}, "example-empty.png")
    try:
        render({**DEMO, "risk": 140}, "bad.png")
    except ValueError:
        print("ok")
    else:
        raise SystemExit("оценка вне шкалы не поймана")
