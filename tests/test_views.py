import json
from unittest.mock import patch, MagicMock
from src.views import (
    get_greeting,
    get_card_info,
    top_transactions,
    currency_rates,
    stock_prices,
    main,
)


def test_get_greeting():
    assert get_greeting("2021-12-20 08:00:00") == "Доброе утро"
    assert get_greeting("2021-12-20 14:00:00") == "Добрый день"
    assert get_greeting("2021-12-20 20:00:00") == "Добрый вечер"
    assert get_greeting("2021-12-20 02:00:00") == "Доброй ночи"


def test_get_card_info():
    data = [
        {"Номер карты": "*1234", "Сумма операции": 1000},
        {"Номер карты": "*1234", "Сумма операции": 500},
    ]
    res = get_card_info(data)
    assert res == [{"last_digits": "1234", "total_spent": 1500.0, "cashback": 15.0}]


def test_top_transactions():
    data = [
        {
            "Дата платежа": "20.12.2021",
            "Сумма платежа": -500,
            "Категория": "Еда",
            "Описание": "Магазин",
        },
        {
            "Дата платежа": "21.12.2021",
            "Сумма платежа": -2000,
            "Категория": "Такси",
            "Описание": "Яндекс",
        },
    ]
    res = top_transactions(data)
    assert len(res) == 2
    assert res[0]["amount"] == -2000


@patch("src.views.user_settings")
@patch("src.views.requests.get")
def test_currency_rates(mock_get, mock_settings):
    mock_settings.return_value = {"user_currencies": ["USD"], "user_stocks": []}
    mock_resp = MagicMock()
    mock_resp.json.return_value = {"result": 90.5}
    mock_get.return_value = mock_resp

    res = currency_rates()
    assert res == [{"currency": "USD", "rate": 90.5}]


@patch("src.views.user_settings")
@patch("src.views.requests.get")
def test_stock_prices(mock_get, mock_settings):
    mock_settings.return_value = {"user_currencies": [], "user_stocks": ["AAPL"]}
    mock_resp = MagicMock()
    mock_resp.json.return_value = {"data": [{"close": 150.25}]}
    mock_get.return_value = mock_resp

    res = stock_prices()
    assert res == [{"stock": "AAPL", "price": 150.25}]


@patch("src.views.stock_prices")
@patch("src.views.currency_rates")
def test_main(mock_stocks, mock_curr):
    mock_curr.return_value = [{"currency": "USD", "rate": 90.0}]
    mock_stocks.return_value = [{"stock": "AAPL", "price": 150.0}]
    data = [
        {
            "Номер карты": "*1234",
            "Сумма операции": 100,
            "Дата платежа": "20.12.2021",
            "Сумма платежа": -100,
            "Категория": "Еда",
            "Описание": "Кафе",
        }
    ]
    res = json.loads(main(data))
    assert "greeting" in res
    assert "cards" in res
    assert "top_transactions" in res
