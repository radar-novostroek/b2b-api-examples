"""Пример: выгрузка всех квартир выбранного ЖК в CSV через B2B API."""
import argparse
import csv
import os
from pathlib import Path

from python_client import RadarB2BClient

COLUMNS = [
    "flat_id",
    "project_id",
    "developer_id",
    "rooms",
    "area_m2",
    "floor",
    "floors_total",
    "building",
    "completion",
    "price",
    "price_promo",
    "price_m2",
    "price_7d_ago",
    "price_30d_ago",
    "sale_status",
    "listed_at",
    "removed_at",
    "url",
]


def main():
    parser = argparse.ArgumentParser(description="Export project flats from Radar Novostroek B2B API to CSV")
    parser.add_argument("--project-id", type=int, required=True, help="ID ЖК из /projects")
    parser.add_argument("--status", choices=("active", "removed", "all"), default="active")
    parser.add_argument("--out", type=Path, default=Path("flats_export.csv"))
    args = parser.parse_args()

    client = RadarB2BClient(os.getenv("RADAR_API_KEY", ""))
    count = 0
    with args.out.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=COLUMNS, extrasaction="ignore")
        writer.writeheader()
        for flat in client.iter_flats(project_ids=[args.project_id], status=args.status):
            writer.writerow(flat)
            count += 1
    print(f"Exported {count} flats to {args.out}")


if __name__ == "__main__":
    main()
