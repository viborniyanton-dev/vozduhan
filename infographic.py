"""Инфографика досье "Воздухан" в стиле жидкого стекла. Нужны Pillow и numpy.

Как пользоваться: заполни словарь по образцу DEMO и вызови render(data, "dossier.png").
Нет данных - ставь None, цифры не придумывай.
story=True - карточка для сторис: без имени, города, денег, опыта и находок.
Шрифты Onest-500.ttf и Onest-600.ttf лежат рядом; без них возьмётся системный.
"""
import os

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont

S = 2  # рисуем вдвое крупнее, чтобы на телефоне было резко
INK, SOFT, FAINT = (11, 11, 13), (107, 107, 115), (160, 160, 168)
GREEN, RED = (29, 183, 173), (248, 82, 67)
NAMES = ["скала", "крепкий", "есть воздух", "воздухан", "воздуханыч"]

DEMO = {  # выдуманный человек
    "name": "Марк, 32", "city": "Тбилиси",
    "verdict": "Прибедняется",
    "summary": "Говорит \"занимаюсь сайтами\". На деле агентство на 30 человек с клиентами в США.",
    "story_text": "Скромный рассказ, крепкое дело.",  # без деталей, по которым его узнают
    "index": 12, "caliber": 70, "perspective": 75, "stability": 55, "risk": 40,
    "layout": "Сильная позиция",
    "money": "$8-20 тыс.", "money_note": "в месяц, оценка",
    "color": "Белый", "ethics": "Полезное", "niche": "Растёт", "safety": "Тревог нет",
    "experience": [  # от старого к новому, до 4; ok / words / conflict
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


def _font(size, bold=False):
    here = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else "."
    name = "Onest-600.ttf" if bold else "Onest-500.ttf"
    spare = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    for p in (os.path.join(here, name), f"/mnt/data/{name}", name, spare):
        try:
            return ImageFont.truetype(p, int(size * S))
        except OSError:
            pass
    import matplotlib  # запасной шрифт с кириллицей лежит внутри matplotlib
    return ImageFont.truetype(os.path.join(matplotlib.get_data_path(), "fonts/ttf", spare), int(size * S))


def _mask(size, box, r):
    m = Image.new("L", size, 0)
    ImageDraw.Draw(m).rounded_rectangle([int(v * S) for v in box], int(r * S), fill=255)
    return m


class Canvas:
    def __init__(self, w, h):
        self.w, self.h = w, h
        yy, xx = np.mgrid[0:h // 4, 0:w // 4].astype("float32") * 4
        img = np.ones((h // 4, w // 4, 3), "float32") * (251, 250, 248)
        for cx, cy, r, c in [(.10, .30, .75, (238, 237, 236)), (1.05, .16, .85, (255, 226, 237)), (.0, .72, .7, (241, 240, 239)),
                             (1.05, .62, .6, (255, 236, 243)), (.45, 1.04, .85, (255, 233, 205))]:
            d = np.hypot(xx - cx * w, yy - cy * h) / (r * w)
            a = np.clip(1 - d, 0, 1)[..., None] ** 1.3
            img = img * (1 - a) + np.array(c, "float32") * a
        self.im = Image.fromarray(img.astype("uint8")).resize((w * S, h * S), Image.BICUBIC)

    def bubble(self, cx, cy, r):
        """Пузырь воздуха: прозрачная середина, светлый край, блик."""
        n = int(r * 2 * S)
        yy, xx = np.mgrid[0:n, 0:n].astype("float32") / n * 2 - 1
        d = np.hypot(xx, yy)
        rim = np.clip((d - .55) / .45, 0, 1) ** 2.6
        t = ((xx + yy) / 2.8 + .5)[..., None].clip(0, 1)
        col = np.array((255, 255, 255)) * (1 - t) + np.array((214, 208, 214)) * t
        col = col * (1 - .35 * (1 - t)) + np.array((226, 226, 232)) * .35 * (1 - t)
        glow = np.exp(-(((xx + .36) / .26) ** 2 + ((yy + .46) / .15) ** 2))
        col = col * (1 - glow[..., None]) + 255 * glow[..., None]
        a = np.clip(rim * .85 + glow * .9 + .10, 0, 1) * np.clip((1 - d) * n / 4, 0, 1)
        rgba = np.dstack([col, a * 255]).clip(0, 255).astype("uint8")
        o = Image.fromarray(rgba, "RGBA")
        self.im.paste(o, (int((cx - r) * S), int((cy - r) * S)), o)

    def glass(self, x, y, w, h, r=34, strong=False):
        box = (x, y, x + w, y + h)
        size = self.im.size
        m = _mask(size, box, r)
        back = ImageEnhance.Color(self.im.filter(ImageFilter.GaussianBlur(26 * S))).enhance(1.8)
        X, Y, W, H = (int(v * S) for v in (x, y, w, h))
        yy, xx = np.mgrid[0:H, 0:W].astype("float32")
        t = (xx / W * .34 + yy / H * .94) / 1.28
        lo = (.86, .62, .74) if strong else (.66, .36, .50)
        a = np.interp(t, [0, .48, 1], lo)
        edge = np.minimum.reduce([xx, yy, W - xx, H - yy])
        a = np.clip(a + .30 * np.exp(-edge / (11 * S)), 0, 1)  # внутренний свет у края
        veil = Image.fromarray((a * 255).astype("uint8"))
        part = back.crop((X, Y, X + W, Y + H))
        part = Image.composite(Image.new("RGB", part.size, "white"), part, veil)
        self.im.paste(part, (X, Y), m.crop((X, Y, X + W, Y + H)))
        ring = ImageChops.subtract(_mask(size, (x - 1, y - 1, x + w + 1, y + h + 1), r + 1), m)
        self.im.paste(INK, mask=ring.point(lambda v: int(v * .075)))
        inner = ImageChops.subtract(m, _mask(size, (x + 1.5, y + 1.5, x + w - 1.5, y + h - 1.5), r - 1.5))
        self.im.paste("white", mask=inner.point(lambda v: int(v * .9)))

    def text(self, x, y, s, size, color=INK, bold=False, anchor="ls", width=None):
        f = _font(size, bold)
        while width and f.getlength(s) > width * S and size > 12:  # длинное - ужать, а не обрезать
            size -= 1
            f = _font(size, bold)
        ImageDraw.Draw(self.im).text((x * S, y * S), s, font=f, fill=color, anchor=anchor)
        return f.getlength(s) / S

    def para(self, x, y, s, size, width, lines, color=INK, anchor="ls"):
        f, out, cur = _font(size), [], ""
        for word in str(s or "не найдено").split():
            if cur and f.getlength(cur + " " + word) > width * S:
                out.append(cur)
                cur = word
            else:
                cur = (cur + " " + word).strip()
        out.append(cur)
        if len(out) > lines:
            out = out[:lines]
            out[-1] = out[-1].rstrip(" ,.") + "…"
        for i, line in enumerate(out):
            self.text(x, y + i * size * 1.34, line, size, color, anchor=anchor)

    def ring(self, cx, cy, r, th, v):
        d = ImageDraw.Draw(self.im, "RGBA")
        box = [int((cx - r) * S), int((cy - r) * S), int((cx + r) * S), int((cy + r) * S)]
        d.arc(box, 0, 360, fill=(11, 11, 13, 18), width=int(th * S))
        if v:
            m = Image.new("L", self.im.size, 0)
            dm = ImageDraw.Draw(m)
            dm.arc(box, -90, -90 + 3.6 * v, fill=255, width=int(th * S))
            for ang in (-90, -90 + 3.6 * v):  # круглые концы дуги
                px = cx + (r - th / 2) * np.cos(np.radians(ang))
                py = cy + (r - th / 2) * np.sin(np.radians(ang))
                dm.ellipse([(px - th / 2) * S, (py - th / 2) * S, (px + th / 2) * S, (py + th / 2) * S], fill=255)
            self.im.paste(INK, mask=m)

    def dot(self, cx, cy, r, color, hollow=False):
        d = ImageDraw.Draw(self.im)
        box = [(cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S]
        d.ellipse(box, fill="white" if hollow else color, outline=color, width=int(3.5 * S))


def render(d, path="dossier.png", story=False):
    idx, r, p = _num(d.get("index")), _num(d.get("risk")), _num(d.get("perspective"))
    rings = [("Калибр", _num(d.get("caliber"))), ("Перспектива", p), ("Стабильность", _num(d.get("stability"))), ("Риск", r)]
    c = Canvas(1080, 1920 if story else 2130)
    o = 175 if story else 0  # карточка для сторис стоит ниже: сверху интерфейс Instagram

    # шапка: чем больше воздуха в словах, тем больше пузырь
    big = 95 + (idx or 0) * 1.0
    c.bubble(900, 190 + o, big)
    c.bubble(735, 95 + o, 34)
    c.bubble(1030, 385 + o, 46)
    if not story:
        c.text(60, 108, " · ".join(v for v in (d.get("name"), d.get("city")) if v), 34, SOFT, width=600)
    c.text(56, 212 + o, d.get("verdict") or "Недостаточно данных", 86, bold=True, width=690 if big < 130 else 600)
    lead = d.get("story_text") if story else d.get("summary")
    if lead:
        c.para(60, 276 + o, lead, 31, 640, 3, SOFT)

    # индекс
    c.glass(40, 420 + o, 1000, 300)
    c.text(84, 486 + o, "Индекс воздуханства", 32, bold=True)
    if idx is None:
        c.text(996, 500 + o, "нет данных", 40, FAINT, anchor="rs")
    else:
        c.text(996, 540 + o, f"{idx:.0f}", 118, bold=True, anchor="rs")
        c.text(84, 542 + o, NAMES[min(4, max(0, int(np.ceil(idx / 20)) - 1))], 40, SOFT)
    ty = 588 + o
    ImageDraw.Draw(c.im, "RGBA").rounded_rectangle([84 * S, ty * S, 996 * S, (ty + 40) * S], 20 * S, fill=(11, 11, 13, 18))
    if idx is not None:
        px = 104 + 872 * idx / 100
        c.im.paste(INK, mask=_mask(c.im.size, (84, ty, px + 20, ty + 40), 20))
        ImageDraw.Draw(c.im).ellipse([(px - 29) * S, (ty - 9) * S, (px + 29) * S, (ty + 49) * S], fill="white", outline=(214, 214, 218), width=S)
    c.text(84, 684 + o, "скала", 27, SOFT)
    c.text(996, 684 + o, "воздуханыч", 27, SOFT, anchor="rs")

    # четыре кольца
    c.glass(40, 744 + o, 1000, 288)
    for i, (label, v) in enumerate(rings):
        cx = 165 + i * 250
        c.ring(cx, 868 + o, 78, 17, v)
        c.text(cx, 870 + o, "-" if v is None else f"{v:.0f}", 50, FAINT if v is None else INK, True, "mm")
        c.text(cx, 996 + o, label, 28, anchor="ms")

    # расклад
    c.glass(40, 1056 + o, 588, 452)
    c.text(84, 1120 + o, d.get("layout") or "Не хватает данных", 36, bold=True, width=500)
    qx, qy, qw, qh = 84, 1150 + o, 500, 314
    cells = [(0, 0, ("Сильная", "позиция")), (1, 0, ("Большая", "ставка")), (0, 1, ("Немного,", "но спокойно")), (1, 1, ("Риск", "без выигрыша"))]
    here = None if r is None or p is None else (int(r >= 50), int(p < 60))
    for i, j, words in cells:
        x, y, w, h = qx + i * (qw / 2 + 5), qy + j * (qh / 2 + 5), qw / 2 - 5, qh / 2 - 5
        if here == (i, j):
            c.glass(x, y, w, h, 24, strong=True)
        for k, word in enumerate(words):
            c.text(x + 24, y + 52 + k * 34, word, 28, INK if here == (i, j) else FAINT, here == (i, j))

    # четыре факта
    c.glass(652, 1056 + o, 388, 452)
    for i, (label, key) in enumerate([("Бизнес", "color"), ("Этичность", "ethics"), ("Ниша", "niche"), ("Безопасность", "safety")]):
        y = 1108 + o + i * 106
        c.text(690, y, label, 25, SOFT)
        c.text(690, y + 40, d.get(key) or "Не установлено", 34, INK if d.get(key) else FAINT, True, width=320)

    if not story:
        # деньги
        c.glass(40, 1532, 1000, 132)
        c.text(84, 1612, "Деньги", 34, bold=True)
        note = c.text(996, 1610, d.get("money_note") or "", 27, SOFT, anchor="rs") if d.get("money") else 0
        c.text(996 - note - (18 if note else 0), 1615, d.get("money") or "не найдено", 56, INK if d.get("money") else FAINT, True, "rs", 560)

        # опыт
        c.glass(40, 1688, 1000, 200)
        jobs = (d.get("experience") or [])[-4:]
        if jobs:
            step = 912 / len(jobs)
            ImageDraw.Draw(c.im, "RGBA").line([(96 * S, 1772 * S), ((96 + step * (len(jobs) - 1)) * S, 1772 * S)], fill=(11, 11, 13, 28), width=4 * S)
            for i, (year, what, status) in enumerate(jobs):
                x = 84 + step * i
                color, hollow = {"ok": (GREEN, False), "words": (FAINT, True), "conflict": (RED, False)}[status]
                c.dot(x + 12, 1772, 12, color, hollow)
                c.text(x, 1744, str(year), 30, bold=True)
                c.para(x, 1822, what, 25, step - 22, 2, SOFT)
        else:
            c.text(84, 1800, "Опыт не найден", 32, FAINT)

        # хорошо и плохо
        for x, key, color, plus in [(40, "good", GREEN, True), (552, "bad", RED, False)]:
            c.glass(x, 1912, 488, 178)
            c.dot(x + 58, 1968, 22, color)
            dr = ImageDraw.Draw(c.im)
            dr.line([((x + 48) * S, 1968 * S), ((x + 68) * S, 1968 * S)], fill="white", width=5 * S)
            if plus:
                dr.line([((x + 58) * S, 1958 * S), ((x + 58) * S, 1978 * S)], fill="white", width=5 * S)
            c.para(x + 100, 1970, d.get(key), 27, 360, 3)

    c.im.save(path, optimize=True)
    return path


if __name__ == "__main__":
    render(DEMO, "example.png")
    render(DEMO, "example-story.png", story=True)
    render({"name": "Дима", "city": "Москва"}, "example-empty.png")
    render({**DEMO, "verdict": "Признаки скама", "index": 88, "caliber": 25, "perspective": 30, "stability": 15, "risk": 90,
            "layout": "Риск большой, выигрыш маленький", "color": "Темки", "ethics": "На потерях людей", "niche": "Хайп",
            "safety": "Внимание", "money": None}, "example-air.png")
    try:
        render({**DEMO, "risk": 140}, "bad.png")
    except ValueError:
        print("ok")
    else:
        raise SystemExit("оценка вне шкалы не поймана")
