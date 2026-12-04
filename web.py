import json
import os
from datetime import date

import streamlit as st

st.set_page_config(page_title="Айкөл Бизнес", page_icon="🤝", layout="wide")

# ---------- Данные (замени на свои из консольной версии) ----------
VULNERABLE = ["нет", "многодетные", "выпускники детдомов", "пенсионеры", "внутренние мигранты"]
CATEGORIES = ["Трудоустройство уязвимых групп", "Социальные услуги",
              "Экология", "Образование и культура"]

registry = [
    {"name": "ОсОО «Ак Жибек»", "region": "Чуйская", "fot": 60, "workers": [
        {"id": "W001", "sex": "Ж", "dis": 2, "cats": []},
        {"id": "W002", "sex": "Ж", "dis": 0, "cats": ["многодетные"]},
        {"id": "W003", "sex": "М", "dis": 3, "cats": []},
        {"id": "W004", "sex": "М", "dis": 0, "cats": []},
    ]},
    {"name": "ИП «Эко Ош»", "region": "Ошская", "fot": 40, "workers": [
        {"id": "W005", "sex": "Ж", "dis": 0, "cats": ["выпускники детдомов"]},
        {"id": "W006", "sex": "М", "dis": 1, "cats": []},
        {"id": "W004", "sex": "М", "dis": 0, "cats": []},  # тот же человек — не считается дважды
    ]},
]

# ---------- Хранение заявлений в файле ----------
APPS_FILE = "applications.json"


def load_apps():
    if os.path.exists(APPS_FILE):
        with open(APPS_FILE, encoding="utf-8") as f:
            return json.load(f)
    return []


def save_apps(apps):
    with open(APPS_FILE, "w", encoding="utf-8") as f:
        json.dump(apps, f, ensure_ascii=False, indent=2)


def is_vulnerable(w):
    return w["dis"] > 0 or len(w["cats"]) > 0


# ---------- Страницы ----------
def show_registry():
    st.header("Реестр социальных предприятий")
    st.table([{"Предприятие": e["name"], "Регион": e["region"],
               "Работников": len(e["workers"])} for e in registry])


def social_passport():
    st.header("Социальный паспорт предприятия")
    e = st.selectbox("Предприятие", registry, format_func=lambda x: x["name"])
    w = e["workers"]
    vuln = round(sum(is_vulnerable(x) for x in w) / len(w) * 100)
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Всего работников", len(w))
    c2.metric("Женщин / Мужчин", f'{sum(x["sex"] == "Ж" for x in w)} / {sum(x["sex"] == "М" for x in w)}')
    c3.metric("Уязвимых (нужно ≥50%)", f"{vuln}%")
    c4.metric("Доля ФОТ (нужно ≥25%)", f'{e["fot"]}%')
    st.caption(f'Регион: {e["region"]} · С инвалидностью: {sum(x["dis"] > 0 for x in w)}')
    if vuln >= 50 and e["fot"] >= 25:
        st.success("✅ Соответствует критериям социального предприятия")
    else:
        st.error("❌ Не соответствует критериям")


def submit_application():
    st.header("Подать заявление на статус")
    with st.form("app_form", clear_on_submit=True):
        name = st.text_input("Название предприятия")
        inn = st.text_input("ИНН (14 цифр)", max_chars=14)
        cat = st.selectbox("Категория", CATEGORIES)
        sent = st.form_submit_button("Отправить")
    if sent:
        if not name.strip():
            st.error("❌ Введите название")
        elif not (inn.isdigit() and len(inn) == 14):
            st.error("❌ ИНН должен состоять ровно из 14 цифр")
        else:
            apps = load_apps()
            no = f"АВ-{len(apps) + 1:04d}"
            today = str(date.today())
            apps.append({"no": no, "name": name.strip(), "inn": inn, "cat": cat,
                         "history": [[today, "Отправлено"], [today, "Зарегистрировано"]]})
            save_apps(apps)
            st.success(f"✅ Заявление {no} зарегистрировано. Срок рассмотрения — 10 рабочих дней.")


def track_applications():
    st.header("История заявлений")
    apps = load_apps()
    if not apps:
        st.info("Заявлений пока нет")
    for a in apps:
        with st.expander(f'{a["no"]} — {a["name"]}'):
            st.write(f'ИНН: {a["inn"]} · Категория: {a["cat"]}')
            for d, s in a["history"]:
                st.write(f"{d}: {s}")


def statistics():
    st.header("Государственная аналитика")
    all_w = {}
    for e in registry:
        for w in e["workers"]:
            all_w[w["id"]] = w  # единый обезличенный ID — без двойного счёта
    w = list(all_w.values())
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Предприятий", len(registry))
    c2.metric("Работников", len(w))
    c3.metric("Женщин", sum(x["sex"] == "Ж" for x in w))
    c4.metric("Женщин с инвалидностью", sum(x["sex"] == "Ж" and x["dis"] > 0 for x in w))

    left, right = st.columns(2)
    with left:
        st.subheader("Инвалидность по группам")
        st.bar_chart({f"{g} группа": sum(x["dis"] == g for x in w) for g in (1, 2, 3)})
    with right:
        st.subheader("Работники по регионам")
        regions = {}
        for e in registry:
            regions[e["region"]] = regions.get(e["region"], 0) + len(e["workers"])
        st.bar_chart(regions)

    st.subheader("Уязвимые категории")
    st.table([{"Категория": c.capitalize(), "Человек": sum(c in x["cats"] for x in w)}
              for c in VULNERABLE[1:]])


def grant_control():
    st.header("Контроль гранта (демо)")
    plan = st.number_input("План рабочих мест", min_value=1, value=10)
    fact = st.number_input("Факт", min_value=0, value=8)
    st.write("Грант: **500 000 сом**")
    st.progress(min(fact / plan, 1.0), text=f"Выполнение: {fact / plan * 100:.0f}%")
    if fact < plan:
        st.warning("⚠️ Отклонение от плана — сигнал уполномоченному органу")
    else:
        st.success("✅ План выполнен")


# ---------- Главное меню ----------
menu = {
    "Реестр социальных предприятий": show_registry,
    "Социальный паспорт предприятия": social_passport,
    "Подать заявление на статус": submit_application,
    "История заявлений": track_applications,
    "Государственная аналитика": statistics,
    "Контроль гранта": grant_control,
}

st.sidebar.title("🤝 «Айкөл Бизнес»")
page = st.sidebar.radio("Меню", list(menu))
st.sidebar.caption("От поддержки к измеримому результату!")
menu[page]()
