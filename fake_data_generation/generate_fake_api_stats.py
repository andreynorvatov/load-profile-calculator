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
START_DATE = datetime(2026, 1, 1)
END_DATE = datetime(2026, 12, 31)

# Допустимый диапазон количества вызовов в день
MIN_TOTAL_CALLS_PER_DAY = 350_000
MAX_TOTAL_CALLS_PER_DAY = 800_000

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
DAY_VARIATION_PERCENT = 0.90


# Распределение по часам (0-23)
# Сумма должна быть 100 (или любое другое число, нормализуется)
HOUR_DISTRIBUTION = {
    0: 1, 1: 1, 2: 1, 3: 1, 4: 1, 5: 1, 6: 2, 7: 5, 8: 8,
    9: 10, 10: 10, 11: 10, 12: 8, 13: 8, 14: 8, 15: 8, 16: 7, 17: 6,
    18: 4, 19: 3, 20: 2, 21: 1, 22: 1, 23: 1
}

# Веса эндпоинтов (чем больше, тем чаще)
ENDPOINT_WEIGHTS = {
    # ========== КАТАЛОГ И ТОВАРЫ (Самые высокие веса 40-70) ==========
    "/api/v1/products": 55,
    "/api/v1/products/popular": 48,
    "/api/v1/products/new": 45,
    "/api/v1/products/discounted": 42,
    "/api/v1/products/{id}": 70,
    "/api/v1/products/{id}/similar": 40,
    "/api/v1/products/{id}/recommendations": 38,
    "/api/v1/products/{id}/related": 35,
    "/api/v1/products/{id}/specs": 32,
    "/api/v1/products/{id}/availability": 30,
    "/api/v1/products/compare": 25,
    "/api/v1/products/quick-view": 44,
    
    # ========== КАТЕГОРИИ (20-45) ==========
    "/api/v1/categories": 35,
    "/api/v1/categories/tree": 28,
    "/api/v1/categories/{id}": 45,
    "/api/v1/categories/{id}/products": 42,
    "/api/v1/categories/{id}/subcategories": 30,
    "/api/v1/categories/{id}/filters": 25,
    "/api/v1/categories/featured": 22,
    "/api/v1/categories/popular": 20,
    
    # ========== ПОИСК И ФИЛЬТРАЦИЯ (30-65) ==========
    "/api/v1/search": 65,
    "/api/v1/search/suggestions": 50,
    "/api/v1/search/history": 18,
    "/api/v1/search/popular": 25,
    "/api/v1/filters": 30,
    "/api/v1/filters/values": 28,
    "/api/v1/filters/categories": 26,
    "/api/v1/sorting/options": 22,
    
    # ========== БРЕНДЫ (15-30) ==========
    "/api/v1/brands": 30,
    "/api/v1/brands/{id}": 28,
    "/api/v1/brands/{id}/products": 32,
    "/api/v1/brands/popular": 22,
    "/api/v1/brands/featured": 18,
    "/api/v1/brands/alphabetical": 15,
    
    # ========== ПОЛЬЗОВАТЕЛИ И ПРОФИЛЬ (15-35) ==========
    "/api/v1/users/profile": 35,
    "/api/v1/users/{id}": 30,
    "/api/v1/users/{id}/orders": 27,
    "/api/v1/users/{id}/favorites": 22,
    "/api/v1/users/{id}/reviews": 20,
    "/api/v1/users/{id}/addresses": 18,
    "/api/v1/users/{id}/payment-methods": 16,
    "/api/v1/users/{id}/settings": 15,
    "/api/v1/users/{id}/activity": 12,
    "/api/v1/users/{id}/wishlist": 25,
    "/api/v1/users/bonuses": 14,
    "/api/v1/users/loyalty": 13,
    
    # ========== ЗАКАЗЫ (25-45) ==========
    "/api/v1/orders": 42,
    "/api/v1/orders/current": 38,
    "/api/v1/orders/history": 30,
    "/api/v1/orders/{id}": 45,
    "/api/v1/orders/{id}/status": 35,
    "/api/v1/orders/{id}/track": 32,
    "/api/v1/orders/{id}/cancel": 20,
    "/api/v1/orders/{id}/return": 15,
    "/api/v1/orders/{id}/invoice": 18,
    "/api/v1/orders/repeat": 25,
    "/api/v1/orders/quick-order": 28,
    
    # ========== КОРЗИНА (20-40) ==========
    "/api/v1/cart": 35,
    "/api/v1/cart/items": 40,
    "/api/v1/cart/items/{id}": 38,
    "/api/v1/cart/total": 32,
    "/api/v1/cart/count": 30,
    "/api/v1/cart/checkout": 37,
    "/api/v1/cart/validate": 25,
    "/api/v1/cart/clear": 20,
    "/api/v1/cart/save": 22,
    "/api/v1/cart/load": 24,
    
    # ========== ПЛАТЕЖИ (15-30) ==========
    "/api/v1/payments": 30,
    "/api/v1/payments/methods": 25,
    "/api/v1/payments/process": 28,
    "/api/v1/payments/{id}/status": 26,
    "/api/v1/payments/{id}/confirm": 18,
    "/api/v1/payments/refund": 12,
    "/api/v1/payments/history": 20,
    "/api/v1/payments/calculate": 22,
    
    # ========== ДОСТАВКА (15-28) ==========
    "/api/v1/delivery": 28,
    "/api/v1/delivery/methods": 25,
    "/api/v1/delivery/calculate": 27,
    "/api/v1/delivery/track/{id}": 22,
    "/api/v1/delivery/points": 20,
    "/api/v1/delivery/cities": 18,
    "/api/v1/delivery/addresses/validate": 15,
    
    # ========== ОТЗЫВЫ И РЕЙТИНГИ (20-35) ==========
    "/api/v1/reviews": 32,
    "/api/v1/reviews/{id}": 28,
    "/api/v1/reviews/product/{productId}": 35,
    "/api/v1/reviews/user/{userId}": 22,
    "/api/v1/reviews/latest": 25,
    "/api/v1/reviews/helpful": 20,
    "/api/v1/ratings": 30,
    "/api/v1/ratings/product/{productId}": 33,
    "/api/v1/ratings/summary": 26,
    
    # ========== АВТОРИЗАЦИЯ (5-20) ==========
    "/api/v1/auth/login": 20,
    "/api/v1/auth/register": 18,
    "/api/v1/auth/logout": 5,
    "/api/v1/auth/refresh": 15,
    "/api/v1/auth/verify": 12,
    "/api/v1/auth/password-reset": 10,
    "/api/v1/auth/password-change": 8,
    "/api/v1/auth/email-confirm": 7,
    "/api/v1/auth/social/{provider}": 14,
    "/api/v1/auth/2fa": 6,
    
    # ========== ПРОМО И АКЦИИ (10-25) ==========
    "/api/v1/promos": 22,
    "/api/v1/promos/validate": 25,
    "/api/v1/promos/active": 20,
    "/api/v1/promos/{code}": 18,
    "/api/v1/sales": 24,
    "/api/v1/sales/current": 22,
    "/api/v1/sales/upcoming": 15,
    "/api/v1/banners": 18,
    "/api/v1/banners/active": 16,
    
    # ========== УВЕДОМЛЕНИЯ (8-20) ==========
    "/api/v1/notifications": 20,
    "/api/v1/notifications/{id}": 16,
    "/api/v1/notifications/unread": 18,
    "/api/v1/notifications/settings": 12,
    "/api/v1/notifications/subscribe": 10,
    "/api/v1/notifications/unsubscribe": 8,
    
    # ========== КОНТЕНТ И СТРАНИЦЫ (12-25) ==========
    "/api/v1/pages": 22,
    "/api/v1/pages/{slug}": 25,
    "/api/v1/pages/home": 20,
    "/api/v1/pages/contacts": 15,
    "/api/v1/pages/about": 14,
    "/api/v1/blog": 18,
    "/api/v1/blog/{id}": 16,
    "/api/v1/blog/latest": 15,
    "/api/v1/faq": 13,
    "/api/v1/faq/categories": 12,
    
    # ========== ПОДПИСКИ (8-18) ==========
    "/api/v1/subscribe": 18,
    "/api/v1/subscribe/confirm": 12,
    "/api/v1/subscribe/unsubscribe": 10,
    "/api/v1/newsletter": 15,
    "/api/v1/newsletter/history": 8,
    
    # ========== АДМИНИСТРАТИВНЫЕ (3-15) ==========
    "/api/v1/admin/dashboard": 10,
    "/api/v1/admin/stats": 12,
    "/api/v1/admin/stats/sales": 15,
    "/api/v1/admin/stats/users": 13,
    "/api/v1/admin/stats/products": 11,
    "/api/v1/admin/users": 8,
    "/api/v1/admin/users/{id}": 7,
    "/api/v1/admin/products": 9,
    "/api/v1/admin/products/{id}": 8,
    "/api/v1/admin/orders": 14,
    "/api/v1/admin/orders/{id}": 12,
    "/api/v1/admin/reports": 6,
    "/api/v1/admin/reports/generate": 5,
    "/api/v1/admin/settings": 4,
    "/api/v1/admin/logs": 3,
    
    # ========== ФАЙЛЫ И ЗАГРУЗКИ (5-15) ==========
    "/api/v1/files/upload": 15,
    "/api/v1/files/{id}": 12,
    "/api/v1/files/images": 10,
    "/api/v1/files/documents": 8,
    "/api/v1/files/export": 7,
    "/api/v1/files/import": 5,
    
    # ========== ИНТЕГРАЦИИ (4-12) ==========
    "/api/v1/integrations/crm": 6,
    "/api/v1/integrations/analytics": 8,
    "/api/v1/integrations/cdn": 10,
    "/api/v1/integrations/webhook": 12,
    "/api/v1/integrations/webhook/{id}": 9,
    
    # ========== СИСТЕМНЫЕ (3-10) ==========
    "/api/v1/system/health": 8,
    "/api/v1/system/status": 10,
    "/api/v1/system/metrics": 6,
    "/api/v1/system/config": 4,
    "/api/v1/system/cache": 5,
    "/api/v1/system/queue": 3,
    "/api/v1/system/version": 7,
    
    # ========== ИЗБРАННОЕ И СПИСКИ (15-25) ==========
    "/api/v1/favorites": 25,
    "/api/v1/favorites/add": 22,
    "/api/v1/favorites/remove": 20,
    "/api/v1/favorites/check/{productId}": 18,
    "/api/v1/lists": 15,
    "/api/v1/lists/{id}": 17,
    "/api/v1/lists/create": 16,
    
    # ========== СРАВНЕНИЕ (15-25) ==========
    "/api/v1/compare": 22,
    "/api/v1/compare/add": 20,
    "/api/v1/compare/remove": 18,
    "/api/v1/compare/clear": 15,
    "/api/v1/compare/products": 25,
    
    # ========== КОНТАКТЫ И ПОДДЕРЖКА (8-18) ==========
    "/api/v1/support/tickets": 15,
    "/api/v1/support/tickets/{id}": 13,
    "/api/v1/support/chat": 18,
    "/api/v1/support/chat/message": 16,
    "/api/v1/contacts": 14,
    "/api/v1/contacts/send": 12,
    "/api/v1/feedback": 10,
    
    # ========== ГЕО-ДАННЫЕ (12-22) ==========
    "/api/v1/locations/countries": 22,
    "/api/v1/locations/cities": 20,
    "/api/v1/locations/regions": 18,
    "/api/v1/locations/streets": 15,
    "/api/v1/locations/coordinates": 12,
    
    # ========== ВАЛЮТЫ И ЦЕНЫ (15-25) ==========
    "/api/v1/currency": 22,
    "/api/v1/currency/convert": 25,
    "/api/v1/currency/rates": 20,
    "/api/v1/prices/convert": 23,
    "/api/v1/prices/history/{productId}": 15,
    
    # ========== СКИДКИ (12-20) ==========
    "/api/v1/discounts": 18,
    "/api/v1/discounts/active": 20,
    "/api/v1/discounts/for-product/{productId}": 16,
    "/api/v1/discounts/calculate": 15,
    "/api/v1/coupons": 14,
    "/api/v1/coupons/validate": 12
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
