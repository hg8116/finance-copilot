"""Write synthetic SMS and their expected labels to a JSONL file.

Each line is {"message": "...", "expected": {...}}.

Usage (from the project root):
    uv run python scripts/make_dataset.py
    uv run python scripts/make_dataset.py -n 50 --seed 7 --out data/big.jsonl
    uv run python scripts/make_dataset.py --today 2026-12-15   # different message dates
"""

import argparse
import json
import random
from datetime import date
from pathlib import Path

from finance_copilot.data.generate_sms import (
    failed_upi,
    neft_salary,
    otp_message,
    promotion,
    upi_debit,
)

# Message dates count back from this date, so the same seed always gives the same file.
# Pass --today to use a different one.
DEFAULT_TODAY = date(2026, 11, 30)

# Add new template functions here as you write them.
TEMPLATES = [upi_debit, neft_salary, failed_upi, otp_message, promotion]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("-n", type=int, default=10, help="messages per template (default 10)")
    parser.add_argument("--seed", type=int, default=42, help="same seed gives the same file (default 42)")
    parser.add_argument("--out", type=Path, default=Path("data/synthetic.jsonl"), help="output file")
    parser.add_argument(
        "--today",
        type=date.fromisoformat,
        default=DEFAULT_TODAY,
        metavar="YYYY-MM-DD",
        help="date that message dates are counted back from (default: %(default)s)",
    )
    parser.add_argument("--shuffle", action="store_true", help="mix the templates instead of grouping them")
    parser.add_argument("--append", action="store_true", help="add to the file instead of replacing it")
    args = parser.parse_args()

    today = args.today
    rng = random.Random(args.seed)
    records = [make(rng, today) for make in TEMPLATES for _ in range(args.n)]
    if args.shuffle:
        rng.shuffle(records)

    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("a" if args.append else "w") as f:
        for r in records:
            expected = r.model_dump(mode="json", exclude={"id", "created_at", "raw_message"})
            f.write(json.dumps({"message": r.raw_message, "expected": expected}) + "\n")

    print(f"Wrote {len(records)} lines to {args.out} (seed={args.seed}, today={today})")


if __name__ == "__main__":
    main()
