"""Умный фуд-хаб: дашборд для управляющего.
Запуск: py -m streamlit run app.py   (CSV рядом с app.py или путь в DATA_DIR)
"""
import math
import os
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import streamlit.components.v1 as components

DATA_DIR = Path(os.environ.get("DATA_DIR", Path(__file__).parent))
slider_component = components.declare_component("food_slider", path=str(DATA_DIR / "slider_component"))
DAYS = ["Пн", "Вт", "Ср", "Чт", "Пт"]
VIEWS = ["Временные ряды", "Тепловая карта", "Блюда-заменители", "Расчёты", "Рекомендации", "Правила"]

st.set_page_config(page_title="Умный фуд-хаб", layout="wide")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Montserrat:wght@200;300;500&display=swap');
html, body, .stApp, [class*="css"] {background:#000 !important; color:#EDEDED; font-family:'Montserrat', 'Segoe UI', sans-serif;}
header[data-testid="stHeader"], [data-testid="stDecoration"], [data-testid="stToolbar"], [data-testid="stStatusWidget"] {display:none !important;}
.block-container {padding-top:3rem; padding-bottom:0 !important; max-width:1240px;}
[data-testid="stBottom"], [data-testid="stBottomBlockContainer"] {display:none !important; height:0 !important; padding:0 !important;}
[data-testid="stMain"] section.main, [data-testid="stAppViewContainer"] {padding-bottom:0 !important;}
html, body, [data-testid="stAppViewContainer"], [data-testid="stMain"], section.main {scroll-behavior:smooth !important;}
@keyframes fadeUp {from {opacity:0; transform:translateY(14px);} to {opacity:1; transform:none;}}
.brand, .hero, .line {animation:fadeUp 1.1s ease-out both;}
.brand {text-align:center; font-weight:200; font-size:3.2rem; letter-spacing:.22em; margin:0 0 1.6rem 0; text-transform:uppercase;}
.line {width:92vw; height:4px; margin:0 0 1.8rem calc(50% - 46vw); border-radius:4px; background:#FFFFFF; opacity:1; box-shadow:0 0 18px 4px rgba(255,255,255,.8);}
.hero {text-align:center; font-weight:300; font-size:1.6rem; letter-spacing:.12em; margin:0 0 1.6rem 0;}
.hero span {display:block; font-size:.75rem; font-weight:400; letter-spacing:.3em; color:#FFFFFF; opacity:1; margin-top:.6rem; text-transform:uppercase;}
.sub {display:flex; align-items:center; justify-content:center; gap:.9rem; text-align:center; font-weight:500; letter-spacing:.22em; text-transform:uppercase; font-size:.9rem; color:#FFFFFF; opacity:.95; text-shadow:0 0 12px rgba(255,255,255,.25); margin:1.6rem 0 .6rem 0;}
.sub::before, .sub::after {content:""; width:2px; height:1.1em; background:#FFFFFF; border-radius:2px; opacity:.85;}
.glass {background:rgba(255,255,255,.07); -webkit-backdrop-filter:blur(16px) saturate(140%); backdrop-filter:blur(16px) saturate(140%); border:1px solid rgba(255,255,255,.4); border-radius:18px; padding:6px 10px; margin:.4rem 0 1rem 0; overflow-x:auto; box-shadow:inset 0 1px 0 rgba(255,255,255,.28), 0 10px 36px rgba(0,0,0,.45);}
.rules-tbl {width:100%; border-collapse:collapse; font-size:.86rem; color:#FFFFFF; font-family:'Montserrat', sans-serif;}
.rules-tbl th {text-align:left; font-weight:500; letter-spacing:.12em; text-transform:uppercase; font-size:.72rem; color:#E6E6E6; padding:10px 14px; border-bottom:1px solid rgba(255,255,255,.6); border-right:1px solid rgba(255,255,255,.22);}
.rules-tbl td {padding:11px 14px; border-bottom:1px solid rgba(255,255,255,.35); border-right:1px solid rgba(255,255,255,.18); vertical-align:top; line-height:1.45; white-space:normal; word-break:normal;}
.rules-tbl tr:hover td {background:rgba(255,255,255,.04);}
div[data-testid="stMetric"] {border:1px solid rgba(255,255,255,.22); border-radius:10px; padding:14px 18px; background:rgba(255,255,255,.02); transition:border-color .3s ease, background .3s ease;}
div[data-testid="stMetric"]:hover {border-color:rgba(255,255,255,.55); background:rgba(255,255,255,.05);}
@keyframes viewIn {from {opacity:0; transform:translateY(10px);} to {opacity:1; transform:none;}}
[data-testid="stElementContainer"], [data-testid="element-container"] {animation:viewIn .6s ease-out both;}

/* кнопки переключения видов: компактные, квадрат, чёрно-белый градиент, текст всегда читается */
div[data-testid="stButton"] button {border:1px solid #FFFFFF; border-radius:4px; background:#000; color:#FFFFFF; font-family:'Montserrat', sans-serif; font-weight:300; font-size:.7rem; letter-spacing:.14em; text-transform:uppercase; padding:8px 8px; min-height:40px; width:100%; overflow:visible; white-space:nowrap; transition:transform .3s ease, box-shadow .3s ease, border-color .3s ease;}
div[data-testid="stButton"] button p {white-space:nowrap !important; overflow:visible !important; text-overflow:clip !important; color:#FFFFFF !important; font-family:'Montserrat', sans-serif; font-size:.7rem; letter-spacing:.14em; text-transform:uppercase; margin:0; mix-blend-mode:difference;}
div[data-testid="stButton"] button:hover, div[data-testid="stButton"] button[kind="primary"], div[data-testid="stButton"] button[data-testid="stBaseButton-primary"] {background:#000; color:#FFFFFF; font-weight:500;}
div[data-testid="stButton"] button[kind="primary"], div[data-testid="stButton"] button[data-testid="stBaseButton-primary"] {border-color:#FFFFFF; box-shadow:0 0 18px 3px rgba(255,255,255,.4);}
div[data-testid="stButton"] button:hover {transform:translateY(-2px); border-color:#FFFFFF; box-shadow:0 0 34px 10px rgba(255,255,255,.85), 0 0 110px 30px rgba(255,255,255,.35);}
div[data-testid="stButton"] button:focus {outline:none; box-shadow:none;}
div[data-testid="stMetricLabel"] p {white-space:normal !important; overflow:visible !important; text-overflow:clip !important; font-size:.72rem !important; letter-spacing:.08em; text-transform:uppercase; opacity:.75;}
div[data-testid="stMetricValue"] {font-weight:300;}
</style>
""", unsafe_allow_html=True)


@st.cache_data
def load_data():
    rd = lambda f: pd.read_csv(DATA_DIR / f, encoding="utf-8-sig")
    ct, ca, mm = rd("cafeteria_transactions.csv"), rd("adjacent_cafes_transactions.csv"), rd("menu_mapping.csv")
    pr = rd("cafeteria_production.csv")
    for d in (ct, ca):
        d["dt"] = pd.to_datetime(d.datetime)
        d["date"] = d.dt.dt.strftime("%Y-%m-%d")
        d["minute"] = d.dt.dt.hour * 60 + d.dt.dt.minute
        d["rev"] = d.quantity * d.unit_price_rub
    return ct, ca, mm, pr


# ---------- графики ----------
def profile15(d):
    """Среднее число чеков за 15 минут (ось X — время)."""
    d = d.assign(slot=d.minute // 15 * 15)
    p = d.groupby(["date", "slot"]).receipt_id.nunique().groupby("slot").mean()
    p = p.reindex(range(630, 946, 15), fill_value=0)  # 10:30–15:45, пропуски = 0 чеков
    p.index = [f"{i // 60:02d}:{i % 60:02d}" for i in p.index]
    return p


def heat30(d):
    """День недели × получасовой интервал 11:00–14:30, среднее число чеков."""
    d = d.assign(slot=d.minute // 30 * 30)
    c = d.groupby(["date", "slot"]).receipt_id.nunique().rename("n").reset_index()
    c["dow"] = pd.to_datetime(c.date).dt.dayofweek
    m = c.groupby(["dow", "slot"]).n.mean().unstack(fill_value=0)
    m = m.reindex(columns=range(660, 870, 30), fill_value=0)
    m.index = [DAYS[i] for i in m.index]
    m.columns = [f"{i // 60:02d}:{i % 60:02d}" for i in m.columns]
    return m


def heat_fig(m, scale):
    fig = go.Figure(go.Heatmap(
        z=m.values, x=list(m.columns), y=list(m.index), colorscale=scale,
        xgap=3, ygap=3, colorbar=dict(thickness=8, outlinewidth=0, tickfont=dict(color="#777")),
    ))
    fig.update_layout(
        template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Montserrat", color="#BBBBBB"), height=340,
        margin=dict(l=10, r=10, t=10, b=10),
        xaxis=dict(showgrid=False, tickangle=-45, color="#777"),
        yaxis=dict(showgrid=False, autorange="reversed", color="#777"),
    )
    return fig


# ---------- расчёты ----------
def lag_table(ct, ca):
    """Лаг пика кафе после столовой по каждому дню (кросс-корреляция 5-минутных потоков)."""
    rows = []
    for day in sorted(ct.date.unique()):
        idx = pd.date_range(f"{day} 11:00", f"{day} 15:00", freq="5min")
        s = ct[ct.date == day].set_index("dt").receipt_id.resample("5min").nunique().reindex(idx, fill_value=0).astype(float).values
        k = ca[ca.date == day].set_index("dt").receipt_id.resample("5min").nunique().reindex(idx, fill_value=0).astype(float).values
        best = None
        for L in range(-6, 15):
            a = s[:len(s) - L] if L >= 0 else s[-L:]
            b = k[L:] if L >= 0 else k[:len(k) + L]
            r = np.corrcoef(a, b)[0, 1]
            if best is None or r > best[1]:
                best = (L * 5, r)
        rows.append({"Дата": day, "День": DAYS[pd.Timestamp(day).dayofweek],
                     "Лаг (мин)": best[0], "Сила связи": round(best[1], 2)})
    return pd.DataFrame(rows)


def substitution_table(ct, ca, mm):
    """Пары из menu_mapping: сырая корреляция, частная (после учёта дневного трафика) и связь с пиком."""
    dc = ct.groupby(["date", "dish"]).quantity.sum().unstack(fill_value=0)
    dk = ca.groupby(["date", "dish"]).quantity.sum().unstack(fill_value=0).reindex(dc.index, fill_value=0)
    load = ct.groupby("date").receipt_id.nunique().reindex(dc.index).values.astype(float)
    tot = dk.sum(axis=1).values.astype(float)
    peak = ct[(ct.minute >= 720) & (ct.minute < 810)].groupby("date").receipt_id.nunique()
    peak = peak.reindex(dc.index).values.astype(float)

    def resid(y, x):
        X = np.c_[np.ones(len(x)), x]
        return y - X @ np.linalg.lstsq(X, y, rcond=None)[0]

    rows = []
    for _, r in mm.iterrows():
        a = dc[r.cafeteria_dish].values.astype(float)
        b = dk[r.cafe_dish].values.astype(float)
        rows.append({
            "Блюдо столовой": r.cafeteria_dish,
            "Аналог в кафе": r.cafe_dish,
            "Связь с продажами блюда": round(np.corrcoef(a, b)[0, 1], 2),
            "Замещение (очищенная связь)": round(np.corrcoef(resid(a, load), resid(b, tot))[0, 1], 2),
            "Связь аналога с загрузкой столовой": round(np.corrcoef(b, peak)[0, 1], 2),
        })
    return pd.DataFrame(rows)


def averages_table(ct, ca):
    """Средние по дням недели: чеки, выручка и пиковая загрузка за день."""
    out = {}
    for name, d in [("Столовая", ct), ("Кафе", ca)]:
        g = d.groupby("date").agg(чеков=("receipt_id", "nunique"), выручка=("rev", "sum"))
        g["пик 12:00–13:30"] = d[(d.minute >= 720) & (d.minute < 810)].groupby("date").receipt_id.nunique().reindex(g.index).fillna(0)
        g["dow"] = pd.to_datetime(g.index).dayofweek
        m = g.groupby("dow").mean()
        m.index = DAYS
        for col in ["чеков", "выручка", "пик 12:00–13:30"]:
            out[f"{name}: {col}"] = m[col].round(0)
    return pd.DataFrame(out).T.reset_index().rename(columns={"index": "Показатель"})


def service_compare(ct):
    peak = ct[(ct.minute >= 720) & (ct.minute < 810)].service_minutes
    off = ct[~((ct.minute >= 720) & (ct.minute < 810))].service_minutes
    return round(peak.mean(), 1), round(off.mean(), 1)


def plan_table(ct, pr, q=0.8):
    """План приготовления на 30.11–04.12: сколько готовить по блюдам и дням недели."""
    s = ct.groupby(["date", "dish"]).quantity.sum().rename("sold").reset_index().merge(pr, on=["date", "dish"])
    s["dow"] = pd.to_datetime(s.date).dt.dayofweek
    out = {}
    for dish in s.dish.unique():
        row = []
        for dw in range(5):
            h = s[(s.dish == dish) & (s.dow == dw)].sold
            if len(h) == 0:
                h = s[s.dish == dish].sold
            row.append(math.ceil(np.quantile(h, q)))
        out[dish] = row
    t = pd.DataFrame(out, index=["Пн 30.11", "Вт 01.12", "Ср 02.12", "Чт 03.12", "Пт 04.12"]).T
    t.index.name = "Блюдо"
    return t.reset_index()


def backtest_summary(ct, pr, q=0.8):
    """Проверка на 14 днях: как бы выглядели списания и нехватка, если готовить по прошлым дням."""
    s = ct.groupby(["date", "dish"]).quantity.sum().rename("sold").reset_index().merge(pr, on=["date", "dish"])
    s["dow"] = pd.to_datetime(s.date).dt.dayofweek
    price = ct.groupby("dish").unit_price_rub.mean()
    rows = []
    for d in sorted(s.date.unique())[1:]:
        hist = s[s.date < d]
        for _, r in s[s.date == d].iterrows():
            h = hist[(hist.dish == r.dish) & (hist.dow == r.dow)].sold
            if len(h) == 0:
                h = hist[hist.dish == r.dish].sold
            cook = math.ceil(np.quantile(h, q))
            rows.append((r.written_off_portions, max(cook - r.sold, 0), max(r.sold - cook, 0),
                         r.unit_cost_rub, price[r.dish]))
    b = pd.DataFrame(rows, columns=["fw", "mw", "sh", "cost", "price"])
    saving = ((b.fw - b.mw) * b.cost).sum()
    lost = (b.sh * (b.price - b.cost)).sum()
    return {"fw": int(b.fw.sum()), "mw": int(b.mw.sum()), "sh": int(b.sh.sum()),
            "saving": float(saving), "lost": float(lost), "net": float(saving - lost)}


RULES_FILE = DATA_DIR / "rules.json"
DEFAULT_RULES = {
    "r1_queue_min": 10,        # R1: в столовой от N чеков за 15 мин
    "r2_cafe_max": 20,         # R2: в кафе от N чеков за 15 мин — перелив отключить
    "r3_cafe_stop": 25,        # R3: в кафе от N чеков за 15 мин — не направлять
    "r4_salad_min": 3,         # R4: в столовой от N салатов за 15 мин
    "r4_offer_per_hour": 3,    # R4: не больше N предложений салата в час
    "r5_monday_push": "12:20", # R5: время первого сообщения в понедельник
    "r6_time": "14:00",        # R6: время проверки остатков
    "r6_leftover_min": 5,      # R6: остаток от N порций
    "r6_discount_pct": 30,     # R6: размер скидки, %
    "r7_cut_min_pct": 20,      # R7: меньше готовить на N–M %
    "r7_cut_max_pct": 30,
}


def load_rules():
    import json
    p = dict(DEFAULT_RULES)
    if RULES_FILE.exists():
        try:
            p.update(json.loads(RULES_FILE.read_text(encoding="utf-8")))
        except Exception:
            pass
    return p


def save_rules(p):
    import json
    RULES_FILE.write_text(json.dumps(p, ensure_ascii=False, indent=2), encoding="utf-8")


VK_API_VERSION = "5.199"
# (номер правила, понятное название, единица измерения) для сообщения в VK
CHANGE_TEXT = {
    "r1_queue_min": (1, "Столовая: очередь, при которой советуем пойти в кафе", " чел. за 15 минут"),
    "r2_cafe_max": (2, "Кафе: загрузка, при которой перестаём отправлять туда", " чел. за 15 минут"),
    "r3_cafe_stop": (3, "Кафе: перегрузка, при которой не отправляем туда никого", " чел. за 15 минут"),
    "r4_salad_min": (4, "Салат: очередь в столовой, при которой предлагаем салат из кафе", " чел. за 15 минут"),
    "r4_offer_per_hour": (4, "Салат из кафе: не больше предложений в час", " раз"),
    "r5_monday_push": (5, "Понедельник: время первого сообщения", ""),
    "r6_time": (6, "Остатки: время проверки", ""),
    "r6_leftover_min": (6, "Остатки: минимум порций для скидки", " порц."),
    "r6_discount_pct": (6, "Остатки: размер скидки", "%"),
    "r7_cut_min_pct": (7, "Пятница: уменьшить готовку, минимум", "%"),
    "r7_cut_max_pct": (7, "Пятница: уменьшить готовку, максимум", "%"),
}


def changes_text(old, new):
    """Понятный текст об изменённых правилах или None, если ничего не менялось."""
    lines = []
    for key, (num, label, unit) in CHANGE_TEXT.items():
        if str(old.get(key)) != str(new.get(key)):
            lines.append(f"Правило {num}. {label}: было {old.get(key)}{unit}, стало {new[key]}{unit}.")
    if not lines:
        return None
    return "Обновлены правила перенаправления студентов:\n" + "\n".join(lines)


def student_advice(p, prof_ct, prof_ca):
    """Рекомендация студенту. Загрузка берётся из типичного профиля по времени,
    пороги — из правил (p). Поэтому при изменении правил меняется и совет."""
    from datetime import datetime, timedelta, timezone
    now = datetime.now(timezone(timedelta(hours=3)))
    t = now.hour * 60 + now.minute
    if t < 10 * 60 + 30:
        return "Столовая откроется в 10:30. Приходите после 10:30, очередей пока не будет."
    if t >= 15 * 60 + 45:
        return "Сейчас обеды не отпускаются. Приходите завтра: столовая работает с 10:30 до 15:00."
    if t >= 15 * 60:
        return "Столовая уже закрыта. Пообедать можно в кафе у входа, оно работает до 15:45."

    slot = t // 15 * 15

    def load(prof, m):
        return float(prof.get(f"{m // 60:02d}:{m % 60:02d}", 0))

    q_now, c_now = load(prof_ct, slot), load(prof_ca, slot)
    r1, r2, r3 = p["r1_queue_min"], p["r2_cafe_max"], p["r3_cafe_stop"]

    def wait_until_free():
        for m in range(slot + 15, 15 * 60, 15):
            if load(prof_ct, m) < r1:
                return m - t
        return None

    if q_now >= r1:
        wait = wait_until_free()
        if c_now >= r3:
            if wait:
                return f"И столовая, и кафе сейчас заполнены. Подойдите в столовую примерно через {wait} мин, когда очередь спадёт."
            return "И столовая, и кафе сейчас заполнены. Лучше подойти немного позже."
        if c_now >= r2:
            if wait:
                return f"В столовой очередь, кафе тоже загружено. Подойдите в столовую примерно через {wait} мин."
            return "В столовой очередь, кафе тоже загружено. Лучше подойти немного позже."
        return "В столовой сейчас очередь. Лучше пообедать в кафе у входа, там пока свободно."

    if c_now >= r2:
        return "Столовая сейчас свободна, а кафе уже заполнено. Лучше пообедать в столовой."
    if load(prof_ct, slot + 15) >= r1 or load(prof_ct, slot + 30) >= r1:
        return "Сейчас в столовой свободно, но скоро начнётся очередь. Лучше пообедать сейчас."
    return "Сейчас в столовой свободно, можно спокойно пообедать."


def _secret(name):
    """Секрет из переменной окружения (сервер) или из секретов Streamlit Cloud."""
    value = os.environ.get(name, "")
    if not value:
        try:
            value = st.secrets.get(name, "")
        except Exception:
            value = ""
    return str(value).strip()


def vk_call(method, params):
    """Вызов метода VK API. Возвращает поле response или бросает исключение с текстом ошибки."""
    import json
    import urllib.parse
    import urllib.request
    token = _secret("VK_TOKEN")
    if not token:
        raise RuntimeError("не задан VK_TOKEN в секретах приложения")
    body = urllib.parse.urlencode({**params, "access_token": token, "v": VK_API_VERSION}).encode("utf-8")
    req = urllib.request.Request(f"https://api.vk.com/method/{method}", data=body)
    with urllib.request.urlopen(req, timeout=15) as r:
        res = json.loads(r.read().decode("utf-8"))
    if "error" in res:
        err = res["error"]
        raise RuntimeError(f"ошибка {err.get('error_code')}: {err.get('error_msg')}")
    return res["response"]


def vk_recipients():
    """id всех пользователей, которые писали сообществу (диалоги сообщества)."""
    items = vk_call("messages.getConversations", {"count": 200, "filter": "all"})["items"]
    return [it["conversation"]["peer"]["id"] for it in items
            if it["conversation"]["peer"]["type"] == "user"]


def vk_send(text, peer_id):
    """Отправка одного сообщения пользователю. Возвращает id сообщения."""
    import random
    return vk_call("messages.send", {"peer_id": peer_id, "message": text,
                                     "random_id": random.randint(1, 2**31 - 1)})


def build_rules(p):
    """Таблица правил для администратора: тексты строятся из параметров."""
    return pd.DataFrame([
        {"Когда": f"{p['r6_time']}, если осталось {p['r6_leftover_min']} и больше котлет или паст",
         "Что сделать": f"Скидка {p['r6_discount_pct']}% в столовой, но не ниже себестоимости",
         "Зачем": "Продать остатки вместо списания"},
        {"Когда": "При подготовке к пятнице",
         "Что сделать": f"Готовить котлету и пасту на {p['r7_cut_min_pct']}–{p['r7_cut_max_pct']}% меньше, чем в прошлую пятницу",
         "Зачем": "В пятницу выбрасывают почти половину еды"},
        {"Когда": f"12:00–12:15, в столовой от {p['r1_queue_min']} человек за 15 минут",
         "Что сделать": "Отправить сообщение: в кафе у входа сейчас свободнее",
         "Зачем": "Перевести часть людей до пика"},
        {"Когда": f"12:30–13:00, в кафе уже от {p['r2_cafe_max']} человек за 15 минут",
         "Что сделать": "Не отправлять в кафе, предложить столовую после 13:15",
         "Зачем": "Не создать очередь в кафе"},
        {"Когда": f"13:00–13:15, в кафе от {p['r3_cafe_stop']} человек за 15 минут",
         "Что сделать": "Не направлять в кафе, предложить обед после 13:30",
         "Зачем": "Не перегрузить кафе"},
        {"Когда": f"12:30–13:15, в столовой берут от {p['r4_salad_min']} салатов за 15 минут",
         "Что сделать": f"Предложить салат из кафе, не больше {p['r4_offer_per_hour']} раз в час",
         "Зачем": "Салат — единственный товар, который уходит в кафе"},
        {"Когда": "Понедельник",
         "Что сделать": f"Первое сообщение отправить в {p['r5_monday_push']}",
         "Зачем": "В понедельник кафе наполняется позже"},
    ])


def render_table(df):
    """Таблица с переносом текста в стеклянной панели (вместо st.dataframe, где текст обрезается)."""
    def fmt(v):
        if isinstance(v, float) and v.is_integer():
            return f"{int(v):,}".replace(",", " ")
        return str(v)
    head = "".join(f"<th>{c}</th>" for c in df.columns)
    body = "".join("<tr>" + "".join(f"<td>{fmt(v)}</td>" for v in r) + "</tr>" for r in df.values.tolist())
    st.markdown(f'<div class="glass"><table class="rules-tbl"><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>', unsafe_allow_html=True)


ct, ca, mm, pr = load_data()

if "view" not in st.session_state:
    st.session_state.view = VIEWS[0]
if st.query_params.get("view") == "rules" and not st.session_state.get("_rules_opened"):
    st.session_state.view = VIEWS[5]
    st.session_state["_rules_opened"] = True


def set_view(name):
    st.session_state.view = name


# ---------- фон: фото из папки проекта (размыто и затемнено) + мягкое пятно света ----------
import base64
BG_CANDIDATES = [DATA_DIR / f"background.{ext}" for ext in ("jpg", "jpeg", "png", "webp")]
BG_FILE = next((p for p in BG_CANDIDATES if p.exists()), None)
BG_BLUR = 8        # размытие фото, px
BG_DIM = 0.4       # яркость фото: 0 — чёрный, 1 — как есть
if BG_FILE is not None:
    _mime = {"png": "image/png", "webp": "image/webp"}.get(BG_FILE.suffix[1:], "image/jpeg")
    _b64 = base64.b64encode(BG_FILE.read_bytes()).decode()
    _photo = f"url(data:{_mime};base64,{_b64})"
else:
    _photo = "none"
st.markdown(f"""
<style>
html, body {{background:#000 !important;}}
.stApp::before {{content:""; position:fixed; inset:-30px; z-index:0; pointer-events:none;
  background:{_photo} center / cover no-repeat;
  filter:blur({BG_BLUR}px) brightness({BG_DIM}); }}
.stApp::after {{content:""; position:fixed; inset:0; z-index:1; pointer-events:none;
  background:radial-gradient(ellipse 55% 32% at 50% 0%, rgba(255,255,255,0.13), rgba(255,255,255,0) 72%); }}
.block-container {{position:relative; z-index:2;}}
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="brand">Умный фуд-хаб</div><div class="line"></div>', unsafe_allow_html=True)

if st.session_state.view != VIEWS[5]:
    _, b1, b2, b3, b4, b5, _ = st.columns([0.2, 2.4, 2.2, 2.4, 2.2, 2.4, 0.2], gap="small")
    with b1:
        st.button(VIEWS[0], key="btn_ts", on_click=set_view, args=(VIEWS[0],),
                  type="primary" if st.session_state.view == VIEWS[0] else "secondary", use_container_width=True)
    with b2:
        st.button(VIEWS[1], key="btn_hm", on_click=set_view, args=(VIEWS[1],),
                  type="primary" if st.session_state.view == VIEWS[1] else "secondary", use_container_width=True)
    with b3:
        st.button(VIEWS[3], key="btn_calc", on_click=set_view, args=(VIEWS[3],),
                  type="primary" if st.session_state.view == VIEWS[3] else "secondary", use_container_width=True)
    with b4:
        st.button(VIEWS[2], key="btn_sub", on_click=set_view, args=(VIEWS[2],),
                  type="primary" if st.session_state.view == VIEWS[2] else "secondary", use_container_width=True)
    with b5:
        st.button(VIEWS[4], key="btn_rec", on_click=set_view, args=(VIEWS[4],),
                  type="primary" if st.session_state.view == VIEWS[4] else "secondary", use_container_width=True)
view = st.session_state.view
# ---------- верхний правый угол: «Отправка в MAX (demo)» или «Выйти в меню» на вкладке правил ----------
_max_html = """
<script>
(function () {
  const win = window.parent, doc = win.document;
  const mode = "__MODE__";
  let style = doc.getElementById('max-btn-style');
  if (!style) {
    style = doc.createElement('style');
    style.id = 'max-btn-style';
    style.textContent = `
      #max-btn {position:fixed; top:10px; right:14px; z-index:100000; padding:10px 20px; border-radius:999px;
        color:#FFFFFF; text-decoration:none; font-family:'Montserrat','Segoe UI',sans-serif; font-size:12px;
        font-weight:500; letter-spacing:.12em; text-transform:uppercase; white-space:nowrap; cursor:pointer;
        transition:transform .25s ease, box-shadow .25s ease;}
      #max-btn.max-mode {background:linear-gradient(120deg,#7B2FF7,#F107A3,#FF6FD8,#7B2FF7); background-size:300% 300%;
        animation:maxFlow 5s ease infinite; box-shadow:0 6px 22px rgba(241,7,163,.45); border:none;}
      #max-btn.exit-mode {background:linear-gradient(#000000,#000000) padding-box,
        linear-gradient(120deg,#FFFFFF,#6E6E6E,#FFFFFF,#6E6E6E) border-box; background-size:100% 100%, 300% 300%;
        border:2px solid transparent; animation:exitFlow 4s ease infinite; box-shadow:0 6px 20px rgba(255,255,255,.12);}
      #max-btn {text-align:center; line-height:1.25;}
      #max-btn .max-sub {display:block; font-size:10px; letter-spacing:.2em; margin-top:2px;}
      #max-btn:hover {transform:translateY(-2px);}
      #max-btn.max-mode:hover {box-shadow:0 8px 30px rgba(241,7,163,.7);}
      #max-btn.exit-mode:hover {box-shadow:0 8px 26px rgba(255,255,255,.35);}
      @keyframes maxFlow {0% {background-position:0% 50%;} 50% {background-position:100% 50%;} 100% {background-position:0% 50%;}}
      @keyframes exitFlow {0% {background-position:0% 0%, 0% 50%;} 50% {background-position:0% 0%, 100% 50%;} 100% {background-position:0% 0%, 0% 50%;}}`;
    doc.head.appendChild(style);
  }
  let a = doc.getElementById('max-btn');
  if (!a) {
    a = doc.createElement('a');
    a.id = 'max-btn';
    a.target = '_self';
    doc.body.appendChild(a);
  }
  if (mode === 'rules') {
    a.innerHTML = 'Выйти в меню';
    a.href = win.location.pathname;
    a.className = 'exit-mode';
  } else {
    a.innerHTML = 'Отправка VK<span class="max-sub">(demo)</span>';
    a.href = win.location.pathname + '?view=rules';
    a.className = 'max-mode';
  }
})();
</script>
"""
components.html(_max_html.replace("__MODE__", "rules" if view == VIEWS[5] else "menu"), height=0)


if view == VIEWS[0]:
    st.markdown('<div class="hero">Поток по 15-минутным интервалам<span>Столовая и кафе</span></div>', unsafe_allow_html=True)
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=profile15(ct).index, y=profile15(ct).values, name="Столовая",
                             mode="lines", line=dict(color="#7FB2FF", width=3),
                             fill="tozeroy", fillcolor="rgba(127,178,255,0.12)"))
    fig.add_trace(go.Scatter(x=profile15(ca).index, y=profile15(ca).values, name="Кафе",
                             mode="lines", line=dict(color="#FFB020", width=3),
                             fill="tozeroy", fillcolor="rgba(255,176,32,0.10)"))
    fig.update_layout(
        template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Montserrat", color="#BBBBBB"), height=460,
        margin=dict(l=10, r=10, t=10, b=10),
        legend=dict(orientation="h", y=1.08, x=0.5, xanchor="center", bgcolor="rgba(0,0,0,0)"),
        xaxis=dict(showgrid=False, tickangle=-45, color="#777"),
        yaxis=dict(gridcolor="#161616", zeroline=False, color="#777"),
    )
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

elif view == VIEWS[1]:
    st.markdown('<div class="hero">Тепловая карта загруженности<span>По дням недели и времени</span></div>', unsafe_allow_html=True)
    left, right = st.columns(2)
    with left:
        st.markdown('<div class="sub">Столовая</div>', unsafe_allow_html=True)
        st.plotly_chart(heat_fig(heat30(ct), [[0, "#000000"], [0.5, "#1F4E9C"], [1, "#7FB2FF"]]),
                        use_container_width=True, config={"displayModeBar": False})
    with right:
        st.markdown('<div class="sub">Кафе</div>', unsafe_allow_html=True)
        st.plotly_chart(heat_fig(heat30(ca), [[0, "#000000"], [0.5, "#9C5A00"], [1, "#FFB020"]]),
                        use_container_width=True, config={"displayModeBar": False})

elif view == VIEWS[2]:
    st.markdown('<div class="hero">Топ блюд-заменителей<span>Сила замещения после учёта дневного трафика</span></div>', unsafe_allow_html=True)
    sub = substitution_table(ct, ca, mm)
    ordered = sub.sort_values("Замещение (очищенная связь)", ascending=False)
    strength = -ordered["Замещение (очищенная связь)"]
    fig = go.Figure(go.Bar(
        x=ordered["Замещение (очищенная связь)"], y=ordered["Аналог в кафе"], orientation="h",
        marker=dict(color=strength, colorscale=[[0, "#2a2a2a"], [0.5, "#7FB2FF"], [1, "#FFB020"]],
                    cmin=-0.1, cmax=0.5, line=dict(width=0)),
        text=[f"{v:.2f}" for v in ordered["Замещение (очищенная связь)"]], textposition="outside",
        textfont=dict(size=14, color="#FFFFFF", family="Montserrat"),
        customdata=ordered["Блюдо столовой"],
        hovertemplate="%{y}<br>Блюдо столовой: %{customdata}<br>Сила: %{x:.2f}<extra></extra>",
    ))
    fig.update_layout(
        template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Montserrat", color="#BBBBBB"), height=380,
        margin=dict(l=10, r=40, t=10, b=10), bargap=0.45,
        xaxis=dict(range=[-0.7, 0.3], zeroline=True, zerolinecolor="#555", showgrid=False, color="#777"),
        yaxis=dict(showgrid=False, color="#FFFFFF", tickfont=dict(size=14, color="#FFFFFF", family="Montserrat"), automargin=True),
    )
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

    st.markdown('<div class="sub">Связь с загрузкой столовой</div>', unsafe_allow_html=True)
    load_col = "Связь аналога с загрузкой столовой"
    ord2 = sub.sort_values(load_col, ascending=True)
    fig2 = go.Figure(go.Bar(
        x=ord2[load_col], y=ord2["Аналог в кафе"], orientation="h",
        marker=dict(color=ord2[load_col], colorscale=[[0, "#2a2a2a"], [0.5, "#7FB2FF"], [1, "#FFFFFF"]],
                    cmin=-0.2, cmax=1, line=dict(width=0)),
        text=[f"{v:.2f}" for v in ord2[load_col]], textposition="outside",
        textfont=dict(size=14, color="#FFFFFF", family="Montserrat"),
        customdata=ord2["Блюдо столовой"],
        hovertemplate="%{y}<br>Блюдо столовой: %{customdata}<br>Связь с загрузкой: %{x:.2f}<extra></extra>",
    ))
    fig2.update_layout(
        template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Montserrat", color="#BBBBBB"), height=380,
        margin=dict(l=10, r=40, t=10, b=10), bargap=0.45,
        xaxis=dict(range=[-0.3, 1.1], zeroline=True, zerolinecolor="#555", showgrid=False, color="#777"),
        yaxis=dict(showgrid=False, color="#FFFFFF", tickfont=dict(size=14, color="#FFFFFF", family="Montserrat"), automargin=True),
    )
    st.plotly_chart(fig2, use_container_width=True, config={"displayModeBar": False})
    st.markdown('<div style="text-align:center;color:#FFFFFF;opacity:.85;font-size:.85rem;">Высокая связь означает, что аналог покупают чаще в загруженные дни. Это общий спрос, а не замещение.</div>', unsafe_allow_html=True)

elif view == VIEWS[5]:
    st.markdown('<div class="hero">Правила системы<span>Меняйте условия — таблица рекомендаций пересчитается</span></div>', unsafe_allow_html=True)
    p = load_rules()
    st.markdown('<div class="sub">Когда советовать кафе или столовую</div>', unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    with c1:
        p["r1_queue_min"] = st.number_input("Очередь в столовой, с которой советуем кафе (человек за 15 минут)", 1, 80, int(p["r1_queue_min"]), key="r1q")
        p["r2_cafe_max"] = st.number_input("Кафе загружено, перестаём отправлять туда людей (человек за 15 минут)", 1, 80, int(p["r2_cafe_max"]), key="r2c")
        p["r3_cafe_stop"] = st.number_input("Кафе переполнено, туда никого не направляем (человек за 15 минут)", 1, 80, int(p["r3_cafe_stop"]), key="r3c")
    with c2:
        p["r4_salad_min"] = st.number_input("Салатов в столовой за 15 минут, с которых предлагаем салат из кафе", 1, 30, int(p["r4_salad_min"]), key="r4s")
        p["r4_offer_per_hour"] = st.number_input("Не больше предложений салата из кафе в час", 1, 30, int(p["r4_offer_per_hour"]), key="r4h")
        p["r5_monday_push"] = st.text_input("Понедельник: время первого сообщения (ЧЧ:ММ)", str(p["r5_monday_push"]), key="r5t")
    st.markdown('<div class="sub">Остатки и пятница</div>', unsafe_allow_html=True)
    d1, d2 = st.columns(2)
    with d1:
        p["r6_time"] = st.text_input("Во сколько проверять остатки еды (ЧЧ:ММ)", str(p["r6_time"]), key="r6t")
        p["r6_leftover_min"] = st.number_input("Скидка, если осталось не меньше порций", 1, 100, int(p["r6_leftover_min"]), key="r6l")
        p["r6_discount_pct"] = st.number_input("Размер скидки на остатки, %", 0, 90, int(p["r6_discount_pct"]), key="r6d")
    with d2:
        p["r7_cut_min_pct"] = st.number_input("Пятница: готовить меньше, минимум %", 0, 90, int(p["r7_cut_min_pct"]), key="r7a")
        p["r7_cut_max_pct"] = st.number_input("Пятница: готовить меньше, максимум %", 0, 90, int(p["r7_cut_max_pct"]), key="r7b")
    if st.button("Сохранить правила", key="save_rules"):
        old = load_rules()
        save_rules(p)
        changed = changes_text(old, p)
        text = student_advice(p, profile15(ct), profile15(ca))
        if changed is None:
            st.info("Изменений нет, сообщение не отправлено.")
        else:
            try:
                peers = vk_recipients()
            except Exception as ex:
                peers = []
                st.warning(f"Правила сохранены, но получатели из VK не получены: {ex}")
            if peers:
                sent, errors = 0, []
                for pid in peers:
                    try:
                        vk_send(text, pid)
                        sent += 1
                    except Exception as ex:
                        errors.append(f"id {pid}: {ex}")
                st.success(f"Правила сохранены. Отправлено получателям: {sent} из {len(peers)}.")
                st.caption("Получатели: " + ", ".join(str(x) for x in peers))
                for err in errors:
                    st.caption(err)
            elif not st.session_state.get("_vk_warned"):
                st.info("Пока никто не писал сообществу, поэтому отправлять некому. Попросите пользователей написать сообществу.")
    st.markdown('<div style="text-align:center;color:#FFFFFF;opacity:.85;font-size:.85rem;">Изменения правил отправляются всем, кто писал сообществу ВКонтакте.</div>', unsafe_allow_html=True)

elif view == VIEWS[3]:
    st.markdown('<div class="hero">Расчёты и сравнения<span>Средние, лаг, замещение</span></div>', unsafe_allow_html=True)
    peak_svc, off_svc = service_compare(ct)
    m = st.columns(4)
    m[0].metric("Обслуживание в пике (мин)", peak_svc)
    m[1].metric("Обслуживание вне пика (мин)", off_svc)
    m[2].metric("Лаг пика кафе (мин)", f"{lag_table(ct, ca)['Лаг (мин)'].median():.0f}")
    m[3].metric("Замещение: салат", f"{substitution_table(ct, ca, mm).iloc[-1]['Замещение (очищенная связь)']:.2f}", help="Сила связи от −1 до 1. Ниже нуля — когда в столовой покупают салат, в кафе его покупают меньше.")

    st.markdown('<div class="sub">Средние по дням недели</div>', unsafe_allow_html=True)
    render_table(averages_table(ct, ca))

    st.markdown('<div class="sub">Лаг пика кафе по дням</div>', unsafe_allow_html=True)
    render_table(lag_table(ct, ca))

    st.markdown('<div class="sub">Замещение и связь с пиком</div>', unsafe_allow_html=True)
    render_table(substitution_table(ct, ca, mm))
elif view == VIEWS[4]:
    st.markdown('<div class="hero">Рекомендации администратору<span>Как сократить списания и очереди на неделю 30.11 – 04.12</span></div>', unsafe_allow_html=True)

    st.markdown('<div class="sub">Главное: университет выбрасывает много еды</div>', unsafe_allow_html=True)
    c = st.columns(3)
    c[0].metric("Списано за 2 недели", "449 порций", help="27% приготовленной еды. Это около 34,8 тыс ₽ себестоимости.")
    c[1].metric("Пятница: доля списаний", "48%", help="В среду и четверг списывается около 17%. В пятницу почти половина еды уходит в отходы.")
    c[2].metric("Больше всего теряем", "Котлета", help="Котлета с пюре: 31% приготовленного списывается, это 15 тыс ₽ за 2 недели.")

    st.markdown('<div class="sub">Что делать: сначала остатки и готовка, потом очередь</div>', unsafe_allow_html=True)
    rules = build_rules(load_rules())
    rows_html = "".join("<tr>" + "".join(f"<td>{v}</td>" for v in r) + "</tr>" for r in rules.values.tolist())
    head_html = "".join(f"<th>{c}</th>" for c in rules.columns)
    st.markdown(f'<div class="glass"><table class="rules-tbl"><thead><tr>{head_html}</tr></thead><tbody>{rows_html}</tbody></table></div>', unsafe_allow_html=True)

    st.markdown('<div class="sub">Сколько готовить на неделю, порций</div>', unsafe_allow_html=True)
    q_pct = int(slider_component(label="Запас: хватит в этом % дней", min=50, max=95, step=5, value=80, default=80, key="plan_q") or 80)
    render_table(plan_table(ct, pr, q_pct / 100))

    st.markdown('<div class="sub">Ожидаемый эффект за 14 дней проверки</div>', unsafe_allow_html=True)
    bt = backtest_summary(ct, pr, q_pct / 100)
    e = st.columns(4)
    e[0].metric("Списания, порций", f"{bt['fw']} → {bt['mw']}", help="Было → стало, если готовить по плану.")
    e[1].metric("Экономия, ₽", f"{bt['saving']:,.0f}".replace(",", " "))
    e[2].metric("Нехватка, порций", f"{bt['sh']}", help="Столько раз студентам не хватило порции.")
    e[3].metric("Чистый эффект, ₽", f"{bt['net']:,.0f}".replace(",", " "), help="Экономия минус упущенная прибыль от нехватки.")
    st.caption(f"Расчёт по 14 дням истории при запасе {q_pct}%. Перед внедрением стоит проверить на одном корпусе в течение 2–4 недель.")
