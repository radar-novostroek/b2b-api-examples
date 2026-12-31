"""Минималистичный Python-клиент для Радар новостроек B2B REST API v1.

Документация: https://www.radar-novostroek.ru/api/b2b/v1/docs
Подключение и тестовый ключ: https://www.radar-novostroek.ru/b2b
"""
from __future__ import annotations

import os
import time
from typing import Any, Iterator

import requests


class RadarAPIError(RuntimeError):
    """Ошибка ответа B2B API."""

    def __init__(self, status_code: int, message: str, payload: Any = None):
        super().__init__(f"HTTP {status_code}: {message}")
        self.status_code = status_code
        self.payload = payload


class RadarB2BClient:
    """Синхронный клиент для /api/b2b/v1 с курсорной пагинацией и retry на 429."""

    DEFAULT_BASE_URL = "https://www.radar-novostroek.ru/api/b2b/v1"

    def __init__(
        self,
        api_key: str,
        base_url: str = DEFAULT_BASE_URL,
        timeout: float = 30.0,
        max_retries: int = 3,
    ):
        if not api_key:
            raise ValueError("API key is required (set RADAR_API_KEY env var).")
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.max_retries = max_retries
        self.session = requests.Session()
        self.session.headers.update(
            {
                "Authorization": f"Bearer {api_key}",
                "Accept": "application/json",
                "Accept-Encoding": "gzip",
                "User-Agent": "radar-novostroek-python-example/1.0",
            }
        )

    def _request(self, method: str, path: str, *, params: dict | None = None, json_body: dict | None = None) -> dict:
        url = f"{self.base_url}{path}"
        clean_params = {k: v for k, v in (params or {}).items() if v is not None}

        for attempt in range(1, self.max_retries + 1):
            resp = self.session.request(
                method,
                url,
                params=clean_params or None,
                json=json_body,
                timeout=self.timeout,
            )
            if resp.status_code == 429 and attempt < self.max_retries:
                retry_after = float(resp.headers.get("Retry-After", attempt * 2))
                time.sleep(min(retry_after, 30.0))
                continue
            if resp.status_code >= 400:
                try:
                    err = resp.json()
                    msg = err.get("error", {}).get("message") or err.get("detail") or resp.text
                except Exception:
                    err = None
                    msg = resp.text[:300]
                raise RadarAPIError(resp.status_code, msg, payload=err)
            return resp.json()

        raise RadarAPIError(429, "Rate limit exceeded after retries")

    def me(self) -> dict:
        """Договор, доступные регионы/ЖК и суточные лимиты."""
        return self._request("GET", "/me")

    def list_regions(self) -> list[dict]:
        """Доступные регионы."""
        return self._request("GET", "/regions")["items"]

    def list_developers(self, region_id: int | None = None) -> list[dict]:
        """Доступные застройщики."""
        return self._request("GET", "/developers", params={"region_id": region_id})["items"]

    def iter_projects(
        self,
        *,
        region_id: int | None = None,
        developer_id: int | None = None,
        include_sold_out: bool = False,
        limit: int = 500,
    ) -> Iterator[dict]:
        """Итератор по всем доступным ЖК с автоматической пагинацией."""
        cursor = None
        while True:
            page = self._request(
                "GET",
                "/projects",
                params={
                    "region_id": region_id,
                    "developer_id": developer_id,
                    "include_sold_out": str(include_sold_out).lower(),
                    "limit": limit,
                    "cursor": cursor,
                },
            )
            yield from page["items"]
            cursor = page.get("next_cursor")
            if not cursor:
                break

    def get_project(self, project_id: int) -> dict:
        """Карточка ЖК с разбивкой по комнатности и продажами по ДДУ."""
        return self._request("GET", f"/projects/{project_id}")

    def iter_flats(
        self,
        *,
        project_ids: list[int] | None = None,
        developer_id: int | None = None,
        region_id: int | None = None,
        rooms: list[int] | None = None,
        status: str = "active",
        price_min: int | None = None,
        price_max: int | None = None,
        area_min: float | None = None,
        area_max: float | None = None,
        limit: int = 1000,
    ) -> Iterator[dict]:
        """Итератор по квартирам с фильтрами и курсорной пагинацией."""
        cursor = None
        proj_param = ",".join(str(i) for i in project_ids) if project_ids else None
        rooms_param = ",".join(str(r) for r in rooms) if rooms else None
        while True:
            page = self._request(
                "GET",
                "/flats",
                params={
                    "project_id": proj_param,
                    "developer_id": developer_id,
                    "region_id": region_id,
                    "rooms": rooms_param,
                    "status": status,
                    "price_min": price_min,
                    "price_max": price_max,
                    "area_min": area_min,
                    "area_max": area_max,
                    "limit": limit,
                    "cursor": cursor,
                },
            )
            yield from page["items"]
            cursor = page.get("next_cursor")
            if not cursor:
                break

    def get_flats_history(
        self,
        flat_ids: list[str],
        *,
        date_from: str | None = None,
        date_to: str | None = None,
    ) -> dict:
        """История цен и событий по квартирам (до 100 flat_ids за вызов)."""
        if not flat_ids or len(flat_ids) > 100:
            raise ValueError("flat_ids must contain between 1 and 100 IDs")
        body: dict[str, Any] = {"flat_ids": flat_ids}
        if date_from:
            body["date_from"] = date_from
        if date_to:
            body["date_to"] = date_to
        return self._request("POST", "/flats/history", json_body=body)

    def fetch_changes(
        self,
        *,
        since: str,
        types: list[str] | None = None,
        region_id: int | None = None,
        developer_id: int | None = None,
        project_ids: list[int] | None = None,
        limit: int = 1000,
    ) -> tuple[list[dict], str]:
        """Загружает все изменения начиная с `since` и возвращает (items, next_sync_token)."""
        items: list[dict] = []
        cursor = None
        sync_token = since
        types_param = ",".join(types) if types else None
        proj_param = ",".join(str(i) for i in project_ids) if project_ids else None
        while True:
            page = self._request(
                "GET",
                "/changes",
                params={
                    "since": since,
                    "types": types_param,
                    "region_id": region_id,
                    "developer_id": developer_id,
                    "project_id": proj_param,
                    "limit": limit,
                    "cursor": cursor,
                },
            )
            items.extend(page["items"])
            cursor = page.get("next_cursor")
            if page.get("sync_token"):
                sync_token = page["sync_token"]
            if not cursor:
                break
        return items, sync_token


if __name__ == "__main__":
    key = os.getenv("RADAR_API_KEY", "")
    client = RadarB2BClient(key)
    info = client.me()
    print("Client:", info["client"]["name"])
    print("Access active:", info["access"]["active"], "| valid_to:", info["access"]["valid_to"])
    print("Limits:", info["limits"])
    regions = client.list_regions()
    print(f"Available regions ({len(regions)}):", [r["name"] for r in regions[:5]])
