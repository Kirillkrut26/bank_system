import pandas as pd
import datetime
from typing import Optional


def save_report(filename: str = "report.json"):
    def wrapper(func):
        def inner(*args, **kwargs):
            result = func(*args, **kwargs)
            result.to_json(filename, orient="records", force_ascii=False, indent=4)
            return result
        return inner
    return wrapper

@save_report
def spending_by_category(transactions: pd.DataFrame, category: str, date: Optional[str] = None) -> pd.DataFrame:
    if date is None:
       end_date = datetime.datetime.now()
    else:
        end_date = pd.to_datetime(date, dayfirst=True)

    start_date = end_date - pd.DateOffset(months=3)
    df = transactions.copy()
    df["Дата операции"] = pd.to_datetime(df["Дата операции"], dayfirst=True)

    return df[
        (df["Категория"] == category)
        & (df["Дата операции"] >= start_date)
        & (df["Дата операции"] <= end_date)
    ]




