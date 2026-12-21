import pandas as pd


# Клас для статистичного аналізу даних
class DataAnalysis:

    # Розраховує середнє, максимальне, мінімальне та останнє значення
    def analyze_data(self, data):

        if data.empty:
            return None

        values = data["Значення"].dropna()

        if values.empty:
            return None

        result = {
            "Середнє": values.mean(),
            "Максимум": values.max(),
            "Мінімум": values.min(),
            "Останнє значення": values.iloc[-1]
        }

        return result

    # Розраховує відсоткову зміну показника за період
    def calculate_change(self, data):

        if data.empty or len(data) < 2:
            return None

        values = data["Значення"].dropna()

        if len(values) < 2:
            return None

        first = values.iloc[0]
        last = values.iloc[-1]

        if first == 0:
            return None

        change = (last - first) / abs(first) * 100
        return change

    # Порівнює країни за останніми доступними значеннями
    def compare_countries(self, data):

        if data.empty:
            return pd.DataFrame()

        result = data.sort_values("Рік").groupby("Країна", as_index=False).tail(1)
        result = result[["Країна", "Рік", "Значення"]]
        result = result.sort_values("Значення", ascending=False)
        return result.reset_index(drop=True)
