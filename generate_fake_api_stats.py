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
    weekday_distribution: Dict[int, float],
    hour_distribution: Dict[int, float],
    total_calls_per_day: int,
    endpoint_weights: Dict[str, float],
    day_variation_percent: float = 0.1
) -> List[Tuple[str, int, str, int]]:
    """
    Генерирует статистику вызовов API.
    
    Параметры вариации:
    - day_variation_percent: добавляет случайный разброс в общее количество вызовов
                             за каждый день. Значение 0.1 означает ±10% вариации
                             от базового значения. Применяется ко всем дням,
                             но общая сумма вызовов сохраняется (коэффициенты
                             нормализуются). Это создает естественный разброс
                             значений OPERATION_COUNT для одинаковых комбинаций
                             (эндпоинт, день, час) в разные дни.
    
    Returns:
        Список кортежей (OPERATION_CODE, OPERATION_COUNT, DATE, HOUR)
    """
    weekday_dist = normalize_distribution(weekday_distribution)
    hour_dist = normalize_distribution(hour_distribution)

    endpoints = list(endpoint_weights.keys())
    total_weight = sum(endpoint_weights.values())
    endpoint_weights = {k: v / total_weight for k, v in endpoint_weights.items()}

    current_date = start_date
    date_list = []
    while current_date <= end_date:
        date_list.append(current_date)
        current_date += timedelta(days=1)

    # Шаг 1: Вычисляем базовое количество вызовов для каждого дня (без вариации)
    base_day_calls_list = []
    total_base_calls = 0
    for date in date_list:
        weekday = date.weekday()
        base_calls = total_calls_per_day * weekday_dist[weekday]
        base_day_calls_list.append((date, base_calls))
        total_base_calls += base_calls

    # Шаг 2: Генерируем случайные коэффициенты вариации для каждого дня
    day_factors = []
    if day_variation_percent > 0:
        for _ in range(len(date_list)):
            # Случайный коэффициент в диапазоне [1 - variation, 1 + variation]
            factor = random.uniform(1 - day_variation_percent, 1 + day_variation_percent)
            day_factors.append(factor)
        # Нормализуем коэффициенты, чтобы среднее = 1.0 (сохраняем общую сумму)
        avg_factor = sum(day_factors) / len(day_factors)
        day_factors = [f / avg_factor for f in day_factors]
    else:
        day_factors = [1.0] * len(date_list)

    # Шаг 3: Применяем коэффициенты и вычисляем целочисленные значения
    weekday_total_calls: Dict[int, int] = {i: 0 for i in range(7)}
    day_calls_map = {}  # дата -> количество вызовов в этот день
    
    for (date, base_calls), factor in zip(base_day_calls_list, day_factors):
        day_calls = int(round(base_calls * factor))
        # Гарантируем минимум 1 вызова, если базовое было > 0
        if base_calls > 0 and day_calls == 0:
            day_calls = 1
        weekday = date.weekday()
        weekday_total_calls[weekday] += day_calls
        day_calls_map[date] = day_calls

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

# Базовое количество вызовов в день
TOTAL_CALLS_PER_DAY = 2000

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
DAY_VARIATION_PERCENT = 0.15


# Распределение по часам (0-23)
# Сумма должна быть 100 (или любое другое число, нормализуется)
HOUR_DISTRIBUTION = {
    0: 1, 1: 1, 2: 0, 3: 0, 4: 0, 5: 1, 6: 2, 7: 5, 8: 8,
    9: 10, 10: 10, 11: 10, 12: 8, 13: 8, 14: 8, 15: 8, 16: 8, 17: 7,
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
OUTPUT_FILE = "generated_stats.csv"


def main():
    print(f"Генерация данных с {format_date(START_DATE)} по {format_date(END_DATE)}...")

    results = generate_stats(
        start_date=START_DATE,
        end_date=END_DATE,
        weekday_distribution=WEEKDAY_DISTRIBUTION,
        hour_distribution=HOUR_DISTRIBUTION,
        total_calls_per_day=TOTAL_CALLS_PER_DAY,
        endpoint_weights=ENDPOINT_WEIGHTS,
        day_variation_percent=DAY_VARIATION_PERCENT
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
