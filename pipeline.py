"""Read, validate, transform, and write a CSV data pipeline."""

import argparse
import csv
from pathlib import Path


REQUIRED_COLUMNS = ("order_id", "customer_name", "region", "amount", "status")


def clean_text(value: str) -> str:
    return " ".join(value.strip().split())


def process_row(row: dict[str, str]) -> dict[str, str | int | float] | None:
    order_id = clean_text(row["order_id"]).upper()
    customer_name = clean_text(row["customer_name"]).title()
    region = clean_text(row["region"]).upper()
    status = clean_text(row["status"]).lower()

    try:
        amount = float(row["amount"])
    except (TypeError, ValueError):
        return None

    if not order_id or amount < 0:
        return None

    return {
        "order_id": order_id,
        "customer_name": customer_name,
        "region": region,
        "amount": round(amount, 2),
        "status": status,
        "amount_category": "high" if amount >= 100 else "low",
    }


def run_pipeline(input_path: Path, output_path: Path, rejected_path: Path) -> tuple[int, int]:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    rejected_path.parent.mkdir(parents=True, exist_ok=True)

    processed_count = 0
    rejected_count = 0

    with input_path.open("r", newline="", encoding="utf-8") as input_file:
        reader = csv.DictReader(input_file)
        missing = [column for column in REQUIRED_COLUMNS if column not in (reader.fieldnames or [])]
        if missing:
            raise ValueError(f"Missing required CSV columns: {', '.join(missing)}")

        fieldnames = [
            "order_id",
            "customer_name",
            "region",
            "amount",
            "status",
            "amount_category",
        ]

        with (
            output_path.open("w", newline="", encoding="utf-8") as output_file,
            rejected_path.open("w", newline="", encoding="utf-8") as rejected_file,
        ):
            writer = csv.DictWriter(output_file, fieldnames=fieldnames)
            writer.writeheader()

            rejection_fields = [*REQUIRED_COLUMNS, "reason"]
            rejected_writer = csv.DictWriter(rejected_file, fieldnames=rejection_fields)
            rejected_writer.writeheader()

            for row in reader:
                processed = process_row(row)
                if processed is None:
                    rejected = {column: row.get(column, "") for column in REQUIRED_COLUMNS}
                    rejected["reason"] = "invalid order_id or amount"
                    rejected_writer.writerow(rejected)
                    rejected_count += 1
                else:
                    writer.writerow(processed)
                    processed_count += 1

    return processed_count, rejected_count


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Process an order CSV file")
    project_root = Path(__file__).resolve().parent
    parser.add_argument(
        "--input",
        type=Path,
        default=project_root / "data" / "input" / "orders.csv",
        help="Input CSV path",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=project_root / "data" / "output" / "processed_orders.csv",
        help="Processed CSV path",
    )
    parser.add_argument(
        "--rejected",
        type=Path,
        default=project_root / "data" / "output" / "rejected_orders.csv",
        help="Rejected CSV path",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if not args.input.is_file():
        raise SystemExit(f"Input CSV not found: {args.input}")

    processed, rejected = run_pipeline(args.input, args.output, args.rejected)
    print(
        f"Pipeline complete: {processed} processed, "
        f"{rejected} rejected -> {args.output}"
    )


if __name__ == "__main__":
    main()
