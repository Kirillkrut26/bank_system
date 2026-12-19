import datetime
import os
import requests
from dotenv import load_dotenv
import json


load_dotenv()

API_KEY = os.getenv("API_KEY")


def get_greeting(date: str) -> str:
    date = datetime.datetime.strptime(date, '%Y-%m-%d %H:%M:%S')
    hour = date.hour

    if 6 <= hour < 12:
        return 'Доброе утро'
    elif 12 <= hour < 18:
        return 'Добрый день'
    elif 18 <= hour < 23:
        return 'Добрый вечер'
    else:
        return 'Доброй ночи'

def get_card_info(data: list[dict]) -> list[dict]:
    card_info = []

    for transaction in data:
        cards = {}
        if not isinstance(transaction.get('Номер карты'), str):
            continue

        card_number = transaction['Номер карты'][-4:]
        card_amount = float(transaction['Сумма операции'])

        found = False

        for card in card_info:
            if card['last_digits'] == card_number:
                card['total_spent'] += card_amount
                card['cashback'] = round(card['total_spent'] / 100, 2)
                found = True
                break

        if not found:
            cards['last_digits'] = card_number
            cards['total_spent'] = card_amount
            cards['cashback'] = round(card_amount / 100, 2)

            card_info.append(cards)

    return card_info

def top_transactions(data: list[dict]) -> list[dict]:
    top_transactions = sorted(
        data,key=lambda transaction: abs(float(transaction['Сумма платежа'])),reverse=True
    )
    finaly_top_tranzactions = []
    for transaction in top_transactions[:5]:
        finaly_top_tranzactions.append({"date": transaction["Дата платежа"], "amount": transaction["Сумма платежа"],
                                        "category": transaction["Категория"], "description": transaction["Описание"]})
    return finaly_top_tranzactions

def user_settings() -> list[dict]:
    with open('data/user_settings.json') as f:
        user_setting = json.load(f)

    return user_setting

def currency_rates ():
    rates = []
    url = "https://api.apilayer.com/exchangerates_data/convert"
    currency = user_settings()
    headers = {
        "apikey": API_KEY,
    }
    for item in currency['user_currencies']:
        params = {"to": "RUB", "from": item, "amount": 1}

        response = requests.get(url, headers=headers, params=params)
        data = response.json()
        rates.append({"currency": item, "rate": round(data["result"], 2)})
    return rates

def stock_prices():
    stocks  = []
    url = "https://apilayer.com/marketstack/v1/eod/latest"
    stock = user_settings()
    headers = {
        "apikey": API_KEY,
    }
    for item in stock['user_stocks']:
        params = {"symbols": item}

        response = requests.get(url, headers=headers, params=params)
        data = response.json()
        stocks.append({"stock": item, "price": round(data["data"][0]["close"], 2)})
    return stocks

def main(data:list[dict]):
    main = {}
    main['greeting'] = get_greeting(datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
    main['cards'] = get_card_info(data)
    main['top_transactions'] = top_transactions(data)
    main['currency_rates'] = currency_rates()
    main['stock_prices'] = stock_prices()
    return json.dumps(main, ensure_ascii=False, indent=4)
