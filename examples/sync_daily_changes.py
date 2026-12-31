"""Пример: ежедневная инкрементальная синхронизация изменений через /changes и sync_token."""
import argparse
import json
import os
from collections import Counter
from pathlib import Path

from python_client import RadarB2BClient

STATE_FILE = Path(".radar_sync_token")


def main():
    parser = argparse.ArgumentParser(description="Incremental sync via Radar Novostroek /changes")
    parser.add_argument("--since", help="Начальная дата YYYY-MM-DD (если нет сохранённого sync_token)")
    parser.add_argument("--region-id", type=int, default=None)
    parser.add_argument("--out", type=Path, default=Path("changes_batch.json"))
    args = parser.parse_args()

    since = args.since
    if not since and STATE_FILE.exists():
        since = STATE_FILE.read_text(encoding="utf-8").strip()
    if not since:
        raise SystemExit("Укажите --since YYYY-MM-DD при первом запуске")

    client = RadarB2BClient(os.getenv("RADAR_API_KEY", ""))
    items, next_token = client.fetch_changes(since=since, region_id=args.region_id)

    args.out.write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")
    STATE_FILE.write_text(next_token, encoding="utf-8")

    stats = Counter(item.get("type", "unknown") for item in items)
    print(f"Fetched {len(items)} changes -> {args.out}")
    print("Breakdown:", dict(stats))
    print("Saved next sync_token:", next_token)


if __name__ == "__main__":
    main()
