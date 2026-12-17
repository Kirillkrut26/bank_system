import os
import pandas as pd
from src.reports import spending_by_category, save_report


def test_spending_by_category():
    data = pd.DataFrame({
        "Дата операции": ["10.12.2021", "01.01.2020", "15.11.2021"],
        "Категория": ["Еда", "Еда", "Такси"],
        "Сумма платежа": [-500, -1000, -300],
    })
    res = spending_by_category(data, "Еда", "20.12.2021")
    assert len(res) == 1
    assert res.iloc[0]["Категория"] == "Еда"
    if os.path.exists("report.json"):
        os.remove("report.json")


def test_save_report():
    file_name = "test_rep.json"

    @save_report(file_name)
    def my_func():
        return pd.DataFrame({"a": [1, 2]})

    my_func()
    assert os.path.exists(file_name)
    os.remove(file_name)
