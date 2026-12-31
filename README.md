# Радар новостроек — B2B REST API Examples

[![API Docs](https://img.shields.io/badge/OpenAPI-Swagger%20UI-2563eb)](https://www.radar-novostroek.ru/api/b2b/v1/docs)
[![B2B Portal](https://img.shields.io/badge/B2B-radar--novostroek.ru%2Fb2b-10b981)](https://www.radar-novostroek.ru/b2b)
[![License: MIT](https://img.shields.io/badge/License-MIT-lightgrey.svg)](LICENSE)

Примеры интеграции с **B2B REST API v1** сервиса **[«Радар новостроек»](https://www.radar-novostroek.ru/b2b)** — ежедневный мониторинг цен, скидок, наличия и истории квартир у 100 застройщиков России (1 100+ ЖК, 250 000+ активных лотов).

- **Base URL:** `https://www.radar-novostroek.ru/api/b2b/v1`
- **Интерактивная документация (OpenAPI / Swagger):** https://www.radar-novostroek.ru/api/b2b/v1/docs
- **Получить тестовый API-ключ на 3 дня:** https://www.radar-novostroek.ru/b2b
- **Открытые агрегированные индексы (CC BY 4.0):** [`radar-novostroek/russia-newbuilds-price-index`](https://github.com/radar-novostroek/russia-newbuilds-price-index)

---

## Авторизация

Все запросы требуют HTTP-заголовок с Bearer-токеном:

```http
Authorization: Bearer <YOUR_API_KEY>
Accept-Encoding: gzip
```

Ответы автоматически сжимаются `gzip` (страница `/flats` на 1 000 лотов весит ~35 КБ вместо ~390 КБ).

---

## Доступные эндпоинты (`v1`)

| Метод | Путь | Назначение |
|---|---|---|
| `GET` | `/me` | Информация о договоре, доступных регионах/ЖК и текущих лимитах |
| `GET` | `/regions` | Справочник регионов в зоне доступа |
| `GET` | `/developers` | Справочник застройщиков (опциональный фильтр `region_id`) |
| `GET` | `/projects` | Список ЖК с курсорной пагинацией (`region_id`, `developer_id`, `include_sold_out`, `limit`, `cursor`) |
| `GET` | `/projects/{project_id}` | Подробная карточка ЖК: агрегаты по комнатности и продажи по ДДУ (`наш.дом.рф`) |
| `GET` | `/flats` | Прайс-лист квартир с фильтрами (`project_id`, `developer_id`, `region_id`, `rooms`, `floor_min/max`, `area_min/max`, `price_min/max`, `status=active\|removed\|all`, `limit`, `cursor`) |
| `POST` | `/flats/history` | Полная история цен и событий (`listed`, `removed`, `relisted`) до 100 `flat_ids` за один запрос |
| `GET` | `/changes` | Инкрементальный поток изменений (`since`, `types`, `sync_token`) для ежедневной синхронизации |

---

## Быстрый старт (Python)

```bash
pip install -r requirements.txt
export RADAR_API_KEY="rn_live_your_key_here"   # Windows PowerShell: $env:RADAR_API_KEY="..."

# 1. Проверка ключа и доступных регионов
python examples/python_client.py

# 2. Выгрузка прайс-листа ЖК в CSV
python examples/export_project_to_csv.py --project-id 412 --out project_412.csv

# 3. Ежедневная инкрементальная синхронизация изменений (sync_token)
python examples/sync_daily_changes.py --since 2026-12-25
```

---

## Примеры в репозитории

- [`examples/python_client.py`](examples/python_client.py) — готовый клиент `RadarB2BClient` (курсорная пагинация, ретраи при `429`, пакетная история квартир, поток изменений).
- [`examples/export_project_to_csv.py`](examples/export_project_to_csv.py) — экспорт активных или всех квартир ЖК в CSV с динамикой за 7 и 30 дней.
- [`examples/sync_daily_changes.py`](examples/sync_daily_changes.py) — инкрементальная синхронизация событий `listed`, `relisted`, `removed`, `price_changed` с сохранением `sync_token`.
- [`examples/curl_examples.sh`](examples/curl_examples.sh) — готовые `curl`-команды для всех эндпоинтов.

---

## English Summary

Official code examples (Python & cURL) for the **[Radar Novostroek](https://www.radar-novostroek.ru/b2b) B2B REST API v1** — daily primary real estate prices, discounts, availability, and unit-level price history across Russia.

- OpenAPI / Swagger UI: https://www.radar-novostroek.ru/api/b2b/v1/docs
- Request a 3-day trial key: https://www.radar-novostroek.ru/b2b
- Open aggregated market dataset: https://github.com/radar-novostroek/russia-newbuilds-price-index
