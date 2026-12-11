# Айкөл Бизнес — информационная система «Реестр социальных предпринимателей» КР
# Построена по Дорожной карте на I–III кварталы 2027 года (проект, декабрь 2026)
# Держатель реестра: МЭК КР · технический исполнитель: ГУ «Кызмат» · обмен данными: «Түндүк»
# Запуск на Mac:  python3 -m streamlit run web.py
# Данные общие для всех пользователей сайта: хранятся в файле data.json

import json
import os
from datetime import date, datetime

import pandas as pd
import streamlit as st

st.set_page_config(page_title="Айкөл Бизнес — Реестр СП", page_icon="🤝", layout="wide",
                   initial_sidebar_state="collapsed")

# ---------- Оформление ----------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Manrope:wght@300;400;500;600;700;800&display=swap');
:root{--blue:#3a63d8;--blue2:#5b82ea;--violet:#8f7cf2;--sky:#86c8ee;--ink:#1c2f66;--text:#2b3350;--mute:#6f7891;
--bg:#eef1f7;--card:#ffffff;--line:#e2e7f1;--r:24px}
html,body,[class*="css"],.stApp,.stMarkdown,button,input,textarea,select{font-family:'Manrope',sans-serif !important}
.stApp{background:var(--bg);color:var(--text)}
#MainMenu,footer,[data-testid="stToolbar"],[data-testid="stDecoration"],[data-testid="stSidebar"],
[data-testid="stSidebarCollapsedControl"],[data-testid="collapsedControl"]{display:none !important}
header[data-testid="stHeader"]{background:transparent;height:0}
.block-container{padding-top:1rem;max-width:1320px}
h1,h2,h3,h4{color:var(--ink);letter-spacing:-.01em}
h2,h3{font-weight:600}

/* ---- Шапка ---- */
.topbar{display:flex;align-items:center;justify-content:space-between;background:var(--card);border-radius:var(--r);
padding:14px 24px;margin-bottom:12px;border:1px solid var(--line)}
.brand{display:flex;align-items:center;gap:12px}
.brand-name{font-size:21px;font-weight:800;letter-spacing:.06em;color:var(--ink);line-height:1}
.brand-sub{font-size:11px;color:var(--mute);margin-top:3px}
.top-meta{display:flex;gap:8px;align-items:center}
.top-meta span{background:var(--bg);color:var(--ink);font-size:12px;font-weight:600;padding:7px 12px;border-radius:999px}

/* ---- Навигация ---- */
.stRadio{background:var(--card);border:1px solid var(--line);border-radius:var(--r);padding:8px 10px;margin-bottom:18px}
.stRadio [role="radiogroup"]{gap:4px;flex-wrap:wrap}
.stRadio [role="radiogroup"] label{padding:9px 16px;border-radius:14px;margin:0;transition:background .15s}
.stRadio [role="radiogroup"] label>div>div:not([data-testid]),
.stRadio [role="radiogroup"] label[data-baseweb="radio"]>div:first-child{display:none !important}
.stRadio [role="radiogroup"] label:hover{background:var(--bg)}
.stRadio [role="radiogroup"] label p{font-size:14px;font-weight:600;color:var(--text)}
.stRadio [role="radiogroup"] label:has(input:checked),.stRadio label[data-selected="true"]{background:var(--blue)}
.stRadio [role="radiogroup"] label:has(input:checked) p,.stRadio label[data-selected="true"] p{color:#fff !important}

/* ---- Заголовок страницы ---- */
.ph{background:var(--card);border:1px solid var(--line);border-radius:var(--r);padding:30px 34px;margin-bottom:20px}
.ph .k{font-size:13px;font-weight:700;color:var(--blue)}
.ph h1{font-size:40px;font-weight:500;margin:6px 0 6px;padding:0;color:var(--ink);line-height:1.1}
.ph p{color:var(--mute);font-size:16px;margin:0}

/* ---- Карточки ---- */
[data-testid="stVerticalBlockBorderWrapper"]{background:var(--card);border:1px solid var(--line) !important;border-radius:20px !important}
[data-testid="stExpander"]{background:var(--card);border-radius:20px;border:1px solid var(--line)}
[data-testid="stExpander"] details{border:0}
[data-testid="stDataFrame"]{border-radius:16px;overflow:hidden;border:1px solid var(--line);background:#fff}
[data-testid="stAlert"]{border-radius:16px}

/* ---- Плитки-показатели как у «Түндүк» ---- */
[data-testid="stMetric"]{border-radius:20px;padding:18px 20px;min-height:118px;background:var(--blue2)}
[data-testid="stColumn"]:nth-child(4n+1) [data-testid="stMetric"]{background:linear-gradient(135deg,#4f78e6,#6a8ff0)}
[data-testid="stColumn"]:nth-child(4n+2) [data-testid="stMetric"]{background:linear-gradient(135deg,#8c78f0,#a596f6)}
[data-testid="stColumn"]:nth-child(4n+3) [data-testid="stMetric"]{background:linear-gradient(135deg,#6db8ea,#93d0f3)}
[data-testid="stColumn"]:nth-child(4n+4) [data-testid="stMetric"]{background:linear-gradient(135deg,#3d55b8,#5a72d4)}
[data-testid="stColumn"]:nth-child(4n+5) [data-testid="stMetric"]{background:linear-gradient(135deg,#4f78e6,#6a8ff0)}
[data-testid="stMetric"] *{color:#fff !important}
[data-testid="stMetricValue"]{font-size:34px !important;font-weight:500 !important}
[data-testid="stMetricLabel"] p{font-size:14px !important;opacity:.92}
[data-testid="stMetricDelta"]{background:rgba(255,255,255,.2) !important;border-radius:999px;padding:0 8px}
[data-testid="stMetricDelta"] svg{display:none}

/* ---- Элементы управления ---- */
div.stButton>button,div.stFormSubmitButton>button,div.stDownloadButton>button{background:var(--blue);color:#fff;font-weight:700;
border:0;border-radius:14px;padding:.6rem 1.2rem}
div.stButton>button:hover,div.stFormSubmitButton>button:hover,div.stDownloadButton>button:hover{background:#2d52bd;color:#fff}
div.stButton>button p,div.stFormSubmitButton>button p,div.stDownloadButton>button p{color:#fff}
.stTextInput input,.stNumberInput input,.stTextArea textarea,[data-baseweb="select"]>div{border-radius:12px !important;background:#f7f9fc !important}
.stTabs [data-baseweb="tab-list"]{gap:6px;background:var(--card);border-radius:16px;padding:6px;border:1px solid var(--line)}
.stTabs [data-baseweb="tab"]{font-weight:600;padding:8px 16px;border-radius:12px}
.stTabs [aria-selected="true"]{background:var(--bg);color:var(--blue) !important}
.stTabs [data-baseweb="tab-highlight"],.stTabs [data-baseweb="tab-border"]{display:none}
[data-testid="stProgressBarTrack"]{background:#e3e8f3 !important;border-radius:6px}
[data-testid="stProgressBarTrack"]>div{background:linear-gradient(90deg,var(--blue),var(--violet)) !important;border-radius:6px}

/* ---- Главная ---- */
.hero{display:grid;grid-template-columns:1.35fr 1fr;gap:16px;margin-bottom:22px}
.hcard{background:var(--card);border:1px solid var(--line);border-radius:var(--r);padding:42px 40px}
.hcard h1{font-size:50px;font-weight:500;line-height:1.08;color:var(--ink);margin:0 0 18px;padding:0}
.hcard p.lead{font-size:18px;color:var(--text);max-width:560px;margin:0 0 30px}
.tiles{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}
.tile{border-radius:20px;padding:18px 20px;color:#fff;min-height:110px}
.tile b{display:block;font-size:34px;font-weight:500;line-height:1.1}
.tile span{font-size:14px;opacity:.92}
.t1{background:linear-gradient(135deg,#4f78e6,#6a8ff0)}.t2{background:linear-gradient(135deg,#8c78f0,#a596f6)}.t3{background:linear-gradient(135deg,#6db8ea,#93d0f3)}
.hside{display:flex;flex-direction:column;justify-content:space-between;background:linear-gradient(160deg,#f6f8fd,#e9eefb)}
.hside .lbl{font-size:13px;font-weight:700;color:var(--blue);margin-bottom:12px}
.agency{display:flex;align-items:center;gap:10px;background:#fff;border-radius:14px;padding:10px 14px;margin-bottom:8px;font-size:14px;font-weight:600;color:var(--ink);border:1px solid var(--line)}
.agency i{width:8px;height:8px;border-radius:50%;background:#34c38f;display:inline-block}
.sec{font-size:28px;font-weight:500;color:var(--ink);margin:30px 0 14px}
.steps{display:grid;grid-template-columns:repeat(4,1fr);gap:14px}
.step{background:var(--card);border:1px solid var(--line);border-radius:20px;padding:22px}
.step .n{font-size:13px;font-weight:700;color:var(--blue);margin-bottom:28px}
.step b{color:var(--ink);display:block;font-size:17px;font-weight:600;margin-bottom:6px}
.step span{color:var(--mute);font-size:14px}
.cats{display:grid;grid-template-columns:repeat(4,1fr);gap:14px}
.cat{background:var(--card);border:1px solid var(--line);border-radius:20px;padding:22px}
.cat b{font-size:36px;font-weight:500;color:var(--blue);display:block}
.cat span{color:var(--ink);font-weight:600;font-size:15px}
.goals{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}
.goal{background:var(--card);border:1px solid var(--line);border-radius:20px;padding:22px;font-size:15px;color:var(--text)}
.goal .ic{width:40px;height:40px;border-radius:12px;display:flex;align-items:center;justify-content:center;font-size:20px;margin-bottom:14px;background:var(--bg)}
@media(max-width:1000px){.hero{grid-template-columns:1fr}.steps,.cats{grid-template-columns:1fr 1fr}.goals{grid-template-columns:1fr}.hcard h1{font-size:36px}.tiles{grid-template-columns:1fr 1fr 1fr}}

.chip{display:inline-block;padding:3px 10px;border-radius:999px;font-size:12px;font-weight:700;margin-right:6px}
.c-done{background:#dcf5ea;color:#16835a}.c-work{background:#e6ecfd;color:#3a63d8}.c-wait{background:#eef1f7;color:#5a6480}
.foot{display:flex;justify-content:space-between;flex-wrap:wrap;gap:10px;margin-top:40px;background:var(--card);border:1px solid var(--line);
border-radius:var(--r);padding:18px 24px;color:var(--mute);font-size:13px}
.foot b{color:var(--ink)}
.pbar{width:160px;height:6px;border-radius:6px;background:#e3e8f3;display:inline-block;vertical-align:middle;margin-left:8px;overflow:hidden}
.pbar>i{display:block;height:100%;background:linear-gradient(90deg,#3a63d8,#8f7cf2)}
</style>
""", unsafe_allow_html=True)

LOGO = """<svg width="46" height="46" viewBox="0 0 46 46"><g fill="#3a63d8">""" + "".join(
    f'<circle cx="{23 + r * __import__("math").cos(k * 0.5236 + r * 0.2):.1f}" cy="{23 + r * __import__("math").sin(k * 0.5236 + r * 0.2):.1f}" r="{2.6 - r / 9:.1f}" opacity="{1 - r / 26:.2f}"/>'
    for r in (6, 12, 18) for k in range(12)) + '<circle cx="23" cy="23" r="4" fill="#8f7cf2"/></g></svg>'


def header(kicker, title, sub=""):
    st.markdown(f'<div class="ph"><div class="k">{kicker}</div><h1>{title}</h1>'
                + (f'<p>{sub}</p>' if sub else '') + '</div>', unsafe_allow_html=True)


# ---------- Справочники ----------
REGIONS = ["Чуйская", "Ошская", "Нарынская", "Иссык-Кульская", "Таласская",
           "Джалал-Абадская", "Баткенская", "г. Бишкек", "г. Ош"]
CATS = {1: "Трудоустройство уязвимых групп",
        2: "Товары, произведённые уязвимыми группами",
        3: "Товары и услуги для уязвимых групп",
        4: "Общественно полезная деятельность"}
STATUSES = ["На рассмотрении", "На доработке", "Одобрено", "Отклонено"]
RM_STATUSES = ["Не начато", "В работе", "Выполнено"]
ADMIN_PASSWORD = "admin123"   # демо-пароль сотрудника МЭК КР
DATA_FILE = "data.json"
PILOT_LIMIT = 10              # пилот: ограниченная группа заявителей (п. 4.1)

# Источники данных реестра (п. 3.1 Дорожной карты): что, откуда, кто отвечает
DATA_SOURCES = [
    ("Наименование, ИНН, ОПФ, руководитель", "Заявитель + Минюст КР (ЕГР юрлиц)", "Министерство юстиции КР"),
    ("Налоговая регистрация, отсутствие задолженности", "ГНС КР", "ГНС при МФ КР"),
    ("Численность работников, ФОТ, страховые взносы", "Социальный фонд КР", "Социальный фонд КР"),
    ("Принадлежность работников к уязвимым группам", "Министерство труда КР", "Министерство труда КР"),
    ("Категория и направление деятельности", "Заявитель (проверяет МЭК КР)", "МЭК КР"),
    ("Решение о внесении / исключении", "ИС «Реестр СП»", "МЭК КР"),
    ("Признак СП для льгот по налогам", "ИС «Реестр СП» → ГНС", "ГНС КР"),
    ("Признак СП для преференций в закупках", "ИС «Реестр СП» → Портал госзакупок", "Минфин КР"),
]


def roadmap_seed():
    R = [
        ("1", "Правовое обеспечение реестра", [
            ("1.1", "Разработка проекта Постановления Кабинета Министров", "Проект внесён на согласование в госорганы", "МЭК КР", "I кв. 2027"),
            ("1.2", "Согласование проекта Постановления", "Постановление Кабинета Министров утверждено", "МЭК КР", "I кв. 2027"),
        ]),
        ("2", "Организационное обеспечение", [
            ("2.1", "Создание межведомственной рабочей группы", "Утверждены состав и задачи МРГ", "МЭК КР, Минюст, ГУ «Кызмат», ГНС, Соцфонд, Минтруда", "I кв. 2027"),
            ("2.2", "Определение источника финансирования платформы", "Источник финансирования определён", "МЭК КР, Минфин КР", "I кв. 2027"),
            ("2.3", "Методика расчёта критериев социального предпринимателя", "Критерии вынесены на согласование МРГ", "МЭК КР, Минюст, ГУ «Кызмат», ГНС, Соцфонд, Минтруда", "II кв. 2027"),
        ]),
        ("3", "Создание реестра", [
            ("3.1", "Определение состава данных реестра и источников", "Согласован перечень данных и ответственных органов", "ГУ «Кызмат»", "II кв. 2027"),
            ("3.2", "Разработка и согласование технического задания", "ТЗ согласовано с владельцем ИС", "ГУ «Кызмат», МЭК КР", "II кв. 2027"),
            ("3.3", "Утверждение ТЗ приказом ведомства", "ТЗ утверждено приказом МЭК КР", "МЭК КР", "II кв. 2027"),
            ("3.4", "Соглашения о межведомственном электронном взаимодействии", "Соглашения заключены с госорганами", "МЭК КР, Минюст, ГУ «Кызмат», ГНС, Соцфонд, Минтруда", "II кв. 2027"),
            ("3.5", "Веб-сервисы передачи данных через «Түндүк»", "Веб-сервисы переданы ГУ «Кызмат»", "МЭК КР, Минюст, ГУ «Кызмат», ГНС, Соцфонд, Минтруда", "III кв. 2027"),
            ("3.6", "Интеграция с ГНС и Порталом госзакупок", "ИС интегрирована с ГНС и Порталом", "ГУ «Кызмат», ГНС КР", "III кв. 2027"),
            ("3.7", "Завершение разработки и передача на тестирование", "ИС передана владельцу на тестирование", "ГУ «Кызмат», МЭК КР", "III кв. 2027"),
        ]),
        ("4", "Запуск и эксплуатация", [
            ("4.1", "Пилотное тестирование с ограниченной группой заявителей", "Отчёт по итогам пилота", "МЭК КР, Минюст, ГУ «Кызмат», ГНС КР", "III кв. 2027"),
            ("4.2", "Устранение недостатков пилота", "Недостатки устранены", "ГУ «Кызмат», МЭК КР", "III кв. 2027"),
            ("4.3", "Промышленная эксплуатация, информирование предпринимателей", "Реестр работает, льготы применяются автоматически", "ГУ «Кызмат», МЭК КР", "III кв. 2027"),
            ("4.4", "Мониторинг показателей, эффективности льгот и цифровой устойчивости", "Мониторинг проводится", "МЭК КР", "Ежеквартально"),
        ]),
    ]
    out = []
    for sec, sname, items in R:
        for no, title, res, ex, term in items:
            out.append({"no": no, "sec": sec, "sname": sname, "title": title, "res": res,
                        "exec": ex, "term": term, "status": "Не начато", "note": ""})
    out[0]["status"] = "В работе"
    return out


def today():
    return date.today().strftime("%d.%m.%Y")


def now():
    return datetime.now().strftime("%d.%m.%Y %H:%M")


def pdate(s):
    try:
        return datetime.strptime(s, "%d.%m.%Y").date()
    except Exception:
        return date.today()


def seed():
    ents = [
        {"id": 1, "name": "ОсОО «Ак Жибек»", "inn": "01234567890123", "region": "Чуйская", "cat": 1, "dir": "Швейное производство", "n": 12, "v": 7, "f": 9, "d": 3, "pt": 240000, "pv": 130000, "since": "12.03.2025"},
        {"id": 2, "name": "ИП «Эко Ош»", "inn": "22222222222222", "region": "Ошская", "cat": 4, "dir": "Переработка пластика", "n": 8, "v": 4, "f": 3, "d": 2, "pt": 150000, "pv": 60000, "since": "05.06.2025"},
        {"id": 3, "name": "Кооператив «Нарын Кийиз»", "inn": "33333333333333", "region": "Нарынская", "cat": 2, "dir": "Войлочные изделия", "n": 15, "v": 11, "f": 14, "d": 2, "pt": 180000, "pv": 120000, "since": "20.09.2024"},
        {"id": 4, "name": "ОсОО «Ысык-Көл Нан»", "inn": "44444444444444", "region": "Иссык-Кульская", "cat": 1, "dir": "Пекарня", "n": 10, "v": 6, "f": 6, "d": 4, "pt": 200000, "pv": 95000, "since": "14.01.2026"},
        {"id": 5, "name": "ОФ «Көмөк Борбор»", "inn": "55555555555555", "region": "г. Бишкек", "cat": 3, "dir": "Реабилитационные услуги", "n": 9, "v": 5, "f": 7, "d": 5, "pt": 170000, "pv": 80000, "since": "02.04.2026"},
        {"id": 6, "name": "ИП «Талас Бал»", "inn": "66666666666666", "region": "Таласская", "cat": 2, "dir": "Пчеловодство", "n": 6, "v": 2, "f": 2, "d": 1, "pt": 90000, "pv": 20000, "since": "18.07.2025"},
    ]
    for e in ents:
        e["state"] = "Действует"
    xlog = []
    for e in ents:
        xlog += [[e["since"], "Реестр → ГНС", f"Статус СП: {e['name']} (налоговая льгота)", "Успешно"],
                 [e["since"], "Реестр → Портал госзакупок", f"Признак СП: {e['name']}", "Успешно"]]
    return {
        "ents": ents,
        "apps": [
            {"no": "AB-0101", "name": "ОсОО «Баткен Өрүк»", "inn": "77777777777777", "region": "Баткенская", "cat": 1, "dir": "Сушка абрикосов", "boss": "Турдубаев Э.", "tel": "+996 555 010 101", "n": 14, "v": 9, "f": 10, "d": 2, "pt": 210000, "pv": 120000, "status": "На рассмотрении", "comment": "", "sub": "01.12.2026", "hist": [["01.12.2026", "Отправлено"], ["02.12.2026", "Зарегистрировано"]]},
            {"no": "AB-0102", "name": "ИП «Жалал-Абад Тигүү»", "inn": "88888888888889", "region": "Джалал-Абадская", "cat": 2, "dir": "Пошив школьной формы", "boss": "Сыдыкова А.", "tel": "+996 700 020 202", "n": 7, "v": 3, "f": 6, "d": 1, "pt": 100000, "pv": 22000, "status": "На рассмотрении", "comment": "", "sub": "03.12.2026", "hist": [["03.12.2026", "Отправлено"]]},
        ],
        "reps": [
            {"inn": "22222222222222", "per": "III квартал 2026", "n": 8, "v": 3, "pt": 150000, "pv": 45000, "date": "05.10.2026"},
            {"inn": "01234567890123", "per": "III квартал 2026", "n": 12, "v": 7, "pt": 240000, "pv": 130000, "date": "03.10.2026"},
        ],
        "grants": [
            {"inn": "01234567890123", "sum": 500000, "goal": "Создание рабочих мест", "plan": 10, "fact": 8},
            {"inn": "33333333333333", "sum": 300000, "goal": "Закупка оборудования", "plan": 5, "fact": 5},
            {"inn": "44444444444444", "sum": 400000, "goal": "Создание рабочих мест", "plan": 8, "fact": 3},
        ],
        "contracts": [
            {"inn": "01234567890123", "subj": "Пошив формы для школ", "sum": 1200000, "date": "10.09.2026"},
            {"inn": "33333333333333", "subj": "Сувенирная продукция", "sum": 350000, "date": "22.10.2026"},
            {"inn": "55555555555555", "subj": "Реабилитационные услуги", "sum": 800000, "date": "15.11.2026"},
        ],
        "decisions": [],
        "xlog": xlog,
        "fb": [{"date": "05.12.2026", "who": "Пилот", "text": "Неудобно вводить ФОТ: нет подсказки, за какой месяц", "state": "Открыто"}],
        "roadmap": roadmap_seed(),
        "log": [],
    }


def load():
    data = None
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, encoding="utf-8") as fh:
                data = json.load(fh)
        except Exception:
            data = None
    if data is None:
        data = seed()
        save(data)
        return data
    # Перенос старых данных в новую структуру (сайт уже работал до дорожной карты)
    base = seed()
    changed = False
    for k, v in base.items():
        if k not in data:
            data[k] = v
            changed = True
    for e in data["ents"]:
        if "state" not in e:
            e["state"] = "Действует"
            changed = True
    for a in data["apps"]:
        if "sub" not in a:
            a["sub"] = a["hist"][0][0] if a.get("hist") else today()
            changed = True
    if changed:
        save(data)
    return data


def save(data):
    with open(DATA_FILE, "w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=1)


def pct(a, b):
    return round(a / b * 100) if b else 0


def crit(x):
    s, p = pct(x["v"], x["n"]), pct(x["pv"], x["pt"])
    return s, p, s >= 50 and p >= 25


def ent_name(data, inn):
    for e in data["ents"]:
        if e["inn"] == inn:
            return e["name"]
    for a in data["apps"]:
        if a["inn"] == inn:
            return a["name"]
    return "—"


def money(n):
    return f"{n:,}".replace(",", " ") + " сом"


def tunduk_check(a):
    """Имитация запросов через «Түндүк» к госорганам (п. 3.4–3.5).
    В реальной системе здесь будут вызовы веб-сервисов ГНС, Соцфонда, Минтруда и Минюста."""
    inn = a["inn"]
    debt = inn.endswith("9")            # демо: ИНН на 9 — есть налоговая задолженность
    staff_gap = inn.endswith("8")       # демо: ИНН на 8 — Соцфонд видит меньше работников
    sf_n = a["n"] - 2 if staff_gap else a["n"]
    return [
        {"src": "ГНС КР" if a.get("opf") == "ИП" else "Минюст КР",
         "what": "Регистрация ИП (по ПИН)" if a.get("opf") == "ИП" else "Регистрация юрлица (ЕГР)",
         "res": f"Зарегистрировано, св-во {a.get('reg_no', '—')}", "ok": True},
        {"src": "ГНС КР", "what": "Налоговая задолженность",
         "res": "Есть задолженность" if debt else "Задолженности нет", "ok": not debt},
        {"src": "Социальный фонд КР", "what": "Застрахованных работников",
         "res": f"{sf_n} (в заявлении {a['n']})", "ok": sf_n == a["n"]},
        {"src": "Министерство труда КР", "what": "Уязвимые работники подтверждены",
         "res": f"{a['v']} из {a['v']}", "ok": True},
    ]


def send_benefits(ent, active=True):
    act = "Статус СП" if active else "Статус СП приостановлен"
    D["xlog"].insert(0, [now(), "Реестр → ГНС", f"{act}: {ent['name']} (налоговая льгота)", "Успешно"])
    D["xlog"].insert(0, [now(), "Реестр → Портал госзакупок", f"{act}: {ent['name']}", "Успешно"])


D = load()

# ---------- Шапка и меню ----------
done = sum(r["status"] == "Выполнено" for r in D["roadmap"])
st.markdown(f'''<div class="topbar"><div class="brand">{LOGO}<div><div class="brand-name">АЙКӨЛ БИЗНЕС</div>
<div class="brand-sub">Реестр социальных предпринимателей Кыргызской Республики</div></div></div>
<div class="top-meta"><span>МЭК КР</span><span>ГУ «Кызмат»</span><span>Обмен через «Түндүк»</span></div></div>''',
            unsafe_allow_html=True)
PAGES = ["Главная", "Реестр", "Подать заявление", "Мой кабинет",
         "Сотрудник МЭК", "Интеграции", "Мониторинг", "Дорожная карта", "Помощь"]
page = st.radio("Разделы", PAGES, horizontal=True, label_visibility="collapsed", key="nav")


# ---------- Главная ----------
def page_home():
    E = [e for e in D["ents"] if e["state"] == "Действует"]
    wait = sum(a["status"] == "На рассмотрении" for a in D["apps"])
    agencies = ["ГНС КР", "Социальный фонд КР", "Министерство труда КР", "Министерство юстиции КР", "Портал госзакупок"]
    st.markdown(f'''<div class="hero">
    <div class="hcard"><h1>Реестр социальных<br>предпринимателей</h1>
    <p class="lead">Подаём заявление онлайн, проверяем критерии через «Түндүк» и автоматически
    даём льготы по налогам и госзакупкам — без справок и очередей.</p>
    <div class="tiles"><div class="tile t1"><b>{len(E)}</b><span>Предприятий в реестре</span></div>
    <div class="tile t2"><b>{sum(e["n"] for e in E)}</b><span>Работников</span></div>
    <div class="tile t3"><b>{sum(e["v"] for e in E)}</b><span>Из уязвимых групп</span></div></div></div>
    <div class="hcard hside"><div><div class="lbl">Подключённые госорганы</div>
    {"".join(f'<div class="agency"><i></i>{a}</div>' for a in agencies)}</div>
    <div style="font-size:14px;color:#6f7891;margin-top:14px">Заявлений на рассмотрении: <b style="color:#1c2f66">{wait}</b></div></div>
    </div>''', unsafe_allow_html=True)
    if os.path.exists("banner.jpg"):
        st.image("banner.jpg", width="stretch")

    steps = [("Заявление онлайн", "Данные предприятия, работники и фонд оплаты труда."),
             ("Проверка через «Түндүк»", "Система сама запрашивает ГНС, Соцфонд, Минтруда и Минюст."),
             ("Решение МЭК КР", "Уполномоченный сотрудник рассматривает заявление."),
             ("Реестр и льготы", "Статус уходит в ГНС и на Портал госзакупок автоматически.")]
    st.markdown('<div class="sec">Как получить статус</div><div class="steps">' + "".join(
        f'<div class="step"><div class="n">Шаг {i}</div><b>{t}</b><span>{d}</span></div>'
        for i, (t, d) in enumerate(steps, 1)) + '</div>', unsafe_allow_html=True)

    st.markdown('<div class="sec">Категории социальных предприятий</div><div class="cats">' + "".join(
        f'<div class="cat"><b>{sum(e["cat"] == n for e in E)}</b><span>{name}</span></div>'
        for n, name in CATS.items()) + '</div>', unsafe_allow_html=True)

    goals = [("🗂", "Единая система учёта социальных предпринимателей с обменом данными между госорганами"),
             ("🏛", "Внедрение реестра социальных предпринимателей"),
             ("📈", "Цифровая основа для решений по налогам, госзакупкам и защите прав потребителей")]
    st.markdown('<div class="sec">Цели проекта</div><div class="goals">' + "".join(
        f'<div class="goal"><div class="ic">{i}</div>{g}</div>' for i, g in goals) + '</div>', unsafe_allow_html=True)


# ---------- Реестр ----------
def page_registry():
    header("Открытые данные", "Реестр социальных предпринимателей", "Поиск по всем предприятиям со статусом и их социальный паспорт.")
    c = st.columns([2, 1, 1, 1])
    q = c[0].text_input("Поиск по названию, ИНН или ПИН", key="rq")
    r = c[1].selectbox("Область", ["Все"] + REGIONS, key="rr")
    k = c[2].selectbox("Категория", ["Все"] + [f"{n}. {t}" for n, t in CATS.items()], key="rk")
    sflt = c[3].selectbox("Статус", ["Все", "Действует", "Приостановлен"], key="rs")
    L = [e for e in D["ents"]
         if (not q or q.lower() in e["name"].lower() or q in e["inn"])
         and (r == "Все" or e["region"] == r)
         and (k == "Все" or e["cat"] == int(k[0]))
         and (sflt == "Все" or e["state"] == sflt)]
    st.caption(f"Найдено: {len(L)} из {len(D['ents'])}")
    if not L:
        st.info("Ничего не найдено. Измените поиск или фильтры.")
        return
    df = pd.DataFrame([{"Название": e["name"], "ИНН / ПИН": e["inn"], "Область": e["region"],
                        "Категория": e["cat"], "Направление": e["dir"], "Работников": e["n"],
                        "Статус": e["state"],
                        "Критерии": "✅ Норма" if crit(e)[2] else "⚠ Отклонение",
                        "В реестре с": e["since"]} for e in L])
    st.dataframe(df, width="stretch", hide_index=True)
    st.download_button("Скачать реестр (CSV, открытые данные)", df.to_csv(index=False).encode("utf-8-sig"),
                       "reestr_sp.csv", "text/csv")

    st.subheader("Социальный паспорт")
    pick = st.selectbox("Выберите предприятие", [e["name"] for e in L])
    e = next(x for x in L if x["name"] == pick)
    s, p, ok = crit(e)
    a, b = st.columns(2)
    with a.container(border=True):
        st.markdown(f"**{e['name']}**  \n{CATS[e['cat']]}  \nСтатус: **{e['state']}**")
        st.write(f"Область: {e['region']}  \nРаботников: {e['n']} (женщин {e['f']}, мужчин {e['n'] - e['f']})  \n"
                 f"С инвалидностью: {e['d']}  \nФонд оплаты труда: {money(e['pt'])}")
        on = e["state"] == "Действует"
        st.markdown(("✅" if on else "⛔") + " Налоговая льгота (ГНС)  \n" +
                    ("✅" if on else "⛔") + " Преференции в госзакупках")
    with b.container(border=True):
        st.write(f"Уязвимые работники: **{s}%** (нужно ≥ 50%)")
        st.progress(min(s, 100) / 100)
        st.write(f"Доля ФОТ уязвимых: **{p}%** (нужно ≥ 25%)")
        st.progress(min(p, 100) / 100)
        if ok:
            st.success("Соответствует критериям")
        else:
            st.warning("Не соответствует. МЭК КР уведомлено")
        g = next((g for g in D["grants"] if g["inn"] == e["inn"]), None)
        if g:
            st.caption(f"Грант: {money(g['sum'])} · {g['fact']} из {g['plan']} рабочих мест")
        cs = [x for x in D["contracts"] if x["inn"] == e["inn"]]
        if cs:
            st.caption(f"Госзакупки: {len(cs)} контракт(а) на {money(sum(x['sum'] for x in cs))}")


# ---------- Заявление ----------
def page_apply():
    header("Электронная услуга", "Заявление на внесение в реестр", "Заполните данные — критерии проверяются сразу, справки из госорганов не нужны.")
    pilot_used = sum(1 for a in D["apps"] if a["no"].startswith("AB-02"))
    pilot = next(r for r in D["roadmap"] if r["no"] == "4.3")["status"] != "Выполнено"
    if pilot:
        st.info(f"Идёт пилотное тестирование: принимаем ограниченную группу заявителей "
                f"({pilot_used} из {PILOT_LIMIT}). Оставьте отзыв о работе системы в разделе «Помощь».")
    st.warning("Подать заявление можно только после официальной регистрации предприятия: "
               "ОсОО — в Министерстве юстиции КР, ИП — в налоговой службе (ГНС). "
               "Регистрация проводится там, а этот сайт принимает заявления на статус социального предприятия.")
    left, right = st.columns([3, 2])
    with left:
        opf = st.radio("Форма предприятия", ["ОсОО", "ИП"], horizontal=True)
        is_ip = opf == "ИП"
        id_label = "ПИН" if is_ip else "ИНН"
        name = st.text_input("Название предприятия",
                             placeholder="ИП «Асанова Г.»" if is_ip else "ОсОО «Алтын Кол»")
        c = st.columns(2)
        inn = c[0].text_input(f"{id_label} (14 цифр)", max_chars=14,
                              help="Персональный идентификационный номер владельца ИП" if is_ip
                              else "Идентификационный налоговый номер организации")
        region = c[1].selectbox("Область", REGIONS)
        c = st.columns(2)
        reg_no = c[0].text_input("Номер свидетельства о регистрации" if not is_ip
                                 else "Номер свидетельства / патента ИП")
        reg_date = c[1].date_input("Дата регистрации", value=None, format="DD.MM.YYYY")
        cat = st.selectbox("Категория", list(CATS), format_func=lambda x: f"{x}. {CATS[x]}")
        direction = st.text_input("Направление деятельности", placeholder="Пошив спецодежды")
        c = st.columns(2)
        boss = c[0].text_input("Руководитель", placeholder="Асанова Гулзат")
        tel = c[1].text_input("Телефон", placeholder="+996 555 123 456")
        c = st.columns(2)
        n = c[0].number_input("Всего работников", min_value=1, value=10)
        v = c[1].number_input("Из них уязвимых", min_value=0, value=6)
        f = c[0].number_input("Женщин", min_value=0, value=7)
        d = c[1].number_input("С инвалидностью", min_value=0, value=2)
        pt = c[0].number_input("ФОТ всего за последний месяц, сом", min_value=0, value=250000, step=10000)
        pv = c[1].number_input("ФОТ уязвимых за последний месяц, сом", min_value=0, value=110000, step=10000)
        st.caption("Справки из ГНС, Соцфонда, Минтруда и Минюста не нужны: система получит данные через «Түндүк».")
        registered = st.checkbox("Подтверждаю, что предприятие официально зарегистрировано"
                                 + (" в ГНС КР" if is_ip else " в Министерстве юстиции КР"))
        agree = st.checkbox("Согласен на получение моих данных из госорганов через «Түндүк»")
        send = st.button("Отправить заявление", type="primary", width="stretch")
    s, p, ok = crit({"n": n, "v": v, "pt": pt, "pv": pv})
    with right.container(border=True):
        st.markdown("### Проверка критериев")
        st.metric("Уязвимые работники", f"{s}%", "норма ≥ 50%", delta_color="off")
        st.progress(min(s, 100) / 100)
        st.metric("Доля ФОТ уязвимых", f"{p}%", "норма ≥ 25%", delta_color="off")
        st.progress(min(p, 100) / 100)
        if ok:
            st.success("Предприятие соответствует критериям")
        else:
            st.warning("Пока не соответствует. Заявление можно отправить, но вероятен отказ")
    if send:
        err = None
        if pilot and pilot_used >= PILOT_LIMIT:
            err = "Пилотная группа заполнена. Приём откроется после ввода реестра в эксплуатацию"
        elif not name.strip():
            err = "Введите название предприятия"
        elif not (inn.isdigit() and len(inn) == 14):
            err = f"{id_label} должен содержать ровно 14 цифр"
        elif any(e["inn"] == inn for e in D["ents"]):
            err = f"Предприятие с таким {id_label} уже есть в реестре"
        elif any(a["inn"] == inn and a["status"] in ("На рассмотрении", "На доработке") for a in D["apps"]):
            err = f"По этому {id_label} уже есть заявление на рассмотрении"
        elif not registered:
            err = ("Сначала зарегистрируйте ИП в ГНС КР, затем подайте заявление здесь" if is_ip
                   else "Сначала зарегистрируйте ОсОО в Министерстве юстиции КР, затем подайте заявление здесь")
        elif not reg_no.strip() or reg_date is None:
            err = "Укажите номер и дату регистрации"
        elif not boss.strip():
            err = "Укажите руководителя"
        elif v > n or f > n or d > n:
            err = "Уязвимых, женщин или людей с инвалидностью не может быть больше всех работников"
        elif pv > pt:
            err = "ФОТ уязвимых не может быть больше общего ФОТ"
        elif not agree:
            err = "Нужно согласие на получение данных через «Түндүк»"
        if err:
            st.error(err)
            return
        no = f"AB-{201 + pilot_used:04d}"
        a = {"no": no, "name": name.strip(), "inn": inn, "opf": opf, "reg_no": reg_no.strip(),
             "reg_date": reg_date.strftime("%d.%m.%Y"), "region": region, "cat": cat,
             "dir": direction.strip() or "—", "boss": boss.strip(), "tel": tel.strip(),
             "n": int(n), "v": int(v), "f": int(f), "d": int(d), "pt": int(pt), "pv": int(pv),
             "status": "На рассмотрении", "comment": "", "sub": today(),
             "hist": [[today(), "Отправлено"], [today(), "Зарегистрировано"]]}
        a["checks"] = tunduk_check(a)
        for ch in a["checks"]:
            D["xlog"].insert(0, [now(), f"«Түндүк» → {ch['src']}", f"{no}: {ch['what']}", "Успешно"])
        a["hist"].append([today(), "Данные получены из госорганов через «Түндүк»"])
        D["apps"].insert(0, a)
        D["log"].insert(0, [now(), f"Подано заявление {no} · {name.strip()}"])
        save(D)
        st.session_state["my_inn"] = inn
        st.success(f"Заявление {no} зарегистрировано. Статус смотрите в разделе «Мой кабинет» по {id_label} {inn}.")
        st.dataframe(pd.DataFrame([{"Источник": c["src"], "Проверка": c["what"], "Результат": c["res"],
                                    "": "✅" if c["ok"] else "⚠"} for c in a["checks"]]),
                     width="stretch", hide_index=True)


# ---------- Кабинет ----------
def page_cabinet():
    header("Для предпринимателя", "Личный кабинет", "Статус заявлений, льготы и квартальная отчётность.")
    inn = st.text_input("Введите ИНН (ОсОО) или ПИН (ИП) вашего предприятия", value=st.session_state.get("my_inn", "01234567890123"),
                        max_chars=14, help="Для примера подставлен ИНН ОсОО «Ак Жибек»")
    st.session_state["my_inn"] = inn
    left, right = st.columns(2)
    mine = [a for a in D["apps"] if a["inn"] == inn]
    ent = next((e for e in D["ents"] if e["inn"] == inn), None)
    with left:
        st.subheader("Мой статус и заявления")
        if ent:
            if ent["state"] == "Действует":
                st.success(f"{ent['name']} в реестре с {ent['since']}. Льготы по налогам и госзакупкам применяются автоматически.")
            else:
                st.error(f"{ent['name']}: статус приостановлен. Сдайте отчёт с выполненными критериями.")
        if not mine and not ent:
            st.info("Заявлений с этим ИНН нет. Подайте заявление в разделе «Подать заявление».")
        for a in mine:
            with st.container(border=True):
                st.markdown(f"**{a['no']} · {a['name']}** — {a['status']}")
                if a.get("comment"):
                    st.caption(f"Комментарий МЭК КР: {a['comment']}")
                for d, t in a["hist"]:
                    st.write(f"• {d} — {t}")
    with right:
        st.subheader("Квартальный отчёт")
        if not ent:
            st.info("Отчёт можно сдать после внесения предприятия в реестр.")
            return
        with st.form("rep"):
            per = st.selectbox("Период", ["IV квартал 2026", "I квартал 2027", "III квартал 2026"])
            c = st.columns(2)
            n = c[0].number_input("Работников", min_value=1, value=ent["n"])
            v = c[1].number_input("Уязвимых", min_value=0, value=ent["v"])
            pt = c[0].number_input("ФОТ всего", min_value=0, value=ent["pt"], step=10000)
            pv = c[1].number_input("ФОТ уязвимых", min_value=0, value=ent["pv"], step=10000)
            if st.form_submit_button("Сдать отчёт", width="stretch"):
                if v > n or pv > pt:
                    st.error("Проверьте цифры: уязвимых не больше всех работников, ФОТ уязвимых не больше общего")
                else:
                    r = {"inn": inn, "per": per, "n": int(n), "v": int(v), "pt": int(pt), "pv": int(pv), "date": today()}
                    D["reps"] = [x for x in D["reps"] if not (x["inn"] == inn and x["per"] == per)]
                    D["reps"].insert(0, r)
                    ent.update({"n": r["n"], "v": r["v"], "pt": r["pt"], "pv": r["pv"]})
                    D["log"].insert(0, [now(), f"Отчёт за {per} · {ent['name']}"])
                    D["xlog"].insert(0, [now(), "«Түндүк» → Социальный фонд КР", f"Сверка отчёта {ent['name']}", "Успешно"])
                    save(D)
                    s, p, ok = crit(r)
                    if ok:
                        st.success(f"Отчёт за {per} принят. Критерии выполнены.")
                    else:
                        st.warning(f"Отчёт принят, но критерии не выполнены ({s}% и {p}%). МЭК КР уведомлено.")
        R = [r for r in D["reps"] if r["inn"] == inn]
        if R:
            st.dataframe(pd.DataFrame([{"Период": r["per"], "Уязвимых": f"{crit(r)[0]}%", "ФОТ": f"{crit(r)[1]}%",
                                        "Итог": "✅ Норма" if crit(r)[2] else "⚠ Отклонение", "Сдан": r["date"]} for r in R]),
                         width="stretch", hide_index=True)


# ---------- Сотрудник МЭК ----------
def login_box(key):
    with st.form(key):
        pw = st.text_input("Пароль сотрудника МЭК КР", type="password", help="Демо-пароль: admin123")
        if st.form_submit_button("Войти"):
            if pw == ADMIN_PASSWORD:
                st.session_state["admin"] = True
                st.rerun()
            st.error("Неверный пароль")


def page_admin():
    header("МЭК КР", "Кабинет уполномоченного сотрудника", "Рассмотрение заявлений, контроль критериев и управление статусами.")
    if not st.session_state.get("admin"):
        login_box("login")
        return
    Q = [a for a in D["apps"] if a["status"] in ("На рассмотрении", "На доработке")]
    V = [r for r in D["reps"] if not crit(r)[2]]
    c = st.columns(4)
    c[0].metric("Ждут решения", len(Q))
    c[1].metric("Одобрено", sum(a["status"] == "Одобрено" for a in D["apps"]))
    c[2].metric("Отчётов с нарушениями", len(V))
    c[3].metric("Грантов с отставанием", sum(g["fact"] < g["plan"] for g in D["grants"]))

    t1, t2, t3, t4 = st.tabs(["Заявления", "Нарушения и статусы", "Гранты", "Журнал действий"])
    with t1:
        if not Q:
            st.success("Все заявления рассмотрены.")
        for a in Q:
            s, p, ok = crit(a)
            checks = a.get("checks") or tunduk_check(a)
            allok = all(ch["ok"] for ch in checks)
            with st.container(border=True):
                st.markdown(f"**{a['no']} · {a['name']}** — {a['status']} · подано {a['sub']}")
                st.write(f"{a['region']} · категория {a['cat']} · руководитель {a['boss']} · {a['tel']}  \n"
                         f"Уязвимые {s}% · ФОТ {p}% → " + ("✅ критерии выполнены" if ok else "⚠ критерии не выполнены"))
                st.caption("Данные госорганов через «Түндүк»: " +
                           " · ".join(("✅ " if ch["ok"] else "⚠ ") + f"{ch['src']}: {ch['res']}" for ch in checks))
                if ok and allok:
                    st.success("Рекомендация системы: одобрить")
                else:
                    st.warning("Рекомендация системы: вернуть на доработку или отклонить")
                cm = st.text_input("Комментарий", key="cm" + a["no"])
                b = st.columns(3)
                act = None
                if b[0].button("Одобрить", key="ok" + a["no"], width="stretch"):
                    act = "ok"
                if b[1].button("На доработку", key="fx" + a["no"], width="stretch"):
                    act = "fix"
                if b[2].button("Отклонить", key="no" + a["no"], width="stretch"):
                    act = "no"
                if act:
                    a["comment"] = cm.strip()
                    if act == "ok":
                        a["status"] = "Одобрено"
                        a["hist"].append([today(), "Одобрено МЭК КР, внесено в реестр"])
                        e = {"id": max([e["id"] for e in D["ents"]] + [0]) + 1, **{k: a[k] for k in
                             ("name", "inn", "region", "cat", "dir", "n", "v", "f", "d", "pt", "pv")},
                             "since": today(), "state": "Действует"}
                        D["ents"].append(e)
                        send_benefits(e, True)
                        a["hist"].append([today(), "Статус передан в ГНС и на Портал госзакупок"])
                    elif act == "fix":
                        a["status"] = "На доработке"
                        a["hist"].append([today(), "Возвращено на доработку"])
                    else:
                        a["status"] = "Отклонено"
                        a["hist"].append([today(), "Отклонено"])
                    if act in ("ok", "no"):
                        D["decisions"].append({"no": a["no"], "res": a["status"], "days": (date.today() - pdate(a["sub"])).days,
                                               "date": today()})
                    D["log"].insert(0, [now(), f"{a['status']}: {a['no']} · {a['name']}"])
                    save(D)
                    st.rerun()
    with t2:
        if V:
            st.dataframe(pd.DataFrame([{"Предприятие": ent_name(D, r["inn"]), "Период": r["per"],
                                        "Уязвимых": f"{crit(r)[0]}%", "ФОТ": f"{crit(r)[1]}%"} for r in V]),
                         width="stretch", hide_index=True)
        else:
            st.success("Нарушений нет.")
        st.markdown("**Управление статусом**")
        for e in D["ents"]:
            c = st.columns([3, 1, 1])
            c[0].write(f"{e['name']} — {e['state']}")
            if e["state"] == "Действует":
                if c[2].button("Приостановить", key="sus" + e["inn"]):
                    e["state"] = "Приостановлен"
                    send_benefits(e, False)
                    D["log"].insert(0, [now(), f"Статус приостановлен: {e['name']}"])
                    save(D)
                    st.rerun()
            else:
                if c[2].button("Восстановить", key="res" + e["inn"]):
                    e["state"] = "Действует"
                    send_benefits(e, True)
                    D["log"].insert(0, [now(), f"Статус восстановлен: {e['name']}"])
                    save(D)
                    st.rerun()
        st.caption("При изменении статуса льготы в ГНС и на Портале госзакупок включаются или отключаются автоматически.")
    with t3:
        for i, g in enumerate(D["grants"]):
            with st.container(border=True):
                pr = pct(g["fact"], g["plan"])
                st.markdown(f"**{ent_name(D, g['inn'])}** · {g['goal']} · {money(g['sum'])}")
                st.progress(min(pr, 100) / 100, text=f"Рабочих мест: {g['fact']} из {g['plan']} ({pr}%)")
                if pr < 100:
                    st.caption("⚠ Отклонение от плана")
                if st.button("+1 рабочее место", key=f"g{i}"):
                    g["fact"] += 1
                    save(D)
                    st.rerun()
    with t4:
        if D["log"]:
            st.dataframe(pd.DataFrame(D["log"], columns=["Дата", "Действие"]), width="stretch", hide_index=True)
        else:
            st.caption("Действий пока нет.")
    if st.button("Выйти"):
        st.session_state["admin"] = False
        st.rerun()


# ---------- Интеграции ----------
def page_integrations():
    header("«Түндүк»", "Межведомственное взаимодействие")
    st.caption("Обмен данными через систему «Түндүк» (п. 3.4–3.6 Дорожной карты). В прототипе ответы госорганов имитируются.")
    systems = [("ГНС КР", "Налоговая регистрация и задолженность; приём статуса СП для льгот", "← → двусторонний"),
               ("Социальный фонд КР", "Численность работников, ФОТ, взносы", "← получение"),
               ("Министерство труда КР", "Подтверждение уязвимых групп", "← получение"),
               ("Министерство юстиции КР", "Регистрация юрлиц и ИП", "← получение"),
               ("Портал госзакупок", "Признак СП для преференций", "→ передача")]
    cols = st.columns(len(systems))
    X = D["xlog"]
    for col, (nm, what, dirn) in zip(cols, systems):
        k = sum(1 for x in X if nm.split(" КР")[0] in x[1])
        with col.container(border=True):
            st.markdown(f"**{nm}**")
            st.caption(f"{what}  \n{dirn}")
            st.markdown("🟢 подключено")
            st.caption(f"Обменов: {k}")

    st.subheader("Состав данных реестра и источники")
    st.dataframe(pd.DataFrame(DATA_SOURCES, columns=["Данные", "Источник", "Ответственный орган"]),
                 width="stretch", hide_index=True)

    st.subheader("Журнал обмена")
    if X:
        st.dataframe(pd.DataFrame(X[:200], columns=["Время", "Канал", "Содержание", "Результат"]),
                     width="stretch", hide_index=True)
    st.subheader("Контракты СП на Портале госзакупок")
    st.dataframe(pd.DataFrame([{"Предприятие": ent_name(D, c["inn"]), "Предмет": c["subj"],
                                "Сумма": money(c["sum"]), "Дата": c["date"]} for c in D["contracts"]]),
                 width="stretch", hide_index=True)


# ---------- Мониторинг ----------
def page_monitoring():
    E = [e for e in D["ents"] if e["state"] == "Действует"]
    n, v, f, d = (sum(e[k] for e in E) for k in ("n", "v", "f", "d"))
    header("Ежеквартально", "Мониторинг показателей реестра")
    st.caption("Ежеквартальный мониторинг (п. 4.4): работа реестра, эффективность льгот, цифровая устойчивость.")

    st.subheader("Работа реестра")
    dec = D["decisions"]
    c = st.columns(4)
    c[0].metric("Действующих СП", len(E))
    c[1].metric("Заявлений всего", len(D["apps"]))
    c[2].metric("Доля одобренных", f"{pct(sum(a['status'] == 'Одобрено' for a in D['apps']), len(D['apps']))}%")
    c[3].metric("Средний срок решения", f"{round(sum(x['days'] for x in dec) / len(dec), 1)} дн." if dec else "—")

    st.subheader("Эффективность льгот")
    tax = sum(e["pt"] for e in E) * 12 // 10   # условно: льгота 10% от годового ФОТ
    c = st.columns(4)
    c[0].metric("Работников из уязвимых групп", v, f"{pct(v, n)}% от всех")
    c[1].metric("Налоговые льготы (оценка)", money(tax))
    c[2].metric("Госзакупки у СП", money(sum(x["sum"] for x in D["contracts"])))
    c[3].metric("Гранты", money(sum(g["sum"] for g in D["grants"])))
    st.caption("Оценка налоговой льготы условная (10% годового ФОТ). Точную сумму даст ГНС после интеграции.")

    st.subheader("Цифровая устойчивость")
    X = D["xlog"]
    okx = sum(x[3] == "Успешно" for x in X)
    c = st.columns(3)
    c[0].metric("Обменов через «Түндүк»", len(X))
    c[1].metric("Успешных", f"{pct(okx, len(X))}%")
    c[2].metric("Отзывов пилота открыто", sum(x["state"] == "Открыто" for x in D["fb"]))

    a, b = st.columns(2)
    with a:
        st.subheader("Работники по регионам")
        if E:
            reg = pd.DataFrame([{"Область": e["region"], "Работников": e["n"]} for e in E]).groupby("Область").sum()
            st.bar_chart(reg.sort_values("Работников", ascending=False), color="#3a63d8", horizontal=True)
        st.subheader("Женщины и мужчины")
        st.bar_chart(pd.DataFrame({"Человек": [f, n - f]}, index=["Женщины", "Мужчины"]), color="#8f7cf2")
    with b:
        st.subheader("Предприятия по категориям")
        st.bar_chart(pd.DataFrame({"Предприятий": [sum(e["cat"] == k for e in E) for k in CATS]},
                                  index=[f"Категория {k}" for k in CATS]), color="#3a63d8")
        st.subheader("Заявления по статусам")
        st.bar_chart(pd.DataFrame({"Заявлений": [sum(x["status"] == s for x in D["apps"]) for s in STATUSES]},
                                  index=STATUSES), color="#8f7cf2")


# ---------- Дорожная карта ----------
def page_roadmap():
    header("I–III кв. 2027", "Дорожная карта создания реестра", "16 мероприятий в четырёх направлениях: от постановления до промышленной эксплуатации.")
    R = D["roadmap"]
    done = sum(r["status"] == "Выполнено" for r in R)
    work = sum(r["status"] == "В работе" for r in R)
    c = st.columns(4)
    c[0].metric("Мероприятий", len(R))
    c[1].metric("Выполнено", done)
    c[2].metric("В работе", work)
    c[3].metric("Готовность", f"{pct(done, len(R))}%")
    st.progress(done / len(R))

    admin = st.session_state.get("admin")
    if not admin:
        st.caption("Менять статусы мероприятий может сотрудник МЭК КР (вход в разделе «Сотрудник МЭК»).")

    sections = []
    for r in R:
        if r["sec"] not in [s[0] for s in sections]:
            sections.append((r["sec"], r["sname"]))
    css = {"Выполнено": "c-done", "В работе": "c-work", "Не начато": "c-wait"}
    for sec, sname in sections:
        items = [r for r in R if r["sec"] == sec]
        sd = sum(r["status"] == "Выполнено" for r in items)
        with st.expander(f"{sec}. {sname} — выполнено {sd} из {len(items)}", expanded=True):
            for r in items:
                with st.container(border=True):
                    a, b = st.columns([4, 1])
                    a.markdown(f"**{r['no']}. {r['title']}**  \n"
                               f"<span class='chip {css[r['status']]}'>{r['status']}</span>"
                               f"<span class='chip c-wait'>{r['term']}</span>", unsafe_allow_html=True)
                    a.caption(f"Результат: {r['res']}  \nИсполнители: {r['exec']}")
                    if r["note"]:
                        a.caption(f"Примечание: {r['note']}")
                    if admin:
                        ns = b.selectbox("Статус", RM_STATUSES, index=RM_STATUSES.index(r["status"]),
                                         key="rm" + r["no"])
                        if ns != r["status"]:
                            r["status"] = ns
                            D["log"].insert(0, [now(), f"Дорожная карта {r['no']}: {ns}"])
                            save(D)
                            st.rerun()

    st.subheader("Как мероприятия отражены в платформе")
    st.dataframe(pd.DataFrame([
        ("1.1–1.2", "Критерии и порядок ведения реестра заложены в проверку заявлений"),
        ("2.3", "Методика расчёта: доля уязвимых ≥ 50% и доля их ФОТ ≥ 25%"),
        ("3.1", "Раздел «Интеграции» → состав данных и источники"),
        ("3.4–3.5", "Запросы в ГНС, Соцфонд, Минтруда, Минюст через «Түндүк» при подаче заявления"),
        ("3.6", "Статус СП автоматически уходит в ГНС и на Портал госзакупок"),
        ("4.1–4.2", "Пилотный лимит заявителей и сбор отзывов в разделе «Помощь»"),
        ("4.3", "После отметки «Выполнено» пилотный лимит снимается"),
        ("4.4", "Раздел «Мониторинг»"),
    ], columns=["Пункт", "Где в платформе"]), width="stretch", hide_index=True)


# ---------- Помощь ----------
def page_help():
    header("Поддержка", "Помощь и обратная связь")
    faq = [("Кто может получить статус?", "Предприятие, где не менее половины работников из уязвимых групп и на них приходится не менее 25% фонда оплаты труда, либо работающее по одной из четырёх социальных категорий."),
           ("Какие справки нужны?", "Никаких: данные ГНС, Социального фонда, Министерства труда и Министерства юстиции система получает сама через «Түндүк»."),
           ("Кто принимает решение?", "Уполномоченный сотрудник Министерства экономики и коммерции КР."),
           ("Как я получу льготы?", "После внесения в реестр статус автоматически передаётся в ГНС и на Портал госзакупок."),
           ("Что будет, если перестать соответствовать критериям?", "По квартальному отчёту система увидит отклонение и уведомит МЭК КР. Статус могут приостановить, тогда льготы отключатся.")]
    a, b = st.columns([3, 2])
    with a:
        for q, ans in faq:
            with st.expander(q):
                st.write(ans)
        st.subheader("Отзыв о работе системы (пилот)")
        with st.form("fb"):
            who = st.text_input("Кто вы", placeholder="Предприниматель / сотрудник госоргана")
            txt = st.text_area("Что не работает или неудобно")
            if st.form_submit_button("Отправить отзыв"):
                if txt.strip():
                    D["fb"].insert(0, {"date": today(), "who": who.strip() or "Аноним", "text": txt.strip(), "state": "Открыто"})
                    save(D)
                    st.success("Спасибо! Отзыв передан ГУ «Кызмат» и МЭК КР.")
                else:
                    st.error("Напишите текст отзыва")
        st.subheader("Недостатки, выявленные в пилоте")
        for i, x in enumerate(D["fb"]):
            c = st.columns([4, 1])
            c[0].write(f"{'✅' if x['state'] == 'Устранено' else '🔸'} {x['date']} · {x['who']}: {x['text']}")
            if st.session_state.get("admin") and x["state"] == "Открыто":
                if c[1].button("Устранено", key=f"fb{i}"):
                    x["state"] = "Устранено"
                    save(D)
                    st.rerun()
    with b.container(border=True):
        st.subheader("Контакты")
        st.write("МЭК КР, горячая линия: 1234  \nПочта: info@aikol.kg  \nг. Бишкек  \nПн–Пт, 9:00–18:00")
        st.caption("Контакты условные, для демонстрации.")
        if st.button("Сбросить демо-данные"):
            save(seed())
            st.session_state.clear()
            st.rerun()



ROUTES = {"Главная": page_home, "Реестр": page_registry, "Подать заявление": page_apply,
          "Мой кабинет": page_cabinet, "Сотрудник МЭК": page_admin, "Интеграции": page_integrations,
          "Мониторинг": page_monitoring, "Дорожная карта": page_roadmap, "Помощь": page_help}
ROUTES[page]()
st.markdown(f'''<div class="foot"><div><b>Айкөл Бизнес</b> · прототип команды Smart Government, АГУПКР · данные демонстрационные</div>
<div>Дорожная карта: <b>{done} из {len(D["roadmap"])}</b><span class="pbar"><i style="width:{pct(done, len(D["roadmap"]))}%"></i></span></div></div>''',
            unsafe_allow_html=True)
