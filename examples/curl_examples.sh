#!/usr/bin/env bash
# Примеры cURL-запросов к Радар новостроек B2B REST API v1
# Документация: https://www.radar-novostroek.ru/api/b2b/v1/docs

set -euo pipefail
BASE_URL="https://www.radar-novostroek.ru/api/b2b/v1"
: "${RADAR_API_KEY:?Set RADAR_API_KEY env variable first}"

# 1. Проверка договора, зоны доступа и лимитов
curl -sS --compressed \
  -H "Authorization: Bearer ${RADAR_API_KEY}" \
  "${BASE_URL}/me" | jq .

# 2. Доступные регионы
curl -sS --compressed \
  -H "Authorization: Bearer ${RADAR_API_KEY}" \
  "${BASE_URL}/regions" | jq .

# 3. Список ЖК (с фильтром по региону)
curl -sS --compressed \
  -H "Authorization: Bearer ${RADAR_API_KEY}" \
  "${BASE_URL}/projects?limit=50" | jq .

# 4. Карточка конкретного ЖК (комнатность + продажи по ДДУ)
curl -sS --compressed \
  -H "Authorization: Bearer ${RADAR_API_KEY}" \
  "${BASE_URL}/projects/412" | jq .

# 5. Прайс-лист активных 1- и 2-комнатных квартир ЖК
curl -sS --compressed \
  -H "Authorization: Bearer ${RADAR_API_KEY}" \
  "${BASE_URL}/flats?project_id=412&rooms=1,2&status=active&limit=100" | jq .

# 6. История цен и событий по списку квартир (до 100 шт. за запрос)
curl -sS --compressed -X POST \
  -H "Authorization: Bearer ${RADAR_API_KEY}" \
  -H "Content-Type: application/json" \
  -d '{"flat_ids": ["9-66214", "9-66215"], "date_from": "2026-06-01"}' \
  "${BASE_URL}/flats/history" | jq .

# 7. Инкрементальная лента изменений с даты
curl -sS --compressed \
  -H "Authorization: Bearer ${RADAR_API_KEY}" \
  "${BASE_URL}/changes?since=2026-12-25&types=price_changed,listed,removed&limit=500" | jq .
