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
nav_component = components.declare_component("food_nav", path=str(DATA_DIR / "nav_component"))

DAYS = ["Пн", "Вт", "Ср", "Чт", "Пт"]
VIEWS = ["Расчёты", "Тепловая карта", "Блюда-заменители", "Таблицы", "Рекомендации", "Правила"]

st.set_page_config(page_title="Умный фуд-хаб", layout="wide")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@200;300;400;500;600;700&display=swap');
@import url('https://fonts.googleapis.com/css2?family=Unbounded:wght@200;300;400&display=swap');
html, body, .stApp, [class*="css"] {background:#000 !important; color:#EDEDED; font-family:'Inter', 'Segoe UI', sans-serif;}
header[data-testid="stHeader"], [data-testid="stDecoration"], [data-testid="stToolbar"], [data-testid="stStatusWidget"] {display:none !important;}
.block-container {padding-top:0.2rem; padding-bottom:0 !important; max-width:1240px;}
[data-testid="stBottom"], [data-testid="stBottomBlockContainer"] {display:none !important; height:0 !important; padding:0 !important;}
[data-testid="stMain"] section.main, [data-testid="stAppViewContainer"] {padding-bottom:0 !important;}
html, body, [data-testid="stAppViewContainer"], [data-testid="stMain"], section.main {scroll-behavior:smooth !important;}
@keyframes fadeUp {from {opacity:0; transform:translateY(14px);} to {opacity:1; transform:none;}}
.brand, .hero, .line {animation:fadeUp 1.1s ease-out both;}
.st-key-tb_left, .st-key-tb_right {position:fixed; top:6px; z-index:100000; width:230px;}
.st-key-tb_left {left:12px;}
.st-key-tb_right {right:12px;}
.st-key-tb_left div[data-testid="stButton"] button, .st-key-tb_right div[data-testid="stButton"] button {width:230px !important; min-width:230px; height:40px; min-height:40px; padding:0 14px; border-radius:999px; font-size:12px; letter-spacing:.12em;}
/* вкладки раздела «Расчёты»: по центру, крупнее, разделены белыми линиями */
div[role="tablist"] {display:flex !important; justify-content:center !important; width:100% !important; gap:0 !important;}
button[role="tab"] {padding:.6rem 1.6rem !important; flex:0 0 auto !important;}
button[role="tab"] p, button[role="tab"] div {color:#FFFFFF !important; font-size:1.08rem !important; font-weight:500 !important; letter-spacing:.06em;}
button[role="tab"] + button[role="tab"] {border-left:2px solid #FFFFFF !important;}
div[data-baseweb="tab-highlight"], div[role="tablist"] + div > div {background-color:#FFFFFF !important;}
[data-testid="stPlotlyChart"], [data-testid="stPlotlyChart"] > div, .js-plotly-plot, .plot-container, .main-svg {background:transparent !important;}
.main-svg .bg {fill:transparent !important;}
/* разделы «Расчёты»: обычный текст, кликабельный, выбранный подчёркнут */
.st-key-subtab_ts button, .st-key-subtab_hm button, .st-key-subtab_sub button, .st-key-subtab_tbl button {background:transparent !important; border:none !important; box-shadow:none !important; color:#FFFFFF !important; padding:6px 4px !important; min-height:auto !important; height:auto !important; width:100% !important; transform:none !important;}
.st-key-subtab_ts button p, .st-key-subtab_hm button p, .st-key-subtab_sub button p, .st-key-subtab_tbl button p {color:#FFFFFF !important; font-size:.95rem !important; font-weight:400 !important; letter-spacing:.06em !important; margin:0 !important; white-space:nowrap !important;}
.st-key-subtab_ts button, .st-key-subtab_hm button, .st-key-subtab_sub button, .st-key-subtab_tbl button:hover {text-shadow:0 0 14px rgba(255,255,255,.7);}
.st-key-subtab_ts button[kind="primary"], .st-key-subtab_hm button[kind="primary"], .st-key-subtab_sub button[kind="primary"], .st-key-subtab_tbl button[kind="primary"] {background:transparent !important; border:none !important; box-shadow:none !important;}
.st-key-subtab_ts button[kind="primary"] p, .st-key-subtab_hm button[kind="primary"] p, .st-key-subtab_sub button[kind="primary"] p, .st-key-subtab_tbl button[kind="primary"] p {font-weight:600 !important; text-decoration:underline; text-underline-offset:8px; text-decoration-thickness:2px;}
.qr-help {color:#FFFFFF; font-size:1.05rem; letter-spacing:.04em; line-height:1.6; padding-top:.6rem;}
.qr-help .qr-title {font-weight:500; letter-spacing:.16em; text-transform:uppercase; margin-bottom:.6rem;}
.qr-help ol {padding-left:1.3rem; margin:0;}
[data-testid="stImage"] img {border-radius:18px; border:1px solid rgba(255,255,255,.8); box-shadow:0 0 30px 6px rgba(255,255,255,.22); padding:12px; background:#FFFFFF;}
/* оформление «liquid glass»: полупрозрачные стеклянные панели с размытием и бликом */
:where(div[data-testid="stButton"]) button {background:rgba(255,255,255,.08) !important; -webkit-backdrop-filter:blur(18px) saturate(170%); backdrop-filter:blur(18px) saturate(170%);
  border:1px solid rgba(255,255,255,.38) !important; border-radius:18px !important; color:#FFFFFF !important;
  box-shadow:inset 0 1px 0 rgba(255,255,255,.35), inset 0 -1px 0 rgba(255,255,255,.08), 0 10px 30px rgba(0,0,0,.35) !important;
  transition:transform .25s ease, box-shadow .25s ease, background .25s ease !important;}
:where(div[data-testid="stButton"]) button:hover {background:rgba(255,255,255,.16) !important;
  box-shadow:inset 0 1px 0 rgba(255,255,255,.5), 0 12px 36px rgba(0,0,0,.4), 0 0 24px rgba(255,255,255,.25) !important; transform:translateY(-2px);}
:where(div[data-testid="stButton"]) button[kind="primary"] {background:rgba(255,255,255,.2) !important;}
div[data-testid="stMetric"] {background:rgba(255,255,255,.06) !important; -webkit-backdrop-filter:blur(18px) saturate(160%); backdrop-filter:blur(18px) saturate(160%);
  border:1px solid rgba(255,255,255,.3) !important; border-radius:18px !important;
  box-shadow:inset 0 1px 0 rgba(255,255,255,.3), 0 10px 30px rgba(0,0,0,.3) !important;}
div[data-testid="stAlert"] {background:rgba(255,255,255,.07) !important; border:1px solid rgba(255,255,255,.3) !important; border-radius:16px !important;
  -webkit-backdrop-filter:blur(18px) saturate(160%); backdrop-filter:blur(18px) saturate(160%); color:#FFFFFF !important;
  box-shadow:inset 0 1px 0 rgba(255,255,255,.3), 0 10px 30px rgba(0,0,0,.3) !important;}
div[data-baseweb="input"] {background:rgba(255,255,255,.06) !important; border:1px solid rgba(255,255,255,.3) !important; border-radius:14px !important;
  -webkit-backdrop-filter:blur(16px); backdrop-filter:blur(16px); box-shadow:inset 0 1px 0 rgba(255,255,255,.25) !important;}
div[data-baseweb="input"] input {background:transparent !important; color:#FFFFFF !important;}
[data-testid="stPlotlyChart"] {background:rgba(255,255,255,.035); border:1px solid rgba(255,255,255,.14); border-radius:20px; padding:10px 6px;
  -webkit-backdrop-filter:blur(14px) saturate(150%); backdrop-filter:blur(14px) saturate(150%);
  box-shadow:inset 0 1px 0 rgba(255,255,255,.18), 0 12px 36px rgba(0,0,0,.35);}
/* единый шрифт сайта */
.stApp, .stApp p, .stApp span, .stApp div, .stApp label, .stApp button, .stApp input, .stApp textarea,
.stApp td, .stApp th, .stApp li, .stApp a, .stApp h1, .stApp h2, .stApp h3, .stApp h4 {font-family:'Inter','Segoe UI',sans-serif !important;}
.brand, .hero, .intro-title {font-family:'Unbounded','Inter',sans-serif !important;}
.brand {text-align:center; font-weight:200; font-size:3.2rem; letter-spacing:.22em; margin:4.2rem 0 1.6rem 0; text-transform:uppercase;}
.line {width:92vw; height:1.5px; margin:0 0 1.8rem calc(50% - 46vw); border-radius:2px; background:#FFFFFF; opacity:1; box-shadow:0 0 8px 1px rgba(255,255,255,.5);}
.hero {text-align:center; font-weight:300; font-size:1.6rem; letter-spacing:.12em; margin:0 0 1.6rem 0;}
.hero span {display:block; font-size:.75rem; font-weight:400; letter-spacing:.3em; color:#FFFFFF; opacity:1; margin-top:.6rem; text-transform:uppercase;}
.sub {display:flex; align-items:center; justify-content:center; gap:.9rem; text-align:center; font-weight:500; letter-spacing:.22em; text-transform:uppercase; font-size:.9rem; color:#FFFFFF; opacity:.95; text-shadow:0 0 12px rgba(255,255,255,.25); margin:1.6rem 0 .6rem 0;}
.sub::before, .sub::after {content:""; width:2px; height:1.1em; background:#FFFFFF; border-radius:2px; opacity:.85;}
.glass {background:rgba(255,255,255,.07); -webkit-backdrop-filter:blur(16px) saturate(140%); backdrop-filter:blur(16px) saturate(140%); border:1px solid rgba(255,255,255,.4); border-radius:18px; padding:6px 10px; margin:.4rem 0 1rem 0; overflow-x:auto; box-shadow:inset 0 1px 0 rgba(255,255,255,.28), 0 10px 36px rgba(0,0,0,.45);}
.rules-tbl {width:100%; border-collapse:collapse; font-size:.86rem; color:#FFFFFF; font-family:'Inter', sans-serif;}
.rules-tbl th {text-align:left; font-weight:500; letter-spacing:.12em; text-transform:uppercase; font-size:.72rem; color:#E6E6E6; padding:10px 14px; border-bottom:1px solid rgba(255,255,255,.12); border-right:1px solid rgba(255,255,255,.04);}
.rules-tbl td {padding:11px 14px; border-bottom:1px solid rgba(255,255,255,.06); border-right:1px solid rgba(255,255,255,.02); vertical-align:top; line-height:1.45; white-space:normal; word-break:normal;}
.rules-tbl tr:hover td {background:rgba(255,255,255,.04);}
div[data-testid="stMetric"] {border:1px solid rgba(255,255,255,.22); border-radius:10px; padding:14px 18px; background:rgba(255,255,255,.02); transition:border-color .3s ease, background .3s ease;}
div[data-testid="stMetric"]:hover {border-color:rgba(255,255,255,.55); background:rgba(255,255,255,.05);}
@keyframes viewIn {from {opacity:0; transform:translateY(10px);} to {opacity:1; transform:none;}}
@keyframes pageFade {from {opacity:0;} to {opacity:1;}}
.block-container {animation:pageFade .5s ease-out both;}

/* кнопки переключения видов: компактные, квадрат, чёрно-белый градиент, текст всегда читается */
div[data-testid="stButton"] button {border:1px solid #FFFFFF; border-radius:4px; background:#000; color:#FFFFFF; font-family:'Inter', sans-serif; font-weight:300; font-size:.7rem; letter-spacing:.14em; text-transform:uppercase; padding:8px 8px; min-height:40px; width:100%; overflow:visible; white-space:nowrap; transition:transform .3s ease, box-shadow .3s ease, border-color .3s ease;}
div[data-testid="stButton"] button p {white-space:nowrap !important; overflow:visible !important; text-overflow:clip !important; color:#FFFFFF !important; font-family:'Inter', sans-serif; font-size:.7rem; letter-spacing:.14em; text-transform:uppercase; margin:0; mix-blend-mode:difference;}
div[data-testid="stButton"] button:hover, div[data-testid="stButton"] button[kind="primary"], div[data-testid="stButton"] button[data-testid="stBaseButton-primary"] {background:#000; color:#FFFFFF; font-weight:500;}
div[data-testid="stButton"] button[kind="primary"], div[data-testid="stButton"] button[data-testid="stBaseButton-primary"] {border-color:#FFFFFF; box-shadow:0 0 18px 3px rgba(255,255,255,.4);}
div[data-testid="stButton"] button:hover {transform:translateY(-2px); border-color:#FFFFFF; box-shadow:0 0 34px 10px rgba(255,255,255,.85), 0 0 110px 30px rgba(255,255,255,.35);}
div[data-testid="stButton"] button:focus {outline:none; box-shadow:none;}
div[data-testid="stMetricLabel"] p {white-space:normal !important; overflow:visible !important; text-overflow:clip !important; font-size:.72rem !important; letter-spacing:.08em; text-transform:uppercase; opacity:.75;}
div[data-testid="stMetricValue"] {font-weight:300;}
</style>
""", unsafe_allow_html=True)


# ---------- стартовый экран: выбор роли и вход администратора ----------
# ---------- индикатор прокрутки: тонкая полоска справа, ниже верхних кнопок, плавное движение ----------
components.html("""
<script>
(function () {
  const win = window.parent, doc = win.document;
  if (win.__scrollRail) return;
  win.__scrollRail = true;
  const style = doc.createElement('style');
  style.textContent = `
    html, body, [data-testid="stMain"], section.main, [data-testid="stAppViewContainer"] {scrollbar-width:none !important;}
    html::-webkit-scrollbar, body::-webkit-scrollbar, [data-testid="stMain"]::-webkit-scrollbar,
    section.main::-webkit-scrollbar, [data-testid="stAppViewContainer"]::-webkit-scrollbar {width:0 !important; height:0 !important; display:none !important;}
    #scroll-rail {position:fixed; right:10px; top:76px; bottom:24px; width:4px; border-radius:4px;
      background:rgba(255,255,255,.10); z-index:999; pointer-events:none; display:none;}
    #scroll-thumb {position:absolute; left:0; right:0; top:0; height:30px; border-radius:4px;
      background:linear-gradient(180deg,#FFFFFF,#8A8A8A); box-shadow:0 0 10px rgba(255,255,255,.4);}`;
  doc.head.appendChild(style);
  const rail = doc.createElement('div'); rail.id = 'scroll-rail';
  const thumb = doc.createElement('div'); thumb.id = 'scroll-thumb';
  rail.appendChild(thumb); doc.body.appendChild(rail);

  let active = null;
  let curTop = 0, curH = 30, tgtTop = 0, tgtH = 30, shown = false;

  function scroller() {
    if (active && active.isConnected && active.scrollHeight > active.clientHeight + 4) return active;
    const cands = [doc.querySelector('[data-testid="stMain"]'), doc.querySelector('section.main'), doc.scrollingElement];
    return cands.find(el => el && el.scrollHeight > el.clientHeight + 4) || doc.scrollingElement;
  }

  function measure() {
    const el = scroller();
    const max = el.scrollHeight - el.clientHeight;
    if (max <= 4) { shown = false; rail.style.display = 'none'; return; }
    if (!shown) { shown = true; rail.style.display = 'block'; }
    const h = rail.clientHeight;
    tgtH = Math.max(28, h * el.clientHeight / el.scrollHeight);
    const ratio = Math.min(1, Math.max(0, el.scrollTop / max));
    tgtTop = (h - tgtH) * ratio;
  }

  function frame() {
    curTop += (tgtTop - curTop) * 0.16;
    curH += (tgtH - curH) * 0.16;
    thumb.style.top = curTop + 'px';
    thumb.style.height = curH + 'px';
    requestAnimationFrame(frame);
  }

  doc.addEventListener('scroll', function (e) {
    active = (e.target === doc || e.target === doc.documentElement || e.target === doc.body) ? doc.scrollingElement : e.target;
    measure();
  }, true);
  win.addEventListener('resize', measure);
  setInterval(measure, 250);
  measure();
  requestAnimationFrame(frame);
})();
</script>
""", height=0)

def _read_secret(name):
    value = os.environ.get(name, "")
    if not value:
        try:
            value = st.secrets.get(name, "")
        except Exception:
            value = ""
    return str(value).strip()


def _admin_token():
    """Подтверждение входа для ссылок: хэш от пароля администратора, сам пароль в ссылке не появляется."""
    import hashlib
    import hmac
    pwd = _read_secret("ADMIN_PASSWORD")
    if not pwd:
        return ""
    return hmac.new(pwd.encode("utf-8"), b"foodhub-admin", hashlib.sha256).hexdigest()


def _set_role(role):
    st.session_state["_role"] = role


def _open_login():
    st.session_state["_want_login"] = True


def _back_to_roles():
    st.session_state.pop("_want_login", None)
    st.session_state.pop("_login_err", None)


def _reset_role():
    for key in ("_role", "_want_login", "_login_err"):
        st.session_state.pop(key, None)
    st.query_params.clear()


def _try_admin_login():
    import hmac
    real_login = _read_secret("ADMIN_LOGIN")
    real_pwd = _read_secret("ADMIN_PASSWORD")
    if not real_login or not real_pwd:
        st.session_state["_login_err"] = "Вход не настроен: в секретах не заданы ADMIN_LOGIN и ADMIN_PASSWORD."
        return
    login = st.session_state.get("adm_login", "").strip()
    pwd = st.session_state.get("adm_pwd", "")
    if hmac.compare_digest(login, real_login) and hmac.compare_digest(pwd, real_pwd):
        st.session_state["_role"] = "admin"
        st.session_state.pop("_login_err", None)
        st.session_state.pop("_want_login", None)
        st.query_params["role"] = "admin"
        st.query_params["k"] = _admin_token()
    else:
        st.session_state["_login_err"] = "Неверный логин или пароль."


if not st.session_state.get("_role"):
    import hmac as _hmac
    _tok = _admin_token()
    if _tok and st.query_params.get("role") == "admin" and _hmac.compare_digest(st.query_params.get("k", ""), _tok):
        st.session_state["_role"] = "admin"
    else:
        components.html("<script>(function(){})();</script>", height=0)
if not st.session_state.get("_role"):
    st.markdown("""
<style>
@keyframes introUp {from {opacity:0; transform:translateY(70px);} to {opacity:1; transform:none;}}
@keyframes introFade {from {opacity:0;} to {opacity:1;}}
@keyframes introLine {from {transform:scaleX(0); opacity:0;} to {transform:scaleX(1); opacity:1;}}
.intro-wrap {display:flex; flex-direction:column; align-items:center; justify-content:center; text-align:center; padding-top:14vh; margin-bottom:1.2rem;}
.intro-title {font-weight:200; font-size:3.6rem; letter-spacing:.24em; text-transform:uppercase; color:#FFFFFF;
  margin:0; animation:introUp 1.6s cubic-bezier(.2,.7,.2,1) both;}
.intro-line {width:min(520px,70vw); height:2px; margin:1.6rem auto 1.4rem auto; background:#FFFFFF; border-radius:2px;
  transform-origin:center; animation:introLine 1.2s .9s ease-out both; box-shadow:0 0 14px 2px rgba(255,255,255,.5);}
.intro-sub {font-weight:300; font-size:1rem; letter-spacing:.18em; text-transform:uppercase; color:#FFFFFF;
  margin:0; animation:introFade 1.4s 1.5s ease-out both;}
.intro-role {font-weight:400; font-size:1.1rem; letter-spacing:.22em; text-transform:uppercase; color:#FFFFFF;
  margin-top:2rem; animation:introFade 1.4s 1.9s ease-out both;}
div[data-testid="stColumn"] {animation:introFade 1.2s 2.1s ease-out both;}
</style>
""", unsafe_allow_html=True)

    if st.session_state.get("_want_login"):
        st.markdown("""
<div class="intro-wrap">
  <div class="intro-title">Умный фуд-хаб</div>
  <div class="intro-line"></div>
  <div class="intro-role">Вход для администратора</div>
</div>
""", unsafe_allow_html=True)
        _, mid, _ = st.columns([1, 1.2, 1])
        with mid:
            st.text_input("Логин", key="adm_login")
            st.text_input("Пароль", type="password", key="adm_pwd")
            if st.session_state.get("_login_err"):
                st.error(st.session_state["_login_err"])
            b1, b2 = st.columns(2)
            with b1:
                st.button("Войти", key="btn_login", on_click=_try_admin_login, use_container_width=True)
            with b2:
                st.button("Назад", key="btn_back", on_click=_back_to_roles, use_container_width=True)
        st.stop()

    st.markdown("""
<div class="intro-wrap">
  <div class="intro-title">Умный фуд-хаб</div>
  <div class="intro-line"></div>
  <div class="intro-sub">Балансировка потоков столовой и кафе</div>
  <div class="intro-role">Выбери свою роль</div>
</div>
""", unsafe_allow_html=True)
    _, c1, c2, _ = st.columns([1, 1, 1, 1], gap="medium")
    with c1:
        st.button("СТУДЕНТ", key="role_student", on_click=_set_role, args=("student",), use_container_width=True)
    with c2:
        st.button("АДМИНИСТРАТОР", key="role_admin", on_click=_open_login, use_container_width=True)
    st.stop()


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
        font=dict(family="Inter", color="#BBBBBB"), height=340,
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


def student_advice(p, queue_now, cafe_now):
    """Совет студенту по текущему числу чеков за 15 минут и порогам правил (без привязки ко времени)."""
    r1, r2, r3 = p["r1_queue_min"], p["r2_cafe_max"], p["r3_cafe_stop"]
    if queue_now >= r1:
        if cafe_now >= r3:
            return "И столовая, и кафе сейчас заполнены. Лучше подойти немного позже."
        if cafe_now >= r2:
            return "В столовой очередь, кафе тоже загружено. Лучше подойти немного позже."
        return "В столовой сейчас очередь. Лучше пообедать в кафе у входа, там пока свободно."
    if cafe_now >= r2:
        return "Столовая сейчас свободна, а кафе уже заполнено. Лучше пообедать в столовой."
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


CURRENT_FILE = DATA_DIR / "current_load.json"


def save_current(queue, cafe, cafe2=None):
    import json
    CURRENT_FILE.write_text(json.dumps({"queue": queue, "cafe": cafe, "cafe2": cafe2}), encoding="utf-8")


def load_current():
    import json
    if not CURRENT_FILE.exists():
        return None
    try:
        return json.loads(CURRENT_FILE.read_text(encoding="utf-8"))
    except Exception:
        return None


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

if st.session_state.get("_role") == "student":
    components.html("<script>(function(){})();</script>", height=0)
    st.markdown('<div class="brand">Умный фуд-хаб</div><div class="line"></div>', unsafe_allow_html=True)
    _outer = st.columns([1, 3, 1])
    with _outer[1]:
        _qcol, _icol = st.columns([1, 1.1], gap="large")
        with _qcol:
            _qr_path = DATA_DIR / "qr.jpg"
            if _qr_path.exists():
                st.image(str(_qr_path), width=300)
            else:
                st.warning("Файл qr.jpg не найден в папке проекта.")
        with _icol:
            st.markdown("""
<div class="qr-help">
  <div class="qr-title">Инструкция:</div>
  <ol>
    <li>Перейти по QR-коду</li>
    <li>Отправить сообщение сообществу, чтобы бот мог вам писать</li>
  </ol>
</div>
""", unsafe_allow_html=True)
    import json as _json
    _places_file = DATA_DIR / "places.json"
    try:
        _places = _json.loads(_places_file.read_text(encoding="utf-8")) if _places_file.exists() else {}
    except Exception:
        _places = {}
    _items = [p for p in _places.get("places", []) if p.get("lat") is not None and p.get("lon") is not None]
    if _items:
        import plotly.graph_objects as go
        _rules = load_rules()
        _cur = load_current() or {}
        _WHITE, _ORANGE, _RED = [255, 255, 255], [255, 176, 32], [255, 77, 77]
        _LEGEND = {"свободно": "#4ADE80", "загружено": "#FFB020", "очередь": "#FF4D4D"}

        def _level(p, value):
            if value is None:
                return "нет данных", [160, 160, 160]
            if p.get("type") == "cafeteria":
                return ("очередь", _RED) if value >= _rules["r1_queue_min"] else ("свободно", _WHITE)
            if value >= _rules["r3_cafe_stop"]:
                return "перегружено", _RED
            if value >= _rules["r2_cafe_max"]:
                return "загружено", _ORANGE
            return "свободно", _WHITE

        _rows = []
        for p in _items:
            _value = _cur.get(p.get("load_key", "queue" if p.get("type") == "cafeteria" else "cafe"))
            _lvl, _color = _level(p, _value)
            _rows.append({"name": p["name"], "lat": float(p["lat"]), "lon": float(p["lon"]), "color": _color,
                          "label": f"{p['name']}: {_lvl}" + (f" ({_value})" if _value is not None else "")})

        st.markdown('<div style="text-align:center;color:#FFFFFF;margin-top:1.6rem;font-size:.9rem;letter-spacing:.14em;text-transform:uppercase;">Столовая и кафе на карте</div>', unsafe_allow_html=True)
        import json as _json_map
        _mk = [{"lat": r["lat"], "lon": r["lon"], "label": r["label"],
                "color": "#%02x%02x%02x" % tuple(r["color"])} for r in _rows]
        _clat = sum(r["lat"] for r in _rows) / len(_rows)
        _clon = sum(r["lon"] for r in _rows) / len(_rows)
        _leaf_html = """<!DOCTYPE html><html><head><meta charset="utf-8">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap"/>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/ol@10.2.1/ol.css"/>
<style>
  html, body { margin:0; background:transparent; }
  #map { height:460px; border-radius:22px; overflow:hidden; background:#0b0b0b;
    border:1px solid rgba(255,255,255,.28);
    box-shadow:inset 0 1px 0 rgba(255,255,255,.28), 0 16px 44px rgba(0,0,0,.5); }
  .ol-layer:first-child { filter: invert(100%) hue-rotate(180deg) brightness(0.85) contrast(0.9); }
  .fh-label { background:rgba(18,18,18,.55); color:#FFFFFF; border:1px solid rgba(255,255,255,.4);
    border-radius:999px; font-family:Inter,Segoe UI,sans-serif; font-size:13px; font-weight:500;
    padding:5px 13px; letter-spacing:.02em; white-space:nowrap; pointer-events:none;
    -webkit-backdrop-filter:blur(12px) saturate(160%); backdrop-filter:blur(12px) saturate(160%);
    box-shadow:inset 0 1px 0 rgba(255,255,255,.35), 0 8px 22px rgba(0,0,0,.45); }
  .ol-zoom { top:12px; left:12px; }
  .ol-zoom button { width:34px; height:34px; margin:3px; border-radius:12px !important;
    background:rgba(255,255,255,.10) !important; color:#FFFFFF !important; font-size:18px;
    border:1px solid rgba(255,255,255,.35) !important;
    -webkit-backdrop-filter:blur(12px); backdrop-filter:blur(12px);
    box-shadow:inset 0 1px 0 rgba(255,255,255,.35), 0 6px 16px rgba(0,0,0,.35); }
  .ol-zoom button:hover { background:rgba(255,255,255,.22) !important; }
  .ol-attribution { background:rgba(0,0,0,.45) !important; color:#AAAAAA !important; font-size:10px;
    border-radius:10px 0 0 0; padding:2px 8px; }
  .ol-attribution a { color:#CCCCCC !important; }
</style></head><body>
<div id="map"></div>
<script src="https://cdn.jsdelivr.net/npm/ol@10.2.1/dist/ol.js"></script>
<script>
  var pts = __DATA__;
  function withAlpha(hex, a) {
    var n = parseInt(hex.slice(1), 16);
    return 'rgba(' + ((n >> 16) & 255) + ',' + ((n >> 8) & 255) + ',' + (n & 255) + ',' + a + ')';
  }
  var features = pts.map(function (p) {
    var f = new ol.Feature({ geometry: new ol.geom.Point(ol.proj.fromLonLat([p.lon, p.lat])) });
    f.set('color', p.color);
    return f;
  });
  var vectorLayer = new ol.layer.Vector({
    source: new ol.source.Vector({ features: features }),
    style: function (feature) {
      var c = feature.get('color');
      return [
        new ol.style.Style({ image: new ol.style.Circle({
          radius: 11,
          fill: new ol.style.Fill({ color: withAlpha(c, 0.22) }), stroke: null }) }),
        new ol.style.Style({ image: new ol.style.Circle({
          radius: 7,
          fill: new ol.style.Fill({ color: c }),
          stroke: new ol.style.Stroke({ color: '#FFFFFF', width: 2 }) }) })
      ];
    }
  });
  var map = new ol.Map({
    target: 'map',
    layers: [
      new ol.layer.Tile({ source: new ol.source.OSM({ attributions: '&copy; OpenStreetMap contributors' }) }),
      vectorLayer
    ],
    view: new ol.View({ center: ol.proj.fromLonLat([__CLON__, __CLAT__]), zoom: 16 })
  });
  pts.forEach(function (p) {
    var el = document.createElement('div');
    el.className = 'fh-label';
    el.textContent = p.label;
    map.addOverlay(new ol.Overlay({
      element: el,
      position: ol.proj.fromLonLat([p.lon, p.lat]),
      positioning: 'bottom-center',
      offset: [0, -16],
      stopEvent: false
    }));
  });
</script></body></html>"""
        _leaf_html = (_leaf_html.replace("__DATA__", _json_map.dumps(_mk, ensure_ascii=False))
                      .replace("__CLAT__", str(_clat)).replace("__CLON__", str(_clon)))
        components.html(_leaf_html, height=470)
        _leg = " ".join(f'<span style="display:inline-block;margin:4px 5px;padding:6px 14px;border-radius:999px;background:rgba(255,255,255,.07);border:1px solid rgba(255,255,255,.25);box-shadow:inset 0 1px 0 rgba(255,255,255,.25);"><span style="color:{c};">&#9679;</span> {n}</span>' for n, c in _LEGEND.items())
        st.markdown(f'<div style="text-align:center;color:#FFFFFF;font-size:.85rem;">{_leg}</div>', unsafe_allow_html=True)
    _, mid, _ = st.columns([1, 1, 1])
    with mid:
        st.button("Сменить роль", key="btn_role_student", on_click=_reset_role, use_container_width=True)
    st.stop()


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
BG_DIM = 0.2       # яркость фото: 0 — чёрный, 1 — как есть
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

# ---------- верхняя панель: настоящие кнопки Streamlit, закреплены в углах (нажимаются без перезагрузки) ----------
def _go_rules():
    st.session_state.view = VIEWS[5]


def _go_menu():
    st.session_state.view = VIEWS[0]


with st.container(key="tb_left"):
    st.button("Выйти в меню", key="nav_exit", on_click=_reset_role)
with st.container(key="tb_right"):
    if st.session_state.view == VIEWS[5]:
        st.button("Назад", key="nav_back", on_click=_go_menu)
    else:
        st.button("Отправка VK (demo)", key="nav_vk", on_click=_go_rules)

st.markdown('<div class="brand">Умный фуд-хаб</div><div class="line"></div>', unsafe_allow_html=True)

if st.session_state.view != VIEWS[5]:
    _, b1, b2, _ = st.columns([1.2, 2, 2, 1.2], gap="small")
    with b1:
        st.button(VIEWS[0], key="btn_calc_main", on_click=set_view, args=(VIEWS[0],),
                  type="primary" if st.session_state.view == VIEWS[0] else "secondary", use_container_width=True)
    with b2:
        st.button(VIEWS[4], key="btn_rec", on_click=set_view, args=(VIEWS[4],),
                  type="primary" if st.session_state.view == VIEWS[4] else "secondary", use_container_width=True)
view = st.session_state.view


if view == VIEWS[0]:
    if "calc_sub" not in st.session_state:
        st.session_state.calc_sub = "ts"

    def _set_sub(k):
        st.session_state.calc_sub = k

    _sub = st.session_state.calc_sub
    _cols = st.columns([0.3, 2.7, 0.1, 2.5, 0.1, 2.9, 0.1, 3.3, 0.3], gap="small")
    _items = [(1, "ts", "Временные ряды"), (3, "hm", "Тепловая карта"),
              (5, "sub", "Блюда-заменители"), (7, "tbl", "Таблицы и показатели")]
    for _pos, _k, _label in _items:
        with _cols[_pos]:
            with st.container(key=f"subtab_{_k}"):
                st.button(_label, key=f"sub_{_k}", on_click=_set_sub, args=(_k,),
                          type="primary" if _sub == _k else "secondary", use_container_width=True)
    for _pos in (2, 4, 6):
        with _cols[_pos]:
            st.markdown('<div style="width:2px;height:26px;background:#FFFFFF;margin:12px auto 0 auto;"></div>', unsafe_allow_html=True)
    if _sub == "ts":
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
            font=dict(family="Inter", color="#BBBBBB"), height=460,
            margin=dict(l=10, r=10, t=10, b=10),
            legend=dict(orientation="h", y=1.08, x=0.5, xanchor="center", bgcolor="rgba(0,0,0,0)"),
            xaxis=dict(showgrid=False, tickangle=-45, color="#777"),
            yaxis=dict(gridcolor="#161616", zeroline=False, color="#777"),
        )
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
    if _sub == "hm":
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
    if _sub == "sub":
        st.markdown('<div class="hero">Топ блюд-заменителей<span>Сила замещения после учёта дневного трафика</span></div>', unsafe_allow_html=True)
        sub = substitution_table(ct, ca, mm)
        ordered = sub.sort_values("Замещение (очищенная связь)", ascending=False)
        strength = -ordered["Замещение (очищенная связь)"]
        fig = go.Figure(go.Bar(
            x=ordered["Замещение (очищенная связь)"], y=ordered["Аналог в кафе"], orientation="h",
            marker=dict(color=strength, colorscale=[[0, "#2a2a2a"], [0.5, "#7FB2FF"], [1, "#FFB020"]],
                        cmin=-0.1, cmax=0.5, line=dict(width=0)),
            text=[f"{v:.2f}" for v in ordered["Замещение (очищенная связь)"]], textposition="outside",
            textfont=dict(size=14, color="#FFFFFF", family="Inter"),
            customdata=ordered["Блюдо столовой"],
            hovertemplate="%{y}<br>Блюдо столовой: %{customdata}<br>Сила: %{x:.2f}<extra></extra>",
        ))
        fig.update_layout(
            template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            font=dict(family="Inter", color="#BBBBBB"), height=380,
            margin=dict(l=10, r=40, t=10, b=10), bargap=0.45,
            xaxis=dict(range=[-0.7, 0.3], zeroline=True, zerolinecolor="#555", showgrid=False, color="#777"),
            yaxis=dict(showgrid=False, color="#FFFFFF", tickfont=dict(size=14, color="#FFFFFF", family="Inter"), automargin=True),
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
            textfont=dict(size=14, color="#FFFFFF", family="Inter"),
            customdata=ord2["Блюдо столовой"],
            hovertemplate="%{y}<br>Блюдо столовой: %{customdata}<br>Связь с загрузкой: %{x:.2f}<extra></extra>",
        ))
        fig2.update_layout(
            template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            font=dict(family="Inter", color="#BBBBBB"), height=380,
            margin=dict(l=10, r=40, t=10, b=10), bargap=0.45,
            xaxis=dict(range=[-0.3, 1.1], zeroline=True, zerolinecolor="#555", showgrid=False, color="#777"),
            yaxis=dict(showgrid=False, color="#FFFFFF", tickfont=dict(size=14, color="#FFFFFF", family="Inter"), automargin=True),
        )
        st.plotly_chart(fig2, use_container_width=True, config={"displayModeBar": False})
        st.markdown('<div style="text-align:center;color:#FFFFFF;opacity:.85;font-size:.85rem;">Высокая связь означает, что аналог покупают чаще в загруженные дни. Это общий спрос, а не замещение.</div>', unsafe_allow_html=True)
    if _sub == "tbl":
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

elif view == VIEWS[5]:
    st.markdown('<div class="hero">Правила системы<span>Меняйте условия — таблица рекомендаций пересчитается</span></div>', unsafe_allow_html=True)
    p = load_rules()
    st.markdown('<div class="sub">Когда советовать кафе или столовую</div>', unsafe_allow_html=True)
    st.markdown('<div style="color:#FFFFFF;opacity:.9;font-size:.9rem;margin-bottom:.6rem;">Каждое число — это количество покупок (чеков) за последние 15 минут. Примерно столько же человек. Чем больше число, тем позже срабатывает совет.</div>', unsafe_allow_html=True)
    p["r1_queue_min"] = st.number_input(
        "Очередь в столовой: от скольких человек советуем кафе", 1, 80, int(p["r1_queue_min"]), key="r1q",
        help=f"Если в столовой за 15 минут покупок {int(p['r1_queue_min'])} или больше, студент получит совет пойти в кафе у входа. Поднимете число — совет будет позже, опустите — раньше.")
    p["r2_cafe_max"] = st.number_input(
        "Кафе загружено: от скольких перестаём направлять туда", 1, 80, int(p["r2_cafe_max"]), key="r2c",
        help=f"Если в кафе за 15 минут покупок {int(p['r2_cafe_max'])} или больше, а в столовой очередь, совет меняется: идите в столовую, подойдите через несколько минут.")
    p["r3_cafe_stop"] = st.number_input(
        "Кафе переполнено: от скольких туда никого не направляем", 1, 80, int(p["r3_cafe_stop"]), key="r3c",
        help=f"Если в кафе за 15 минут покупок {int(p['r3_cafe_stop'])} или больше, никого в кафе не направляем, даже если в столовой очередь.")
    st.markdown(
        f'<div style="color:#FFFFFF;font-size:.9rem;margin-top:.4rem;">Сейчас: советуем кафе, если в столовой за 15 минут от <b>{int(p["r1_queue_min"])}</b> покупок. '
        f'Кафе считаем загруженным от <b>{int(p["r2_cafe_max"])}</b>, переполненным от <b>{int(p["r3_cafe_stop"])}</b>.</div>',
        unsafe_allow_html=True)
    st.markdown('<div class="sub">Текущая загрузка</div>', unsafe_allow_html=True)
    q_now = st.number_input("Сейчас в столовой: покупок (чеков) за 15 минут", 0, 300, 12, key="q_now",
        help="Введите число из кассы за последние 15 минут. По нему строится совет студенту.")
    c_now = st.number_input("Сейчас в кафе 1: покупок (чеков) за 15 минут", 0, 300, 5, key="c_now",
        help="Введите число из кассы кафе 1 за последние 15 минут.")
    c2_now = st.number_input("Сейчас в кафе 2: покупок (чеков) за 15 минут", 0, 300, 3, key="c2_now",
        help="Введите число из кассы кафе 2 за последние 15 минут.")
    save_current(int(q_now), int(c_now), int(c2_now))
    preview = student_advice(p, q_now, c_now)
    st.markdown('<div style="color:#FFFFFF;opacity:.85;font-size:.85rem;margin-top:1.2rem;">Так будет выглядеть сообщение студентам. Оно меняется вместе с порогами и зависит от текущего времени.</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="glass" style="font-size:.95rem;color:#FFFFFF;">{preview}</div>', unsafe_allow_html=True)
    if st.button("Сохранить правила", key="save_rules"):
        old = load_rules()
        save_rules(p)
        changed = changes_text(old, p)
        text = student_advice(p, q_now, c_now)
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
