#!/usr/bin/env python3
"""
Генератор фейковой статистики вызовов API.

Генерирует CSV файл с колонками:
- OPERATION_CODE: эндпоинт API
- OPERATION_COUNT: количество вызовов в указанный час
- DATE: дата
- HOUR: час (0-23)
"""

import random
from datetime import datetime, timedelta
from typing import List, Tuple, Dict


def format_date(date: datetime) -> str:
    """Форматирует дату в строку D.M.YYYY (с ведущими нулями)."""
    return date.strftime("%d.%m.%Y")


def normalize_distribution(dist: Dict[int, float]) -> Dict[int, float]:
    """Нормализует распределение, чтобы сумма процентов = 1."""
    total = sum(dist.values())
    if total == 0:
        n = len(dist)
        return {k: 1.0 / n for k in dist}
    return {k: v / total for k, v in dist.items()}


def generate_stats(
    start_date: datetime,
    end_date: datetime,
    min_calls_per_day: int,
    max_calls_per_day: int,
    hour_distribution: Dict[int, float],
    endpoint_weights: Dict[str, float],
) -> List[Tuple[str, int, str, int]]:
    """
    Генерирует статистику вызовов API.
    
    Returns:
        Список кортежей (OPERATION_CODE, OPERATION_COUNT, DATE, HOUR)
    """
    hour_dist = normalize_distribution(hour_distribution)

    endpoints = list(endpoint_weights.keys())
    total_weight = sum(endpoint_weights.values())
    endpoint_weights = {k: v / total_weight for k, v in endpoint_weights.items()}

    current_date = start_date
    date_list = []
    while current_date <= end_date:
        date_list.append(current_date)
        current_date += timedelta(days=1)

    # Генерируем случайное количество вызовов для каждого дня в заданном диапазоне
    day_calls_map = {}
    for date in date_list:
        day_total = random.randint(min_calls_per_day, max_calls_per_day)
        day_calls_map[date] = day_total
    results = []

    for date in date_list:
        weekday = date.weekday()
        day_total = day_calls_map[date]

        hour_calls: Dict[int, int] = {}
        remaining = day_total

        for hour in range(24):
            if hour == 23:
                hour_calls[hour] = remaining
            else:
                calls = int(day_total * hour_dist[hour])
                hour_calls[hour] = calls
                remaining -= calls

        if remaining > 0:
            max_hour = max(hour_dist.items(), key=lambda x: x[1])[0]
            hour_calls[max_hour] += remaining

        for hour, total_in_hour in hour_calls.items():
            if total_in_hour <= 0:
                continue

            endpoint_calls: Dict[str, int] = {}
            remaining_ep = total_in_hour

            for i, endpoint in enumerate(endpoints):
                if i == len(endpoints) - 1:
                    endpoint_calls[endpoint] = remaining_ep
                else:
                    weight = endpoint_weights[endpoint]
                    calls = int(total_in_hour * weight)
                    endpoint_calls[endpoint] = calls
                    remaining_ep -= calls

            for endpoint, count in endpoint_calls.items():
                if count > 0:
                    results.append((endpoint, count, format_date(date), hour))

    return results





# ============ КОНФИГУРАЦИЯ ============


# Диапазон дат для генерации
START_DATE = datetime(2026, 2, 9)
END_DATE = datetime(2026, 2, 15)

# Допустимый диапазон количества вызовов в день
MIN_TOTAL_CALLS_PER_DAY = 2_000
MAX_TOTAL_CALLS_PER_DAY = 10_000

# Распределение по дням недели (0=понедельник, 6=воскресенье)
# Сумма должна быть 100 (или любое другое число, нормализуется)
WEEKDAY_DISTRIBUTION = {
    0: 15,  # понедельник
    1: 15,  # вторник
    2: 15,  # среда
    3: 15,  # четверг
    4: 15,  # пятница
    5: 15,  # суббота
    6: 10   # воскресенье
}

# Процент вариации количества вызовов между днями (0.0 = нет вариации, 0.1 = ±10%)
DAY_VARIATION_PERCENT = 0.40


# Распределение по часам (0-23)
# Сумма должна быть 100 (или любое другое число, нормализуется)
HOUR_DISTRIBUTION = {
    0: 1, 1: 1, 2: 1, 3: 0, 4: 0, 5: 1, 6: 2, 7: 5, 8: 8,
    9: 10, 10: 10, 11: 10, 12: 8, 13: 8, 14: 8, 15: 8, 16: 7, 17: 7,
    18: 5, 19: 3, 20: 2, 21: 1, 22: 1, 23: 1
}

# Веса эндпоинтов (чем больше, тем чаще)
ENDPOINT_WEIGHTS = {
    "/business-cards/accounts/{clientId}": 25,
    "/business-cards/bank-account-contracts": 10,
    "/business-cards/card-products": 15,
    "/business-cards/get-page": 40,
    "/business-cards/issued-accounts": 10
}

# Выходной файл
OUTPUT_FILE = "artifacts/generated_stats.csv"


def main():
    print(f"Генерация данных с {format_date(START_DATE)} по {format_date(END_DATE)}...")

    results = generate_stats(
        start_date=START_DATE,
        end_date=END_DATE,
        min_calls_per_day=MIN_TOTAL_CALLS_PER_DAY,
        max_calls_per_day=MAX_TOTAL_CALLS_PER_DAY,
        hour_distribution=HOUR_DISTRIBUTION,
        endpoint_weights=ENDPOINT_WEIGHTS
    )

    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        f.write("OPERATION_CODE,OPERATION_COUNT,DATE,HOUR\n")
        for op_code, count, date, hour in results:
            f.write(f"{op_code},{count},{date},{hour}\n")

    total_generated = len(results)
    print(f"Сгенерировано {total_generated} записей")
    print(f"Файл сохранен: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
