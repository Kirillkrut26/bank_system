import json
import logging
logger = logging.getLogger(__name__)


def get_lucrative_cashback_categories(data: list[dict], year: int, month: int) -> str:
    """Анализирует транзакции и возвращает сумму начисленного кешбэка по категориям за
    определенный год и месяц в формате JSON."""
    cashback_by_category = {}
    logger.info('старт рассчета')
    for transaction in data:
        try:
            if int(transaction["Дата платежа"][-4:]) == year and int(transaction["Дата платежа"][3:5]) == month:
                if transaction["Категория"] in cashback_by_category:
                    cashback_by_category[transaction["Категория"]] += int(transaction["Бонусы (включая кэшбэк)"])
                else:
                    cashback_by_category[transaction["Категория"]] = int(transaction["Бонусы (включая кэшбэк)"])
        except (IndexError, TypeError, ValueError):
            pass
    cashback_by_category_sorted = sorted(cashback_by_category.items(), key=lambda, item: item[1], reverse=True)
    logger.info('коннец рассчета')
    return json.dumps(dict(cashback_by_category_sorted), ensure_ascii=False)
