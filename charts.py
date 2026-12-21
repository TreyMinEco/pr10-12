import plotly.express as px

# Створює лінійний графік динаміки показника
def make_line_chart(data, indicator_name):
    chart = px.line(data, x="Рік", y="Значення", markers=True, title=f"Динаміка показника: {indicator_name}")
    # Налаштовує назви осей та вигляд графіка
    chart.update_layout(xaxis_title="Рік", yaxis_title="Значення", template="plotly_white")
    # Додає сітку для зручності перегляду
    chart.update_xaxes(showgrid=True)
    chart.update_yaxes(showgrid=True)
    return chart


# Створює стовпчиковий графік порівняння країн
def make_bar_chart(data, indicator_name):
    chart = px.bar(data, x="Країна", y="Значення", color="Країна", title=f"Порівняння країн: {indicator_name}")
    # Налаштовує вигляд стовпчикового графіка
    chart.update_layout( xaxis_title="Країна", yaxis_title="Значення", template="plotly_white", showlegend=False)
    chart.update_yaxes(showgrid=True)
    return chart
