import os
import streamlit as st
import pandas as pd

from data import WorldBankData
from analysis import DataAnalysis
from charts import make_line_chart, make_bar_chart
from report import make_report

# Налаштування сторінки програми
st.set_page_config(page_title="World Bank Dashboard", layout="wide")

# Список країн та їхніх кодів
countries = {
    "Україна": "UKR",
    "Польща": "POL",
    "Німеччина": "DEU",
    "Франція": "FRA",
    "США": "USA",
    "Японія": "JPN",
    "Китай": "CHN",
    "Італія": "ITA",
    "Іспанія": "ESP",
    "Канада": "CAN"
}

# Список економічних показників та їхніх кодів
indicators = {
    "ВВП (дол. США)": "NY.GDP.MKTP.CD",
    "ВВП на душу населення": "NY.GDP.PCAP.CD",
    "Населення": "SP.POP.TOTL",
    "Інфляція (%)": "FP.CPI.TOTL.ZG",
    "Безробіття (%)": "SL.UEM.TOTL.ZS"
}

# Створення заголовка програми
st.title("Аналіз економічного розвитку країн світу")

# Створення панелі налаштувань користувача
st.sidebar.header("Налаштування")

country_name = st.sidebar.selectbox("Оберіть країну", list(countries.keys()))
indicator_name = st.sidebar.selectbox("Оберіть показник", list(indicators.keys()))

years = st.sidebar.slider("Період аналізу", min_value=2000, max_value=2024, value=(2000, 2024))

compare_names = st.sidebar.multiselect("Країни для порівняння", list(countries.keys()), default=["Україна", "Польща", "Німеччина"])

# Отримання вибраних параметрів аналізу
start_year, end_year = years
country_code = countries[country_name]
indicator_code = indicators[indicator_name]

# Створення об'єктів для роботи з даними та аналізу
world_bank = WorldBankData()
analyzer = DataAnalysis()

# Завантаження даних із API Світового банку
with st.spinner("Завантаження даних"):
    data = world_bank.get_data(country_code, indicator_code, start_year, end_year)

# Перевірка наявності отриманих даних
if not world_bank.check_data(data):
    st.warning("Дані не знайдено. Спробуйте змінити параметри аналізу.")
else:
    # Відображення назви вибраного показника та країни
    st.subheader(f"{indicator_name}: {country_name}")
    # Виконання статистичного аналізу
    result = analyzer.analyze_data(data)
    change = analyzer.calculate_change(data)

    if result is None:
        st.warning("Не вдалося виконати статистичний аналіз.")

    else:
        # Відображення основних статистичних показників
        col1, col2, col3 = st.columns(3)
        col1.metric("Середнє значення", f"{result['Середнє']:,.2f}")
        col2.metric("Максимум", f"{result['Максимум']:,.2f}")
        col3.metric("Мінімум", f"{result['Мінімум']:,.2f}")

        # Відображення відсоткової зміни показника
        if change is not None:
            st.metric("Зміна за обраний період", f"{change:.2f}%")

        else:
            st.info("Зміну показника неможливо розрахувати для цього періоду.")

    # Побудова та відображення лінійного графіка
    st.subheader("Динаміка показника")

    line_chart = make_line_chart(data, indicator_name)

    st.plotly_chart(line_chart, use_container_width=True)
    st.subheader("Таблиця даних")
    st.dataframe(data, use_container_width=True, hide_index=True)
    st.subheader("Порівняння країн")

    if compare_names:
        compare_codes = [countries[name] for name in compare_names]
        # Завантаження даних для порівняння країн
        with st.spinner("Завантаження даних для порівняння"):
            compare_data = world_bank.get_many_countries(compare_codes, indicator_code, start_year, end_year)

        if not compare_data.empty:
            compare_table = analyzer.compare_countries(compare_data)
            # Побудова стовпчикового графіка
            bar_chart = make_bar_chart(compare_table, indicator_name)
            st.plotly_chart(bar_chart, use_container_width=True)
            # Відображення таблиці порівняння
            st.dataframe(compare_table, use_container_width=True, hide_index=True)
        else:
            st.info("Немає даних для порівняння обраних країн")
    else:
        st.info("Оберіть хоча б одну країну для порівняння")

    # Підготовка даних для завантаження у CSV та JSON
    st.subheader("Збереження результатів")
    csv_file = data.to_csv(index=False).encode("utf-8")
    json_file = data.to_json(orient="records", force_ascii=False, indent=4).encode("utf-8")

    # Створення кнопок завантаження файлів
    col1, col2 = st.columns(2)
    col1.download_button("Завантажити CSV", data=csv_file, file_name="world_bank_data.csv", mime="text/csv")
    col2.download_button("Завантажити JSON", data=json_file, file_name="world_bank_data.json", mime="application/json")

    # Збереження файлів та формування HTML-звіту
    try:
        os.makedirs("exports", exist_ok=True)
        # Збереження даних у CSV
        data.to_csv("exports/world_bank_data.csv", index=False, encoding="utf-8")
        # Збереженняданих у JSON
        data.to_json("exports/world_bank_data.json", orient="records", force_ascii=False, indent=4)
        # Створення та завантаження HTML-звіту
        if result is not None:
            report_file = make_report(data, result, change, indicator_name, country_name)
            st.download_button("Завантажити HTML-звіт", data=report_file, file_name="world_bank_report.html", mime="text/html")

    except (OSError, ValueError) as error:
        st.error(f"Помилка збереження файлів: {error}")
