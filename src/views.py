import datetime
import os
import requests
from dotenv import load_dotenv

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
    return top_transactions

def currency_rates (currency = ['EUR', 'USD']):
    url = "https://api.apilayer.com/exchangerates_data/convert"

    headers = {
        "apikey": API_KEY,
    }
