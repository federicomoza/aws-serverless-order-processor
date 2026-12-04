"""
AWS Lambda Serverless Order Processor (SQS Event-Driven)
--------------------------------------------------------
Processes Amazon SQS order batches with idempotency protection, Colombia VAT
(IVA 19%) calculation, structured JSON logging for CloudWatch, and AWS SQS
partial batch failure reporting (`batchItemFailures`).
"""

from __future__ import annotations

from datetime import datetime, timezone
import json
from pathlib import Path
import sys
from typing import Any

IVA_RATE = 0.19


def log_json(level: str, event_name: str, **fields: Any) -> None:
    record = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "level": level,
        "event": event_name,
        **fields,
    }
    print(json.dumps(record, ensure_ascii=False))


def process_single_order(payload: dict[str, Any]) -> dict[str, Any]:
    """Validate an order payload and compute tax & grand total."""
    order_id = str(payload.get("order_id", "")).strip()
    customer_email = str(payload.get("customer_email", "")).strip()
    items = payload.get("items")

    if not order_id:
        raise ValueError("Missing order_id")
    if "@" not in customer_email:
        raise ValueError("Invalid customer_email")
    if not isinstance(items, list) or not items:
        raise ValueError("Order must contain at least one item")

    subtotal = 0.0
    for item in items:
        qty = int(item["quantity"])
        unit_price = float(item["unit_price"])
        if qty <= 0 or unit_price <= 0:
            raise ValueError("Item quantity and unit_price must be positive")
        subtotal += qty * unit_price

    tax = round(subtotal * IVA_RATE, 2)
    total = round(subtotal + tax, 2)

    return {
        "order_id": order_id,
        "customer_email": customer_email,
        "subtotal": round(subtotal, 2),
        "iva_19": tax,
        "total": total,
        "status": "PROCESSED",
    }


def handler(
    event: dict[str, Any],
    context: Any = None,
    processed_ids: set[str] | None = None,
) -> dict[str, Any]:
    """AWS Lambda entry point supporting SQS ReportBatchItemFailures."""
    seen = processed_ids if processed_ids is not None else set()
    failures: list[dict[str, str]] = []
    processed: list[dict[str, Any]] = []

    for record in event.get("Records", []):
        message_id = str(record.get("messageId", "unknown"))
        try:
            payload = json.loads(record.get("body", "{}"))
            order_id = str(payload.get("order_id", "")).strip()

            if order_id and order_id in seen:
                log_json("INFO", "order_duplicate_skipped", message_id=message_id, order_id=order_id)
                continue

            result = process_single_order(payload)
            seen.add(result["order_id"])
            processed.append(result)
            log_json("INFO", "order_processed", message_id=message_id, **result)
        except Exception as exc:
            log_json("ERROR", "order_failed", message_id=message_id, error=str(exc))
            failures.append({"itemIdentifier": message_id})

    return {
        "batchItemFailures": failures,
        "processedCount": len(processed),
    }


if __name__ == "__main__":
    event_file = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("sample_sqs_event.json")
    sample_event = json.loads(event_file.read_text(encoding="utf-8"))
    response = handler(sample_event)
    print(json.dumps(response, indent=2))
