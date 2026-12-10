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
                   initial_sidebar_state="expanded")

# ---------- Оформление ----------
st.markdown("""
<style>
[data-testid="stSidebar"]{background:#151d36}
[data-testid="stSidebar"] *{color:#f4efe2 !important}
h1,h2,h3{color:#151d36}
@media (prefers-color-scheme: dark){h1,h2,h3{color:#f4efe2}}
h1{border-bottom:3px solid #d4a72c;padding-bottom:6px}
div.stButton>button,div.stFormSubmitButton>button{background:#d4a72c;color:#151d36;font-weight:700;border:0;border-radius:10px}
div.stButton>button:hover,div.stFormSubmitButton>button:hover{background:#e8bd45;color:#151d36}
[data-testid="stMetric"]{background:rgba(212,167,44,.12);border-left:5px solid #d4a72c;border-radius:10px;padding:12px 16px}
.hero{background:linear-gradient(135deg,#151d36,#2a3766);color:#f4efe2;border-radius:16px;padding:32px 28px;margin-bottom:18px}
.hero h2{color:#f4efe2;margin:0 0 8px;font-size:34px;line-height:1.1}
.hero p{font-size:18px;opacity:.9;margin:0}
.chip{display:inline-block;padding:2px 10px;border-radius:999px;font-size:13px;font-weight:600;margin-right:6px}
.c-done{background:#d9f2e3;color:#1a7f4b}.c-work{background:#fbeccb;color:#8a6300}.c-wait{background:#e6e8ef;color:#3b4463}
</style>
""", unsafe_allow_html=True)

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
        {"src": "Минюст КР", "what": "Регистрация юрлица / ИП", "res": "Зарегистрировано", "ok": True},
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

# ---------- Меню ----------
if os.path.exists("logo.png"):
    st.sidebar.image("logo.png", width="stretch")
st.sidebar.markdown("## Айкөл Бизнес")
st.sidebar.caption("ИС «Реестр социальных предпринимателей» КР")
PAGES = ["🏠 Главная", "📋 Реестр", "📝 Подать заявление", "👤 Мой кабинет",
         "🏛 Сотрудник МЭК", "🔗 Интеграции", "📊 Мониторинг", "🗺 Дорожная карта", "❓ Помощь"]
page = st.sidebar.radio("Разделы", PAGES, label_visibility="collapsed")
st.sidebar.divider()
done = sum(r["status"] == "Выполнено" for r in D["roadmap"])
st.sidebar.caption(f"Дорожная карта: выполнено {done} из {len(D['roadmap'])} мероприятий")
st.sidebar.caption("Держатель: МЭК КР · Исполнитель: ГУ «Кызмат» · Обмен: «Түндүк»")
st.sidebar.caption("Прототип команды Smart Government. Все данные демонстрационные.")


# ---------- Главная ----------
def page_home():
    st.markdown("""<div class="hero"><h2>Единый реестр социальных предпринимателей Кыргызстана</h2>
    <p>Электронная подача заявления, автоматическая проверка критериев через «Түндүк», решение МЭК КР
    и льготы по налогам и госзакупкам без лишних справок.</p></div>""", unsafe_allow_html=True)
    if os.path.exists("banner.jpg"):
        st.image("banner.jpg", width="stretch")
    E = [e for e in D["ents"] if e["state"] == "Действует"]
    c = st.columns(4)
    c[0].metric("Действующих СП в реестре", len(E))
    c[1].metric("Работников", sum(e["n"] for e in E))
    c[2].metric("Из уязвимых групп", sum(e["v"] for e in E))
    c[3].metric("Заявлений ждут решения", sum(a["status"] == "На рассмотрении" for a in D["apps"]))

    st.subheader("Как получить статус")
    s = st.columns(4)
    steps = [("1. Заявление онлайн", "Данные предприятия, работники и фонд оплаты труда."),
             ("2. Проверка через «Түндүк»", "Система сама запрашивает ГНС, Соцфонд, Минтруда и Минюст."),
             ("3. Решение МЭК КР", "Уполномоченный сотрудник МЭК принимает решение."),
             ("4. Реестр и льготы", "Статус уходит в ГНС и на Портал госзакупок автоматически.")]
    for col, (t, d) in zip(s, steps):
        with col.container(border=True):
            st.markdown(f"**{t}**")
            st.caption(d)

    st.subheader("Цели проекта")
    for t in ["Единая система учёта социальных предпринимателей с обменом данными между госорганами",
              "Внедрение реестра социальных предпринимателей",
              "Цифровая основа для решений в сферах соцпредпринимательства, налогов, госзакупок и защиты прав потребителей"]:
        st.markdown(f"- {t}")

    st.subheader("Четыре категории социальных предприятий")
    k = st.columns(2)
    for i, (num, name) in enumerate(CATS.items()):
        with k[i % 2].container(border=True):
            st.markdown(f"**{num}. {name}**")
            st.caption(f"В реестре: {sum(e['cat'] == num for e in E)}")


# ---------- Реестр ----------
def page_registry():
    st.title("Реестр социальных предпринимателей")
    c = st.columns([2, 1, 1, 1])
    q = c[0].text_input("Поиск по названию или ИНН", key="rq")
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
    df = pd.DataFrame([{"Название": e["name"], "ИНН": e["inn"], "Область": e["region"],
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
    st.title("Заявление на внесение в реестр")
    pilot_used = sum(1 for a in D["apps"] if a["no"].startswith("AB-02"))
    pilot = next(r for r in D["roadmap"] if r["no"] == "4.3")["status"] != "Выполнено"
    if pilot:
        st.info(f"Идёт пилотное тестирование: принимаем ограниченную группу заявителей "
                f"({pilot_used} из {PILOT_LIMIT}). Оставьте отзыв о работе системы в разделе «Помощь».")
    left, right = st.columns([3, 2])
    with left:
        name = st.text_input("Название предприятия", placeholder="ОсОО «Алтын Кол»")
        c = st.columns(2)
        inn = c[0].text_input("ИНН (14 цифр)", max_chars=14)
        region = c[1].selectbox("Область", REGIONS)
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
            err = "ИНН должен содержать ровно 14 цифр"
        elif any(e["inn"] == inn for e in D["ents"]):
            err = "Предприятие с таким ИНН уже есть в реестре"
        elif any(a["inn"] == inn and a["status"] in ("На рассмотрении", "На доработке") for a in D["apps"]):
            err = "По этому ИНН уже есть заявление на рассмотрении"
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
        a = {"no": no, "name": name.strip(), "inn": inn, "region": region, "cat": cat,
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
        st.success(f"Заявление {no} зарегистрировано. Статус смотрите в разделе «Мой кабинет» по ИНН {inn}.")
        st.dataframe(pd.DataFrame([{"Источник": c["src"], "Проверка": c["what"], "Результат": c["res"],
                                    "": "✅" if c["ok"] else "⚠"} for c in a["checks"]]),
                     width="stretch", hide_index=True)


# ---------- Кабинет ----------
def page_cabinet():
    st.title("Личный кабинет предпринимателя")
    inn = st.text_input("Введите ИНН вашего предприятия", value=st.session_state.get("my_inn", "01234567890123"),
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
    st.title("Кабинет уполномоченного сотрудника МЭК КР")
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
    st.title("Межведомственное взаимодействие")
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
    st.title("Мониторинг показателей реестра")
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
            st.bar_chart(reg.sort_values("Работников", ascending=False), color="#d4a72c", horizontal=True)
        st.subheader("Женщины и мужчины")
        st.bar_chart(pd.DataFrame({"Человек": [f, n - f]}, index=["Женщины", "Мужчины"]), color="#151d36")
    with b:
        st.subheader("Предприятия по категориям")
        st.bar_chart(pd.DataFrame({"Предприятий": [sum(e["cat"] == k for e in E) for k in CATS]},
                                  index=[f"Категория {k}" for k in CATS]), color="#d4a72c")
        st.subheader("Заявления по статусам")
        st.bar_chart(pd.DataFrame({"Заявлений": [sum(x["status"] == s for x in D["apps"]) for s in STATUSES]},
                                  index=STATUSES), color="#151d36")


# ---------- Дорожная карта ----------
def page_roadmap():
    st.title("Дорожная карта создания реестра (I–III кв. 2027)")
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
    st.title("Помощь и обратная связь")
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


{"🏠 Главная": page_home, "📋 Реестр": page_registry, "📝 Подать заявление": page_apply,
 "👤 Мой кабинет": page_cabinet, "🏛 Сотрудник МЭК": page_admin, "🔗 Интеграции": page_integrations,
 "📊 Мониторинг": page_monitoring, "🗺 Дорожная карта": page_roadmap, "❓ Помощь": page_help}[page]()
